"""Matched-video confidence analysis, independent of decoding, model weights and CUDA."""
from __future__ import annotations

import csv
import json
import math
import os
from pathlib import Path

import numpy as np

CONDITIONS = ("B","U","P","L1","L2","L3","L4")
LAYERS = ("0","(0, 0.3)","[0.3, 0.5)","[0.5, 0.7)","[0.7, 1]")
EFFECTS = ("du","u_p","p_b","local_mean_b","local_best_b","local_best_u")
DRAWS, SEED = 2000, 42
NAN = float("nan")


def check(value, why):
    if not value:
        raise ValueError(why)


def number(value):
    return float(value) if value is not None and math.isfinite(float(value)) else NAN


def stratum(v):
    if not math.isfinite(v):
        return None
    check(0 <= v <= 1,"outside tIoU range")
    return 0 if v==0 else 1 if v<.3 else 2 if v<.5 else 3 if v<.7 else 4


def ranks(values):
    """Average ranks without tie-splitting. Missing observations never enter n."""
    good = sorted((value,j) for j,value in enumerate(values) if math.isfinite(value))
    out = [(NAN,None)]*len(values)
    n = len(good)
    lo = 0
    while lo<n:
        hi = lo+1
        while hi<n and good[hi][0]==good[lo][0]:
            hi += 1
        p = (lo+hi)/(2*n)
        quintile = 1+(5*(lo+hi))//(2*n)
        for _,i in good[lo:hi]:
            out[i] = (p,quintile)
        lo = hi
    return out


def effects(i0,iu,ip,local):
    check(len(local)==4, "need four local conditions")
    ok = all(map(math.isfinite,local))
    best = max(local) if ok else NAN
    avg = math.fsum(local)/4 if ok else NAN
    return dict(du=iu-i0, u_p=iu-ip, p_b=ip-i0, local_mean_b=avg-i0,
                local_best_b=best-i0, local_best_u=best-iu)


def boot_weights(n, draws=DRAWS):
    """One row per replicate. There is exactly one query per unique video."""
    check(n>0,"empty pilot")
    sampled = np.random.default_rng(SEED).integers(n,size=(draws,n))
    w = np.zeros((draws,n),np.float64)
    np.add.at(w,(np.arange(draws)[:,None],sampled),1.)
    return w


def bounds(v):
    keep = v[np.isfinite(v)]
    lo,hi = np.percentile(keep,[2.5,97.5]) if len(keep) else (NAN,NAN)
    return float(lo),float(hi),int(len(v)-len(keep))


def mean_ci(values,w):
    v = np.asarray(values,dtype=float)
    ok = np.isfinite(v)
    den = np.einsum("ij,j->i",w,ok.astype(float))
    num = np.einsum("ij,j->i",w,np.where(ok,v,0.))
    draws = np.divide(num,den,out=np.full_like(num,NAN),where=den>0)
    return int(ok.sum()),float(np.mean(v[ok])) if ok.any() else NAN,*bounds(draws)


def transition(before,after,w):
    a,b = map(lambda z:np.asarray(z,dtype=float),(before,after))
    ok = np.isfinite(a)&np.isfinite(b)
    misses,hits = ok & (a<.5),ok & (a>=.5)
    restored,damaged = misses & (b>=.5),hits & (b<.5)
    y = restored.astype(float)-damaged.astype(float)
    check(int(y.sum())==int((ok&(b>=.5)).sum())-int(hits.sum()), "R@0.5 identity failed")
    out = dict(n=int(ok.sum()),misses=int(misses.sum()),hits=int(hits.sum()),
               corrected=int(restored.sum()),harmed=int(damaged.sum()),net=int(y.sum()))
    for name,mask,val in (("correction",misses,restored),("harm",hits,damaged),("r05_delta",ok,y)):
        n,est,lo,hi,invalid = mean_ci(np.where(mask,val,NAN),w)
        out.update({name:est,name+"_lo":lo,name+"_hi":hi,name+"_invalid":invalid})
    return out


