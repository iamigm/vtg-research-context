"""Replace a completed four-digit pilot with FP32-roundtripping nine-digit edges.

Restore all original merged nodes from native traces. Teacher-force exactly
the remaining token-ID prefixes. Recheck both coverage criteria at the new
precision, then add only the still-required prefixes under the original cap.
"""
from __future__ import annotations

import concurrent.futures as futures
import copy
import json
import os
import time
from collections import Counter

from . import (
    STORE, LIMIT, SIGNIFICANT_DIGITS, Codec, Scan, probability,
    count_nodes, rounded, csv_read, exclusive, iter_trees, now,
)
from .build import (
    script_hashes, Progress, VALID, META, COST, dump_query, read,
    resume, save, setup, sha,
)
from .sources import samples, merge_query, input_hash
from .expand import expand, verify_merge

STAGE = "precision"

# Original (flat script) and relocated source digests. These are the three
# frozen decoder dependencies of the 4-digit predecessor. A legacy receipt
# is valid only when BOTH its original hash and the new file hash match.
_RELOCATION = {
    "gpu.py": (
        "e4a9c06ec83c4089b5e8ce23dacfee2cdd2c6185ed0930caab83afad1fa741da",
        "47d1fa7905d672f813c5b1db129e7f5c5ad5e955e9e05f3e95cd596a11c78e23",
    ),
    "sources.py": (
        "74f4c6a9e4e41a6728b555ee0ff0035e63716101c3077bffe42cd759bb6e6fe8",
        "507832d264db9e4ed8d13ecee7cc60452204c8205d8981737c451ec2ffcaacf5",
    ),
    "time.py": (
        "80eefd6de37f347a5ece4cafe578b75e54746fd9db53b5e9f3f771c48f62bb93",
        "80eefd6de37f347a5ece4cafe578b75e54746fd9db53b5e9f3f771c48f62bb93",
    ),
}


def verify_decoder_sources(previous, current):
    for name, (old_hash, new_hash) in _RELOCATION.items():
        key = "rollout_tree/" + name
        actual = current[key]
        if key in previous:
            matches = actual == previous[key]
        else:
            matches = (previous.get("rollout_tree_" + name) == old_hash
                       and actual == new_hash)
        if not matches:
            raise ValueError(f"Decoder source changed: {key}")


def replace_node(node, native, codec, *, source, stats):
    """Keep the old key set (including tied tokens) and every existing child."""
    for key, edge in node.items():
        i = codec.ids[key]
        p = native[i]
        old = probability(edge)
        if float(format(p, ".4g")) != old:
            if source:
                raise ValueError(f"source changed for token {key!r}: {old} vs {p}")
            stats["different_at_four_digits"] += 1
            stats["max_replay_delta"] = max(stats["max_replay_delta"], abs(old - p))
        value = rounded(p)
        if isinstance(edge, list):
            edge[0] = value
        else:
            node[key] = value
    stats["source_edges" if source else "replayed_edges"] += len(node)


def restore(tree, sample, info, codec, expected):
    """Populate source values on CPU and identify all missing distributions by ID."""
    meta, source, _, _ = merge_query(sample)
    key = info["sample_key"]
    if (meta["input_hash"] != info["input_hash"] or meta["sample_key"] != key
            or len(source) != int(expected["existing_nodes"])):
        raise ValueError(f"baseline source identity changed for {key}")
    # Keep a snapshot only in memory for reconstructing the original BF16 batch
    # sequence if the depth-major replay changes a retained probability.
    original_tree = copy.deepcopy(tree) if int(expected["new_nodes"]) else None
    todo = {}
    stats = Counter(source_nodes=len(source), different_at_four_digits=0, max_replay_delta=0.)
    stack = [((), tree)]
    while stack:
        path, node = stack.pop()
        if path in source:
            original = source.pop(path)
            if len(original) != len(node):
                raise ValueError(f"trace key count mismatch for {key} {path}")
            replace_node(node, original, codec, source=True, stats=stats)
        else:
            todo[path] = node
        for label, edge in node.items():
            if isinstance(edge, list):
                stack.append((path + (codec.ids[label],), edge[1]))
    if source or len(todo) != int(expected["new_nodes"]):
        raise ValueError(f"old path inventory mismatch for {key}")
    if stats["source_nodes"] + len(todo) != int(info["nodes"]):
        raise ValueError(f"old node count mismatch for {key}")
    stats["replayed_nodes"] = len(todo)
    return tree, todo, stats, original_tree, int(expected["batch_capacity"] or 128)


