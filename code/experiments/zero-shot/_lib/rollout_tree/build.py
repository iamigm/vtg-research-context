"""Stage 1, CPU-only. Checkpoint each query, verify a complete store, then publish."""
from __future__ import annotations

import ast
import concurrent.futures as futures
import hashlib
import json
import lzma
import math
import os
import statistics
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

from . import (
    PROJECT, MODEL, RUN, STORE, DATASETS, LIMIT, HISTORY_FIELDS, SIGNIFICANT_DIGITS, Codec, Scan,
    count_nodes, csv_read, csv_write, encode_record, exclusive, iter_trees, now, probability,
    _publish_files, write_shards, MAX_SHARD_BYTES,
)

COHORT = PROJECT / "artifacts/common/cohorts/nested_pilot_v1/pilot_900/samples.json"
BASELINE = PROJECT / "artifacts/runs/rollout/deterministic/pilot/900"
VALID = RUN / "validation"
METRICS = RUN / "metrics"
META = RUN / "metadata"
COST = RUN / "compute_cost"
LOGS = RUN / "logs"
STAGES = ("merge", "expand")
MODEL_NAME = MODEL.name


def save(path, value):
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    tmp.replace(path)


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def setup():
    for path in (VALID, METRICS, META, COST, LOGS, STORE):
        path.mkdir(parents=True, exist_ok=True)


def script_hashes():
    """Hash runnable package files under their paths relative to _lib."""
    package = Path(__file__).resolve().parent
    return {str(path.relative_to(package.parent)): sha(path)
            for path in sorted(package.glob("*.py"))}


def config():
    from .sources import INPUT_SOURCES

    timelens = PROJECT.parent / "_shared/timelens/vendor/TimeLens"
    source = timelens / "evaluation/utils.py"
    prompt = next(ast.literal_eval(s.value) for s in ast.parse(source.read_text()).body
                  if isinstance(s, ast.Assign) and getattr(s.targets[0], "id", "") == "GROUNDER_PROMPT")
    model = next(m for m in read(MODEL.parents[1] / "manifests/registry.json")
                 if m["name"] == MODEL_NAME)
    weights = sorted(MODEL.glob("*.safetensors"))
    assert len(weights) == model["weight_files"] == 4
    with futures.ThreadPoolExecutor(max_workers=4) as pool:
        hashes = {f.name: h for f, h in zip(weights, pool.map(sha, weights))}
    for name, h in hashes.items():
        meta = (MODEL / ".cache/huggingface/download" / (name + ".metadata")).read_text()
        assert meta.splitlines()[:2] == [model["revision"], h], name
    for name, h in model["metadata_sha256"].items():
        assert sha(MODEL / name) == h, name
    resolutions = Counter()
    for row in read(COHORT):
        detail = read(BASELINE / "inputs" / (row["sample_key"] + ".json"))
        assert prompt.format(row["query"]) in detail["expanded_prompt"]
        assert detail["fps"] == 2 and detail["order"] == "video_query" and not detail["uses_gt"]
        resolutions["x".join(map(str, detail["hw"]))] += 1
    return dict(model=model["repo_id"], revision=model["revision"], dtype="BF16",
                weights_sha256=hashes, model_files_sha256=model["metadata_sha256"],
                tuning=None, prompt_name="GROUNDER_PROMPT", prompt=prompt,
                prompt_source="TimeLens/evaluation/utils.py", prompt_source_sha256=sha(source),
                timelens_commit=subprocess.check_output(
                    ["git", "-C", str(timelens), "rev-parse", "HEAD"], text=True).strip(),
                cohort=str(COHORT.relative_to(PROJECT)), cohort_sha256=sha(COHORT), queries=900,
                input_order="video_query", target_fps=2, target_pixels=100352,
                height_width_query_counts=dict(sorted(resolutions.items())),
                frames="deterministic/pilot/900 IDs, PTS, padding and HxW unchanged; temporal merge 2",
                frame_plans=str(BASELINE.relative_to(PROJECT) / "inputs/{sample_key}.json"),
                input_hash="SHA256 of sorted compact JSON of the four input tensor SHA256 digests",
                probability=dict(temperature=1, softmax="FP32 full vocabulary, no filtering or penalties",
                                 vocab_size=151936, renormalized=False, significant_digits=SIGNIFICANT_DIGITS,
                                 stored="top 30 with p >= 1e-5, plus expanded edges"),
                token_keys="Unique single-token text including leading space, else #decimal_ID",
                nodes="Root plus each expanded prefix; existing descendants retained after resolution",
                mass="Absorb first determined pair at end tenth or integer delimiter; truncate to tenths. "
                     "Unknown includes omitted mass and unexplored edges. No clipping to video or GT. "
                     "rounding_excess sums positive row overshoots after 9-digit FP32 round-trip serialization.",
                stop=dict(resolved=.99, start_reach=.01, resolved_given_start=.95, total_nodes=LIMIT),
                sources=list(INPUT_SOURCES))


