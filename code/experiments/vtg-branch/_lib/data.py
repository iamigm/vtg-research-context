"""Seeded video-disjoint Charades splits and the existing 2 FPS TimeLens processor."""
from __future__ import annotations
import os, sys, math, json, hashlib, random, time, fcntl, argparse
from collections import defaultdict, Counter
from pathlib import Path
from functools import lru_cache

ROOT = Path(__file__).resolve().parents[1]
ZERO = ROOT.parent / "zero-shot"
RUN = ROOT / "artifacts/runs/grounding/start_branch/pilot/96"
DATA = Path(os.environ.get("VTG_DATA_ROOT", "/data/video/MR"))
STA = DATA / "Charades-STA"
BENCH = DATA / "TimeLens/TimeLens-Bench"
PILOT = ZERO / "artifacts/common/cohorts/nested_pilot_v1/pilot_900/samples.json"
SPLIT = RUN / "metadata/split_manifest.json"
for folder in (ZERO / "_lib", ROOT.parent / "_lib"):
    if str(folder) not in sys.path:
        sys.path.append(str(folder))
import fps_spatial_control as fps
from timelens.dataset.timelens_data import CharadesTimeLensDataset, parse_query

PUBLIC = ("sample_key", "dataset", "video_path", "query", "duration")


def select_split(train, test, forbidden, ntrain=256, neval=96):
    """Split by video before drawing a single query per video without looking at IoU."""
    rng = random.Random(42)
    result = {}
    blocked = set(forbidden) | {q["video_id"] for q in test}
    for name, rows, count in (("train", train, ntrain), ("eval", test, neval)):
        by_id = defaultdict(list)
        for q in rows:
            if name == "train" and q["video_id"] in blocked:
                continue
            by_id[q["video_id"]].append(q)
        videos = sorted(by_id)
        rng.shuffle(videos)
        if len(videos) < count:
            raise ValueError("Insufficient unique videos for " + name)
        result[name] = [rng.choice(by_id[video]) for video in videos[:count]]
    if {s["video_id"] for s in result["train"]} & blocked:
        raise ValueError("Split leakage")
    return result


def _make_split():
    source = STA / "charades_sta_train.txt"
    target = BENCH / "charades-timelens.json"
    metadata = STA / "video_metadata.json"
    details = {Path(i["path"]).stem: i for i in fps.read(metadata)}
    train = []
    for line, record in enumerate(source.read_text().splitlines(), 1):
        if not record.strip():
            continue
        spec, raw = record.split("##", 1)
        vid, start, end = spec.split()
        train.append(dict(sample_key=f"charades-sta_train_{line:05d}", dataset="charades-sta",
                          video_id=vid, video_path=str(STA / details[vid]["path"]), source="Charades-STA",
                          query=parse_query(raw), duration=details[vid]["duration"],
                          span=[[float(start), float(end)]], source_line=line))
    class LocalBench(CharadesTimeLensDataset):
        ANNO_PATH_TEST = str(target)
        VIDEO_ROOT = str(BENCH / "videos/charades")
    test = LocalBench.load_annos()
    for i, s in enumerate(test, 1):
        s.update(sample_key=f"charades-timelens_{i:05d}", dataset="charades-timelens",
                 video_id=Path(s["video_path"]).stem)
    pilot_ids = {Path(x["video_path"]).stem for x in fps.read(PILOT)}
    train_ids = {s["video_id"] for s in train}
    eval_ids = {s["video_id"] for s in test}
    official_test = {s.split()[0] for s in (STA / "charades_sta_test.txt").read_text().splitlines() if s.strip()}
    blocked = pilot_ids | eval_ids | official_test
    selected = select_split(train, test, blocked)
    for row in selected["train"] + selected["eval"]:
        s, e = row["span"][0]
        if not (math.isfinite(e) and 0 <= s < e and row["query"] and Path(row["video_path"]).is_file()):
            raise ValueError(f"Check source for {row['sample_key']}")
    files = [source, target, PILOT, metadata, STA / "charades_sta_test.txt",
             Path(fps.__file__), Path(sys.modules[parse_query.__module__].__file__)]
    stats = dict(train_source=len(train), train_videos=len(train_ids), eval_source=len(test),
                 eval_videos=len(eval_ids), train_overlap_all_eval=sorted(train_ids & eval_ids),
                 excluded_train_videos=sorted(train_ids & blocked), train_pilot_overlap=sorted(train_ids & pilot_ids),
                 train_eval_selected_overlap=0, selected_eval_also_pilot_videos=sum(s["video_id"] in pilot_ids for s in selected["eval"]),
                 train_selected_videos=256, eval_selected_videos=96)
    sources = {str(p): fps.sha(p) for p in files}
    return dict(**selected, seed=42, stats=stats, provenance=sources,
                train_annotation="TALL official Charades-STA train TXT distributed via VSLNet commit 3793c625f2e251a5f19a0d59f0c83b12e386f808",
                eval_annotation="TimeLens-Bench Charades-TimeLens test, official TimeLens load_annos",
                selection="Drop all Charades-TimeLens and Charades-STA test and pilot900 IDs from train. "
                          "Python Random(42), train then eval, shuffle sorted unique IDs then choose one query per video. "
                          "Keep raw endpoints, even if beyond duration. Training duration is container metadata. "
                          "Evaluation duration is the benchmark field. Sample frames using decoded N/fps, without annotations.",
                smoke=dict(train=8, eval=4, position="first in cohort"))


