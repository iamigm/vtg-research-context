"""GPU-free reanalysis of the locked Charades-TimeLens holdout.

The validation entry point uses only the Val records and optional training logs.
The final entry point checks frozen choices before reporting paired scores.
"""
from __future__ import annotations

import csv
import json
import math
from collections import Counter
from pathlib import Path

import numpy as np

import ablation_report as policy
import confidence_analysis as cf
from confidence_analysis import (CONDITIONS,DRAWS,MEASURES,NAN,SEED,array,boot_weights,
                                 check,clean,describe,finite,save_csv,save_text,transition)
from ablation_report import load_rows

EPOCHS = range(1,6)
SFT = ("sft_B","sft_U")
ORIGINAL = (*CONDITIONS,*SFT)
PRIMARY = (*ORIGINAL,"S","V","E")
DIAGNOSTICS = ("Pa","E_shuffle","oracle")
LABEL = {**{m:m for m in CONDITIONS}, **policy.LABEL, "sft_B":"GT-SFT(B)", "sft_U":"GT-SFT(U)"}
PAIRS = (("U","B"),("U","P"),("P","B"),("sft_B","B"),("sft_U","U"),("sft_U","sft_B"),
         ("S","U"),("V","S"),("E","V"),("E","E_shuffle"),("S","Pa"),("oracle","S"),
         ("oracle","E"),("S","B"),("V","B"),("E","B"),("E","U"))
COSTS = ("seconds","forwards","input_tokens","output_tokens","teacher_tokens","new_frames")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path,info):
    save_text(path,json.dumps(clean(info),ensure_ascii=False,allow_nan=False,indent=2)+"\n")


def self_test():
    checks = cf.self_test()
    z = np.array([0,.1,1.])
    check(np.allclose((1-z-z)-(z-(1-z)),[2,1.6,-2]),"interaction must not be clipped")
    return {**checks,"interaction":True}


