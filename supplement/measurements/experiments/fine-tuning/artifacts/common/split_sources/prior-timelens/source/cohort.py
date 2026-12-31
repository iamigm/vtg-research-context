"""Freeze technical eligibility and one independent query per Charades-TimeLens video."""
from __future__ import annotations
import argparse, collections, fcntl, hashlib, json, multiprocessing, os, random, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT.parent
COMMON = ROOT/"artifacts/common/charades_timelens"
MANIFEST = COMMON/"split_manifest.json"
PLANS = COMMON/"plans"
BENCH = Path("/data/video/MR/TimeLens/TimeLens-Bench")
ANNO = BENCH/"charades-timelens.json"
PRIOR = EXP/"vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metadata/split_manifest.json"
PILOT = EXP/"zero-shot/artifacts/common/cohorts/nested_pilot_v1/pilot_900/samples.json"
RESERVED = COMMON/"reserved_video_ids.json"
for d in (ROOT/"_lib",EXP/"zero-shot/_lib",EXP/"_lib"):
    if str(d) not in sys.path:
        sys.path.append(str(d))
import sampling
from fps_spatial_control import grid
from timelens.dataset.timelens_data import CharadesTimeLensDataset


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def read(p):
    return json.loads(Path(p).read_bytes())


def freeze(p,d):
    data = (json.dumps(d,allow_nan=False,ensure_ascii=False,separators=(",",":"))+"\n").encode()
    if p.exists():
        if p.read_bytes()!=data:
            raise ValueError(f"Frozen data differs: {p}")
    else:
        p.parent.mkdir(parents=True,exist_ok=True)
        tmp = p.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_bytes(data)
        tmp.replace(p)
    return hashlib.sha256(data).hexdigest()


def sources():
    class Local(CharadesTimeLensDataset):
        ANNO_PATH_TEST = str(ANNO)
        VIDEO_ROOT = str(BENCH/"videos/charades")
    queries = {}
    videos = collections.defaultdict(list)
    for i,r in enumerate(Local.load_annos(),1):
        v = Path(r["video_path"]).stem
        k = f"charades-timelens_{i:05d}"
        queries[k] = dict(r,sample_key=k,query_id=k,dataset="charades-timelens",video_id=v)
        videos[v].append(k)
    old = read(PRIOR)["eval"]
    pilot = [s for s in read(PILOT) if s["dataset"]=="charades-timelens"]
    for r in old+pilot:
        s = queries[r["sample_key"]]
        if any(s[k]!=r[k] for k in ("video_path","query","duration","span")):
            raise ValueError("Reference query changed: "+r["sample_key"])
    if len(old)!=96 or len({s["video_id"] for s in old})!=96:
        raise ValueError("Expected the frozen 96-video reference")
    first = [s["sample_key"] for s in old]
    prefs = collections.defaultdict(list)
    for s in pilot:
        prefs[queries[s["sample_key"]]["video_id"]].append(s["sample_key"])
    return queries,videos,first,prefs


