"""Immutable Charades-TimeLens custom split. Only annotated() can join labels."""
from __future__ import annotations
import argparse, collections, csv, fcntl, hashlib, io, json, math, multiprocessing, os, re, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT.parent
COMMON = ROOT/"artifacts/common/charades_timelens"
MANIFEST = COMMON/"split_manifest.json"
PLANS = COMMON/"plans"
LABELS = COMMON/"ground_truth"
RUN = ROOT/"artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256"
BENCH = Path("/data/video/MR/TimeLens/TimeLens-Bench")
ANNO = BENCH/"charades-timelens.json"
SOURCES = ROOT/"artifacts/common/split_sources"
PREVIOUS = SOURCES/"prior-timelens"
BRANCH = SOURCES/"charades-sta"

# The locked history uses the original identifiers as hash keys.
def history_source(rel):
    for prefix,folder in (
        ("vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/", BRANCH),
        ("vtg-branch/results/grounding/start_branch/pilot/96/", BRANCH/"reports"),
        ("vtg-timelens/artifacts/common/charades_timelens/", PREVIOUS),
        ("vtg-timelens/artifacts/runs/grounding/gt_sft/pilot/256/", PREVIOUS/"gt-sft")):
        if rel.startswith(prefix):return folder/rel[len(prefix):]
    return EXP/rel
PILOT = EXP/"zero-shot/artifacts/common/cohorts/nested_pilot_v1/pilot_900/samples.json"
FULL = EXP/"zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/inputs/samples.json"
SCOPES = ("train","val","test","train_reserve")
TIERS = ("unused","aggregate_only","unknown","exploratory")
for d in (ROOT/"_lib",EXP/"zero-shot/_lib",EXP/"_lib"):
    if str(d) not in sys.path:
        sys.path.append(str(d))
import sampling
from fps_spatial_control import grid
from timelens.dataset.timelens_data import parse_query


def key(purpose,stable_id):
    return hashlib.sha256(f"42|{purpose}|{stable_id}".encode()).hexdigest()


def source_rows():
    public,labels,by_video = {},{},collections.defaultdict(list)
    source=read(ANNO)
    n=0
    for v,entry in source.items():
        if len(entry["queries"])!=len(entry["spans"]):
            raise ValueError("Query / annotation mismatch for "+v)
        for query,span in zip(entry["queries"],entry["spans"]):
            n+=1
            k=f"charades-timelens_{n:05d}"
            text=parse_query(query)
            duration=entry["duration"]
            valid=bool(text and math.isfinite(duration) and duration>0 and isinstance(span,list) and
                       len(span)==2 and all(type(t) in (float,int) and math.isfinite(t) for t in span)
                       and 0<=span[0]<span[1])
            public[k]=dict(sample_key=k,query_id=k,source_row=n,video_id=v,video_path=str(BENCH/"videos/charades"/(v+".mp4")),
                           source="Charades-TimeLens",dataset="charades-timelens",data_type="grounding",query=text,duration=duration)
            labels[k]=dict(span=[span],format_valid=valid,over_duration=bool(valid and span[1]>duration))
            by_video[v].append(k)
    if len(by_video)!=1313 or n!=3363:
        raise ValueError("Unexpected TimeLens-Bench snapshot")
    return public,labels,by_video


def retired_sources(history):
    # Historical source identifiers are immutable audit keys, never links or live dependencies.
    return {k.split("/")[0] for k in history["sources"] if k.endswith("/gt_sft/pilot/96/metadata/dev_manifest.json")}

