"""Stage 2. Batched best-first expansion using only stored edges and model inputs."""
from __future__ import annotations

import concurrent.futures as futures
import heapq
import importlib.metadata
import json
import math
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

from rollout_tree import (
    Codec, DATASETS, LIMIT, MODEL, PROJECT, RUN, STORE, Scan, count_nodes, csv_read,
    exclusive, iter_trees, now, probability,
)
from rollout_tree_build import (
    COHORT, META, METRICS, VALID, Progress, checkpoint, clean_checkpoints,
    dump_query, publish, read, resume, save, setup, sha,
)


def choose(scan, capacity):
    """Pop the highest joint masses globally, *then* partition that batch by depth.

    Stop growing a batch as soon as its total weight could resolve all
    outstanding deficits. No local probability, grammar or GT filter.
    """
    need = max(0., .99 - scan.resolved)
    deficits = {id(g): .95 * g[0] - g[1] for g in scan.groups.values() if g[1] < (.95 - 1e-12) * g[0]}
    selected = []
    while scan.heap and len(selected) < capacity:
        item = heapq.heappop(scan.heap)
        selected.append(item)
        need += item[0]
        for g in item[3]:
            if id(g) in deficits:
                deficits[id(g)] += item[0]
                if deficits[id(g)] <= 0:
                    del deficits[id(g)]
        if need <= 0 and not deficits:
            break
    return selected


def expand(scan, existing, codec, session, tick=None, limit=LIMIT):
    """Mutate unresolved scalar leaves only. No sample metadata enters this loop."""
    n = rounds = 0
    last = time.monotonic()
    while not scan.done() and n + existing < limit and scan.heap:
        batch = choose(scan, min(limit - existing - n, session.batch_size))
        by_depth = defaultdict(list)
        for item in batch:
            by_depth[len(item[1])].append(item)
        predictions = {}
        for depth, items in by_depth.items():
            if depth > session.max_depth:
                raise RuntimeError(f"context overflow at answer depth {depth}")
            paths = [tuple(map(codec.ids.__getitem__, x[1])) for x in items]
            outputs = session.predict(paths)
            assert len(outputs) == len(items)
            for item, output in zip(items, outputs):
                predictions[item[1]] = codec.top(output)
        for item in batch:
            scan.expand(item, predictions.pop(item[1]))
            n += 1
        rounds += 1
        if tick is not None and time.monotonic() - last > 5.:
            tick(active_new_nodes=n, active_resolved=scan.resolved,
                 active_unresolved=scan.unresolved, active_min_local=scan.local_min())
            last = time.monotonic()
    stop = ("target" if scan.done() else "node_limit" if n + existing >= limit else "no_stored_frontier")
    return dict(new_nodes=n, stop=stop, rounds=rounds)


def check_extension(before, after):
    """Confirm every existing edge, probability, and old subtree survives."""
    stack = [(before, after)]
    while stack:
        old, new = stack.pop()
        if old.keys() != new.keys():
            raise ValueError("changed stored top tokens")
        for key, e in old.items():
            if probability(e) != probability(new[key]):
                raise ValueError("changed stored probability")
            if isinstance(e, list):
                if not isinstance(new[key], list):
                    raise ValueError("lost historical prefix")
                stack.append((e[1], new[key][1]))


def todo(records, sample_info):
    for dataset in DATASETS:
        for key, tree in iter_trees(STORE, dataset):
            if key in records:
                continue
            scan = Scan(tree, search=True)
            existing = count_nodes(tree)
            if existing != int(sample_info[key]["nodes"]):
                raise ValueError(f"node count changed for {key}")
            yield key, tree, scan, existing


def verify_merge(stage1):
    assert stage1["passed"] and stage1["queries"] == 900
    for name, h in stage1["sha256"].items():
        assert sha(STORE / name) == h, name
    cfg = read(STORE / "input.json")
    assert sha(COHORT) == cfg["cohort_sha256"]
    with futures.ThreadPoolExecutor(max_workers=4) as pool:
        hashes = cfg["weights_sha256"]
        assert list(pool.map(sha, (MODEL / name for name in hashes))) == list(hashes.values())