class Progress:
    """The parent supervisor mirrors this state to disk and log every 20 s."""
    def __init__(self, stage):
        self.stage = stage
        self.started = time.monotonic()
        self.counts = Counter()
        self.fresh = self.nodes = 0
        self.info = {}
        self.update("starting")

    def add(self, record, fresh=True):
        self.counts[record["row"]["dataset"]] += 1
        self.fresh += int(fresh)
        self.nodes += record["row"]["nodes"]

    def update(self, phase, **extra):
        done = sum(self.counts.values())
        elapsed = time.monotonic() - self.started
        self.info = dict(stage=self.stage, phase=phase, model=MODEL_NAME, completed=done,
                         total=900, percent=done / 9, by_dataset=dict(self.counts),
                         by_model={MODEL_NAME: done}, nodes=self.nodes,
                         stage_elapsed_seconds=elapsed, timestamp=now(),
                         eta_seconds=(elapsed / self.fresh * (900 - done) if self.fresh else None),
                         eta_scope="remaining queries in this stage at observed rate, excluding validation",
                         **extra)
        save(META / "worker.json", self.info)


def checkpoint(stage):
    return RUN / "checkpoints" / stage


def dump_query(stage, tree, meta, **extra):
    key = meta["sample_key"]
    branch = checkpoint(stage)
    scan = Scan(tree)
    row = {k: meta[k] for k in ("sample_key", "dataset", "duration", "gt", "greedy",
                               "greedy_span", "input_hash")}
    row.update(nodes=count_nodes(tree), **scan.totals())
    xz = branch / f"{key}.xz"
    tmp = xz.with_suffix(".tmp")
    tmp.write_bytes(encode_record(key, tree))
    tmp.replace(xz)
    record = dict(row=row, local_min=scan.local_min(), local_groups=len(scan.groups),
                  met_both=scan.done(), xz_sha256=sha(xz), **extra)
    save(branch / f"{key}.json", record)
    return record


def resume(stage, progress):
    branch = checkpoint(stage)
    branch.mkdir(exist_ok=True, parents=True)
    records = {}
    for path in branch.glob("*.json"):
        r = read(path)
        key = r["row"]["sample_key"]
        assert key == path.stem and sha(path.with_suffix(".xz")) == r["xz_sha256"]
        records[key] = r
        progress.add(r, fresh=False)
    progress.update("resuming" if records else "preparing")
    return records


def summary(values):
    seq = sorted(values)
    if not seq:
        return {}
    def quantile(q):
        idx = (len(seq) - 1) * q
        part = idx % 1
        return seq[int(idx)] * (1. - part) + seq[math.ceil(idx)] * part
    return dict(mean=statistics.fmean(seq), min=seq[0], p10=quantile(.10),
                p25=quantile(.25), median=quantile(.5), p75=quantile(.75),
                p90=quantile(.9), p95=quantile(.95), max=seq[-1])