def exposure(public,by_video,inventory):
    """Project old ID fields only. Do not load prior prediction traces, scores or labels."""
    flags=collections.defaultdict(set)
    logs={}
    def note(path):
        logs[str(path.relative_to(EXP))]=sha(path)
        return path.read_text(errors="replace")
    def mark(name,ids):
        for v in set(ids)&set(by_video):
            flags[v].add(name)
    def tokens(text):
        return set(re.findall(r"charades-timelens_[0-9]{5}(?![0-9])",text))&public.keys()
    def refs(text):
        names={public[k]["video_id"] for k in tokens(text)}
        names.update(re.findall(r"(?<![A-Z0-9])([A-Z0-9]{5})(?![A-Z0-9])",text))
        return names & by_video.keys()
    def ids(text):
        return {public[k]["video_id"] for k in tokens(text)}
    base=note(BRANCH/"metadata/split_manifest.json")
    previous96={public[k]["video_id"]:k for k in tokens(base)}
    if len(previous96)!=96:
        raise ValueError("Prior Pilot IDs disagree")
    mark("pilot96",previous96)
    mark("pilot900",ids(note(PILOT)))
    mark("full9404",ids(note(FULL)))
    # Input manifests, directory membership and epoch order only, never the previous answers.
    prior=note(PREVIOUS/"split_manifest.json")
    old={}
    for section,next_section in (("test","train"),("train","val"),("val","reserve")):
        subset=prior.split('"'+section+'":[',1)[1].split('],"'+next_section+'":[',1)[0]
        old[section]=tokens(subset)
        mark("previous_"+section,ids(subset))
    if tuple(len(old[n]) for n in ("train","val","test"))!=(256,96,256):
        raise ValueError("Previous split IDs changed")
    src=PREVIOUS/"gt-sft"
    order=json.loads(note(src/"metadata/order.json"))["epochs"]
    with (src/"training/GT-SFT.jsonl").open("rb") as f:
        complete=sum(line.endswith(b"\n") for line in f)
    previous_used=set(sum(order,[])[:4*complete])
    if not previous_used<=old["train"]:
        raise ValueError("Prior order outside Train")
    mark("previous_updates",{public[k]["video_id"] for k in previous_used})
    base_seen={p.parent.name for p in (PREVIOUS/"responses/Base").glob("*/B.json")}
    mark("previous_inference",{public[k]["video_id"] for k in base_seen})
    # Compare original video IDs AND bytes of prior STA sources without importing their labels.
    by_sha={r["source_sha256"]:v for v,(r,*_) in inventory.items() if r["source_sha256"]}
    sta_counts={}
    # STA overlap counts and case IDs are part of the signed common history.
    archived=read(COMMON/"history.json")
    for label in ("baseline_train","sta_dev"):
        sta_counts[label]=archived["previous_sta"][label]
        assert not sta_counts[label]["id_overlap"] and not sta_counts[label]["sha_overlap"]
    for label,p in (("branch_train",BRANCH/"metadata/split_manifest.json"),):
        paths=set(re.findall(r'/data/video/MR/Charades-STA/videos/[A-Z0-9]+\.mp4',note(p)))
        overlaps={by_sha[h] for h in map(sha,paths) if h in by_sha}
        id_matches={Path(path).stem for path in paths}&by_video.keys()
        mark(label,id_matches|overlaps)
        sta_counts[label]=dict(videos=len(paths),id_overlap=len(id_matches),sha_overlap=len(overlaps))
    for project in ("zero-shot","attention","similarity"):
        folder=EXP/project/"artifacts/runs"
        paths=set(folder.glob("*/**/pilot/*/inputs/samples.json"))
        paths.update(folder.glob("*/**/pilot/*/config/samples.json"))
        paths.update(folder.glob("*/**/pilot/*/metadata/cohort.json"))
        for p in sorted(paths):
            mark("other_pilot",refs(note(p)))
    mark("legacy_pilot",refs(note(EXP/"zero-shot/artifacts/common/predictions/legacy/cohorts/pilot_300/samples.json")))
    # ID references explicitly printed in case reports, gallery cases and reviewed manifests
    # are treated conservatively as direct exposure, even without a human viewing log.
    review_docs=[]
    for project in ("zero-shot","attention","similarity","vtg-branch","analysis/failure_mode_timestamp/failure_cases"):
        folder=BRANCH/"reports" if project=="vtg-branch" else EXP/project/"results"
        for p in sorted(folder.rglob("*.md")):
            named=refs(p.read_text(errors="replace"))
            if named:
                mark("case_reference",named)
                logs[str(p.relative_to(EXP))]=sha(p)
                review_docs.append(dict(path=str(p.relative_to(EXP)),ids=sorted(named)))
    for p in (BRANCH/"validation/case_review.json",BRANCH/"validation/semantic_review.json"):
        mark("case_reference",refs(note(p)))
    case_root=EXP/"analysis/failure_mode_timestamp/failure_cases/artifacts"
    cases={p.stem.split("__")[1] for p in case_root.glob("runs/*/*/pilot/*/data/cases/charades-timelens__*__*.json")}
    mark("case_gallery",cases)
    for p in sorted((case_root/"common/inputs").glob("samples_*.json")):
        mark("other_aggregate" if p.name=="samples_full.json" else "other_pilot",refs(note(p)))
    for case in archived["case_reports"]:
        if case["path"].split("/")[0] in retired_sources(archived):
            mark("case_reference",case["ids"])
            review_docs.append(case)
    logs.update({k:h for k,h in archived["sources"].items() if k.split("/")[0] in retired_sources(archived)})
    review_docs.sort(key=lambda item:[r["path"] for r in archived["case_reports"]].index(item["path"]))
    historical=dict(sources=logs,previous_sft_complete_steps=complete,previous_sft_train_ids=len(previous_used),
                    previous_response_directories=len(base_seen),previous_sta=sta_counts,case_reports=review_docs,
                    gallery_ids=sorted(cases),coverage="ID manifests, directory names and explicit report references. "
                    "No human viewing logs. Full inputs treated as aggregate exposure, never certified unseen.")
    return flags,previous96,historical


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
        decoded=vr.get_batch([0,len(vr)-1]).asnumpy()
        if decoded.shape!=(2,*rec["source_hw"],3):
            raise sampling.Ineligible("decoder_shape_mismatch")
        rec.update(quarter_candidates=plan["quarter_candidates"],M=plan["M"],K=plan["K"])
        return rec,t,scale,end
    except sampling.Ineligible as exc:
        rec.update(reason=exc.reason,**exc.details)
    except (OSError,IndexError,ValueError,decord.DECORDError) as exc:
        rec.update(reason="source_unreadable",detail=str(exc))
    return rec,None,None,None