def design(i0,d,model,extras=()):
    cols = {}
    if model in ("M1","M2","M2+"):
        cols["I0"] = i0
        for k in (.3,.5,.7):
            cols["hinge_"+str(k)] = np.maximum(i0-k,0.)
        cols.update(is_zero=(i0==0).astype(float),is_one=(i0==1).astype(float))
    if model in ("M2","M2+"):
        cols["log_D"] = np.log(d)
    if model=="M2+":
        cols.update(zip(("start_digits","end_digits","log_gt_ratio"),extras))
    return cols


def fit(x,y,z):
    """Partial out nuisance columns, including any that are collinear with one another."""
    if len(x)<2 or np.ptp(x)==0:
        return np.full(3,NAN)
    z = np.column_stack((np.ones(len(x)),z[:,np.ptp(z,axis=0)>0]))
    # Check identifiability of x itself, not just full column rank.
    xy = np.column_stack((x,y))
    proj = np.linalg.lstsq(z,xy,rcond=None)[0]
    rx,ry = (xy-z@proj).T
    if np.linalg.norm(rx) <= 1e-10*max(1.,np.linalg.norm(x)):
        return np.full(3,NAN)
    beta = float((rx@ry)/(rx@rx))
    common = z@(proj[:,1]-beta*proj[:,0])
    # Hold each observed vector of controls fixed while assigning p=.25 and p=.75.
    p25,p75 = float(np.mean(common-.5*beta)),float(np.mean(common+.5*beta))
    return np.array([beta,p25,p75])


def self_test():
    """Pure CPU invariants for the preflight, including sparse and degenerate cases."""
    check([stratum(x) for x in (0.,1e-12,.29999,.3,.49999,.5,.69999,.7,1.)]==[0,1,1,2,2,3,3,4,4],
          "incorrect 0/.3/.5/.7/1 edges")
    check([q for _,q in ranks([1,2,3,4,5,NAN])]==[1,2,3,4,5,None],"quintile ordering")
    check(ranks([2,2,3,4,5])[0]==ranks([2,2,3,4,5])[1]==(.2,2),"tie at quintile edge")
    check(ranks([7,7])==[(.5,3),(.5,3)],"constant confidence")
    e = effects(.8,.9,.95,[.1,.3,.5,.7])
    np.testing.assert_allclose(list(e.values()),[.1,-.05,.15,-.4,-.1,-.2],atol=1e-12)
    check(math.isnan(effects(0,.5,0,[NAN,.2,.4,.1])["local_best_b"]),"partial oracle")
    w = boot_weights(5,48)
    check(np.all(w.sum(1)==5) and np.array_equal(w,boot_weights(5,48)),"bootstrap pairing")
    t = transition([0,.2,.5,.9,.1],[.5,.6,.49,.9,NAN],w)
    check((t["n"],t["corrected"],t["harmed"],t["correction"],t["harm"],t["r05_delta"])==
          (4,2,1,1.,.5,.25),"correction or harm")
    no_hits = transition([0.]*5,[.7]*5,w)
    check(math.isnan(no_hits["harm"]) and no_hits["harm_invalid"]==48,"empty risk set")
    x = np.arange(-.95,1,.1)
    z = np.column_stack([np.sin(np.arange(len(x))),np.zeros(len(x))])
    y = .3-.2*x+.4*z[:,0]
    b,a,c = fit(x,y,z)
    np.testing.assert_allclose([b,c-a,a],[-.2,-.2,.4+.4*z[:,0].mean()],atol=1e-12)
    check(np.isnan(fit(x,y,x[:,None])).all(),"non-identifiable x")
    check(np.isnan(fit(0*x,y,z)).all(),"constant x")
    check(np.isfinite(fit(x,y,np.empty((len(x),0)))).all(),"intercept-only controls")
    return dict(passed=True,boundaries=True,quintile_ties=True,correction_harm=True,
                signed_oracle=True,paired_bootstrap=True,ols_identification=True)


