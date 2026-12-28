"""Analyze frozen ablation decisions without loading models, future actions or GT-based alternatives."""
from __future__ import annotations

import json
import math

import numpy as np

from confidence_analysis import NAN,check,finite,number

METHODS = ("B","U","S","V","E")
LABEL = {"B":"B","U":"U","S":"S","V":"S+V","E":"S+E","E_shuffle":"S+E (v 셔플)",
         "Pa":"Pₐ","oracle":"두 답 사후 최선"}
ACTIONS = ("U","L1","L2","L3","L4")
GATES = ("V","E","E_shuffle")


def load_rows(path):
    with path.open(encoding="utf-8") as fp:
        return [json.loads(s) for s in fp if s.strip()]


def verify(record):
    k = record["sample_key"]
    action = record["action"]
    check(action in ACTIONS,f"invalid action {k}")
    ids = [record["candidate_sha256"][name] for name in ("S","V","E")]
    check(all(ids) and len(set(ids))==1,f"changed selected frame, input or candidate tokens {k}")
    check(action==record["decision"].get("action",action),f"selection changed for {k}")
    if finite(record.get("v")) and finite(record.get("mp")):
        check(math.isclose(record["v"],record["ma"]-record["mp"],abs_tol=1e-8),f"v mismatch {k}")
    score,failure = record["scores"],record["failures"]
    for key in (*METHODS,"Pa","E_shuffle"):
        v = score.get(key)
        if v is not None:
            check(finite(v) and 0<=v<=1,f"invalid score {k}/{key}")
            check(key in failure and (not failure[key] or v==0.),f"failed output must score zero {k}/{key}")
    if action=="U" and all(finite(score.get(m)) for m in ("U","S")):
        check(score["U"]==score["S"] and failure["U"]==failure["S"],f"U and selected U differ for {k}")
    for g in GATES:
        if not finite(score.get(g)):
            continue
        choice = record["decision"][g]
        check(choice in ("B",action),f"choice outside fixed pair {k}/{g}")
        ref_key = "B" if choice=="B" else "S"
        check(score.get(ref_key)==score[g] and failure[ref_key]==failure[g],f"wrong final candidate {k}/{g}")
        if failure.get("B") and not failure.get("S") and finite(score.get("S")):
            check(choice==action, f"failed B chosen despite valid action {k}/{g}")
        if failure.get("S") and not failure.get("B") and finite(score.get("B")):
            check(choice=="B",f"failed action chosen despite valid B {k}/{g}")


def assemble(decisions,cohort):
    meta = {x["sample_key"]:x for x in cohort}
    check(len(meta)==len(cohort)==len({x["video_id"] for x in cohort}),"expected one query per video")
    saved = {r["sample_key"]:r for r in decisions}
    check(len(saved)==len(decisions) and saved.keys()<=meta.keys(),"duplicate or out-of-split decision")
    data = []
    for key,s in meta.items():
        r = saved.get(key)
        if r is None:
            continue
        verify(r)
        check(s["video_id"]==r["video_id"] and s["query"]==r["query"] and
              r["gt"]==s["span"][0],"evaluation split changed for "+key)
        gt = r["gt"]
        a = dict(sample_key=key,video_id=r["video_id"],query=r["query"],gt_start=gt[0],gt_end=gt[1],
                 D=r["duration"],gt_length=gt[1]-gt[0],n0=r["n0"],nadd=r["nadd"],action=r["action"],
                 start_digits=number(r.get("start_digits")),end_digits=number(r.get("end_digits")),
                 m0=number(r.get("m0")),ma=number(r.get("ma")),mp=number(r.get("mp")),v=number(r.get("v")),
                 reason=r.get("decision",{}).get("reason"))
        for method in (*METHODS,"E_shuffle","Pa"):
            a[method] = number(r["scores"].get(method))
            a[method+"_failure"] = r["failures"].get(method)
        for m in GATES:
            a[m+"_decision"] = r["decision"].get(m)
        a["oracle"] = max(a["B"],a["S"]) if finite(a["B"]) and finite(a["S"]) else NAN
        data.append(a)
    check(data,"no pilot decisions available")
    return data,saved,[k for k in meta if k not in saved]


def decisions_metrics(data):
    summary = []
    for key in GATES:
        keep = [r for r in data if all(finite(r[c]) for c in ("B","S",key))]
        good = [r for r in keep if r["B"]>=.5]
        threatening = [r for r in good if r["S"]<.5]
        opportunity = [r for r in keep if r["B"]<.5<=r["S"]]
        summary.append(dict(method=key,label=LABEL[key],n=len(keep),
             accepted=sum(r[key+"_decision"]==r["action"] for r in keep),
             initial_hits=len(good),preserved=sum(r[key]>=.5 for r in good),
             kept_initial=sum(r[key+"_decision"]=="B" for r in good),
             threatened=len(threatening),protected=sum(r[key]>=.5 for r in threatening),
             opportunities=len(opportunity),missed=sum(r[key]<.5 for r in opportunity)))
    return summary


def development(dev,split):
    val = {r["sample_key"] for r in split["val"]}
    index = set()
    choices = {}
    for r in dev:
        key = (r["module"],r["epoch"],r["sample_key"])
        check(key not in index and key[2] in val and key[0] in ("S","V","E") and key[1] in range(1,6),
              f"unexpected Dev row {key}")
        index.add(key)
        check((r["iou"] is None and r.get("failure") in (None,"unavailable")) or
              (finite(r["iou"]) and 0<=r["iou"]<=1 and (not r["failure"] or r["iou"]==0.)),f"bad Val score {key}")
        if r["module"]!="S":
            check(choices.setdefault(r["sample_key"],r["action"])==r["action"],"V/E Dev actions differ")
    table_rows = []
    for module in ("S","V","E"):
        for epoch in range(1,6):
            subset = [r for r in dev if r["module"]==module and r["epoch"]==epoch and finite(r["iou"])]
            n = len(subset)
            table_rows.append(dict(module=module,epoch=epoch,n=n,missing=len(val)-n,
                 miou=float(np.mean([r["iou"] for r in subset])) if n else NAN,
                 recalled05=sum(r["iou"]>=.5 for r in subset),recalled07=sum(r["iou"]>=.7 for r in subset),
                 failed=sum(bool(r["failure"]) for r in subset),
                 **{k:sum(r["action"]==k for r in subset) for k in ACTIONS}))
    return table_rows


def split_check(split):
    seen_ids,seen_hashes,seen_keys = set(),set(),set()
    for role in ("train","val","test"):
        for s in split[role]:
            key,video = s["sample_key"],s["video_id"]
            check(video not in seen_ids and key not in seen_keys,f"duplicate split ID {role}/{video}")
            seen_ids.add(video)
            seen_keys.add(key)
            if s.get("source_sha256"):
                check(s["source_sha256"] not in seen_hashes,f"duplicate split media {role}/{video}")
                seen_hashes.add(s["source_sha256"])
    return len(seen_hashes)