def metrics(stage, records):
    rows = [r["row"] for r in records]
    below = [r for r in rows if r["resolved"] < .99 - 1e-12]
    totals = dict(queries=len(rows), nodes=sum(r["nodes"] for r in rows),
                  nodes_per_query=summary(r["nodes"] for r in rows),
                  resolved=summary(r["resolved"] for r in rows),
                  invalid=summary(r["invalid"] for r in rows),
                  unresolved=summary(r["unresolved"] for r in rows),
                  below_99=len(below), below_99_unresolved=summary(r["unresolved"] for r in below),
                  met_both=sum(r["met_both"] for r in records),
                  local_below_95=sum(r["local_min"] < .95 - 1e-12 for r in records))
    if stage == "merge":
        sums = defaultdict(Counter)
        for r in records:
            for name, s in r["sources"].items():
                sums[name].update(s)
        totals["sources"] = {name: dict(c) for name, c in sums.items()}
        positions = sum(c["positions"] for c in sums.values())
        totals.update(stored_top30_positions=positions,
                      source_bytes=sum(c["bytes"] for c in sums.values()),
                      prefix_reduction=1. - totals["nodes"] / positions)
        assert sum(c["added"] for c in sums.values()) == totals["nodes"]
    else:
        totals.update(new_nodes=sum(r["cost"]["new_nodes"] for r in records),
                      gpu_seconds=sum(r["cost"]["gpu_seconds"] for r in records),
                      stop_reasons=dict(Counter(r["cost"]["stop"] for r in records)),
                      new_nodes_per_query=summary(r["cost"]["new_nodes"] for r in records),
                      gpu_seconds_per_query=summary(r["cost"]["gpu_seconds"] for r in records))
    return totals


def validate_query(tree, record):
    row = record["row"]
    assert count_nodes(tree) == row["nodes"]
    scan = Scan(tree)
    for k, v in scan.totals().items():
        assert abs(row[k] - v) < 1e-10, (row["sample_key"], k, row[k], v)
    assert scan.done() == record["met_both"]
    assert math.isclose(scan.resolved + scan.unresolved + scan.invalid,
                        1 + row["rounding_excess"], abs_tol=1e-8)
    stack = [tree]
    while stack:
        node = stack.pop()
        assert sum(probability(edge) for edge in node.values()) <= 1.001
        for key, edge in node.items():
            assert key and 0 <= probability(edge) <= 1
            if isinstance(edge, list):
                assert len(edge) == 2 and isinstance(edge[1], dict)
                stack.append(edge[1])
            else:
                assert edge >= 1e-5


def clean_checkpoints(stage):
    folder = checkpoint(stage)
    if folder.exists():
        for path in folder.iterdir():
            if path.suffix in (".json", ".xz", ".tmp"):
                path.unlink()
        folder.rmdir()


