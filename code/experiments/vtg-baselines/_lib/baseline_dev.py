"""Fixed, video-disjoint Charades-STA Dev split and CPU input audit."""
from __future__ import annotations

import argparse
import collections
import fcntl
import itertools
import json
import math
import multiprocessing
import random
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import baseline_data as data

fps = data.fps
RUN = data.RUN
DEV_MANIFEST = RUN / "metadata/dev_manifest.json"
DEV_CHECK = RUN / "validation/dev_check.json"
PILOT900 = data.ZERO / "artifacts/common/cohorts/nested_pilot_v1/pilot_900/samples.json"
TRAIN = data.STA / "charades_sta_train.txt"
TEST = data.STA / "charades_sta_test.txt"
TIMELENS = data.BENCH / "charades-timelens.json"
METADATA = data.STA / "video_metadata.json"


def _forbidden():
    official = {line.split()[0] for line in TEST.read_text().splitlines() if line.strip()}
    return {
        "official_test": {str(data.STA/"videos"/(v+".mp4")) for v in official},
        "timelens_eval": {str(data.BENCH/"videos/charades"/(v+".mp4")) for v in fps.read(TIMELENS)},
        "pilot900": {r["video_path"] for r in fps.read(PILOT900)},
    }


def _ids(rows):
    return {r["video_id"] for r in rows}


def _choose(split):
    external = _forbidden()
    banned = {Path(path).stem for paths in external.values() for path in paths}
    if _ids(split["train"]) & banned:
        raise ValueError("Frozen Train overlaps an external exclusion")
    banned |= _ids(split["train"]) | _ids(split["eval"])
    info = {Path(r["path"]).stem:r for r in fps.read(METADATA)}
    pool = collections.defaultdict(list)
    for i,line in enumerate(TRAIN.read_text().splitlines(),1):
        if not line.strip():
            continue
        spec,raw = line.split("##",1)
        v,a,b = spec.split()
        if v in banned:
            continue
        pool[v].append(dict(sample_key=f"charades-sta_train_{i:05d}",dataset="charades-sta",
                            video_id=v,video_path=str(data.STA/info[v]["path"]),source="Charades-STA",
                            query=data.parse_query(raw),duration=info[v]["duration"],
                            span=[[float(a),float(b)]],source_line=i))
    rng = random.Random(42)
    order = sorted(pool)
    rng.shuffle(order)
    dev = [rng.choice(pool[v]) for v in order[:96]]
    if len(_ids(dev)) != 96 or _ids(dev)&banned:
        raise ValueError("Dev must contain 96 distinct allowed videos")
    if any(not r["query"] or not Path(r["video_path"]).is_file() for r in dev):
        raise ValueError("Missing Dev query or source")
    return dict(dev=dev, seed=42, available_videos=len(pool), available_queries=sum(map(len,pool.values())),
                selection="Charades-STA train source order. Exclude all frozen Train/Pilot, official test, "
                          "all Charades-TimeLens and pilot900 IDs. Random(42).shuffle(sorted(allowed_ids)), "
                          "then choice from each of the first 96 videos in order. No score or GT filter.",
                time_unit="seconds", raw_gt=True,
                provenance={str(p):fps.sha(p) for p in [data.SPLIT,TRAIN,METADATA,TEST,TIMELENS,PILOT900]})