IOU = dict(zip(CONDITIONS,("I0","IU","IP","I1","I2","I3","I4")))
TITLES = {"du":"U − B","u_p":"U − P","p_b":"P − B",
          "local_mean_b":"지역 평균 − B","local_best_b":"지역 최선 − B","local_best_u":"지역 최선 − U",
          "local_range":"지역 최대 − 최소","local_mean_u":"지역 평균 − U",
          **{f"l{i}_b":f"L{i} − B" for i in range(1,5)}}
MEASURES = ("confidence","c_int")


def finite(x):
    return x is not None and math.isfinite(float(x))


def try_avg(v):
    a = np.asarray(v,dtype=float)
    a = a[np.isfinite(a)]
    return float(a.mean()) if len(a) else NAN


def raw_iou(gt,pred):
    a,b = gt
    c,d = pred
    return max(0.,min(b,d)-max(a,c))/(max(b,d)-min(a,c))


def build_wide(records,metadata):
    """Start from the fixed cohort. Keep unavailable generations distinct from failed answers."""
    samples = metadata.get("samples") or []
    if isinstance(samples,dict):
        samples = samples.get("test",list(samples.values()))
    grouped = {}
    source = {s["sample_key"]:s for s in samples}
    check(len(source)==len(samples),"duplicate sample in metadata")
    for v in records:
        key,condition = v["sample_key"],v["condition"]
        check(condition in CONDITIONS and (not samples or key in source), f"unplanned row {key}/{condition}")
        src = source.setdefault(key,v)
        check(src["video_id"]==v["video_id"] and src["query"]==v["query"], f"input changed for {key}")
        group = grouped.setdefault(key,{})
        check(condition not in group, f"repeated row {key}/{condition}")
        group[condition] = v
    check(source and len({r["video_id"] for r in source.values()})==len(source),
          "expected one query per video")
    result = []
    for key,src in source.items():
        group = grouped.get(key,{})
        first = next(iter(group.values()),src)
        gt = src.get("gt") or (src.get("span") or [first.get("gt")])[0]
        check(gt and len(gt)==2 and all(map(finite,gt)),f"missing GT for {key}")
        d = float(src.get("D") or first.get("D") or first["duration"])
        check(d>0 and math.isfinite(d),f"bad duration {key}")
        b = group.get("B",{})
        n0,nadd = int(first.get("n0",2*int(d))),int(first.get("nadd",2*math.floor(int(d)*.5+.5)))
        check(n0>0 and nadd>0,f"zero budget {key}")
        row = dict(sample_key=key,video_id=src["video_id"],query=src["query"],gt_start=gt[0],gt_end=gt[1],
                   gt_length=gt[1]-gt[0],gt_over=gt[1]>d,D=d,n0=n0,nadd=nadd,initial_fps=n0/d,
                   ratio=nadd/n0,final_fps=(n0+nadd)/d,start_digits=number(b.get("start_digits")),
                   end_digits=number(b.get("end_digits")),valid_b=bool(b and not b["failure"]))
        row["gt_bin"] = int(np.searchsorted([1,2,4,8,16],row["gt_length"])) if row["gt_length"]>0 else None
        row["initial_stratum"] = None
        for cond,name in IOU.items():
            item = group.get(cond)
            if item is None:
                row.update({name:NAN,f"{cond}_state":"technical_missing",f"{cond}_start":NAN,f"{cond}_end":NAN})
                continue
            check(item["gt"]==gt and item["n0"]==n0 and item["nadd"]==nadd,f"GT or budget mismatch {key}/{cond}")
            score = number(item["iou"])
            pair = item.get("interval")
            if item["failure"]:
                check(score==0, f"failure must score zero {key}/{cond}")
            else:
                check(pair and len(pair)==2 and all(map(finite,pair)) and pair[0]<pair[1] and
                      item.get("eos",True),f"invalid successful interval {key}/{cond}")
                check(math.isclose(raw_iou(gt,pair),score,abs_tol=1e-7),f"tIoU mismatch {key}/{cond}")
            check(0<=score<=1,f"unbounded tIoU {key}/{cond}")
            row.update({name:score,f"{cond}_state":item["failure"] or "ok",
                        f"{cond}_start":number(pair[0]) if pair else NAN,f"{cond}_end":number(pair[1]) if pair else NAN})
        if row["valid_b"]:
            row["initial_stratum"]=stratum(row["I0"])
        for measure in MEASURES:
            row[measure] = number(b.get(measure)) if row["valid_b"] else NAN
        local = [row["I"+str(i)] for i in range(1,5)]
        row.update(effects(row["I0"],row["IU"],row["IP"],local))
        complete = all(map(finite,local))
        row["local_range"] = max(local)-min(local) if complete else NAN
        row["local_mean_u"] = math.fsum(local)/4-row["IU"] if complete else NAN
        row["local_best"] = max(local) if complete else NAN
        row["local_winners"] = ",".join(f"L{i}" for i,s in enumerate(local,1) if s==max(local)) if complete else None
        for j,v in enumerate(local,1):
            row[f"l{j}_b"] = v-row["I0"]
        check(all(not finite(row[name]) or -1<=row[name]<=1 for name in TITLES),"effect outside [-1,1]")
        result.append(row)
    for row in result:
        for cond in CONDITIONS:
            item = grouped.get(row["sample_key"],{}).get(cond,{})
            for key in ("seconds","peak_gib","input_tokens","visual_tokens"):
                row[cond+"_"+key] = item.get(key)
            row[cond+"_generated_tokens"] = len(item["ids"]) if "ids" in item else None
    for key in MEASURES:
        for row,(p,q) in zip(result,ranks([r[key] for r in result])):
            row[key+"_p"],row[key+"_q"] = p,q
    return result