def compute(task, codec, engine, smoke, progress):
    from .precision_gpu import replay, replay_historical
    key, info, restored, prepared, query = task
    t = time.monotonic()
    tree, todo, stats, original_tree, capacity = restored.result()
    existing = int(info["nodes"])
    session = None
    scan = None
    last = time.monotonic()
    replayed = 0
    def tick(**details):
        progress.update("precision_replay", sample_key=key, replay_total=stats["replayed_nodes"],
                        active_replayed=replayed, **details)
    if not todo:
        scan = Scan(tree, search=True)
    try:
        if todo or (not scan.done() and scan.heap and existing < LIMIT):
            progress.update("prefill", sample_key=key)
            data = prepared.result() if prepared else engine.prepare(key, query)
            if input_hash(data[1]["hashes"]) != info["input_hash"]:
                raise ValueError(f"tensor mismatch for {key}")
            session = engine.prefill(data)
            if smoke:
                progress.update("gpu_smoke", sample_key=key)
                result = session.smoke()
                save(VALID / "precision_gpu_smoke.json", result)
                if not result["passed"]:
                    raise ValueError("precision GPU smoke failed")
                smoke = False
            tick()
            edges = {path: tuple(map(codec.ids.__getitem__, node)) for path, node in todo.items()}
            # Check against the original four-digit grid *before* changing the
            # working tree. A changed reduction order can perturb BF16 decoding.
            # In that case use the exact original search batches with this same
            # video prefill and check every edge again.
            pending = {}
            for path, native in replay(session, edges, edges):
                node = todo[path]
                if any(float(format(native[codec.ids[k]], ".4g")) != probability(e)
                       for k, e in node.items()):
                    stats["historical_replay"] = 1
                    stats["fast_nodes_before_fallback"] = replayed
                    pending.clear()
                    replayed = 0
                    tick(historical_replay=True)
                    break
                pending[path] = native
                replayed += 1
                if time.monotonic() - last >= 6:
                    tick()
                    last = time.monotonic()
            if stats["historical_replay"]:
                for path, native in replay_historical(session, original_tree, edges, codec, capacity):
                    pending[path] = native
                    replayed += 1
                    if time.monotonic() - last >= 6:
                        tick(historical_replay=True)
                        last = time.monotonic()
            if pending.keys() != todo.keys():
                raise ValueError(f"missing replay paths: {key}")
            for path, native in pending.items():
                replace_node(todo[path], native, codec, source=False, stats=stats)
            pending.clear()
            if stats["different_at_four_digits"]:
                raise ValueError(f"historical replay mismatch, {key}: {stats}")
            scan = Scan(tree, search=True)
            cost = expand(scan, existing, codec, session, tick)
            cost.update(session.cost())
        else:
            cost = dict(new_nodes=0, stop="target" if scan.done() else "node_limit",
                        gpu_seconds=0., prefill_count=0, rounds=0)
        cost.update(stats)
        cost.update(existing_nodes=existing, wall_seconds=time.monotonic() - t)
        if not scan.done() and existing + cost["new_nodes"] != LIMIT:
            raise ValueError(f"neither stopping criterion met for {key}")
        if count_nodes(tree) != existing + cost["new_nodes"] or count_nodes(tree) > LIMIT:
            raise ValueError(f"invalid expanded node count for {key}")
        return tree, cost, smoke
    finally:
        if session is not None:
            session.close()


def run_queries(records, progress):
    from .precision_gpu import Engine
    from collections import namedtuple
    Task = namedtuple("Task", ["key", "info", "restored", "prepared", "query"])
    rows = {s["sample_key"]: s for s in samples()}
    info = {r["sample_key"]: r for r in csv_read(STORE / "queries.csv")}
    costs = {r["sample_key"]: r for r in csv_read(COST / "queries.csv")}
    assert set(rows) == set(info) == set(costs) and len(rows) == 900
    progress.update("loading_model")
    codec = Codec()
    engine = Engine()
    smoke = True
    iterator = ((k, tree) for k, tree in iter_trees(STORE) if k not in records)
    prefetch = int(os.environ.get("TREE_PREFETCH", "1"))
    with futures.ThreadPoolExecutor(1) as data_cpu, futures.ThreadPoolExecutor(1) as video_cpu:
        def schedule():
            pair = next(iterator, None)
            if pair is None:
                return None
            key, tree = pair
            row = rows[key]
            prepared = (video_cpu.submit(engine.prepare, key, row["query"])
                        if int(costs[key]["new_nodes"]) else None)
            restored = data_cpu.submit(restore, tree, row, info[key], codec, costs[key])
            return Task(key, info[key], restored, prepared, row["query"])

        task = schedule()
        while task:
            key = task.key
            task.restored.result()
            if task.prepared:
                task.prepared.result()
            pending = schedule() if prefetch else None
            tree, cost, smoke = compute(task, codec, engine, smoke, progress)
            record = dump_query(STAGE, tree, task.info, cost=cost)
            records[key] = record
            progress.add(record)
            progress.update("query_complete", sample_key=key, resolved=record["row"]["resolved"],
                            replayed=cost["replayed_nodes"], added=cost["new_nodes"],
                            gpu_seconds=cost["gpu_seconds"])
            print(now(), key, json.dumps(cost), flush=True)
            task = pending if prefetch else schedule()


def main():
    setup()
    if SIGNIFICANT_DIGITS != 9:
        raise RuntimeError("9-digit writer required")
    with exclusive(STORE):
        progress = Progress(STAGE)
        digits = read(STORE / "input.json")["probability"]["significant_digits"]
        if digits not in (4, 9):
            raise ValueError(f"unsupported precision {digits}")
        if digits == 9 and (VALID / "precision.json").exists():
            check = read(VALID / "precision.json")
            assert check["passed"] and all(sha(STORE / n) == h for n, h in check["sha256"].items())
            from .precision_publish import cleanup
            cleanup(check)
            progress.counts.update(Counter(r["dataset"] for r in csv_read(STORE / "queries.csv")))
            progress.nodes = check["nodes"]
            progress.update("complete")
            return
        records = resume(STAGE, progress)
        if digits == 4:
            progress.update("checking_predecessor_hashes")
            old = read(VALID / "expand.json")
            verify_merge(old)
            assert old["nodes"] == 9663180
            assert len(records) <= 900
            current = script_hashes()
            verify_decoder_sources(read(META / "environment.json")["scripts"], current)
            save(META / "precision_input.json", dict(timestamp=now(), original=old,
                precision=9, previous=4, prefill="once per query needing inference",
                source_priority="original merge", batch=int(os.environ.get("ROLLOUT_TREE_BATCH","128")),
                strategy="replay retained token-ID paths, then top up both original coverage targets",
                scripts=current))
            if len(records) < 900:
                run_queries(records, progress)
        if len(records) != 900:
            raise ValueError("incomplete checkpoint set")
        from .precision_publish import publish_precision
        publish_precision(records, progress, digits)
        progress.update("complete")


if __name__ == "__main__":
    main()
