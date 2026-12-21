"""CPU-only input checks for the pilot. Read-only unless --record-missing is given.

Run from experiments/vtg-branch with
    ../_shared/timelens/.venv_recovered/bin/python -B _lib/input_checks.py
No inference, model weights, cache extensions or output files are needed.
"""
from __future__ import annotations

import os
import sys

sys.dont_write_bytecode = True
os.environ["CUDA_VISIBLE_DEVICES"] = ""
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"

import csv
import hashlib
import json
import statistics
from collections import Counter
from pathlib import Path
from unittest.mock import patch

# Use the same public mount and import order as run.sh, including source paths
# recorded in the split manifest. No project files are imported from snapshots.
EXP = Path(str(Path(__file__).resolve().parents[2]).replace("/home1/irteam/", "/home/irteam/"))
TL = EXP / "_shared/timelens"
sys.path[:0] = [str(Path(__file__).resolve().parent), str(TL / "runtime/timelens_deps"),
                str(TL / "vendor/TimeLens"), str(EXP / "zero-shot/_lib"), str(EXP / "_lib")]
import data

VALIDATION = data.RUN / "validation"


def check(condition, problem):
    if not condition:
        raise ValueError(problem)


def read(path):
    return json.loads(path.read_bytes())


def cache(sample):
    """Unlike the collection path, never create directories, locks or frames."""
    key = hashlib.sha256(sample["video_path"].encode()).hexdigest()
    c = read(data.RUN / "media" / key / "metadata.json")
    check(c["key"] == key and c["video"] == sample["video_path"], f"Cache mismatch for {key}")
    return c


def split_audit(split):
    check(data._make_split() == split, "Split differs from seed 42 source reconstruction")
    stats, fingerprints = {}, {}
    for name, size in (("train", 256), ("eval", 96)):
        rows = split[name]
        check(len(rows) == len({x["video_id"] for x in rows}) == size, f"Invalid {name} size")
        fingerprints[name] = set()
        dt_max = excess_max = dt_bad = over = reused = 0
        hw = Counter()
        for row in rows:
            c = cache(row)
            key = row["sample_key"]
            dt = abs(c["duration"] - row["duration"])
            dt_bad += dt > 1e-6
            dt_max = max(dt_max, dt)
            excess = row["span"][0][1] - c["duration"]
            over += excess > 0
            excess_max = max(excess_max, excess)
            if c["reused_metadata"]:
                reused += 1
                src = read(Path(c["reused_metadata"]))
                check(all(src[k] == c[k] for k in ("source_sha256", "array_sha256", "ids", "rgb_hashes"))
                      and src["plans"]["2"] == c["plans"]["2"], "Stale reused cache " + key)
            else:
                plan = data.fps.temporal_plan(dict(pts=c["source_pts"], ids=list(range(c["N"])),
                                                  duration=c["duration"]), 2)
                check(plan == c["plans"]["2"], "Frame plan changed " + key)
            check(data.fps.sha(c["video"]) == c["source_sha256"], "Video changed " + key)
            check(data.fps.sha(c["array"]) == c["array_sha256"], "RGB array changed " + key)
            fingerprints[name].add(c["source_sha256"])
            hw[str(c["hw"])] += 1
        stats[name] = dict(videos=size, duration_delta_gt_1e_6=dt_bad, max_duration_delta=dt_max,
                           gt_oob=over, max_gt_delta=excess_max, reused=reused, hw=dict(hw))
    check(not (fingerprints["train"] & fingerprints["eval"]), "Shared train and eval video SHA")
    return dict(split_reproduction=True, stats=stats,
                validation="All RGB arrays and source hashes checked; PTS plan recomputed for fresh "
                           f"caches; existing hashed metadata for {stats['eval']['reused']} evaluation videos.")


def synthetic_split():
    train = [dict(video_id=v, query=str(j), span=[[1, 3]]) for v in "abcde" for j in range(2)]
    test = [dict(video_id=v, query=str(j), span=[[1, 4]]) for v in "efg" for j in range(2)]
    a = data.select_split(train, test, {"d"}, 3, 3)
    b = data.select_split([dict(x, span=[[42, 80]]) for x in train], test, {"d"}, 3, 3)
    ids = {r["video_id"] for r in a["train"]}
    check(ids == set("abc"), "Synthetic split contains excluded videos")
    def identity(split):
        return [(r["video_id"], r["query"]) for r in split["train"]]
    check(identity(a) == identity(b), "Split changes on replacing GT")
    try:
        data.select_split(train, test, {"d"}, 4, 3)
    except ValueError as error:
        check("Insufficient unique videos" in str(error), str(error))
    else:
        raise ValueError("Insufficient-pool test did not fail")
    return dict(no_overlap=True, pilot_exclusion=True, gt_invariance=True, insufficient_pool_fails=True)