def _checked_rows(run, samples, scope):
    """Reconcile the raw generation file with the fixed cohort and score again."""
    index = {s["sample_key"]:s for s in samples}
    records = load_rows(run/"evaluation"/scope/"responses.jsonl")
    check(index and len(index)==len(samples) and records, "missing rows in "+scope)
    seen = set()
    allowed = {("Base",k) for k in CONDITIONS}
    allowed.update({("epoch_5","B"),("epoch_5","U")})
    if scope=="val":
        allowed.update((f"epoch_{e}","B") for e in EPOCHS)
    for r in records:
        k,t,c = r["sample_key"],r["tag"],r["condition"]
        key = (k,t,c)
        check(k in index and (t,c) in allowed and key not in seen, f"duplicate or foreign row {scope}/{key}")
        seen.add(key)
        s = index[k]
        check(r["video_id"]==s["video_id"] and r["query"]==s["query"] and
              r["gt"]==s["span"][0],f"changed sample or GT {key}")
        check(finite(r["iou"]) and 0<=r["iou"]<=1, f"bad score {key}")
        if r["failure"]:
            check(r["iou"]==0, f"nonzero failure score {key}")
        else:
            p = r["interval"]
            check(p and all(map(finite,p)) and p[1]>p[0] and r.get("eos",True) and
                  math.isclose(cf.raw_iou(r["gt"],p),r["iou"],abs_tol=1e-7), f"wrong score {key}")
        m = int(s.get("D",r["duration"]))
        check((r["n0"],r["nadd"])==(2*m,2*((m+1)//2)), f"bad budget {key}")
        check(len(r["ids"])<=64, f"too many tokens {key}")
        added = 0 if c in ("B","P") else r["nadd"]
        check(r.get("new_frames",added)==added, f"changed real observation budget {key}")
    base = {(r["sample_key"],r["condition"]):r for r in records if r["tag"]=="Base"}
    for r in records:
        if r["tag"]=="Base":
            continue
        b = base.get((r["sample_key"],r["condition"]))
        if b is not None:
            for name in ("input_hash","frame_ids","visual_tokens","input_tokens","hw"):
                if name in b or name in r:
                    check(b.get(name)==r.get(name),f"changed GT-SFT {name} at {r['sample_key']}")
    return records


def _confidence(run,samples,scope,records):
    from confidence_figures import render
    raw = [r for r in records if r["tag"]=="Base"]
    results = cf.compute(raw,{"samples":samples})
    stats = results["by"]
    folder = run/"metrics"/scope/"confidence"
    files = {key:results[key] for key in ("wide","performance","overall")}
    for key in ("quintiles","cells","transitions","models","conditional_effects"):
        files[key] = [dict(measure=m,**{k:v for k,v in r.items() if k!="measure"})
                      for m in MEASURES for r in stats[m][key]]
    files["transitions"].insert(0,results["transitions"])
    files["quintile_contrast"] = [stats[k]["contrast"] for k in MEASURES]
    for key,rows in files.items():
        save_csv(folder/(key+".csv"),rows)
    figures = render(run/"figures"/scope,results,scope)
    for paths in figures.values():
        for path in paths.values():
            check(path.stat().st_size>500,f"missing figure {path}")
    info = clean(dict(passed=True,scope=scope,counts=results["counts"],tables={k:len(v) for k,v in files.items()},
                      valid_confidence={m:stats[m]["n"] for m in MEASURES},
                      primary=stats["confidence"]["models"][2],sensitivity=stats["c_int"]["models"][2],
                      overall=results["overall"],transitions=results["transitions"]))
    return results,figures,info


def _sft_log(run,train):
    rows = load_rows(run/"training/GT-SFT.jsonl")
    expected = {s["sample_key"] for s in train}
    check(len(expected)==len(train)==256 and len(rows)==320,"GT-SFT must exhaust 256 samples × 5")
    for i,r in enumerate(rows):
        check((r["step"],r["epoch"],r["epoch_step"],r["n"])==(i+1,i//64+1,i%64+1,4) and
              len(r["keys"])==4, "bad update index")
        check(all(finite(r[k]) and r[k]>=0 for k in ("loss","grad_norm","seconds","peak_gib")) and
              math.isclose(r["lr"],2e-5,abs_tol=1e-12),"invalid training values")
        if "individual_loss" in r:
            v = r["individual_loss"]
            check(len(v)==4 and all(map(finite,v)) and math.isclose(np.mean(v),r["loss"],abs_tol=1e-7),
                  "wrong accumulation")
    result = []
    for e in EPOCHS:
        part = [r for r in rows if r["epoch"]==e]
        check({k for r in part for k in r["keys"]}==expected,f"GT-SFT epoch {e} changed cohort")
        result.append(dict(epoch=e,updates=len(part),step=part[-1]["step"],exposures=sum(r["n"] for r in part),
                           mean_loss=cf.try_avg([r["loss"] for r in part]),
                           mean_grad_norm=cf.try_avg([r["grad_norm"] for r in part]),
                           peak_gib=max(r["peak_gib"] for r in part),seconds=sum(r["seconds"] for r in part),
                           checkpointed=sum(r["checkpointing"] for r in part)))
    save_csv(run/"metrics/val/gt_sft_training.csv",result)
    return result


def _curves(run,split,records):
    from confidence_figures import learning_curve
    train_log = _sft_log(run,split["train"])
    n = len(split["val"])
    dev = load_rows(run/"evaluation/dev.jsonl")
    lines = policy.development(dev,split)
    check(len(dev)==n*15 and all(r["n"]==n for r in lines if r["module"]=="S"),"incomplete S/V/E Val curves")
    for e in EPOCHS:
        for cond in (("B","U") if e==5 else ("B",)):
            subset = [r for r in records if r["tag"]==f"epoch_{e}" and r["condition"]==cond]
            check(len(subset)==n,f"incomplete GT-SFT Val at epoch {e}/{cond}")
            lines.append(dict(module="sft_"+cond,epoch=e,n=n,missing=0,
                              miou=cf.try_avg([r["iou"] for r in subset]),
                              recalled05=sum(r["iou"]>=.5 for r in subset),recalled07=sum(r["iou"]>=.7 for r in subset),
                              failed=sum(bool(r["failure"]) for r in subset)))
    for r in lines:
        count = r["n"]
        check(not count or finite(r["miou"]),"bad Val curve")
        r.update(r05=r["recalled05"]/count if count else NAN,r07=r["recalled07"]/count if count else NAN)
    save_csv(run/"metrics/val/curves.csv",lines)
    fig = learning_curve(run/"figures/val",lines,train_log,n)
    return dict(curves=lines,sft=train_log,plot=fig)


def validation(run:Path,split:dict,require_curves:bool=False):
    """Preliminary analysis: no access to the Test split, labels, decisions or responses."""
    run = Path(run)
    samples = split["val"]
    records = _checked_rows(run,samples,"val")
    _,_,info = _confidence(run,samples,"val",records)
    info.update(complete=True,checked=self_test(),curves_checked=False)
    if require_curves:
        curves = _curves(run,split,records)
        info.update(curves_checked=True,curves=curves["curves"],sft=curves["sft"])
        study = run/"metadata/development.json"
        if study.is_file():
            info["policy_training"] = _study_check(read(study))
    write(run/"validation/val_analysis.json",info)
    return clean(info)


def _paired(data,w,scope):
    out = []
    for a,b in (*PAIRS,("interaction",None)):
        if scope=="val" and b in ("E_shuffle","Pa"):
            continue
        if b:
            key,label = f"{a}_{b}",f"{LABEL[a]} − {LABEL[b]}"
            v = array(data,a)-array(data,b)
        else:
            key,label = a,"추가 관찰 × GT-SFT"
            v = (array(data,"sft_U")-array(data,"sft_B"))-(array(data,"U")-array(data,"B"))
        counts = dict(gain=int((v>1e-10).sum()),loss=int((v< -1e-10).sum()),tie=int((np.abs(v)<=1e-10).sum()))
        row = describe(dict(name=key,label=label,**counts),"delta",v,w)
        check(row["delta_n"]==sum(counts.values()),f"incorrect difference denominator {key}")
        if b:
            row.update(transition(array(data,b),array(data,a),w))
        for r,x in zip(data,v):
            r[key] = float(x)
        out.append(row)
    return out


def _metrics(data,w,scope):
    performance = []
    for m in (*PRIMARY,*DIAGNOSTICS):
        if scope=="val" and m in ("Pa","E_shuffle"):
            continue
        score = array(data,m)
        ok = np.isfinite(score)
        entry = dict(method=m,label=LABEL[m],technical_missing=int((~ok).sum()))
        describe(entry,"miou",score,w)
        for j in (5,7):
            describe(entry,f"r0{j}",np.where(ok,score>=j/10,NAN),w)
        if m!="oracle":
            flags = [r[m+"_failure"] if finite(r[m]) else None for r in data]
            entry.update(failed=sum(bool(f) for f in flags),parse_failed=flags.count("parse"),
                         truncated=flags.count("truncated"),nonpositive=flags.count("nonpositive"))
            for key,values in (("parse_rate",[f=="parse" for f in flags]),("failure_rate",[bool(f) for f in flags])):
                describe(entry,key,np.where(ok,values,NAN),w)
        entry.update(transition(array(data,"B"),score,w))
        performance.append(entry)
    return performance


def _wide(scope,run,cohort,records,conf):
    decisions = load_rows(run/"evaluation"/scope/"decisions.jsonl")
    choices,saved,missing = policy.assemble(decisions,cohort)
    choices = {r["sample_key"]:r for r in choices}
    direct = {(r["sample_key"],r["condition"] if r["tag"]=="Base" else "sft_"+r["condition"]):r
              for r in records if r["tag"] in ("Base","epoch_5")}
    frozen = run/"validation"/("frozen_decisions.json" if scope=="test" else "val_decisions.json")
    if scope=="test" or frozen.exists():
        lock = read(frozen)
        for k,r in saved.items():
            check(lock["actions"][k]==r["action"] and lock["pairs"][k]==r["candidate_sha256"]["S"],
                  "candidate changed after freeze "+k)
            for gate in policy.GATES:
                check(lock["decisions"][k].get(gate)==r["decision"].get(gate),"choice changed after freeze "+k)
    data = []
    for s,base in zip(cohort,conf["wide"]):
        k = s["sample_key"]
        check(k==base["sample_key"],"inconsistent query order")
        row = dict(choices.get(k,{}),**base)
        row["exposure"] = s.get("exposure")
        row["independent"] = bool(s.get("independent"))
        if k not in choices:
            row.update(action=None,oracle=NAN,reason="technical_missing",m0=NAN,ma=NAN,mp=NAN,v=NAN)
            for m in ("S","Pa",*policy.GATES):
                row[m],row[m+"_failure"],row[m+"_decision"] = NAN,"technical_missing",None
        for m in ORIGINAL:
            r = direct.get((k,m))
            if m in ("B","U") and k in choices and r:
                check(r["iou"]==row[m] and r["failure"]==row[m+"_failure"],f"decision/source mismatch {k}/{m}")
            row[m] = r["iou"] if r else NAN
            row[m+"_failure"] = r["failure"] if r else "technical_missing"
            if m in SFT:
                p = r.get("interval") if r else None
                row[m+"_start"],row[m+"_end"] = p if p else (NAN,NAN)
        if k in choices:
            a = row["action"]
            check(row["S"]==row[a] and row["S_failure"]==row[a+"_failure"],"selected action mismatch "+k)
            if a=="U":
                check(row["Pa"]==row["P"] and row["Pa_failure"]==row["P_failure"],"P not reused "+k)
            elif scope=="val":
                check(not finite(row["Pa"]),"unplanned Val Pa generation")
            for gate in ("S",*policy.GATES):
                choice = a if gate=="S" else row[gate+"_decision"]
                for edge in ("start","end"):
                    row[gate+"_"+edge] = row.get(f"{choice}_{edge}",NAN)
            row["candidate_sha256"] = saved[k]["candidate_sha256"]["S"]
        data.append(row)
    return data,saved,missing


def _sample_cost(r):
    return dict(seconds=r["seconds"],peak_gib=r["peak_gib"],input_tokens=r["input_tokens"],
                output_tokens=len(r["ids"]),teacher_tokens=0,forwards=len(r["ids"]),
                new_frames=r.get("new_frames",0 if r["condition"] in ("B","P") else r["nadd"]))


def _cost_entry(label,items):
    items = list(items)
    n = len(items)
    row = dict(label=label,n=n,peak_gib=max((q["peak_gib"] for q in items if finite(q.get("peak_gib"))),default=NAN))
    for key in COSTS:
        values = [r[key] for r in items]
        check(all(finite(v) and v>=-1e-8 for v in values),"invalid cost "+label)
        row[key] = math.fsum(values) if n else NAN
        row["mean_"+key] = row[key]/n if n else NAN
    return row


def _increment(saved,high,low,extra=False):
    out = []
    for row in saved.values():
        if extra and row["action"]=="U":
            continue
        a,b = row["cost"].get(high),row["cost"].get(low)
        if not a or not b:
            continue
        out.append({**{c:a.get(c,0)-b.get(c,0) for c in COSTS},"new_frames":0})
    return out


def _costs(records,saved,scope):
    costs = []
    for m in ORIGINAL:
        tag = "Base" if m in CONDITIONS else "epoch_5"
        subset = [_sample_cost(r) for r in records if r["tag"]==tag and r["condition"]==m.removeprefix("sft_")]
        costs.append(_cost_entry(LABEL[m],subset))
    for m,label in (("U","B → U"),("S","S"),("V","S+V"),("E","S+E")):
        subset = [dict(r["cost"][m],new_frames=r["nadd"]) for r in saved.values() if r["cost"].get(m)]
        costs.append(_cost_entry(label,subset))
    for a,b in (("V","S"),("E","V")):
        costs.append(_cost_entry(LABEL[a]+" − "+LABEL[b],_increment(saved,a,b)))
    if scope=="test":
        costs.append(_cost_entry("지역 Pₐ 추가 생성",_increment(saved,"Pa","B",True)))
    return costs


def _summary(run,split,scope):
    from confidence_figures import paired_plot
    cohort = split[scope]
    records = _checked_rows(run,cohort,scope)
    conf,figures,info = _confidence(run,cohort,scope,records)
    data,saved,missing = _wide(scope,run,cohort,records,conf)
    n = len(data)
    w = boot_weights(n)
    perf = _metrics(data,w,scope)
    pairs = _paired(data,w,scope)
    tables = dict(performance=perf,paired=pairs,wide=data,cost=_costs(records,saved,scope),
                  decisions=[g for g in policy.decisions_metrics(data) if scope=="test" or g["method"]!="E_shuffle"])
    action_rows = []
    for a in policy.ACTIONS:
        mask = np.array([r["action"]==a for r in data])
        ac = dict(action=a,count=int(mask.sum()),n=len(saved))
        describe(ac,"rate",np.where([r["action"] is not None for r in data],mask,NAN),w)
        for key in ("S_U","S_B","E_V"):
            describe(ac,key,np.where(mask,array(data,key),NAN),w)
        action_rows.append(ac)
    check(sum(a["count"] for a in action_rows)==len(saved),"action totals")
    tables["actions"] = action_rows
    if scope=="test" and any(r["independent"] for r in data):
        subset = [dict(r) for r in data if r["independent"]]
        sw = boot_weights(len(subset))
        tables["independent_performance"] = _metrics(subset,sw,scope)
        tables["independent_paired"] = _paired(subset,sw,scope)
    figures["paired_effects"] = paired_plot(run/"figures"/scope,scope,pairs,n)
    for key,rows in tables.items():
        save_csv(run/"metrics"/scope/(key+".csv"),rows)
    with (run/"metrics"/scope/"wide.csv").open(encoding="utf-8") as f:
        back = list(csv.DictReader(f))
    check(len(back)==n and all(a["sample_key"]==b["sample_key"] for a,b in zip(data,back)),"export mismatch")
    for a,b in zip(data,back):
        for key in (*PRIMARY,"interaction","E_V","S_U"):
            check((not b[key] and not finite(a[key])) or (b[key] and float(b[key])==a[key]),"changed score on export")
    info.update(generations=len(records),missing_decisions=missing,matched_candidates=len(saved),
                reasons=dict(Counter(str(r.get("reason") or "unspecified") for r in data)),
                unavailable={r["method"]:r["technical_missing"] for r in perf},
                primary_policy=next(p for p in pairs if p["name"]=="E_V"),paired=pairs,
                decisions=tables["decisions"],table_rows={k:len(v) for k,v in tables.items()})
    return dict(conf=conf,figures=figures,info=info,tables=tables,scope=scope,n=n,
                all_cost=_cost_entry(scope.title(),map(_sample_cost,records)))


def _study_check(study):
    s,v = study["selector_summary"],study["verifier_summary"]
    check(s["updates"]==5*math.ceil(s["complete_train"]/4),"unexpected selector updates")
    check(v["eligible"]==v["improved"]+v["tied"]+v["harmed"] and
          v["updates"]==5*math.ceil(v["eligible"]/4),"verifier updates or counts")
    curves = []
    for model,stats in [("S",s.get("full",{})),*((f"S fold {i}",f) for i,f in enumerate(s.get("folds",[]),1))]:
        for rec in stats.get("epochs",[]):
            curves.append(dict(rec,model=model))
    for model,rows in v.get("epochs",{}).items():
        curves.extend(dict(r,model=model) for r in rows)
    for r in curves:
        check(finite(r["loss"]) and r["updates"]==math.ceil(r["n"]/4),"invalid policy training epoch")
    for model in {r["model"] for r in curves}:
        check([r["epoch"] for r in curves if r["model"]==model]==list(EPOCHS),"incomplete policy training")
    return curves


def generate(run:Path,out:Path,split:dict):
    from holdout_text import documents
    run,out = Path(run),Path(out)
    checked = self_test()
    hashes = policy.split_check(split)
    check(hashes==sum(len(split[k]) for k in ("val","train","test")),"missing source hash")
    check(not split.get("stats",{}).get("test_prohibited_overlap",0),"prohibited Test overlap")
    study = read(run/"metadata/study.json")
    pol = _study_check(study)
    save_csv(run/"metrics/val/policy_training.csv",pol)
    val = _summary(run,split,"val")
    curves = _curves(run,split,_checked_rows(run,split["val"],"val"))
    val["figures"]["learning_curve"] = curves["plot"]
    for r in curves["curves"]:
        if r["epoch"]!=5:
            continue
        row = next(x for x in val["tables"]["performance"] if x["method"]==r["module"])
        check(row["miou_n"]==r["n"] and (r["n"]==0 or math.isclose(row["miou"],r["miou"],abs_tol=1e-8)),
              f"Val final curve changed {r['module']}")
    test = _summary(run,split,"test")
    train_rows = load_rows(run/"evaluation/train/responses.jsonl")
    train_keys = {s["sample_key"] for s in split["train"]}
    check(all(r["sample_key"] in train_keys and r["condition"] in ("B",*policy.ACTIONS) for r in train_rows)
          and len({(r["sample_key"],r["condition"]) for r in train_rows})==len(train_rows),"wrong Train generation")
    greedy = [_cost_entry("Train",map(_sample_cost,train_rows)),val["all_cost"],test["all_cost"]]
    total = sum(r["n"] for r in greedy)
    target = 6*len(train_keys)+13*val["n"]+9*test["n"]
    check(val["all_cost"]["n"]==13*val["n"] and test["all_cost"]["n"]==9*test["n"],"incomplete final evaluation")
    check(not val["info"]["missing_decisions"] and not test["info"]["missing_decisions"],"missing decision rows")
    check(total==target or study.get("incomplete_train"),"undocumented training omission")
    save_csv(run/"metrics/greedy_totals.csv",greedy)
    ctx = dict(val=val,test=test,curves=curves,policy=pol,greedy=greedy,target=target,total=total,
               split=split,study=study,run=run,out=out)
    body,appendix = documents(ctx)
    for scope in (val,test):
        for paths in scope["figures"].values():
            for p in paths.values():
                check(p.is_file() and p.stat().st_size>500,"empty plot")
    save_text(out/"REPORT.md",body)
    save_text(out/"APPENDIX.md",appendix)
    res = clean(dict(passed=True,complete=True,run_id=study["run_id"],checked=checked,
                     source_hashes=hashes,queries=test["n"],val=val["info"],test=test["info"],
                     greedy=total,expected_greedy=target,technical_missing=target-total,
                     extra_greedy=test["tables"]["cost"][-1]["n"],
                     bootstrap=dict(seed=SEED,draws=DRAWS,unit="video_id",fixed_ranks=True)))
    write(run/"validation/analysis.json",res)
    return res