def get_dev():
    split = data.get_split()
    expected = _choose(split)
    with (DEV_MANIFEST.parent/"dev.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if not DEV_MANIFEST.exists():
            fps.write(DEV_MANIFEST,expected)
        elif fps.read(DEV_MANIFEST) != expected:
            raise ValueError("Dev source or frozen IDs differ from the recorded manifest")
    return expected["dev"]


def prepare(sample, processor):
    """No training targets or other annotation-dependent fields reach the processor."""
    public = {k:sample[k] for k in data.PUBLIC}
    cache = data.frame_cache(public)
    with data._processor_lock:
        cpu,detail = fps.prepare_input(public,cache,2,"video_query",processor)
    detail.update(cache_metadata=str(data.FRAMES/cache["key"]/"metadata.json"),
                  source_fps=cache["source_fps"],video_id=sample["video_id"],source_hw=cache["source_hw"])
    return cpu,detail


def _probe(item):
    import decord, numpy as np
    name,s = item
    cache = data.frame_cache(s)
    vr = decord.VideoReader(s["video_path"],num_threads=1)
    ids = list(range(len(vr)))
    measured = vr.get_frame_timestamp(ids)[:,0]
    if "parent_metadata" in cache:
        # The shared RGB cache records source PTS in double precision. Decord
        # exposes float32. Verify every value at native decoder precision first.
        if fps.sha(cache["parent_metadata"]) != cache["parent_sha256"]:
            raise ValueError("Prior source metadata changed: "+s["video_id"])
        parent = fps.read(cache["parent_metadata"])
        if parent["source_video_hash"] != cache["source_sha256"] or parent["ids"] != ids:
            raise ValueError("Prior PTS source changed: "+s["video_id"])
        pts = parent["pts"]
    else:
        pts = cache["source_pts"]
    if not np.array_equal(np.asarray(pts,dtype=measured.dtype),measured):
        raise ValueError("Fresh decode and source PTS differ: "+s["video_id"])
    delta = float(np.max(np.abs(np.asarray(pts)-measured)))
    duration = len(vr)/vr.get_avg_fps()
    plan = fps.temporal_plan(dict(pts=pts,ids=ids,duration=duration),2)
    fresh = fps.temporal_plan(dict(pts=measured.tolist(),ids=ids,duration=duration),2)
    if plan != cache["plans"]["2"] or len(vr) != cache["N"] or fresh["frame_ids"] != plan["frame_ids"]:
        raise ValueError("PTS replay failed: "+s["video_id"])
    sha = fps.sha(s["video_path"])
    if sha != cache["source_sha256"]:
        raise ValueError("Source changed: "+s["video_id"])
    a,b = s["span"][0]
    if not all(map(math.isfinite,(a,b,duration,s["duration"]))) or not 0 <= a < b:
        raise ValueError("Invalid raw GT: "+s["sample_key"])
    row = dict(key=s["sample_key"],video_id=s["video_id"],source_sha256=sha,
               source_fps=cache["source_fps"],source_frames=len(vr),duration_seconds=duration,
               annotation_duration_seconds=s["duration"],gt_seconds=[a,b],
               unique_frames=plan["unique_frames"],packed_frames=plan["packed_frames"],
               first_pts=pts[0],last_pts=pts[-1],last_sample_pts=plan["source_pts"][-1],
               pts_match=True,max_source_pts_delta_seconds=delta,hw=cache["hw"])
    if name=="dev":
        _,d = prepare(s,data._processor())
        row["input"] = data._fingerprint(d)
    return row


def _audit_group(rows):
    ids = {r["video_id"] for r in rows}
    hashes = {r["source_sha256"] for r in rows}
    if len(rows) != len(ids) or len(rows) != len(hashes):
        raise ValueError("Duplicate video ID or file SHA within a split")
    above = [r for r in rows if r["gt_seconds"][1] > r["annotation_duration_seconds"]]
    over = [r for r in rows if r["gt_seconds"][1] > r["duration_seconds"]]
    return dict(queries=len(rows),videos=len(ids),unique_sha256=len(hashes),
                gt_end_after_duration=len(above),gt_end_after_decoded_duration=len(over),
                gt_end_after_duration_keys=[r["key"] for r in above],
                gt_end_after_decoded_duration_keys=[r["key"] for r in over],
                max_source_pts_delta_seconds=max(r["max_source_pts_delta_seconds"] for r in rows),
                pts_verified=sum(r["pts_match"] for r in rows))


def _external_check(results):
    # Collapse symlink/hardlink aliases before hashing. Reuse SHA only for an identical inode.
    excluded = _forbidden()
    inode = {}
    for path in sorted(set.union(*excluded.values())):
        st = Path(path).stat()
        inode[path] = (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns)
    paths = {v:k for k,v in inode.items()}
    with ThreadPoolExecutor(max_workers=2) as pool:
        raw = dict(zip(paths,pool.map(fps.sha,paths.values())))
    output = {}
    for label,items in excluded.items():
        digests = {p:raw[inode[p]] for p in sorted(items)}
        ids = {Path(p).stem for p in items}
        stats = dict(videos=len(items),unique_hashes=len(set(digests.values())),
                     path_sha256_digest=fps.objhash(digests))
        for name in ("train","dev"):
            a = _ids(results[name]) & ids
            b = {r["source_sha256"] for r in results[name]} & set(digests.values())
            if a or b:
                raise ValueError(f"{name} overlaps {label}: {a}, {b}")
            stats[name+"_id_overlap"] = len(a)
            stats[name+"_sha_overlap"] = len(b)
        output[label] = stats
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers",type=int,default=4)
    parser.add_argument("--split-only",action="store_true")
    args = parser.parse_args()
    start = time.monotonic()
    dev = get_dev()
    print("Dev",len(dev),"unique videos",len(_ids(dev)),DEV_MANIFEST,flush=True)
    if args.split_only:
        return
    split = data.get_split()
    groups = {"dev":dev,"train":split["train"],"pilot":split["eval"]}
    results = {}
    with multiprocessing.get_context("spawn").Pool(args.workers) as pool:
        for name,queries in groups.items():
            results[name] = []
            for index,row in enumerate(pool.imap(_probe,[(name,s) for s in queries]),1):
                results[name].append(row)
                if index==1 or index%8==0 or index==len(queries):
                    print(json.dumps(dict(timestamp=fps.stamp(),split=name,completed=index,total=len(queries),
                                           elapsed=time.monotonic()-start)),flush=True)
    checks = {name:_audit_group(rows) for name,rows in results.items()}
    pairs = {}
    for a,b in itertools.combinations(groups,2):
        ids = _ids(results[a]) & _ids(results[b])
        sha = {r["source_sha256"] for r in results[a]} & {r["source_sha256"] for r in results[b]}
        if ids or sha:
            raise ValueError(f"{a} and {b} overlap: {ids}, {sha}")
        pairs[a+"_"+b]=dict(id_overlap=len(ids),sha_overlap=len(sha))
    print("Checking official test, TimeLens and pilot900 source hashes",flush=True)
    external = _external_check(results)
    report = dict(passed=True,time_unit="seconds",target_fps=2,target_pixels=100352,
                  timing="Raw endpoints unchanged. Duration from metadata or benchmark, also checked against "
                         "decoded N/fps. All original PTS exactly equal at native Decord precision. The cached "
                         "source precision reproduces the exact plan, fresh decoding gives identical frame IDs.",
                  dev_manifest_sha256=fps.sha(DEV_MANIFEST),split_manifest_sha256=fps.sha(data.SPLIT),
                  workers=args.workers,elapsed=time.monotonic()-start,groups=checks,pairs=pairs,
                  external=external,source_checks=results)
    fps.write(DEV_CHECK,report)
    print("PASS",DEV_CHECK,json.dumps(checks),flush=True)


if __name__=="__main__":
    main()
