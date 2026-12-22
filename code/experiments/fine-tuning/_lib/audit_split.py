"""CPU-only verification of the frozen split, without reading any split labels."""
from __future__ import annotations

import collections
import csv
import hashlib
import itertools
import json
import os
import re
import sys
from pathlib import Path
from unittest.mock import patch

import cohort as c

SCOPES = ("train", "val", "test", "train_reserve")
PUBLIC = set("sample_key query_id source_row video_id video_path source dataset data_type query duration "
             "group_id source_sha256 source_fps D plan_sha256 exposure history independent prior96".split())
PLAN = set("D N pts pts_units units_per_second end_units M K N0 Nadd Ntotal offset quarter_candidates "
           "initial_fps added_ratio final_fps conditions sample_key video_path video_id source_sha256 "
           "source_fps source_hw hw start_pts last_duration time_base stream_start_ticks "
           "stream_duration_ticks first_pts_ticks last_pts_ticks last_duration_ticks".split())
CONDITION = set("frame_ids rgb_ids source_pts centers pair_ids added duplicate targets".split())
DIRECT = set("previous_train previous_updates branch_train baseline_train case_reference case_gallery".split())
EXPLORED = set("pilot96 pilot900 legacy_pilot other_pilot previous_test previous_val previous_inference sta_dev".split())
AGGREGATE = {"full9404", "other_aggregate"}


def check(value, context):
    if not value:
        raise ValueError("Split audit failed: " + str(context))


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def rank(kind, item):
    return hashlib.sha256(f"42|{kind}|{item}".encode()).digest()


def no_ground_truth(event, args):
    if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
        p = Path(os.fsdecode(args[0])).absolute()
        if p == c.ANNO or c.LABELS in p.parents:
            raise RuntimeError("An audit attempted to read labels")


def gate_tests(split):
    """Negative cases are memory-only and never write fake locks to a real run."""
    meta = c.RUN/"metadata"
    cfg, lock, done = (meta/f for f in ("run.json","evaluation_lock.json","predictions_frozen.json"))
    run = read(cfg)
    stamp = dict(run_id=run["run_id"], split_sha256=digest(c.MANIFEST))
    check(stamp["split_sha256"] == run["split_sha256"], "run binding")
    cases = ["no_locks", "missing_lock", "missing_predictions", "wrong_lock_run",
             "wrong_predictions_run", "wrong_lock_split", "wrong_predictions_split", "changed_lock"]
    for case in cases:
        fake = {lock: dict(stamp), done: dict(stamp, evaluation_lock_sha256="expected")}
        if case in ("no_locks","missing_lock"):
            del fake[lock]
        if case in ("no_locks","missing_predictions"):
            del fake[done]
        if case.startswith("wrong_"):
            fake[lock if "_lock_" in case else done]["run_id" if case.endswith("run") else "split_sha256"] = "wrong"
        with patch.object(Path, "is_file", lambda p: p in fake), \
             patch.object(c, "read", lambda p: fake[p] if p in fake else read(p)), \
             patch.object(c, "sha", lambda p: "changed" if p == lock else digest(p)):
            try:
                c.annotated(split, "test")
            except PermissionError as exc:
                expected = ("Test scoring requires" if len(fake)<2 else
                            "Different lock or split" if case.startswith("wrong_") else "Evaluation lock has changed")
                check(str(exc).startswith(expected), case)
            else:
                raise ValueError("Test gate unexpectedly opened: " + case)
    return cases


