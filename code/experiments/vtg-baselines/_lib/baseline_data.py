"""Matched 256/96 Charades-STA train and Charades-TimeLens eval, 2 FPS, CPU-only preparation.

One immutable array per video. The detached prefetch job and training can create a
missing entry independently under the same flock. No global readiness barrier.
"""
from __future__ import annotations
import os, sys, math, json, hashlib, time, fcntl, argparse, threading
from pathlib import Path
from functools import lru_cache
ROOT = Path(__file__).resolve().parents[1]
ZERO = ROOT.parent / "zero-shot"
COMMON = ROOT / "artifacts/common"
RUN = ROOT / "artifacts/runs/grounding/gt_sft/pilot/96"
FRAMES = COMMON / "frames"
EXPECTED = {"train": (256, 256), "eval": (96, 96)}
PRIOR = ROOT.parent / "vtg-branch/artifacts/runs/grounding/start_branch/pilot/96"
REFERENCE = COMMON / "input_reference.json"
DATA = Path(os.environ.get("VTG_DATA_ROOT", "/data/video/MR"))
STA = DATA / "Charades-STA"
BENCH = DATA / "TimeLens/TimeLens-Bench"
SPLIT = RUN / "metadata/split_manifest.json"
for folder in (ZERO / "_lib", ROOT.parent / "_lib"):
    if str(folder) not in sys.path:
        sys.path.append(str(folder))
import fps_spatial_control as fps
from timelens.dataset.timelens_data import CharadesTimeLensDataset, parse_query

PUBLIC = ("sample_key", "dataset", "video_path", "query", "duration")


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

    official = {s.split()[0] for s in (STA / "charades_sta_test.txt").read_text().splitlines() if s.strip()}
    train_ids = {s["video_id"] for s in train}
    if train_ids & official:
        raise ValueError("Charades-STA train/test video overlap")
    raw = fps.read(target)
    if any(len(row["queries"]) != len(row["spans"]) for row in raw.values()):
        raise ValueError("Misaligned benchmark query/span counts")
    prior_manifest = PRIOR/"metadata/split_manifest.json"
    prior = fps.read(prior_manifest)
    verified = {}
    if set(raw) & train_ids:
        raise ValueError("Any train/eval source ID overlap")
    for name,source_rows in (("train",train),("eval",test)):
        lookup = {row["sample_key"]:row for row in source_rows}
        verified[name] = [lookup[row["sample_key"]] for row in prior[name]]
        if verified[name] != prior[name]:
            raise ValueError("Prior cohort differs from raw source: "+name)
    files = [source, target, metadata, STA/"charades_sta_test.txt", prior_manifest,
             Path(fps.__file__), Path(sys.modules[parse_query.__module__].__file__)]
    return dict(**verified, seed=prior["seed"], provenance={str(p):fps.sha(p) for p in files},
                selection="Match all 256 train and 96 eval examples and order from the frozen pilot manifest. "
                          "Each annotation reconstructed from original source. No reward filtering or clipping. "
                          "TimeLens parse_query for both splits. Train duration is container metadata. Evaluation "
                          "duration is supplied by the benchmark. Frame selection uses PTS and N/source_fps only.",
                stats=_check(verified, check_files=True),train_sta_test_overlap=0,train_all_eval_overlap=0)


def _fingerprint(d):
    fields = ("hashes","fps","order","video_id","input_tokens","visual_tokens","source_sha256","grid","uses_gt")
    return dict(**{k:d[k] for k in fields},prompt_sha256=hashlib.sha256(d["expanded_prompt"].encode()).hexdigest())


@lru_cache(maxsize=1)
def _reference():
    return fps.read(REFERENCE)


def _check(split, check_files=False):
    stats, unique, keys = {}, {}, set()
    for name, (nq,nv) in EXPECTED.items():
        rows = split[name]
        unique[name] = {row["video_id"] for row in rows}
        paths = {row["video_path"] for row in rows}
        if (len(rows),len(unique[name]),len(paths)) != (nq,nv,nv):
            raise ValueError(f"Unexpected dataset size for {name}")
        if check_files:
            for path in paths:
                if not Path(path).is_file():
                    raise FileNotFoundError(path)
        beyond, nonpositive = 0, 0
        for row in rows:
            k = row["sample_key"]
            if k in keys or not row["query"] or Path(row["video_path"]).stem != row["video_id"]:
                raise ValueError(f"Invalid key or query {k}")
            keys.add(k)
            start,end = row["span"][0]
            if not all(math.isfinite(x) for x in (start,end,row["duration"])):
                raise ValueError(f"Nonfinite timing {k}")
            beyond += int(end > row["duration"])
            nonpositive += int(end <= start)
        stats[name] = dict(queries=nq,videos=nv,gt_end_after_duration=beyond,nonpositive_duration_gt=nonpositive)
    if unique["train"] & unique["eval"]:
        raise ValueError("Train/eval ID overlap")
    stats.update(train_eval_video_overlap=0, unique_query_keys=len(keys))
    return stats