def inventory(workers=4):
    public,labels,by_video=source_rows()
    dest=COMMON/"source_clock.json"
    if dest.exists():
        result=read(dest)
        if set(result)!=set(by_video):raise ValueError("Incomplete source index")
        return result
    now=time.monotonic()
    files=[public[keys[0]]["video_path"] for keys in by_video.values()]
    records={}
    with multiprocessing.get_context("spawn").Pool(workers) as pool:
        for n,r in enumerate(pool.imap_unordered(_probe,files),1):
            records[r[0]["video_id"]]=r
            if n%100==0:print(n,round(time.monotonic()-now,1),flush=True)
    records=dict(sorted(records.items()))
    freeze(dest,records)
    return records

DIRECT={"previous_train","previous_updates","branch_train","baseline_train","case_reference","case_gallery"}
EXPLORED={"pilot96","pilot900","legacy_pilot","other_pilot","previous_test","previous_val","previous_inference","sta_dev"}


def _tier(flags):
    if flags&EXPLORED:return "exploratory"
    if flags&{"full9404","other_aggregate"}:return "aggregate_only"
    # No certificate of non-use is inferred from an absent historical log.
    return "unknown"


def _allocation(public,labels,by_video,inventory,flags,previous96):
    joined=collections.defaultdict(list)
    for v in by_video:
        h=inventory[v][0]["source_sha256"]
        joined[h or "missing-"+v].append(v)
    groups,eligible,excluded=[],{},[]
    for _,ids in sorted(joined.items()):
        ids.sort()
        rep=ids[0]
        keys=[k for v in ids for k in by_video[v]]
        valid=[k for k in keys if labels[k]["format_valid"]]
        seen=set().union(*(flags[v] for v in ids))
        prior=[previous96[v] for v in ids if v in previous96 and previous96[v] in valid]
        rec=inventory[rep][0]
        reason=rec.get("reason") or ("no_valid_annotation" if not valid else None)
        info=dict(group_id=rep,video_ids=ids,source_sha256=rec["source_sha256"],query_ids=keys,
                  prior96=bool(prior),history=sorted(seen),exposure=_tier(seen),independent=False,
                  prohibited_test=sorted(seen&DIRECT),reason=reason,selected_query=None,used=False,scope="excluded")
        groups.append(info)
        if reason:
            excluded.append(dict(rec,reason=reason,prior96=bool(prior)))
            continue
        info["selected_query"]=prior[0] if prior else min(valid,key=lambda k:key("query",public[k]["source_row"]))
        eligible[rep]=info
    if len(eligible)<352:raise ValueError("Insufficient eligible sources for Train and Val")
    def rank_val(v):
        g=eligible[v]
        return (0 if g["prior96"] else 1 if g["exposure"]=="exploratory" else 2,key("val",v))
    val=sorted(eligible,key=rank_val)[:96]
    remaining=set(eligible)-set(val)
    allowed=[v for v in remaining if not eligible[v]["prohibited_test"]]
    tests=sorted(allowed,key=lambda v:(TIERS.index(eligible[v]["exposure"]),key("test",v)))[:min(256,len(remaining)-256)]
    train=sorted(remaining-set(tests),key=lambda v:key("train",v))
    assignment=dict(train=train[:256],val=val,test=tests,train_reserve=train[256:])
    for name,chosen in assignment.items():
        for v in chosen:
            eligible[v].update(scope="train" if name=="train_reserve" else name,used=name!="train_reserve")
    return groups,eligible,assignment,excluded