def ensure_split():
    SPLIT.parent.mkdir(parents=True, exist_ok=True)
    with (SPLIT.parent / "split.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if not SPLIT.exists():
            fps.write(SPLIT, _make_split())
        content = fps.read(SPLIT)
    for key, n in (("train", 256), ("eval", 96)):
        if len(content[key]) != n or len({s["video_id"] for s in content[key]}) != n:
            raise ValueError(f"Invalid split {key}")
    if set(r["video_id"] for r in content["train"]) & set(r["video_id"] for r in content["eval"]):
        raise ValueError("Overlap in split manifest")
    return {k: content[k] for k in ("train", "eval")}


def _old_cache(video, key, sha):
    for rel in ["rollout/deterministic/pilot/900", "sampling/fps_spatial_control/pilot/300"]:
        path = ZERO / "artifacts/runs" / rel / "media" / key / "metadata.json"
        if not path.exists():
            continue
        c = fps.read(path)
        arr = path.parent / "selected_rgb.npy"
        if c["video"] != video or c["source_sha256"] != sha or not arr.is_file():
            continue
        if c["hw"] != fps.grid(*c["source_hw"]) or "2" not in c["plans"]:
            continue
        if c["array_sha256"] != fps.sha(arr):
            raise ValueError("Corrupt prior frame cache")
        c.update(array=str(arr), reused_metadata=str(path), plans={"2": c["plans"]["2"]})
        return c
    return None


def _decode(video, key, sha, dest):
    import decord, torch, numpy as np
    from torchvision.transforms import functional as TF, InterpolationMode
    vr = decord.VideoReader(video, num_threads=1)
    n, rate = len(vr), vr.get_avg_fps()
    ids = list(range(n))
    pts = np.asarray(vr.get_frame_timestamp(ids))[:, 0].tolist()
    plan = fps.temporal_plan(dict(pts=pts, ids=ids, duration=n/rate), 2)
    selected = sorted(set(plan["frame_ids"]))
    needed = set(selected)
    chunks = []
    for start in range(0, n, 32):
        batch = list(range(start, min(start+32, n)))
        raw = vr.get_batch(batch).asnumpy()
        if start == 0:
            h, w = raw.shape[1:3]
            hw = fps.grid(h, w)
        local = [i-start for i in batch if i in needed]
        if local:
            rgb = torch.from_numpy(raw[local]).permute(0, 3, 1, 2)
            resized = TF.resize(rgb, hw, interpolation=InterpolationMode.BICUBIC, antialias=True)
            chunks.append(resized.numpy())
    data = np.concatenate(chunks)
    if data.shape != (len(selected), 3, *hw) or data.dtype != np.uint8:
        raise ValueError("Incorrect preprocessed RGB shape")
    hashes = [hashlib.sha256(a.tobytes()).hexdigest() for a in data]
    dst = dest / "selected_rgb.npy"
    tmp = dest / "building.npy"
    np.save(tmp, data, allow_pickle=False)
    tmp.replace(dst)
    return dict(video=video, key=key, source_sha256=sha, N=n, source_fps=rate, source_hw=[h,w], hw=hw,
                duration=n/rate, ids=selected, plans={"2":plan}, source_pts=pts,
                actual_pixels=math.prod(hw), area_error=math.prod(hw)/100352-1, aspect_error=(hw[1]/hw[0])/(w/h)-1,
                rgb_hashes=hashes, array=str(dst), array_sha256=fps.sha(dst), reused_metadata=None)


def frame_cache(sample):
    video = sample["video_path"]
    key = hashlib.sha256(video.encode()).hexdigest()
    dest = RUN / "media" / key
    dest.mkdir(parents=True, exist_ok=True)
    meta = dest / "metadata.json"
    if not meta.exists():
        with (dest / "prepare.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if not meta.exists():
                sha = fps.sha(video)
                c = _old_cache(video, key, sha) or _decode(video, key, sha, dest)
                fps.write(meta, c)
    return fps.read(meta)


def prepare(sample, processor):
    public = {k:sample[k] for k in PUBLIC}
    cache = frame_cache(public)
    cpu, detail = fps.prepare_input(public, cache, 2, "video_query", processor)
    detail.update(cache_metadata=str(RUN/"media"/cache["key"]/"metadata.json"),
                  source_fps=cache["source_fps"], video_id=sample["video_id"], source_hw=cache["source_hw"])
    p = RUN / "inputs" / (public["sample_key"] + ".json")
    if p.exists():
        if fps.read(p)["hashes"] != detail["hashes"]:
            raise ValueError("Input tensors changed for " + public["sample_key"])
    else:
        fps.write(p, detail)
    return cpu, detail


def _worker(s):
    c = frame_cache(s)
    return dict(key=s["sample_key"], video_id=s["video_id"], source_sha256=c["source_sha256"],
                frames=c["plans"]["2"]["packed_frames"], hw=c["hw"], reused=bool(c["reused_metadata"]))


def main():
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing
    p = argparse.ArgumentParser()
    p.add_argument("--workers", type=int, default=5)
    p.add_argument("--split-only", action="store_true")
    args = p.parse_args()
    split = ensure_split()
    print(str(SPLIT), fps.read(SPLIT)["stats"], flush=True)
    if args.split_only:
        return
    tr, ev = split["train"], split["eval"]
    order = tr[:8]+ev[:4]+ev[4:]+tr[8:]
    started = time.time()
    results = []
    with ProcessPoolExecutor(max_workers=args.workers, mp_context=multiprocessing.get_context("spawn")) as pool:
        for count, result in enumerate(pool.map(_worker, order), 1):
            results.append(result)
            elapsed = time.time()-started
            info = dict(timestamp=fps.stamp(), stage="frames", completed=count, total=len(order),
                        percent=100*count/len(order), elapsed=elapsed, eta_seconds=(len(order)-count)*elapsed/count,
                        eta_scope="frame preparation", **result)
            print(json.dumps(info), flush=True)
    src = {x["source_sha256"] for x in results if x["key"].startswith("charades-sta_train_")}
    dst = {x["source_sha256"] for x in results if x["key"].startswith("charades-timelens_")}
    if src & dst:
        raise ValueError("Video content hash overlap")
    fps.write(RUN/"validation/frame_check.json", dict(queries=len(results), train_eval_sha_overlap=0,
              reused=sum(x["reused"] for x in results), elapsed=time.time()-started,
              source_checks=results))
    print("complete", len(results), "queries", flush=True)


if __name__ == "__main__":
    main()