def get_split():
    SPLIT.parent.mkdir(parents=True, exist_ok=True)
    with (SPLIT.parent/"split.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if not SPLIT.exists():
            fps.write(SPLIT, _make_split())
        content = fps.read(SPLIT)
        verified = _check(content)
        if verified != content["stats"]:
            raise ValueError("Invalid split statistics")
        for path,expected in content["provenance"].items():
            if fps.sha(path) != expected:
                raise ValueError(f"Source changed: {path}")
        if not REFERENCE.exists():
            refs = {}
            for sample in content["train"] + content["eval"]:
                key = sample["sample_key"]
                d = fps.read(PRIOR/"inputs"/(key+".json"))
                if d["uses_gt"] or d["sample_key"] != key or d["video_id"] != sample["video_id"]:
                    raise ValueError(f"Invalid reference input {key}")
                refs[key] = _fingerprint(d)
            fps.write(REFERENCE,refs)
        audit = dict(**verified,train_sta_test_overlap=content["train_sta_test_overlap"],
                     train_all_eval_overlap=content["train_all_eval_overlap"],matched_order=True,
                     input_reference_sha256=fps.sha(REFERENCE),
                     manifest_sha256=fps.sha(SPLIT))
        path = RUN/"validation/split_audit.json"
        if not path.exists():
            fps.write(path,audit)
        elif fps.read(path) != audit:
            raise ValueError("Split manifest changed")
    return {k:content[k] for k in EXPECTED}


def _old_cache(video, key, sha):
    for run in [PRIOR, ZERO/"artifacts/runs/rollout/deterministic/pilot/900",
                ZERO/"artifacts/runs/sampling/fps_spatial_control/pilot/300"]:
        path = run / "media" / key / "metadata.json"
        if not path.exists():
            continue
        c = fps.read(path)
        arr = Path(c["array"])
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
    return _cached_video(sample["video_path"])


@lru_cache(maxsize=256)
def _cached_video(video):
    key = hashlib.sha256(video.encode()).hexdigest()
    dest = FRAMES / key
    dest.mkdir(parents=True, exist_ok=True)
    meta = dest / "metadata.json"
    if not meta.exists():
        with (dest / "prepare.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if not meta.exists():
                sha = fps.sha(video)
                c = _old_cache(video, key, sha) or _decode(video, key, sha, dest)
                c.update(video_stat=_stat(video), array_stat=_stat(c["array"]))
                fps.write(meta,c)
    c = fps.read(meta)
    if (c["key"] != key or c["video"] != video or _stat(video) != c["video_stat"] or
            _stat(c["array"]) != c["array_stat"] or c["plans"]["2"]["uses_gt"]):
        raise ValueError(f"Cache or video changed: {video}")
    return c


def _stat(path):
    st = Path(path).stat()
    return [st.st_size, st.st_mtime_ns]


_processor_lock = threading.Lock()


def prepare(sample, processor):
    public = {k:sample[k] for k in PUBLIC}
    cache = frame_cache(public)
    with _processor_lock:
        cpu, detail = fps.prepare_input(public, cache, 2, "video_query", processor)
    detail.update(cache_metadata=str(FRAMES/cache["key"]/"metadata.json"),
                  source_fps=cache["source_fps"], video_id=sample["video_id"], source_hw=cache["source_hw"])
    if _fingerprint(detail) != _reference()[sample["sample_key"]]:
        raise ValueError("Prior prompt, video or tensor mismatch for "+sample["sample_key"])
    return cpu, detail


@lru_cache(maxsize=1)
def _processor():
    from transformers import AutoProcessor
    return AutoProcessor.from_pretrained(os.environ.get("VTG_MODEL","/home/irteam/backbones/models/Qwen3-VL-8B-Instruct"),
                                         local_files_only=True)


def _worker(s):
    c = frame_cache(s)
    cpu,d = prepare(s,_processor())
    return dict(key=s["sample_key"], video_id=s["video_id"], source_sha256=c["source_sha256"],
                matched=True,input_tokens=d["input_tokens"],visual_tokens=d["visual_tokens"],
                frames=c["plans"]["2"]["packed_frames"], hw=c["hw"], reused=bool(c["reused_metadata"]))


def main():
    import multiprocessing
    p = argparse.ArgumentParser()
    p.add_argument("--workers", type=int, default=5)
    p.add_argument("--split-only", action="store_true")
    args = p.parse_args()
    start = time.monotonic()
    split = get_split()
    print(str(SPLIT), fps.read(SPLIT)["stats"], flush=True)
    if args.split_only:
        return
    lock = (SPLIT.parent/"frames.lock").open("a")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    orders = {}
    for name,rows in split.items():
        distinct = {}
        for s in rows:
            distinct.setdefault(s["video_id"],s)
        orders[name] = list(distinct.values())
    total = sum(len(v) for v in orders.values())
    results = []
    with multiprocessing.get_context("spawn").Pool(args.workers, maxtasksperchild=400) as pool:
        for name,order in orders.items():
            for result in pool.imap_unordered(_worker,order,chunksize=1):
                count = len(results)+1
                results.append(result)
                elapsed = time.monotonic()-start
                info = dict(timestamp=fps.stamp(), stage="frames", split=name, completed=count, total=total,
                            percent=100*count/total, elapsed=elapsed, eta_seconds=(total-count)*elapsed/count,
                            eta_scope="all unique videos", **result)
                print(json.dumps(info),flush=True)
    src = {x["source_sha256"] for x in results if x["key"].startswith("charades-sta_train_")}
    dst = {x["source_sha256"] for x in results if x["key"].startswith("charades-timelens_")}
    if src & dst:
        raise ValueError("Video content hash overlap")
    fps.write(RUN/"validation/frame_check.json",dict(queries=sum(map(len,split.values())),videos=len(results),
              train_eval_sha_overlap=0,split_sha256=fps.sha(SPLIT),workers=args.workers,
              prior_prompt_and_tensors_matched=len(results),input_reference_sha256=fps.sha(REFERENCE),
              reused=sum(x["reused"] for x in results), elapsed=time.monotonic()-start,
              source_checks=sorted(results,key=lambda x:x["key"])))
    print("complete",len(results),"videos",flush=True)


if __name__ == "__main__":
    main()