def _save_plan(s,item,old_paths):
    meta,t,scale,end=item
    old=old_paths.get(s["video_id"])
    if old:
        plan=read(old)
        if not (plan["source_sha256"]==meta["source_sha256"] and plan["video_id"]==s["video_id"]
                and plan["pts_units"]==t and plan["units_per_second"]==scale and plan["end_units"]==end
                and plan["hw"]==meta["hw"] and plan["N"]==meta["N"]):
            raise ValueError("Mismatch between old frame plan and fresh video "+s["video_id"])
    else:
        plan=sampling.make_plan(t,scale,end)
    plan.update(meta)
    plan.update(sample_key=s["sample_key"],video_path=s["video_path"])
    sampling.validate(plan)
    if sampling.placebo(plan,"U")!=plan["conditions"]["P"]:
        raise ValueError("Placebo validation")
    return freeze(PLANS/(s["sample_key"]+".json"),plan)


def build(workers=4):
    sampling.unit_tests()
    records=inventory(workers)
    public,labels,by_video=source_rows()
    flags,previous96,historical=exposure(public,by_video,records)
    groups,eligible,assignment,excluded=_allocation(public,labels,by_video,records,flags,previous96)
    print("Allocated", {k:len(v) for k,v in assignment.items()},
          collections.Counter(eligible[v]["exposure"] for v in assignment["test"]),flush=True)
    old_paths={public[p.stem]["video_id"]:p for p in (PREVIOUS/"plans").glob("charades-timelens_*.json")}
    split,labels_sha={},{}
    for name,chosen in assignment.items():
        split[name]=[]
        gt={}
        for v in chosen:
            g=eligible[v]
            s=public[g["selected_query"]].copy()
            item=records[s["video_id"]]
            rec=item[0]
            if sha(s["video_path"])!=rec["source_sha256"]: raise ValueError("Raw source changed")
            plan_sha=_save_plan(s,item,old_paths)
            s.update(group_id=v,source_sha256=rec["source_sha256"],source_fps=rec["source_fps"],
                     D=rec["D"],plan_sha256=plan_sha,exposure=g["exposure"],history=g["history"],
                     independent=g["independent"],prior96=g["prior96"])
            split[name].append(s)
            gt.update({k:labels[k] for k in g["query_ids"]})
        labels_sha[name]=freeze(LABELS/(name+".json"),gt)
        print("Prepared",name,len(chosen),flush=True)
    labels_sha["excluded"]=freeze(LABELS/"excluded.json",{k:labels[k] for g in groups if g["reason"] for k in g["query_ids"]})
    ordered=sorted(split["train"],key=lambda s:key("fold",s["group_id"]))
    folds=[[s["sample_key"] for s in ordered[i::4]] for i in range(4)]
    fold_sha=freeze(COMMON/"folds.json",dict(seed=42,formula="sorted by fold SHA256, index modulo four",folds=folds))
    group_sha=freeze(COMMON/"groups.json",groups)
    history_sha=freeze(COMMON/"history.json",historical)
    test=split["test"]
    history_names=sorted(set().union(*(set(g["history"]) for g in groups)))
    stats=dict(source_videos=len(by_video),source_queries=len(public),source_groups=len(groups),
               duplicate_sha_videos=len(by_video)-len(groups),missing_videos=sum(r[0]["source_sha256"] is None for r in records.values()),
               valid_annotations=sum(v["format_valid"] for v in labels.values()),gt_over_duration=sum(v["over_duration"] for v in labels.values()),
               eligible=len(eligible),excluded=len(excluded),exclusions=dict(collections.Counter(r["reason"] for r in excluded)),
               prior96_eligible=sum(s["prior96"] for s in split["val"]),prior96_excluded=sum(e["prior96"] for e in excluded),
               count={k:len(v) for k,v in split.items()},train_reserve=len(split["train_reserve"]),
               test_exposure={tier:sum(s["exposure"]==tier for s in test) for tier in TIERS},
               test_history={name:sum(name in s["history"] for s in test) for name in history_names},
               source_history={name:sum(name in g["history"] for g in groups) for name in history_names},
               test_prohibited_overlap=sum(bool(set(s["history"])&DIRECT) for s in test),
               independent_test=sum(r["independent"] for r in test),id_overlap=0,sha_overlap=0,
               previous_sft_complete_steps=historical["previous_sft_complete_steps"],previous_sta=historical["previous_sta"])
    fields=["group_id","video_id","source_sha256","query_id","source_row","scope","used","exposure","independent",
            "selected_for_group","history","prohibited_test","reason"]
    text=io.StringIO(newline="")
    writer=csv.DictWriter(text,fieldnames=fields)
    writer.writeheader()
    ids=set()
    for g in groups:
        for k in g["query_ids"]:
            if k in ids:raise ValueError("Duplicate query membership")
            ids.add(k)
            writer.writerow(dict(group_id=g["group_id"],video_id=public[k]["video_id"],source_sha256=g["source_sha256"],
                query_id=k,source_row=public[k]["source_row"],scope=g["scope"],used=g["used"] and g["selected_query"]==k,
                selected_for_group=g["selected_query"]==k,exposure=g["exposure"],independent=g["independent"],
                history="|".join(g["history"]),prohibited_test="|".join(g["prohibited_test"]),reason=g["reason"]))
    if ids!=public.keys():raise ValueError("Incomplete group coverage")
    exposure_file=COMMON/"exposure.csv"
    if exposure_file.exists() and exposure_file.read_bytes()!=text.getvalue().encode():raise ValueError("Changed exposure table")
    if not exposure_file.exists():
        tmp=exposure_file.with_suffix(".tmp");tmp.write_bytes(text.getvalue().encode());tmp.replace(exposure_file)
    split.update(seed=42,dataset="Charades-TimeLens",scope="custom split",folds=folds,stats=stats,excluded=excluded,
                 selection="SHA256('42|purpose|stable_id') ascending. Original global 1-based row for query choice. "
                           "Existing query IDs preserved. Group representative is the smallest source ID. "
                           "Fold index is the SHA-sorted Train ordinal modulo four. No outcome-based filtering.",
                 annotation_sha256=sha(ANNO),label_sha256=labels_sha,group_sha256=group_sha,history_sha256=history_sha,
                 exposure_sha256=sha(exposure_file),fold_sha256=fold_sha,source_clock_sha256=sha(COMMON/"source_clock.json"))
    verify(split)
    digest=freeze(MANIFEST,split)
    freeze(COMMON/"split_audit.json",dict(passed=True,split_sha256=digest,stats=stats,
           all_query_ids_verified=len(ids),technical_clock_replayed=len(eligible),
           gt_files_separate=True,hash_algorithm="SHA-256",source_annotation=str(ANNO)))
    print("Frozen",MANIFEST,digest,stats,flush=True)
    return split