def history_replay(history, lookup, videos, shas):
    """Use historical ID listings alone. Do not inspect prediction files or score rows."""
    tags = collections.defaultdict(set)
    pilot_keys = {}
    prior_sta = {}
    report_ids = {}
    keys = re.compile(r"charades-timelens_\d{5}(?!\d)")
    names = re.compile(r"(?<![A-Z0-9])[A-Z0-9]{5}(?![A-Z0-9])")
    for rel, expected in history["sources"].items():
        path = c.history_source(rel)
        if rel.split("/")[0] in c.retired_sources(history):
            if path.suffix==".md":
                report_ids[rel]=next(x["ids"] for x in history["case_reports"] if x["path"]==rel)
                tags["case_reference"].update(report_ids[rel])
            else:
                tag="baseline_train" if path.name=="split_manifest.json" else "sta_dev"
                prior_sta[tag]=history["previous_sta"][tag]
                check(prior_sta[tag]["sha_overlap"]==prior_sta[tag]["id_overlap"]==0,tag)
            continue
        check(digest(path)==expected, rel)
        content = path.read_text(errors="replace")
        ids = set(keys.findall(content)) & lookup.keys()
        v = {lookup[k] for k in ids}
        named = v | (set(names.findall(content)) & videos)
        if path == c.PREVIOUS/"split_manifest.json":
            cuts = list(re.finditer(r'"(test|train|val|reserve)":\[', content))
            check([m.group(1) for m in cuts]==["test","train","val","reserve"], "old split sections")
            for first, nxt in zip(cuts,cuts[1:]):
                subset = {lookup[k] for k in keys.findall(content[first.end():nxt.start()])}
                tags["previous_"+first.group(1)].update(subset)
        elif path.name == "order.json":
            steps = path.parents[1]/"training/GT-SFT.jsonl"
            with steps.open("rb") as stream:
                n = sum(line.endswith(b"\n") for line in stream)
            check(n==history["previous_sft_complete_steps"], "prior completed steps")
            order = itertools.chain.from_iterable(json.loads(content)["epochs"])
            tags["previous_updates"].update(lookup[k] for k in itertools.islice(order,4*n))
        elif path.name in ("split_manifest.json","dev_manifest.json"):
            if path.name=="split_manifest.json":
                pilot_keys[path] = ids
                tags["pilot96"].update(v)
            tag = ("sta_dev" if path.name=="dev_manifest.json" else
                   "branch_train" if rel.startswith("vtg-branch/") else "baseline_train")
            files = {Path(f) for f in re.findall(r"/data/video/MR/Charades-STA/videos/[A-Z0-9]+\.mp4",content)}
            prior_sta[tag] = dict(videos=len(files), id_overlap=len(videos & {f.stem for f in files}),
                                  sha_overlap=len(shas & {digest(f) for f in files}))
            check(not any(prior_sta[tag][k] for k in ("id_overlap","sha_overlap")),tag)
        elif path==c.PILOT:
            tags["pilot900"].update(v)
        elif path==c.FULL:
            tags["full9404"].update(v)
        elif path.name=="samples_full.json":
            tags["other_aggregate"].update(named)
        elif "/legacy/" in rel:
            tags["legacy_pilot"].update(named)
        elif path.suffix==".md" or path.name in ("case_review.json","semantic_review.json"):
            tags["case_reference"].update(named)
            if path.suffix==".md":
                report_ids[rel]=sorted(named)
        elif "/pilot/" in rel or path.name.startswith("samples_"):
            tags["other_pilot"].update(named)
        else:
            raise ValueError("Unclassified historical ID source " + rel)
    check(prior_sta==history["previous_sta"], "Charades-STA")
    check(report_ids=={r["path"]:r["ids"] for r in history["case_reports"]}, "reviewed reports")
    check(len(pilot_keys)==1 and len(set.intersection(*pilot_keys.values()))==len(tags["pilot96"])==96, "prior 96")
    gallery=c.EXP/"analysis/failure_mode_timestamp/failure_cases/artifacts/runs"
    tags["case_gallery"]={p.stem.split("__")[1] for p in gallery.glob("*/*/pilot/*/data/cases/charades-timelens__*__*.json")}
    check(sorted(tags["case_gallery"])==history["gallery_ids"], "gallery")
    tags["previous_inference"]={lookup[p.parent.name] for p in (c.PREVIOUS/"responses/Base").glob("*/B.json")}
    check(len(tags["previous_inference"])==history["previous_response_directories"],"inference directories")
    check(len(tags["previous_updates"])==history["previous_sft_train_ids"] and
          tags["previous_updates"] <= tags["previous_train"], "prior training order")
    return tags, set.intersection(*pilot_keys.values()), prior_sta