def run_queries(samples, records, info, progress):
    """Prepare one CPU input ahead, with exactly one model and one GPU session."""
    progress.update("loading_model")
    from rollout_tree_gpu import Engine
    from rollout_tree_sources import input_hash
    engine = Engine()
    codec = Codec()
    assert engine.tokenizer.decode([151645], skip_special_tokens=False) == codec.key[151645]
    queries = {s["sample_key"]: s["query"] for s in samples}
    iterator = todo(records, info)
    smoke_needed = True
    prefetch = int(os.environ.get("TREE_PREFETCH", "1"))
    with futures.ThreadPoolExecutor(max_workers=1) as cpu:
        def schedule():
            task = next(iterator, None)
            if task is None:
                return
            key, _, scan, existing = task
            prepared = None
            if not scan.done() and scan.heap and existing < LIMIT:
                prepared = cpu.submit(engine.prepare, key, queries[key])
            return task, prepared

        pending = schedule()
        while pending is not None:
            (key, tree, scan, existing), prepared = pending
            start = time.monotonic()
            progress.update("preparing", sample_key=key)
            if prepared is None:
                cost = dict(gpu_seconds=0., prefill_count=0, new_nodes=0, rounds=0,
                            stop=("target" if scan.done() else
                                  "node_limit" if existing >= LIMIT else "no_stored_frontier"))
                pending = schedule()
            else:
                data = prepared.result()
                if input_hash(data[1]["hashes"]) != info[key]["input_hash"]:
                    raise ValueError(f"input tensor digest changed for {key}")
                pending = schedule() if prefetch else None
                progress.update("prefill", sample_key=key)
                session = engine.prefill(data)
                del data, prepared
                try:
                    if smoke_needed:
                        progress.update("gpu_smoke", sample_key=key)
                        smoke = session.smoke()
                        save(VALID / "gpu_smoke.json", smoke)
                        assert smoke["passed"]
                        smoke_needed = False
                    def tick(**fields):
                        progress.update("expanding", sample_key=key, existing_nodes=existing,
                                        batch_capacity=session.batch_size, **fields)
                    tick(active_new_nodes=0, active_resolved=scan.resolved)
                    cost = expand(scan, existing, codec, session, tick)
                    cost.update(session.cost())
                    assert cost["decoder_inputs"] == cost["new_nodes"] + cost["replay_tokens"]
                finally:
                    session.close()
                    del session
                if not prefetch:
                    pending = schedule()
            cost.update(wall_seconds=time.monotonic() - start, existing_nodes=existing)
            record = dump_query("expand", tree, info[key], cost=cost)
            assert record["row"]["nodes"] == existing + cost["new_nodes"] <= LIMIT
            assert record["met_both"] == (cost["stop"] == "target")
            for name, value in scan.totals().items():
                assert math.isclose(value, record["row"][name], abs_tol=1e-8)
            records[key] = record
            progress.add(record)
            progress.update("query_complete", sample_key=key, new_nodes=cost["new_nodes"],
                            gpu_seconds=cost["gpu_seconds"], resolved=scan.resolved, stop=cost["stop"])
            print(now(), key, json.dumps(cost), flush=True)


def verify_extensions(records, progress):
    import lzma
    for key, old in iter_trees(STORE):
        path = checkpoint("expand") / f"{key}.xz"
        with lzma.open(path) as stream:
            rec = json.load(stream)
        assert rec["q"] == key
        check_extension(old, rec["tree"])
        assert records[key]["row"]["nodes"] <= LIMIT
    save(VALID / "preservation.json", dict(queries=900, passed=True, timestamp=now(),
         checked="all original probabilities, top token keys, expanded descendants and ID paths"))


def finish(progress):
    from artifact_store import register
    from rollout_tree_example import example
    progress.update("verifying_example_and_registry")
    report = read(METRICS / "expand.json")
    table = example(STORE, METRICS / "expand_iou.csv")
    assert report["queries"] == 900 and report["nodes"] == read(VALID / "expand.json")["nodes"]
    assert read(VALID / "preservation.json")["passed"]
    assert len(csv_read(RUN / "compute_cost/queries.csv")) == 900
    for name, h in read(VALID / "expand.json")["sha256"].items():
        assert sha(STORE / name) == h
    register("rollout_tree.qwen3vl8b-instruct_fps2_px100352_video-query", "token_traces",
             STORE, "Native next-token rollout trees, pilot 900, one tree per input, BF16",
             "rollout_tree_run.py", "nested_pilot_v1.pilot_900", "complete",
             ["nested_pilot_v1.900.cohort", "probability_budget.pilot900.search",
              "temporal_mode_search.capped_rollouts.pilot900.responses"])
    save(VALID / "complete.json", dict(passed=True, timestamp=now(), queries=900,
         nodes=report["nodes"], new_nodes=report["new_nodes"], gpu_seconds=report["gpu_seconds"],
         below_99=report["below_99"], iou_example=table))
    progress.update("complete")


def main():
    setup()
    with exclusive(STORE):
        progress = Progress("expand")
        if not (VALID / "expand.json").exists():
            records = resume("expand", progress)
            progress.update("checking_merge")
            samples = [{k: row[k] for k in ("sample_key", "dataset", "query")} for row in read(COHORT)]
            if len(records) < 900:
                verify_merge(read(VALID / "merge.json"))
                info = {r["sample_key"]: r for r in csv_read(STORE / "queries.csv")}
                sys.path.insert(0, str(PROJECT.parent / "_shared/timelens/runtime/timelens_deps"))
                versions = {p: importlib.metadata.version(p) for p in
                            ("torch", "transformers", "tokenizers", "flash-attn")}
                save(META / "environment.json", dict(timestamp=now(), versions=versions,
                    python=sys.version, batch_ceiling=int(os.environ.get("ROLLOUT_TREE_BATCH", "128")),
                    scripts={p.name: sha(p) for p in Path(__file__).parent.glob("rollout_tree*.py")}))
                run_queries(samples, records, info, progress)
            assert len(records) == 900
            progress.update("checking_original_distributions")
            if not (VALID / "preservation.json").exists():
                verify_extensions(records, progress)
            publish("expand", samples, records, progress)
        else:
            clean_checkpoints("expand")
            progress.counts.update({d: 300 for d in DATASETS})
            progress.nodes = read(VALID / "expand.json")["nodes"]
        finish(progress)


if __name__ == "__main__":
    main()