def array(rows,key):
    return np.asarray([r[key] for r in rows],dtype=float)


def describe(output,key,v,w):
    n,est,lo,hi,invalid = mean_ci(v,w)
    output.update({key+"_n":n,key:est,key+"_lo":lo,key+"_hi":hi,key+"_invalid":invalid})
    return output


def summarize(rows,weights):
    performance = []
    for cond,col in IOU.items():
        values = array(rows,col)
        state = [r[cond+"_state"] for r in rows]
        missing = state.count("technical_missing")
        failed = len(rows)-missing-state.count("ok")
        out = dict(condition=cond,total=len(rows),n=len(rows)-missing,technical_missing=missing,
                   failed=failed,valid=state.count("ok"))
        describe(out,"miou",values,weights)
        describe(out,"r05",np.where(np.isfinite(values),values>=.5,NAN),weights)
        describe(out,"failure_rate",np.asarray([float(x!="ok") if x!="technical_missing" else NAN for x in state]),weights)
        performance.append(out)
    return performance


def all_effects(rows,weights):
    result = []
    for k in TITLES:
        values = array(rows,k)
        ok = np.isfinite(values)
        out = dict(effect=k,positive=int((values>1e-10).sum()),negative=int((values< -1e-10).sum()),
                   tie=int((ok&(np.abs(values)<=1e-10)).sum()))
        describe(out,"value",values,weights)
        result.append(out)
    return result


def grouping(rows,measure,w):
    """Compute Q and stratum summaries on fixed B ranks, with paired B/U means."""
    q = array(rows,measure+"_q")
    ranks0 = array(rows,measure)
    i0,iu = array(rows,"I0"),array(rows,"IU")
    layer = array(rows,"initial_stratum")
    valid = np.isfinite(q)
    matched = valid & np.isfinite(iu)
    groups,cells,transitions = [],[],[]
    def changes(label,mask):
        entry = dict(measure=measure,group=label)
        entry.update(transition(np.where(mask,i0,NAN),iu,w))
        transitions.append(entry)
    changes("all",valid)
    changes("I0=0",valid&(i0==0))
    changes("Q5_misses",(q==5)&(i0<.5))
    for v in range(1,6):
        mask = q==v
        pair = mask & matched
        n = int(mask.sum())
        out = dict(measure=measure,q=v,n=n,n_paired=int(pair.sum()),
                   low=float(ranks0[mask].min()) if n else NAN,high=float(ranks0[mask].max()) if n else NAN,
                   mean_D=try_avg(array(rows,"D")[mask]),mean_nadd=try_avg(array(rows,"nadd")[mask]))
        for key in ("I0","IU",*TITLES):
            z = np.where(pair if key in ("I0","IU") else mask,array(rows,key),NAN)
            describe(out,key,z,w)
        groups.append(out)
        changes(f"Q{v}",mask)
        for si,s in enumerate(LAYERS):
            m = pair & (layer==si)
            cell = dict(measure=measure,q=v,stratum=si,label=s,n=int(m.sum()),sparse=bool(0<m.sum()<10))
            describe(cell,"I0",np.where(m,i0,NAN),w)
            describe(cell,"du",np.where(m,iu-i0,NAN),w)
            cells.append(cell)
    return groups,cells,transitions