def audit():
    split=c.get_split()
    check(c.verify(split), "cohort API")
    stats=split["stats"]
    for key,path in (("group","groups.json"),("history","history.json"),("fold","folds.json"),
                     ("source_clock","source_clock.json"),("exposure","exposure.csv")):
        check(digest(c.COMMON/path)==split[key+"_sha256"], path)
    groups=read(c.COMMON/"groups.json")
    clocks=read(c.COMMON/"source_clock.json")
    history=read(c.COMMON/"history.json")
    with (c.COMMON/"exposure.csv").open() as stream:
        rows=list(csv.DictReader(stream))
    lookup={row["query_id"]:row["video_id"] for row in rows}
    check(len(lookup)==len(rows)==stats["valid_annotations"]==3363 and
          set(lookup)=={f"charades-timelens_{i:05d}" for i in range(1,3364)}, "query coverage")
    videos=set(lookup.values())
    shas={g["source_sha256"] for g in groups}
    check(len(videos)==len(groups)==len(shas)==1313 and videos==set(clocks), "source identity")
    index={g["group_id"]:g for g in groups}
    check(set(index)==videos, "group identity")
    for v,g in index.items():
        path=c.BENCH/"videos/charades"/(v+".mp4")
        check(g["video_ids"]==[v] and digest(path)==g["source_sha256"]==clocks[v][0]["source_sha256"], v)
    tags,first96,sta=history_replay(history,lookup,videos,shas)
    test={s["video_id"] for s in split["test"]}
    counts={tag:len(ids) for tag,ids in tags.items()}
    test_counts={tag:len(ids & test) for tag,ids in tags.items()}
    check(counts==stats["source_history"] and test_counts==stats["test_history"], "exposure totals")
    check(not any(n for tag,n in test_counts.items() if tag not in AGGREGATE), "test prior exposure")
    eligible=set()
    grouped=collections.defaultdict(set)
    for row in rows:
        v,k=row["video_id"],row["query_id"]
        grouped[v].add(k)
        g=index[v]
        check(k==f'charades-timelens_{int(row["source_row"]):05d}' and row["group_id"]==v and
              row["history"]=="|".join(g["history"]) and row["source_sha256"]==g["source_sha256"] and
              row["scope"]==g["scope"] and row["reason"]==(g["reason"] or "") and
              row["selected_for_group"]==str(g["selected_query"]==k) and row["independent"]=="False" and
              row["used"]==str(g["used"] and g["selected_query"]==k) and
              row["prohibited_test"]=="|".join(g["prohibited_test"]) and row["exposure"]==g["exposure"], k)
    for v,g in index.items():
        observed={tag for tag,ids in tags.items() if v in ids}
        tier="exploratory" if observed & EXPLORED else "aggregate_only" if observed & AGGREGATE else "unknown"
        check(g["history"]==sorted(observed) and g["prohibited_test"]==sorted(observed&DIRECT) and
              g["exposure"]==tier and not g["independent"] and
              sorted(grouped[v])==sorted(g["query_ids"]) and g["prior96"]==(v in tags["pilot96"]), v)
        meta=clocks[v][0]
        if meta.get("reason"):
            check(g["reason"]==meta["reason"]=="insufficient_quarter_pairs" and min(meta["available"])<meta["required"]
                  and g["scope"]=="excluded" and not g["used"] and not g["selected_query"], v)
        else:
            eligible.add(v)
            choice=min(grouped[v],key=lambda q:(q not in first96,rank("query",int(q[-5:]))))
            check(g["selected_query"]==choice and not g["reason"], v)
    check(len(eligible)==1172 and {r["video_id"] for r in split["excluded"]}==videos-eligible, "eligibility")
    val=sorted(eligible,key=lambda v:(v not in tags["pilot96"],index[v]["exposure"]!="exploratory",rank("val",v)))[:96]
    candidates=eligible-set(val)-set.union(*(tags.get(tag,set()) for tag in DIRECT))
    expected_test=sorted(candidates,key=lambda v:(("unused","aggregate_only","unknown","exploratory").index(index[v]["exposure"]),
                                                  rank("test",v)))[:256]
    pool=sorted(eligible-set(val)-set(expected_test),key=lambda v:rank("train",v))
    actual={}
    for scope,expected in zip(SCOPES,(pool[:256],val,expected_test,pool[256:])):
        records=split[scope]
        check([r["video_id"] for r in records]==expected, scope+" order")
        actual[scope]=len(records)
        for r in records:
            v=r["video_id"]
            g=index[v]
            check(set(r)==PUBLIC and bool(r["query"]) and r["query_id"]==r["sample_key"]==g["selected_query"]
                  and r["source_row"]==int(r["query_id"][-5:]) and r["group_id"]==v and
                  r["video_path"]==str(c.BENCH/"videos/charades"/(v+".mp4")) and
                  all(r[f]==g[f] for f in ("source_sha256","history","exposure","independent","prior96"))
                  and g["scope"]==("train" if scope=="train_reserve" else scope)
                  and g["used"]==(scope!="train_reserve"), v)
            plan=c.load_plan(r)
            check(set(plan)==PLAN and all(set(x)==CONDITION for x in plan["conditions"].values()) and
                  plan["pts_units"]==clocks[v][1] and plan["units_per_second"]==clocks[v][2] and
                  plan["end_units"]==clocks[v][3] and c.sampling.validate(plan), v)
    overlap={}
    for a,b in itertools.combinations(SCOPES,2):
        pair={f:len({r[f] for r in split[a]} & {r[f] for r in split[b]})
              for f in ("query_id","sample_key","video_id","group_id","source_sha256")}
        check(not any(pair.values()), (a,b))
        overlap[a+"__"+b]=pair
    fold_order=sorted(pool[:256],key=lambda v:rank("fold",v))
    folds=[[index[v]["selected_query"] for v in fold_order[i::4]] for i in range(4)]
    check(folds==split["folds"]==read(c.COMMON/"folds.json")["folds"],"folds")
    check(sum(row["used"]=="True" for row in rows)==608 and actual==stats["count"], "active counts")
    negative_cases=gate_tests(split)
    return dict(passed=True, run_id=read(c.RUN/"metadata/run.json")["run_id"], split_sha256=digest(c.MANIFEST),
                cohort_sha256=digest(Path(c.__file__)), audit_sha256=digest(Path(__file__)),
                source_videos_rehashed=len(videos), query_ids=len(lookup), public_samples_checked=sum(actual.values()),
                public_plans_checked=sum(actual.values()), active_queries=608, split_counts=actual, excluded=len(videos-eligible),
                hash_order_replayed=True, fold_sizes=list(map(len,folds)), overlap=overlap,
                prior96_in_val=len(tags["pilot96"] & set(val)), history_files_checked=len(history["sources"]),
                source_history=counts, test_history=test_counts, previous_sta=sta, previous_steps=history["previous_sft_complete_steps"],
                test_aggregate_only=len(test & tags["full9404"]), independent_test=0,
                test_prohibited_overlap=0, public_field_allowlist=True, ground_truth_files_opened=0,
                test_access_denied=negative_cases, scope="Public cohort audit only. Human viewing history is unavailable.")


if __name__=="__main__":
    sys.addaudithook(no_ground_truth)
    report=audit()
    dest=c.RUN/"validation/split.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    payload=(json.dumps(report,ensure_ascii=False,indent=2)+"\n").encode()
    if dest.exists():
        recorded=read(dest)
        source_fields={"audit_sha256","cohort_sha256"}
        check({k:v for k,v in recorded.items() if k not in source_fields}==
              {k:v for k,v in report.items() if k not in source_fields},"split or exposure audit differs")
        from provenance import verify_code
        verify_code({"timelens-vtg/_lib/cohort.py":recorded["cohort_sha256"],
                     "timelens-vtg/_lib/audit_split.py":recorded["audit_sha256"]})
        print("Historical exposure IDs and counts replayed from frozen history. Original audit preserved.")
    else:
        tmp=dest.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_bytes(payload)
        tmp.replace(dest)
    print("PASS",dest,report["split_counts"],report["test_access_denied"])