def _probe(path):
    """Read all video packet timestamps in presentation order. No model input here."""
    import av
    import decord
    import numpy as np
    path = str(path)
    v = Path(path).stem
    rec = dict(video_id=v,source_sha256=None,source_fps=None,D=None)
    try:
        rec["source_sha256"] = sha(path)
        with av.open(path) as container:
            stream = container.streams.video[0]
            tb = stream.time_base
            packets = sorted((p.pts,p.duration) for p in container.demux(stream) if p.pts is not None)
            if not packets or packets[-1][1] is None or packets[-1][1]<=0:
                raise sampling.Ineligible("missing_last_frame_duration")
            start = packets[0][0]
            duration = packets[-1][0]-start+packets[-1][1]
            t = [(p-start)*tb.numerator for p,_ in packets]
            scale = tb.denominator
            end = duration*tb.numerator
            rec.update(source_fps=float(stream.average_rate),D=end/scale,N=len(t),
                       source_hw=[stream.height,stream.width],hw=grid(stream.height,stream.width),
                       start_pts=float(start*tb),last_duration=float(packets[-1][1]*tb),
                       time_base=[tb.numerator,tb.denominator],stream_start_ticks=stream.start_time,
                       stream_duration_ticks=stream.duration,first_pts_ticks=start,last_pts_ticks=packets[-1][0],
                       last_duration_ticks=packets[-1][1])
        # Preserve exact integer clock semantics even on midpoint ties.
        plan = sampling.make_plan(t,scale,end)
        vr = decord.VideoReader(path,num_threads=1)
        if len(vr)!=len(t):
            raise sampling.Ineligible("packet_decoder_count_mismatch",decoder_frames=len(vr))
        measured = vr.get_frame_timestamp(list(range(len(vr))))
        if not (np.array_equal(measured[:,0],np.asarray(plan["pts"],dtype=measured.dtype))
                and measured[-1,1]==np.float32(plan["D"])):
            raise sampling.Ineligible("decoder_pts_mismatch")
        rec.update(quarter_candidates=plan["quarter_candidates"],M=plan["M"],K=plan["K"])
        return rec,t,scale,end
    except sampling.Ineligible as exc:
        rec.update(reason=exc.reason,**exc.details)
    except (OSError,IndexError,ValueError,decord.DECORDError) as exc:
        rec.update(reason="source_unreadable",detail=str(exc))
    return rec,None,None,None


def build(workers=4):
    sampling.unit_tests()
    queries,videos,first,prefs = sources()
    initial = {queries[k]["video_id"] for k in first}
    exploratory = initial|set(prefs)
    reserved = set(read(RESERVED)) if RESERVED.exists() else set()
    if reserved-set(videos):
        raise ValueError("Unknown video ID in reservations")
    # Keep the original 96 in manifest order, then sample distinct pilot900 IDs,
    # then the independent remainder. No score, answer or GT is inspected.
    rng = random.Random(42)
    ranked = list(first)
    for group,choices in ((set(prefs)-initial,prefs),(set(videos)-exploratory,videos)):
        ids = sorted(group)
        rng.shuffle(ids)
        ranked += [rng.choice(sorted(choices[v])) for v in ids]
    if len(ranked)!=len(videos):
        raise ValueError("Candidate coverage")
    start = time.monotonic()
    with multiprocessing.get_context("spawn").Pool(workers) as pool:
        results = {}
        paths = [queries[k]["video_path"] for k in ranked if queries[k]["video_id"] not in reserved]
        for i,item in enumerate(pool.imap_unordered(_probe,paths),1):
            results[item[0]["video_id"]] = item
            if i%100==0 or i==len(paths):
                print(f"Technical checks {i}/{len(paths)} elapsed {time.monotonic()-start:.2f}s",flush=True)
    seen = set()
    kept,excluded = [],[]
    for k in ranked:
        row = queries[k]
        v = row["video_id"]
        if v in reserved:
            excluded.append(dict(video_id=v,reason="reserved",sample_key=k,D=None,source_fps=None))
            continue
        meta = results[v][0]
        if meta["source_sha256"] in seen:
            meta = dict(meta,reason="duplicate_sha256")
        if "reason" in meta:
            excluded.append(dict(meta,sample_key=k))
        else:
            kept.append(k)
            seen.add(meta["source_sha256"])
    chosen = kept[:256]
    independent = [k for k in kept[256:] if queries[k]["video_id"] not in exploratory]
    if len(independent)<352:
        raise ValueError("Insufficient disjoint non-exploratory sources for training and validation")
    split_keys = dict(test=chosen,train=independent[:256],val=independent[256:352])
    used = set(sum(split_keys.values(),[]))
    split_keys["reserve"] = [k for k in kept if k not in used]
    split = {}
    for name,keys in split_keys.items():
        split[name] = []
        for k in keys:
            row = queries[k]
            v = row["video_id"]
            meta,t,scale,end = results[v]
            plan = dict(**sampling.make_plan(t,scale,end),sample_key=k,video_path=row["video_path"])
            plan.update(meta)
            sampling.validate(plan)
            if sampling.placebo(plan,"U")!=plan["conditions"]["P"]:
                raise ValueError("Uniform placebo mismatch")
            digest = freeze(PLANS/(k+".json"),plan)
            split[name].append(dict(row,D=meta["D"],source_fps=meta["source_fps"],
                                    source_sha256=meta["source_sha256"],plan_sha256=digest,
                                    origin="baseline96" if v in initial else "pilot900" if v in prefs else "other"))
        print(f"Planned {name}: {len(keys)}",flush=True)
    stats = dict(source_videos=len(videos),source_queries=len(queries),available=len(kept),
                 excluded=len(excluded),exclusions=dict(collections.Counter(e["reason"] for e in excluded)),
                 baseline96_eligible=len(set(first)&set(kept)),baseline96_excluded=[e for e in excluded if e["video_id"] in initial],
                 pilot900_videos=len(prefs),pilot900_baseline_overlap=len(initial&set(prefs)),
                 train_val_exploratory_overlap=0,test_origins=dict(collections.Counter(r["origin"] for r in split["test"])),
                 count={k:len(v) for k,v in split.items()},id_overlap=0,sha_overlap=0,reserved_ids=sorted(reserved))
    files = [ANNO,PRIOR,PILOT]+([RESERVED] if RESERVED.exists() else [])
    manifest = dict(**split,seed=42,stats=stats,excluded=excluded,provenance={str(f):sha(f) for f in files},
                    selection="Prior 96 in original order, then seed 42 shuffled sorted pilot900 Charades IDs, "
                    "then other sorted IDs shuffled with the same RNG. One random query per new ID from its tier. "
                    "Technical exclusions and file SHA deduplication precede evaluation. Train and Val use only "
                    "non-exploratory IDs, then all remaining eligible IDs form the reserve. No GT-based selection.",
                    reservation_source=str(RESERVED) if RESERVED.exists() else None,
                    clock="Video packet presentation timestamps, normalized by first PTS. Last PTS plus final packet duration. "
                          "Exact integer clock comparisons, Decord agreement checked at native precision.")
    verify(manifest)
    freeze(MANIFEST,manifest)
    print("Frozen",MANIFEST,sha(MANIFEST),{k:v for k,v in stats.items() if k!="baseline96_excluded"},flush=True)
    return manifest