def regress(rows,measure,w,comparisons=None):
    p = array(rows,measure+"_p")
    i0,d = array(rows,"I0"),array(rows,"D")
    length = array(rows,"gt_length")
    ratio = np.full(len(d),NAN)
    ok = length>0
    ratio[ok] = np.log(length[ok]/d[ok])
    extras = (array(rows,"start_digits"),array(rows,"end_digits"),ratio)
    output = []
    terms = comparisons or (("M0","du"),("M1","du"),("M2","du"),("M2+","du"),
                            ("M2","u_p"),("M2","local_mean_b"),("M2","local_best_u"))
    for model,outcome in terms:
        y = array(rows,outcome)
        cols = design(i0,d,model,extras)
        usable = np.isfinite(y)&np.isfinite(p)
        for v in cols.values():
            usable &= np.isfinite(v)
        x0 = 2*p[usable]-1
        y0 = y[usable]
        constant = [k for k,v in cols.items() if not len(x0) or np.ptp(v[usable])==0]
        retained = {k:v[usable] for k,v in cols.items() if k not in constant}
        z = np.column_stack(list(retained.values())) if retained else np.empty((len(x0),0))
        point = fit(x0,y0,z)
        valid_draws = np.full((len(w),3),NAN)
        if np.isfinite(point[0]):
            for idx,counts in enumerate(w[:,usable]):
                ids = np.repeat(np.arange(len(x0)),counts.astype(int))
                valid_draws[idx] = fit(x0[ids],y0[ids],z[ids])
            check(abs(point[0]-(point[2]-point[1]))<1e-7,"percentile predictions disagree with coefficient")
        entry = dict(measure=measure,model=model,outcome=outcome,n=len(x0),
                     omitted=",".join(constant),included=",".join(retained))
        for j,name in enumerate(("beta","p25","p75")):
            lo,hi,bad = bounds(valid_draws[:,j])
            entry.update({name:float(point[j]),name+"_lo":lo,name+"_hi":hi,name+"_invalid":bad})
        output.append(entry)
    return output


def standardize_length(rows,measure,w):
    """Direct standardization to the pilot's GT-length mix on shared support only.

    A stratum without one or more quintiles cannot support full direct standardization.
    Do not impute the missing error rates. The restricted target population is explicit.
    """
    strata,q = array(rows,"gt_bin"),array(rows,measure+"_q")
    i0 = array(rows,"I0")
    both = np.isfinite(strata)&np.isfinite(q)
    counts = np.zeros((6,5),int)
    for h in range(6):
        for k in range(5):
            counts[h,k] = int(((strata==h)&(q==k+1)).sum())
    shared = (counts.min(1)>0)
    total = counts.sum(1)
    length_table = []
    for h in range(6):
        length_table.append(dict(measure=measure,gt_bin=h,n=int(total[h]),shared=bool(shared[h]),
                                 **{f"Q{k+1}":int(v) for k,v in enumerate(counts[h])}))
    retained = int(total[shared].sum())
    result = []
    for k in range(1,6):
        mask = (q==k)&both
        raw_n,raw,lo,hi,bad = mean_ci(np.where(mask,i0<.5,NAN),w)
        score = 0.
        v = np.zeros(len(w),float)
        for h in np.where(shared)[0]:
            chosen = mask&(strata==h)
            wt = total[h]/retained
            error = (i0[chosen]<.5).astype(float)
            score += wt*error.mean()
            subset = w[:,chosen]
            den = subset.sum(1)
            v += wt*np.divide(np.einsum("ij,j->i",subset,error),den,
                              out=np.full_like(v,NAN),where=den>0)
        if retained==0:
            score,v[:] = NAN,NAN
        adj_lo,adj_hi,adj_bad = bounds(v)
        result.append(dict(measure=measure,q=k,n_raw=raw_n,n_retained=int(counts[shared,k-1].sum()),
            reference_n=retained,reference_total=int(total.sum()),full_support=bool((shared|(total==0)).all()),
            raw=raw,raw_lo=lo,raw_hi=hi,raw_invalid=bad,adjusted=float(score),
            adjusted_lo=adj_lo,adjusted_hi=adj_hi,adjusted_invalid=adj_bad))
    return result,length_table