def publish(stage, samples, records, progress, input_config=None):
    """No new image or probability copies survive successful publication."""
    progress.update("validating")
    assert len(records) == len(samples) == 900
    ordered = [records[s["sample_key"]] for s in samples]
    rows = [r["row"].copy() for r in ordered]
    for row in rows:
        for key in ("gt", "greedy_span"):
            if not isinstance(row[key], str):
                row[key] = json.dumps(row[key], separators=(",", ":"))
    out = checkpoint(stage) / "publish"
    out.mkdir(exist_ok=True)
    if stage == "merge":
        save(out / "input.json", input_config)
    else:
        (out / "input.json").write_bytes((STORE / "input.json").read_bytes())
    for dataset in DATASETS:
        keys = [s["sample_key"] for s in samples if s["dataset"] == dataset]
        assert len(keys) == len(set(keys)) == 300
        # Discard only incomplete staging shards from an earlier attempt.
        for old in [out / f"{dataset}.jsonl.xz", *out.glob(f"{dataset}.[0-9][0-9][0-9].jsonl.xz")]:
            old.unlink(missing_ok=True)
        write_shards(out, dataset, ((checkpoint(stage) / f"{key}.xz").read_bytes()
                                    for key in keys), limit=MAX_SHARD_BYTES)
        actual = []
        for key, tree in iter_trees(out, dataset):
            validate_query(tree, records[key])
            actual.append(key)
        assert keys == actual
        progress.update("verified_" + dataset)
    csv_write(out / "queries.csv", rows)
    assert [r["sample_key"] for r in csv_read(out / "queries.csv")] == [s["sample_key"] for s in samples]
    report = metrics(stage, ordered)
    report["by_dataset"] = {d: metrics(stage, [r for r in ordered if r["row"]["dataset"] == d])
                            for d in DATASETS}
    history = [] if stage == "merge" else csv_read(STORE / "history.csv")[:1]
    added = report.get("new_nodes", 0)
    if history:
        assert int(history[0]["total_nodes"]) + added == report["nodes"]
    history.append(dict(date=now(), experiment="baseline_" + stage,
                        new_nodes=added, total_nodes=report["nodes"]))
    csv_write(out / "history.csv", history, HISTORY_FIELDS)
    report["file_bytes"] = {p.name: p.stat().st_size for p in sorted(out.iterdir())}
    report["tree_bytes"] = sum(v for k, v in report["file_bytes"].items() if k.endswith(".xz"))
    report["total_bytes"] = sum(report["file_bytes"].values())
    if stage == "merge":
        report["storage_reduction"] = 1. - report["tree_bytes"] / report["source_bytes"]
    fields = ["sample_key", "nodes", "resolved", "unresolved", "invalid", "rounding_excess"]
    table = [dict({k: r["row"][k] for k in fields}, local_min=r["local_min"],
                  local_groups=r["local_groups"], met_both=r["met_both"]) for r in ordered]
    csv_write(METRICS / f"{stage}_coverage.csv", table)
    csv_write(METRICS / f"{stage}_below_99.csv", [row for row in table if row["resolved"] < .99 - 1e-12],
              list(table[0]))
    if stage == "expand":
        costs = [dict(sample_key=r["row"]["sample_key"], **r["cost"]) for r in ordered]
        csv_write(COST / "queries.csv", costs, list(dict.fromkeys(k for r in costs for k in r)))
    else:
        assert report["sources"]["deterministic"]["added"] == 199189
    progress.update("publishing")
    _publish_files(STORE, out, DATASETS)
    save(METRICS / f"{stage}.json", report)
    save(VALID / f"{stage}.json", dict(passed=True, timestamp=now(), queries=900,
         nodes=report["nodes"], sha256={k: sha(STORE / k) for k in report["file_bytes"]}))
    clean_checkpoints(stage)
    progress.update("published")


_codec = None


def merge_one(sample):
    from .sources import merge_query
    meta, nodes, labels, stats = merge_query(sample)
    assert meta["sample_key"] == sample["sample_key"]
    assert all(_codec.text[i] == s for i, s in labels.items()), sample["sample_key"]
    tree = _codec.compact(nodes)
    return dump_query("merge", tree, meta, sources=stats)


def merge():
    global _codec
    from .sources import samples
    if (VALID / "merge.json").is_file():
        clean_checkpoints("merge")
        return
    progress = Progress("merge")
    rows = samples()
    assert rows == read(COHORT) and rows == read(BASELINE / "metadata/cohort.json")
    records = resume("merge", progress)
    progress.update("verifying_weights_prompt_inputs")
    inputs = config()
    _codec = Codec()
    remaining = [row for row in rows if row["sample_key"] not in records]
    workers = int(os.environ.get("TREE_WORKERS", "8"))
    with futures.ProcessPoolExecutor(max_workers=workers) as pool:
        tasks = {pool.submit(merge_one, s): s for s in remaining}
        for task in futures.as_completed(tasks):
            s = tasks[task]
            try:
                record = task.result()
            except BaseException:
                for pending in tasks:
                    pending.cancel()
                print("failed source query", s["sample_key"], flush=True)
                raise
            records[s["sample_key"]] = record
            progress.add(record)
            progress.update("merging", sample_key=s["sample_key"])
    publish("merge", rows, records, progress, inputs)
    from .example import example
    example(STORE, METRICS / "merge_iou.csv")


if __name__ == "__main__":
    setup()
    with exclusive(STORE):
        merge()

