"""Verify the FP32 pilot in staging, then replace the local store as one unit."""
from __future__ import annotations

import ctypes
import hashlib
import os
import re
from pathlib import Path
from tempfile import TemporaryDirectory

from rollout_tree import (
    STORE, DATASETS, HISTORY_FIELDS, FP32, LIMIT, MAX_SHARD_BYTES, SIGNIFICANT_DIGITS,
    csv_write, csv_read, exclusive, iter_trees, now, probability, write_shards,
)
from rollout_tree_build import (
    VALID, COST, METRICS, checkpoint, clean_checkpoints, metrics, read, save, sha,
    summary, validate_query,
)
from rollout_tree_example import example

STAGE = "precision"
EXPECTED_INVENTORY = (900, 2414509, 7248671, 50836660)
IDENTITY = ("sample_key", "dataset", "duration", "gt", "greedy", "greedy_span", "input_hash")


def exchange(first, second):
    """Linux RENAME_EXCHANGE keeps a complete directory visible even on failure."""
    libc = ctypes.CDLL(None, use_errno=True)
    fn = libc.renameat2
    fn.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)
    fn.restype = ctypes.c_int
    if fn(-100, os.fsencode(first), -100, os.fsencode(second), 2):
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err))
    for parent in {first.parent, second.parent}:
        fd = os.open(parent, os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def verify_files(folder, hashes):
    if set(p.name for p in folder.iterdir()) != set(hashes):
        raise ValueError(f"Unexpected file set in {folder}")
    for name, expected in hashes.items():
        path = folder / name
        if path.is_symlink() or not path.is_file() or sha(path) != expected:
            raise ValueError(f"File changed during migration: {path}")


def verify_edges(old, new):
    """Compare via binary32 to avoid double rounding at four-digit midpoints."""
    stack = [(old, new)]
    edges = previous = 0
    while stack:
        before, after = stack.pop()
        if before is not None:
            if before.keys() != after.keys():
                raise ValueError("The stored token IDs changed")
            previous += len(before)
        edges += len(after)
        for key, edge in after.items():
            p = probability(edge)
            original = FP32.unpack(FP32.pack(p))[0]
            if float(format(original, ".9g")) != p:
                raise ValueError(f"Invalid FP32 encoding of {key!r}: {p}")
            prior = before[key] if before is not None else None
            if prior is not None and float(format(original, ".4g")) != probability(prior):
                raise ValueError(f"Historical probability mismatch on {key!r}")
            if isinstance(prior, list) and not isinstance(edge, list):
                raise ValueError("Lost an expanded historical prefix")
            if isinstance(edge, list):
                stack.append((prior[1] if isinstance(prior, list) else None, edge[1]))
    return previous, edges


def statistics(records):
    result = metrics(STAGE, records)
    costs = [r["cost"] for r in records]
    for field in ("source_nodes", "source_edges", "replayed_nodes", "replayed_edges",
                  "different_at_four_digits", "historical_replay", "prefill_count"):
        result[field] = sum(c.get(field, 0) for c in costs)
    result["replayed_nodes_per_query"] = summary(c["replayed_nodes"] for c in costs)
    result["gpu_seconds_scope"] = "completed production queries, including retries within prefill, excluding smoke"
    return result


def checked_blobs(keys, records):
    for key in keys:
        blob = (checkpoint(STAGE) / f"{key}.xz").read_bytes()
        if hashlib.sha256(blob).hexdigest() != records[key]["xz_sha256"]:
            raise ValueError(f"Bad checkpoint for {key}")
        yield blob


def verify_record(old, record):
    row, cost = record["row"], record["cost"]
    key = old["sample_key"]
    if any(old[k] != row[k] for k in IDENTITY):
        raise ValueError(f"Metadata changed for {key}")
    if not (int(old["nodes"]) == cost["existing_nodes"] == cost["source_nodes"] + cost["replayed_nodes"]
            and row["nodes"] == cost["existing_nodes"] + cost["new_nodes"] <= LIMIT
            and cost["prefill_count"] == int(bool(cost["replayed_nodes"] or cost["new_nodes"]))
            and cost["different_at_four_digits"] == 0):
        raise ValueError(f"Invalid replay counts for {key}")
    if record["met_both"] != (cost["stop"] == "target") or (
            not record["met_both"] and (cost["stop"] != "node_limit" or row["nodes"] != LIMIT)):
        raise ValueError(f"Invalid stopping rule for {key}")


def assemble(out, records, progress):
    old_rows = csv_read(STORE / "queries.csv")
    if len(old_rows) != len(records) or {r["sample_key"] for r in old_rows} != records.keys():
        raise ValueError("Missing or duplicate queries")
    ordered = [records[r["sample_key"]] for r in old_rows]
    for before, r in zip(old_rows, ordered):
        verify_record(before, r)
    report = statistics(ordered)
    report["by_dataset"] = {}
    for dataset in DATASETS:
        selected = [r for r in ordered if r["row"]["dataset"] == dataset]
        keys = [r["row"]["sample_key"] for r in selected]
        if len(keys) != 300:
            raise ValueError(f"Wrong pilot size for {dataset}")
        files = write_shards(out, dataset, checked_blobs(keys, records))
        stats = report["by_dataset"][dataset] = statistics(selected)
        if any(p.stat().st_size > MAX_SHARD_BYTES for p in files):
            raise ValueError(f"Oversized shard for {dataset}")
        stats["tree_bytes"] = sum(p.stat().st_size for p in files)
        edges = previous = 0
        for i, (expected, (old_key, old), (key, tree)) in enumerate(zip(
                keys, iter_trees(STORE, dataset), iter_trees(out, dataset), strict=True), 1):
            if key != expected or key != old_key:
                raise ValueError(f"Changed tree order for {key}")
            validate_query(tree, records[key])
            n_old, n_new = verify_edges(old, tree)
            previous += n_old
            edges += n_new
            if i % 20 == 0:
                progress.update("validating", dataset=dataset, verified=i, sample_key=key)
        if previous != stats["source_edges"] + stats["replayed_edges"]:
            raise ValueError(f"Incomplete edge verification for {dataset}")
        stats.update(edges=edges, previous_edges=previous, leaves=edges-stats["nodes"]+len(keys))
    for k in ("edges", "previous_edges", "leaves"):
        report[k] = sum(d[k] for d in report["by_dataset"].values())
    cfg = read(STORE / "input.json")
    cfg["probability"]["significant_digits"] = SIGNIFICANT_DIGITS
    cfg["mass"] = cfg["mass"].replace("4-digit rounding", "9-digit FP32 round-trip serialization")
    save(out / "input.json", cfg)
    csv_write(out / "queries.csv", [r["row"] for r in ordered])
    history = csv_read(STORE / "history.csv")
    if int(history[-1]["total_nodes"]) + report["new_nodes"] != report["nodes"]:
        raise ValueError("History does not agree with new node count")
    history.append(dict(date=now(), experiment="baseline_precision_9",
                        new_nodes=report["new_nodes"], total_nodes=report["nodes"]))
    csv_write(out / "history.csv", history, HISTORY_FIELDS)
    report["file_bytes"] = {p.name: p.stat().st_size for p in sorted(out.iterdir())}
    report["tree_bytes"] = sum(v for k, v in report["file_bytes"].items() if k.endswith(".xz"))
    report["total_bytes"] = sum(report["file_bytes"].values())
    return report, ordered


def write_metrics(out, report, ordered):
    fields = ("sample_key", "nodes", "resolved", "unresolved", "invalid", "rounding_excess")
    table = [dict({k: r["row"][k] for k in fields}, local_min=r["local_min"],
                  local_groups=r["local_groups"], met_both=r["met_both"]) for r in ordered]
    csv_write(METRICS / "precision_coverage.csv", table)
    csv_write(METRICS / "precision_below_99.csv", [r for r in table if r["resolved"] < .99-1e-12],
              list(table[0]))
    costs = [dict(sample_key=r["row"]["sample_key"], **r["cost"]) for r in ordered]
    csv_write(COST / "precision.csv", costs, list(dict.fromkeys(k for r in costs for k in r)))
    report["iou_example"] = example(out, METRICS / "precision_iou.csv")
    save(METRICS / "precision.json", report)


def update_collection(report):
    path = STORE.parent / "README.md"
    if not path.exists():
        return
    original = path.read_text()
    text = original.replace("트리의 확률 정본은 유효숫자 4자리다.",
                            "트리 확률은 FP32로 다시 읽으면 원래 값이 복원되도록 유효숫자 9자리로 저장한다.")
    heading = "#### [" + STORE.name + "]"
    if heading in text:
        start = text.index(heading)
        end = text.find("\n###", start)
        if end < 0:
            end = len(text)
        section = text[start:end]
        for d, r in report["by_dataset"].items():
            line = f"| {d} | {r['queries']} | {r['edges']} | {r['nodes']} | {r['leaves']} | {r['tree_bytes']} |"
            section = re.sub(r"(?m)^\| " + re.escape(d) + r" \|.*$", line, section)
        text = text[:start] + section + text[end:]
    if text != original:
        tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
        tmp.write_text(text)
        if path.read_text() != original:
            tmp.unlink()
            raise RuntimeError("Collection README changed concurrently")
        tmp.replace(path)


def finish(plan, progress):
    from artifact_store import register
    progress.update("verifying_published_store")
    verify_files(STORE, plan["sha256"])
    report = read(METRICS / "precision.json")
    update_collection(report)
    register("rollout_tree." + STORE.name, "token_traces", STORE,
             "Qwen3-VL-8B BF16, pilot 900, T=1 native FP32 probabilities stored at 9 significant digits",
             "rollout_tree_run.py", "nested_pilot_v1.pilot_900", "complete",
             ["nested_pilot_v1.900.cohort", "probability_budget.pilot900.search",
              "temporal_mode_search.capped_rollouts.pilot900.responses"])
    receipt = dict(plan, passed=True, timestamp=now(), iou_example=report["iou_example"])
    save(VALID / "complete.json", receipt)
    save(VALID / "precision.json", receipt)


def cleanup(plan):
    """Remove only the verified predecessor and transaction-owned checkpoints."""
    backup = checkpoint(STAGE) / "previous"
    if backup.exists():
        for path in backup.iterdir():
            if path.is_symlink() or plan["previous_sha256"].get(path.name) != sha(path):
                raise ValueError(f"Unexpected file in old snapshot: {path}")
            path.unlink()
        backup.rmdir()
    clean_checkpoints(STAGE)


def publish_precision(records, progress, digits):
    """Called under the live store lock, including after an interrupted swap."""
    progress.update("validating")
    branch = checkpoint(STAGE)
    backup = branch / "previous"
    prepared = VALID / "precision_prepared.json"
    if digits == 9:
        plan = read(prepared)
        finish(plan, progress)
    else:
        previous = read(VALID / "expand.json")
        verify_files(STORE, previous["sha256"])
        if backup.exists():
            # A crash between staging and exchange leaves the exact prepared
            # candidate here. An unrelated file must never be removed.
            verify_files(backup, read(prepared)["sha256"])
            for path in backup.iterdir():
                path.unlink()
            backup.rmdir()
        # An interrupted validation can leave only migration-owned staging files.
        for staging in branch.glob(".staging-*"):
            if staging.is_symlink() or not staging.is_dir():
                raise ValueError(f"Unexpected staging entry: {staging}")
            for path in staging.iterdir():
                if path.is_symlink() or not path.is_file() or not (
                        re.fullmatch(r"(?:activitynet|charades|qvhighlights)-timelens(?:\.\d{3})?\.jsonl\.xz", path.name)
                        or re.fullmatch(r"(?:queries|history)\.csv(?:\.tmp)?|input\.json(?:\.\d+\.tmp)?", path.name)):
                    raise ValueError(f"Unexpected staging file: {path}")
                path.unlink()
            staging.rmdir()
        with TemporaryDirectory(dir=branch, prefix=".staging-") as tmp:
            out = Path(tmp)
            report, ordered = assemble(out, records, progress)
            if (report["queries"], report["source_nodes"], report["replayed_nodes"],
                report["previous_edges"]) != EXPECTED_INVENTORY:
                raise ValueError("Unexpected predecessor inventory")
            progress.update("verifying_iou_example")
            write_metrics(out, report, ordered)
            fields = ("queries", "nodes", "new_nodes", "source_nodes", "replayed_nodes",
                      "previous_edges", "edges", "gpu_seconds", "below_99", "tree_bytes", "total_bytes")
            plan = dict({k: report[k] for k in fields}, prepared_at=now(), significant_digits=9,
                        previous_sha256=previous["sha256"], sha256={p.name: sha(p) for p in out.iterdir()},
                        publisher_sha256=sha(Path(__file__)))
            save(prepared, plan)
            save(VALID / "expand_complete.json", read(VALID / "complete.json"))
            verify_files(STORE, plan["previous_sha256"])
            progress.update("publishing")
            with exclusive(out):
                # Keep the same directory permissions as the predecessor.
                out.chmod(STORE.stat().st_mode & 0o777)
                out.rename(backup)
                exchange(backup, STORE)
                finish(plan, progress)
    cleanup(plan)