def contrast_q1_q5(rows,measure,w):
    q = array(rows,measure+"_q")
    dv = array(rows,"du")
    draws,point = [],[]
    for label in (1,5):
        mask = (q==label)&np.isfinite(dv)
        point.append(try_avg(dv[mask]))
        count = w[:,mask].sum(1)
        numer = np.einsum("ij,j->i",w[:,mask],dv[mask])
        draws.append(np.divide(numer,count,out=np.full(len(w),NAN),where=count>0))
    lo,hi,bad = bounds(draws[1]-draws[0])
    return dict(measure=measure,contrast="Q5 - Q1",delta=point[1]-point[0],lo=lo,hi=hi,invalid=bad)


def clean(obj):
    if isinstance(obj,dict):
        return {k:clean(v) for k,v in obj.items()}
    if isinstance(obj,(list,tuple)):
        return [clean(v) for v in obj]
    if isinstance(obj,np.generic):
        obj = obj.item()
    if isinstance(obj,float) and not math.isfinite(obj):
        return None
    if isinstance(obj,Path):
        return str(obj)
    return obj


def save_text(path,text):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(text,encoding="utf-8")
    os.replace(tmp,path)


def save_csv(path,rows):
    if not rows:
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with tmp.open("w",encoding="utf-8",newline="") as s:
        writer = csv.DictWriter(s,fieldnames=keys,lineterminator="\n")
        writer.writeheader()
        writer.writerows(clean(rows))
    os.replace(tmp,path)


def compute(records,metadata):
    wide = build_wide(records,metadata)
    n = len(wide)
    w = boot_weights(n)
    conditions = summarize(wide,w)
    total_t = dict(measure="all",group="all",**transition(array(wide,"I0"),array(wide,"IU"),w))
    overall = all_effects(wide,w)
    by = {}
    for measure in MEASURES:
        eligible = np.isfinite(array(wide,measure))
        sub = [r for r,keep in zip(wide,eligible) if keep]
        q,c,t = grouping(wide,measure,w)
        models = regress(wide,measure,w)
        normalized,length_bins = standardize_length(wide,measure,w)
        contrast = contrast_q1_q5(wide,measure,w)
        usable = sum(eligible)
        check(sum(v["n"] for v in q)==usable,"incorrect rank denominator")
        check(sum(v["n"] for v in c)==sum(v["n_paired"] for v in q)==models[0]["n"]==
              models[1]["n"]==models[2]["n"]==t[0]["n"],"unmatched B/U samples")
        check(sum(v["net"] for v in t if v["group"] in ("Q1","Q2","Q3","Q4","Q5"))==t[0]["net"],
              "quintile transition reconciliation")
        sparse = sum(v["sparse"] for v in c)
        counts = np.array([v["n"] for v in c]).reshape(5,5)
        support = (counts[0]>0)&(counts[4]>0)
        support10 = (counts[0]>=10)&(counts[4]>=10)
        by[measure] = dict(n=int(usable),paired=models[0]["n"],missing=sum(r["valid_b"] for r in wide)-int(usable),
            quintiles=q,cells=c,transitions=t,models=models,length_standardization=normalized,length_bins=length_bins,
            contrast=contrast,conditional_effects=all_effects(sub,w[:,eligible]),sparse=sparse,
            zero_cells=int((counts==0).sum()),shared=int(support.sum()),shared10=int(support10.sum()))
    accounting = dict(target=n,generations=len(records),technical_missing=n*len(CONDITIONS)-len(records),
                      valid_B=sum(r["valid_b"] for r in wide),gt_over=sum(r["gt_over"] for r in wide),
                      nonpositive_gt=sum(r["gt_length"]<=0 for r in wide),
                      i0_zero=sum(r["I0"]==0 and r["valid_b"] for r in wide))
    check(accounting["technical_missing"]==sum(r["technical_missing"] for r in conditions),"missing-row reconciliation")
    return dict(wide=wide,performance=conditions,overall=overall,transitions=total_t,
                by=by,counts=accounting)