def verify(split):
    rows = [r for name in ("test","train","val","reserve") for r in split[name]]
    for k in ["video_id","sample_key","source_sha256"]:
        if len({s[k] for s in rows})!=len(rows):
            raise ValueError("Duplicate "+k)
    if len(rows)+len(split["excluded"])!=split["stats"]["source_videos"]:
        raise ValueError("Incomplete candidate audit")
    if len(split["train"])!=256 or len(split["val"])!=96 or len(split["test"])!=min(256,len(rows)):
        raise ValueError("Unexpected split counts")
    if any(r["origin"]!="other" for r in split["train"]+split["val"]):
        raise ValueError("Exploratory overlap")
    if split["test"][0]["D"]==split["test"][1]["D"]:
        raise ValueError("Choose distinct lengths for smoke tests")
    return True


def get_split():
    split = read(MANIFEST)
    verify(split)
    for f,expected in split["provenance"].items():
        if sha(f)!=expected:
            raise ValueError("Changed cohort source "+f)
    return split


def load_plan(sample):
    path = PLANS/(sample["sample_key"]+".json")
    if sha(path)!=sample["plan_sha256"]:
        raise ValueError("Changed plan "+sample["sample_key"])
    plan = read(path)
    for k in ("video_id","sample_key","video_path","source_sha256","source_fps","D"):
        if plan[k]!=sample[k]:
            raise ValueError("Mismatched plan "+k)
    return plan


if __name__=="__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--workers",type=int,default=4)
    args = cli.parse_args()
    COMMON.mkdir(parents=True,exist_ok=True)
    with (COMMON/"split.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if MANIFEST.exists():
            split = get_split()
            for name in ("test","train","val","reserve"):
                for r in split[name]:
                    sampling.validate(load_plan(r))
            print("PASS",sha(MANIFEST),split["stats"]["count"])
        else:
            build(args.workers)