def input_equivalence(split):
    from transformers import AutoProcessor

    reference = data.ZERO / "artifacts/runs/rollout/deterministic/pilot/900/rollouts"
    matches = []
    fields = ["video_path", "query", "duration", "span"]
    tensors = ["pixel_values_videos", "attention_mask", "input_ids", "video_grid_thw"]
    for row in split["eval"]:
        key = row["sample_key"]
        old_path = reference / (key + ".json")
        if not old_path.exists():
            continue
        old = read(old_path)
        new = read(data.RUN / "inputs" / (key + ".json"))
        check(all(old["sample"][k] == row[k] for k in fields), "Query differs " + key)
        check(set(new["hashes"]) == set(tensors) and old["input_hashes"] == new["hashes"],
              "Input tensors differ " + key)
        matches.append(key)
    processor = AutoProcessor.from_pretrained(
        os.environ.get("VTG_MODEL", "/home/irteam/backbones/models/Qwen3-VL-8B-Instruct"),
        padding_side="left", do_resize=False, local_files_only=True)
    row = split["train"][0]
    # Exercise the actual input function while forbidding the cache write path.
    with patch.object(data, "frame_cache", cache), patch.object(
            data.fps, "write", side_effect=RuntimeError("Missing saved input. Audit is read-only.")):
        original = data.prepare(row, processor)[1]
        perturbed = data.prepare(dict(row, span=[[999, 999.9]]), processor)[1]
    check(original["hashes"] == perturbed["hashes"], "GT override altered inputs")
    return dict(shared_query_matches=matches, checked=tensors + fields, reference=str(reference),
                matched=True, training_input_gt_override_same_hash=row["sample_key"],
                synthetic=synthetic_split())


def timing_audit(split):
    media = {Path(x["path"]).stem: x["duration"] for x in read(data.STA / "video_metadata.json")}
    csv_path = data.STA / "annotations/Charades_v1_train.csv"
    with csv_path.open() as stream:
        durations = {x["id"]: x["length"] for x in csv.DictReader(stream)}
    raw = []
    with (data.STA / "charades_sta_train.txt").open() as stream:
        for line in stream:
            if line.strip():
                vid, start, end = line.split("##", 1)[0].split()
                raw.append(dict(span=[[float(start), float(end)]], duration=media[vid]))
    out = {}
    for label, rows in (("train_source", raw), ("train_selected", split["train"]),
                        ("eval_selected", split["eval"])):
        late = [r for r in rows if r["span"][0][1] > r["duration"]]
        excess = [r["span"][0][1] - r["duration"] for r in late]
        out[label] = dict(n=len(rows), over_end=len(excess),
                          over_start=sum(r["span"][0][0] >= r["duration"] for r in rows),
                          zero_or_inverted=sum(r["span"][0][1] <= r["span"][0][0] for r in rows),
                          above_0_5=sum(x > .5 for x in excess), above_1=sum(x > 1 for x in excess),
                          max_excess=max(excess, default=0),
                          median_excess=statistics.median(excess) if excess else None)
        if label == "train_selected":
            out[label]["exceedances"] = [
                dict(key=r["sample_key"], duration=r["duration"], end=r["span"][0][1]) for r in late]
    longest = []
    for row in sorted(split["train"], key=lambda r: -r["duration"])[:3]:
        c = cache(row)
        p = c["plans"]["2"]
        s, e = row["span"][0]
        selected = p["source_pts"][:p["unique_frames"]]
        inside = [t for t in selected if s <= t <= e]
        vid = row["video_id"]
        longest.append(dict(video=vid, annotation_duration=durations[vid], decoded_duration=c["duration"],
                            source_fps=c["source_fps"], source_frames=c["N"],
                            unique_pts=len(set(c["source_pts"])), last_source_pts=c["source_pts"][-1],
                            first_sample=selected[0], last_sample=selected[-1], unique_2fps=p["unique_frames"],
                            padding=p["padding_frames"], gt=[s, e], samples_in_gt=len(inside),
                            first_sample_in_gt=inside[0], last_sample_in_gt=inside[-1]))
    out.update(longest_train=longest, training_csv_source=str(csv_path), training_csv_sha=data.fps.sha(csv_path),
               timing_policy="Source metadata duration = N/fps. GT beyond end retained without clipping or correction.")
    return out


def main():
    split = read(data.SPLIT)
    for audit in (split_audit, input_equivalence, timing_audit):
        path = VALIDATION / (audit.__name__ + ".json")
        result = audit(split)
        if '--record-missing' in sys.argv and not path.exists():
            with path.open("x", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
                f.write("\n")
        frozen = path.read_bytes()
        check(result == json.loads(frozen), "Audit mismatch in " + path.name)
        check(path.read_bytes() == frozen, "Audit file changed while checking " + path.name)
        print(f"PASS {path.name}  sha256={hashlib.sha256(frozen).hexdigest()}", flush=True)


if __name__ == "__main__":
    main()