def verify(split):
    records=sum([split[scope] for scope in SCOPES],[])
    if any("span" in r or "gt" in r or "over_duration" in r for r in records):
        raise ValueError("Annotation entered the public cohort")
    for field in ("video_id","source_sha256","sample_key","query_id","group_id"):
        if len({s[field] for s in records})!=len(records):
            raise ValueError("Duplicate "+field)
    n=len(records)
    if len(split["train"])!=256 or len(split["val"])!=96 or len(split["test"])>min(256,n-352):
        raise ValueError("Unexpected allocation")
    if n!=split["stats"]["eligible"] or n+len(split["excluded"])!=split["stats"]["source_groups"]:
        raise ValueError("Group coverage")
    if any(s["prior96"] or set(s["history"])&DIRECT for s in split["test"]):raise ValueError("Forbidden test exposure")
    if len({s["D"] for s in split["train"][:2]})<2:raise ValueError("Smoke requires two distinct lengths")
    train=sorted(split["train"],key=lambda s:key("fold",s["group_id"]))
    if split["folds"]!=[[s["sample_key"] for s in train[i::4]] for i in range(4)]:
        raise ValueError("Changed fold assignment")
    return True


def get_split():
    if sha(MANIFEST)!=read(COMMON/"split_audit.json")["split_sha256"]:
        raise ValueError("Changed split manifest")
    split=read(MANIFEST)
    verify(split)
    return split