def analyze(run:Path,out:Path,metadata:dict):
    """Recompute metrics, paired uncertainty, figures and Markdown solely from saved rows."""
    run,out = Path(run),Path(out)
    with (run/"evaluation/responses.jsonl").open(encoding="utf-8") as stream:
        records = [json.loads(line) for line in stream if line.strip()]
    metadata = dict(metadata)
    manifest = next((p/"common/charades_timelens/split_manifest.json" for p in run.resolve().parents
                     if p.name=="artifacts"),None)
    if manifest and manifest.is_file():
        split = json.loads(manifest.read_text(encoding="utf-8"))
        for k in ("stats","excluded"):
            metadata.setdefault(k,split.get(k))
        if not metadata.get("samples") or isinstance(metadata["samples"],int):
            metadata["samples"] = split["test"][:int(metadata.get("n") or run.name)]
    if isinstance(metadata.get("samples"),dict):
        metadata["samples"] = metadata["samples"]["test"]
    results = compute(records,metadata)
    stats = results["by"]
    metric_dir = run/"metrics"
    files = {key:results[key] for key in ("wide","performance","overall")}
    for key in ("quintiles","cells","transitions","models","length_standardization","length_bins","conditional_effects"):
        files[key] = [dict(measure=measure,**{k:v for k,v in row.items() if k!="measure"})
                      for measure in MEASURES for row in stats[measure][key]]
    files["transitions"].insert(0,results["transitions"])
    files["quintile_contrast"] = [stats[k]["contrast"] for k in MEASURES]
    for name,rows in files.items():
        save_csv(metric_dir/(name+".csv"),rows)
    from confidence_figures import render
    from confidence_text import documents
    figures = render(run/"figures",results)
    body,appendix = documents(run,out,metadata,results,figures)
    save_text(out/"REPORT.md",body)
    save_text(out/"APPENDIX.md",appendix)
    for fig in figures.values():
        for path in fig.values():
            check(path.is_file() and path.stat().st_size>500,f"missing figure {path}")
    with (metric_dir/"wide.csv").open(encoding="utf-8") as f:
        back = list(csv.DictReader(f))
    check(len(back)==results["counts"]["target"],"wide export lost rows")
    for raw,row in zip(results["wide"],back):
        for key in (*IOU.values(),*TITLES):
            check((not row[key] and not finite(raw[key])) or float(row[key])==raw[key],"changed score on export")
    info = clean(dict(passed=True,complete=True,run_id=metadata.get("run_id"),counts=results["counts"],
                      bootstrap=dict(unit="video_id",fixed_ranks=True,seed=SEED,draws=DRAWS),
                      checked=self_test(),tables={k:len(v) for k,v in files.items()},
                      valid_confidence={m:stats[m]["n"] for m in MEASURES},
                      primary=stats["confidence"]["models"][2],sensitivity=stats["c_int"]["models"][2],
                      overall=results["overall"],transitions=results["transitions"],
                      figures={name:{key:str(p.relative_to(run)) for key,p in paths.items()} for name,paths in figures.items()}))
    save_text(run/"validation/analysis.json",json.dumps(info,ensure_ascii=False,allow_nan=False,indent=2)+"\n")
    return info