def annotated(split,scope):
    if scope not in ("train","val","test"):
        raise ValueError("Only active splits may be scored")
    frozen=get_split()
    if split[scope]!=frozen[scope]:
        raise ValueError("Requested samples differ from frozen split")
    if scope=="test":
        meta=RUN/"metadata"
        lock,done=meta/"evaluation_lock.json",meta/"predictions_frozen.json"
        if not (lock.is_file() and done.is_file()):
            raise PermissionError("Test scoring requires frozen configuration and predictions")
        cfg=read(meta/"run.json")
        stamp=read(done)
        if any(r["run_id"]!=cfg["run_id"] or r["split_sha256"]!=sha(MANIFEST) for r in (read(lock),stamp)):
            raise PermissionError("Different lock or split")
        if stamp["evaluation_lock_sha256"]!=sha(lock):raise PermissionError("Evaluation lock has changed")
    path=LABELS/(scope+".json")
    if sha(path)!=frozen["label_sha256"][scope]:raise ValueError("Changed annotation file")
    labels=read(path)
    return [dict(s,span=labels[s["sample_key"]]["span"]) for s in frozen[scope]]


def load_plan(sample):
    p=PLANS/(sample["sample_key"]+".json")
    if sha(p)!=sample["plan_sha256"]:raise ValueError("Changed plan "+sample["sample_key"])
    plan=read(p)
    if not all(plan[field]==sample[field] for field in ("sample_key","video_id","video_path","source_sha256","source_fps","D")):
        raise ValueError("Plan / sample mismatch")
    return plan


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--workers",type=int,default=4)
    args=cli.parse_args()
    COMMON.mkdir(parents=True,exist_ok=True)
    with (COMMON/"split.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if MANIFEST.exists():
            split=get_split()
            for scope in SCOPES:
                for s in split[scope]:sampling.validate(load_plan(s))
            print("PASS",sha(MANIFEST),split["stats"])
        else:
            build(args.workers)
