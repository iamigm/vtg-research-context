"""Replay the earlier Qwen3 confidence and entropy analyses on paired B traces.

No inference, training, or publication. The command-line test uses synthetic
records in an automatically removed directory and never opens experiment rows.
"""
from __future__ import annotations

import collections
import json
import math
import os
import re
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib as mpl
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg

from provenance import ART, COM, MODEL, ROOT, SHARED, digest, read, save, sha, write
from confidence_analysis import ranks

ZERO = SHARED/"zero-shot"
for lib in (ZERO/"_lib",SHARED/"_lib"):
    if str(lib) not in sys.path:
        sys.path.append(str(lib))

import confidence_overlap as old
import entropy_error_appendix as entropy
import timelens_digit_correctness as digits
from deterministic_rollout300 import time_matches
from token_uncertainty_metrics import entropy_top30

TAGS = ("Base","epoch_5")
LABEL = {"Base":"Zero-shot","epoch_5":"GT-SFT"}
BINS = ("≤1","(1,2]","(2,4]","(4,8]","(8,16]",">16")
SCORES = ["zero","poor","partial","good","strong","miss","miou","mae","tolerant_error","invalid"]
REPS,SEED = 1000,42
NAN = float("nan")
OLD_REPORTS = ZERO/"results/uncertainty/token_analysis/full/9404"


def need(ok,msg):
    if not ok:
        raise ValueError("confidence_error: "+msg)


def _risk(tag,key,side,number,gt,steps,match):
    """Apply the original rounded-prefix feasibility rule including format steps."""
    if gt != int(gt):
        return []
    seq = []
    for j,st in enumerate(steps):
        a,b = st["offset"]
        if b<=match["start"]:
            continue
        closed = a>=match["end"]
        seq.append(dict(prefix=number[:max(0,b-match["start"])],closed=closed,ar_step=j,
                        token=st["piece"],entropy=st["h30"]))
        if closed:
            break
    if not seq or not seq[-1]["closed"]:
        return []
    _,classified,_ = digits.classify(number,gt,seq)
    out = []
    prev = last_number = None
    for st in classified:
        if not st["previous_correct"]:
            break
        j = st["ar_step"]
        h = st["entropy"]
        region = "fractional" if st["role"]=="tenths" else "integer" if st["numeric"] else "format"
        out.append(dict(tag=tag,sample_key=key,endpoint=side,ar_step=j,role=st["role"],region=region,
                        digit_ordinal=st["digit_ordinal"] or 0,first_error=st["first_error"],entropy=h,
                        previous_kind=entropy.class_token(prev["token"]) if prev else "outside_endpoint",
                        token_delta=h-steps[j-1]["h30"] if j else None,
                        numeric_delta=h-last_number if st["numeric"] and last_number is not None else None))
        if st["numeric"] and st["prefix_correct"]:
            last_number=h
        prev=st
    return out


def extract(row,steps,index):
    key,tag = row["sample_key"],row["tag"]
    gt = row["gt"]
    pair = row["interval"]
    score = (0.0 if row["failure"] else _iou(pair,gt))
    need(math.isclose(row["iou"],score,rel_tol=0,abs_tol=1e-12),"continuous score "+key)
    need(len(steps)==len(row["ids"]) and len(steps)<=64,"step counts "+key)
    need("".join(st["piece"] for st in steps)==row["answer"],"decoded pieces "+key)
    offset=0
    for j,st in enumerate(steps):
        p=st["top30_probs"]
        need(len(p)==30 and st["token_id"]==row["ids"][j] and
             st["offset"]==[offset,offset+len(st["piece"])],"token or span "+key)
        offset+=len(st["piece"])
        h=entropy_top30({"top30":[{"probability":v} for v in p]})
        need(abs(h-st["h30"])<1e-10 and 0<sum(p)<=1.00001,"raw top-30 replay "+key)
    out=dict(tag=tag,sample_key=key,video_id=row["video_id"],index=index,dataset="charades-timelens",
             gs=gt[0],ge=gt[1],duration=row["duration"],length=gt[1]-gt[0],miou=score,
             miss=int(score<.5),zero=int(score==0),failure=row["failure"] or "",input_hash=row["input_hash"],
             confidence=NAN,c_int=NAN,excluded="",pred_start=pair[0] if pair else NAN,pred_end=pair[1] if pair else NAN)
    matches=time_matches(row["answer"])
    canonical=len(matches)==2 and all(re.fullmatch(r"(0|[1-9][0-9]*)(\.[0-9])?",m["text"]) for m in matches)
    if not canonical or row.get("confidence") is None:
        out["excluded"]=";".join(row.get("format_flags") or ["unsupported_or_missing_digits"])
        return out,[]
    need(pair==[float(m["text"]) for m in matches],"parsed time "+key)
    values,all_digits,full_h,risk=[],[],[],[]
    for side,match,target in zip(("start","end"),matches,gt):
        text=match["text"]
        lo,hi=match["start"],match["end"]
        end=lo+len(text.split(".")[0])
        ids = []
        for j,st in enumerate(steps):
            a,b=st["offset"]
            if max(lo,a)<min(hi,b) and st["piece"].strip().isdigit():
                all_digits.append(1-st["h30"]/math.log(30))
                if max(lo,a)<min(end,b):
                    ids.append(j)
        need(ids and ids==row[side+"_indices"],"integer token mask "+key)
        c=[1-steps[j]["h30"]/math.log(30) for j in ids]
        if side=="start":
            out["first_start"]=c[0]
        out[side+"_conf"]=min(c)
        values.extend(c)
        full_h.append(math.fsum(steps[j]["entropy"] for j in ids)/len(ids))
        risk.extend(_risk(tag,key,side,text,target,steps,match))
    confidence=min(values)
    c_int=1/(sum(full_h)/2+1e-8)
    need(abs(confidence-row["confidence"])<1e-10 and
         math.isclose(c_int,row["c_int"],rel_tol=1e-8),"confidence replay "+key)
    out.update(confidence=confidence,mean_conf=float(np.mean(values)),incl_tenths=min(all_digits),c_int=c_int,
               rounded_iou=0. if row["failure"] else _iou([round(v) for v in pair],gt))
    return out,risk


def _iou(p,g):
    return max(0,min(p[1],g[1])-max(p[0],g[0]))/max(1e-12,max(p[1],g[1])-min(p[0],g[0]))


def _read_source(split):
    path = ART/"runs/grounding/gt_sft/pilot/256/evaluation/responses.jsonl"
    samples = split["test"]
    need(len(samples)==len({s["video_id"] for s in samples})==256,"frozen test size")
    bank={}
    for line in path.read_text().splitlines():
        if not line.strip():continue
        r=json.loads(line)
        if r["scope"]!="test":continue
        k=r["tag"],r["sample_key"]
        need(k not in bank and r["condition"]=="B","duplicated or non-B prediction")
        bank[k]=r
    need(set(bank)=={(t,s["sample_key"]) for s in samples for t in TAGS},"unpaired test rows")
    rows,risk,ledger=[],[],{}
    for i,s in enumerate(samples):
        key=s["sample_key"]
        meta_path=COM/"inputs"/key/"B.json"
        meta=read(meta_path)
        for tag in TAGS:
            row=bank[tag,key]
            f=COM/"responses"/tag/key/"B.json"
            obj=read(f)
            raw=obj["response"]
            need(digest(raw)==obj["sha256"] and raw["input_metadata_sha256"]==sha(meta_path),"raw trace "+key)
            need(all(raw[k]==v for k,v in row.items() if k in raw),"raw/evaluation mismatch "+key)
            need(row["query"]==s["query"] and row["video_id"]==s["video_id"] and row["gt"]==s["span"][0] and
                 row["input_hash"]==meta["input_hash"] and row["duration"]==s["D"],"source mismatch "+key)
            result,events=extract(row,raw["steps"],i)
            rows.append(result)
            risk.extend(events)
            ledger[tag+"/"+key]=obj["sha256"]
    return rows,risk,dict(responses_sha256=sha(path),trace_index_sha256=digest(ledger),
                          split_sha256=sha(COM/"split_manifest.json"))


def _bind_quintiles(df):
    x=df.copy()
    n=len(x)
    need(n>=5,"fewer than five supported responses")
    x["rank_q"]=[v[1] for v in ranks(x.confidence.to_numpy())]
    try:
        x["q"]=1+pd.qcut(x.confidence,5,labels=False)
        rule="qcut"
    except ValueError:
        x["q"]=x.rank_q
        rule="average rank"
    x["stratum"]=old.stratum(x,old.FULL).str.rsplit("_",n=1).str[-1].astype(int)
    need(np.array_equal(x.stratum.to_numpy(),np.searchsorted([1,2,4,8,16],x.length)), "GT strata")
    x["exact"]=x.length
    return x,rule


def _score_values(x,rounded):
    p=x[["pred_start","pred_end"]].to_numpy(float)
    if rounded:
        p=np.round(p)
    ae=np.abs(p-x[["gs","ge"]].to_numpy(float))
    i=x.rounded_iou.to_numpy() if rounded else x.miou.to_numpy()
    invalid=(p[:,1]<=p[:,0]) | (x.failure.to_numpy()!="")
    return np.column_stack((i==0,(i>0)&(i<.3),(i>=.3)&(i<.5),(i>=.5)&(i<.7),i>=.7,
                            i<.5,i,ae.mean(1),(i<.5)&((ae.max(1)>1)|invalid),invalid)).astype(float)


def _mix(x,col,weights,scores,field,targets):
    """Fixed target shares, positive video multipliers and no empty-cell imputation."""
    eligible=np.ones(len(x),bool) if field is None else x[field].isin(targets).to_numpy()
    inside=(x.q.to_numpy()==col)&eligible
    points=np.zeros(scores.shape[1])
    draws=np.zeros((len(weights),scores.shape[1]))
    if not inside.any():
        return np.full_like(points,NAN),np.full_like(draws,NAN),inside
    for cell,prop in targets.items():
        ids=inside if field is None else inside&(x[field].to_numpy()==cell)
        need(ids.any(),"empty reference cell")
        w=weights[:,x["index"].to_numpy()[ids]]
        points+=prop*scores[ids].mean(0)
        draws+=prop*(w@scores[ids])/w.sum(1)[:,None]
    return points,draws,inside


def _ci(a):
    if len(a)<2 or not np.isfinite(a).all():return NAN,NAN
    return tuple(float(v) for v in np.quantile(a,[.025,.975]))


def _support(frames,field,population):
    overlap=None
    for x in frames.values():
        for q in range(1,6):
            present=set(x.loc[x.q==q,field])
            overlap=present if overlap is None else overlap&present
    counts=collections.Counter(k for k in population if k in overlap)
    return {k:counts[k]/sum(counts.values()) for k in sorted(counts)}


def analyze(rows,risk):
    df=pd.DataFrame(rows)
    frames,rules={},{}
    for tag in TAGS:
        x=df[(df.tag==tag)&df.confidence.notna()].copy().reset_index(drop=True)
        frames[tag],rules[tag]=_bind_quintiles(x)
    base=df[df.tag=="Base"].sort_values("index")
    tuned=df[df.tag=="epoch_5"].sort_values("index").set_index("sample_key")
    weights=np.random.default_rng(SEED).exponential(size=(REPS,len(base)))
    strata=np.searchsorted([1,2,4,8,16],base.length)
    mixes={"raw":{0:1.},"stratum":_support(frames,"stratum",strata),
           "exact":_support(frames,"exact",base.length)}
    counts=[]; quintiles=[]; contrast=[]; auc=[]; paired=[]; extreme=[]
    for tag,x in frames.items():
        for j,label in enumerate(BINS):
            counts.append(dict(tag=tag,gt_length=label,target_share=mixes["stratum"].get(j,0.),
                          **{f"Q{q}":int(((x.stratum==j)&(x.q==q)).sum()) for q in range(1,6)}))
        for field in old.MEASURES+["c_int"]:
            auc.append(dict(tag=tag,measure=field,n=len(x),miss_auc=old.auc(x[field],x.miss),zero_auc=old.auc(x[field],x.zero)))
        for rounded in (False,True):
            values=_score_values(x,rounded)
            for mode,mix in mixes.items():
                points=[];draws=[]
                for q in range(1,6):
                    p,d,mask=_mix(x,q,weights,values,None if mode=="raw" else mode,mix)
                    points.append(p);draws.append(d)
                    if np.isfinite(p[0]):
                        need(abs(p[:5].sum()-1)<1e-10 and abs(p[:3].sum()-p[5])<1e-10,"bad overlap sum")
                    sub=x[mask]
                    rec=dict(tag=tag,score="rounded" if rounded else "continuous",mode=mode,q=q,n=int(mask.sum()),
                             c_low=sub.confidence.min(),c_high=sub.confidence.max(),
                             **dict(zip(SCORES,p)))
                    for k in ("miss","zero","miou"):
                        j=SCORES.index(k)
                        rec[k+"_lo"],rec[k+"_hi"]=_ci(d[:,j]) if len(sub)>1 else (NAN,NAN)
                    quintiles.append(rec)
                for k in ("miss","zero","miou"):
                    j=SCORES.index(k)
                    lo,hi=_ci(draws[4][:,j]-draws[0][:,j])
                    contrast.append(dict(tag=tag,score=rec["score"],mode=mode,metric=k,
                                         q5_minus_q1=points[4][j]-points[0][j],lo=lo,hi=hi))
        for _,r in x[(x.q==5)&(x.miss==1)].sort_values("confidence",ascending=False).iterrows():
            extreme.append(dict(tag=tag,sample_key=r.sample_key,video_id=r.video_id,confidence=r.confidence,
                                gt_start=r["gs"],gt_end=r["ge"],pred_start=r.pred_start,pred_end=r.pred_end,iou=r.miou))
    x=frames["Base"]
    for field in ("q","rank_q"):
        for q in range(1,6):
            sub=x[x[field]==q]
            a=sub.miou.to_numpy()
            b=tuned.loc[sub.sample_key].miou.to_numpy()
            delta=b-a
            w=weights[:,sub["index"].to_numpy()]
            lo,hi=_ci(w@delta/w.sum(1)) if len(sub)>1 else (NAN,NAN)
            paired.append(dict(bin_rule=field,q=q,n=len(a),base=float(a.mean()) if len(a) else NAN,
                               tuned=float(b.mean()) if len(a) else NAN,delta=float(delta.mean()) if len(a) else NAN,
                               lo=lo,hi=hi,recovered=int(((a<.5)&(b>=.5)).sum()),harmed=int(((a>=.5)&(b<.5)).sum())))
    step_stats,path_stats,adjusted=[],[],[]
    for tag in TAGS:
        events=[r for r in risk if r["tag"]==tag]
        paths=collections.defaultdict(list)
        for r in events:paths[r["sample_key"],r["endpoint"]].append(r)
        for basis in ("token","numeric"):
            name=basis+"_delta"
            for region in ("integer","fractional","format"):
                selected=[r for r in events if r["region"]==region and r[name] is not None]
                bad=[r for r in selected if r["first_error"]]
                good=[r for r in selected if not r["first_error"]]
                rate=lambda a:sum(r[name]>0 for r in a)/len(a) if a else NAN
                step_stats.append(dict(tag=tag,basis=basis,region=region,first_errors=len(bad),safe=len(good),
                                       sensitivity=rate(bad),false_alarm=rate(good)))
            contrasts=[]
            for (key,side),ev in paths.items():
                err=[r[name] for r in ev if r["first_error"] and r[name] is not None]
                safe=[r[name] for r in ev if not r["first_error"] and r[name] is not None]
                if err and safe:
                    contrasts.append(dict(sample_key=key,endpoint=side,delta=err[0]-np.mean(safe),
                                          rise_gap=int(err[0]>0)-np.mean(np.asarray(safe)>0)))
            for side in ("start","end","both"):
                rows_side=[r for r in contrasts if side=="both" or r["endpoint"]==side]
                stat=entropy.query_stat(rows_side,"delta")
                rg=entropy.query_stat(rows_side,"rise_gap")
                path_stats.append(dict(tag=tag,basis=basis,side=side,paths=len(rows_side),videos=stat["queries"],
                                       mean=stat["mean"],lo=stat["ci95"][0],hi=stat["ci95"][1],rise_gap=rg["mean"]))
            result=entropy.fixed_effect(events,basis)
            adjusted.append(dict(tag=tag,basis=basis,identified=result["identified"],paths=result["paths"],
                                 beta=result["beta"],lo=result["ci95"][0],hi=result["ci95"][1]))
    supported=pd.concat(frames.values(),ignore_index=True)
    df=df.merge(supported[["sample_key","tag","q","rank_q","stratum"]],on=["sample_key","tag"],how="left",validate="one_to_one")
    tables=dict(per_query=df,quintiles=pd.DataFrame(quintiles),contrasts=pd.DataFrame(contrast),support=pd.DataFrame(counts),
                base_paired=pd.DataFrame(paired),signal_auc=pd.DataFrame(auc),risk_steps=pd.DataFrame(risk),
                entropy_rates=pd.DataFrame(step_stats),path_contrasts=pd.DataFrame(path_stats),
                adjusted_paths=pd.DataFrame(adjusted),high_confidence_errors=pd.DataFrame(extreme,columns=[
                    "tag","sample_key","video_id","confidence","gt_start","gt_end","pred_start","pred_end","iou"]))
    return tables,rules,mixes


def _num(x,scale=1,decimals=2,signed=False):
    if x is None or not math.isfinite(x):return "NA"
    return f"{scale*x:{'+' if signed else ''}.{decimals}f}"


def _pct(x):return _num(x,100,1)


def _bound(v,lo,hi,scale=100):
    if v is None or not math.isfinite(v):return "NA"
    return f"{_num(v,scale)} [{_num(lo,scale)}, {_num(hi,scale)}]"


def _take(df,**fields):
    for k,v in fields.items():
        df=df.loc[df[k]==v]
    return df


def figures(folder,t):
    folder.mkdir(parents=True,exist_ok=True)
    colors=("#862e45","#d57055","#e8b884","#82b9bd","#146471")
    ink,slate,blue,rust="#162f45","#53687c","#19639a","#a8442f"
    font=mpl.font_manager.FontProperties(fname=str(SHARED/"artifacts/common/ui/fonts/NotoSansKR.ttf"))
    def text(fig,x,y,label,size=10,color=ink,align="left"):
        fig.text(x,y,label,ha=align,va="center",fontproperties=font,fontsize=size,color=color)
    def page(title,sub,height):
        fig=Figure(figsize=(11.5,height),facecolor="white")
        FigureCanvasAgg(fig)
        text(fig,.048,.948,title,17)
        text(fig,.954,.948,"Charades-TimeLens  /  Pilot  /  B",10,slate,"right")
        text(fig,.048,.89,sub,10,slate)
        return fig
    def axis(fig,rect,title):
        ax=fig.add_axes(rect)
        for edge in ax.spines.values():edge.set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="x",color="#dfe6eb",lw=.7)
        ax.tick_params(axis="both",labelsize=9,length=0,pad=6,colors=ink)
        ax.set_title(title,loc="left",fontsize=11,color=ink,pad=11,fontweight="bold")
        return ax
    def finish(fig,stem):
        for ext in ("png","pdf"):
            tmp=folder/("."+stem+"."+ext)
            fig.savefig(tmp,dpi=220,format=ext,facecolor="white",metadata={"Creator":"VTG TimeLens"})
            tmp.replace(folder/(stem+"."+ext))
        fig.clear()
    def interval(ax,y,r,x,l,h,color,marker):
        v=r[x]
        if not math.isfinite(v):return
        if math.isfinite(r[l]) and math.isfinite(r[h]):
            ax.plot([100*r[l],100*r[h]],[y,y],color=color,lw=1.65)
            ax.plot([100*r[l],100*r[h]],[y,y],"|",ms=5,color=color)
        ax.plot(100*v,y,marker,color=color,ms=6.5,mec="white",mew=.6)
    with mpl.rc_context({"font.family":"DejaVu Sans","pdf.fonttype":42,"axes.unicode_minus":False}):
        fig=page("Confidence가 높을 때 시간 구간 오류는 얼마나 남는가",
                 "왼쪽은 보정 전 연속 tIoU 분포다. 오른쪽은 오답률과 영상 단위 95% 구간이다. 두 모델의 분위 경계는 각각 계산했다.",8.6)
        for j,name in enumerate(("0","(0, .3)","[.3, .5)","[.5, .7)","[.7, 1]")):
            x=.05+j*.087
            fig.add_artist(mpl.patches.Rectangle((x,.831),.014,.015,transform=fig.transFigure,color=colors[j]))
            text(fig,x+.021,.838,name,9)
        text(fig,.574,.838,"●  보정 전",10,slate)
        text(fig,.714,.838,"◆  공통 GT 길이 분포로 보정",10,blue)
        for i,tag in enumerate(TAGS):
            raw=_take(t["quintiles"],tag=tag,score="continuous",mode="raw")
            adj=_take(t["quintiles"],tag=tag,score="continuous",mode="stratum")
            y=.49-.38*i
            left=axis(fig,[.104,y,.37,.265],f"{'AC'[i]}    {LABEL[tag]}    /    tIoU distribution (%)")
            right=axis(fig,[.594,y,.35,.265],f"{'BD'[i]}    {LABEL[tag]}    /    tIoU < 0.5 (%)")
            for ax in (left,right):
                ax.set_xlim(0,100);ax.set_xticks(range(0,101,20));ax.set_ylim(4.5,-.5)
                ax.set_yticks(range(5),[f"Q{j+1}" for j in range(5)])
            left.set_yticks(range(5),[f"Q{r.q}   n={r.n}" for r in raw.itertuples()])
            prev=np.zeros(5)
            for j,col in enumerate(SCORES[:5]):
                v=100*raw[col].fillna(0).to_numpy()
                left.barh(np.arange(5),v,left=prev,color=colors[j],height=.69,edgecolor="white",lw=.65)
                for k,w in enumerate(v):
                    if w>=12:left.text(prev[k]+w/2,k,f"{w:.0f}",color="white" if j in (0,4) else ink,fontsize=8,ha="center",va="center")
                prev+=v
            for frame,off,color,marker in ((raw,-.12,slate,"o"),(adj,.12,blue,"D")):
                for r in frame.to_dict("records"):
                    interval(right,r["q"]-1+off,r,"miss","miss_lo","miss_hi",color,marker)
        text(fig,.049,.035,"Q1은 최저 confidence, Q5는 최고 confidence다. 보정에 공통으로 쓸 수 있는 층이 없으면 보정 추정치를 표시하지 않는다.",9,slate)
        finish(fig,"confidence_distribution")
        fig=page("같은 영상에서의 GT-SFT 변화와 숫자 오류 진단",
                 "왼쪽은 Zero-shot 분위에 두 결과를 함께 놓은 비교다. 오른쪽은 직전 decoding token보다 entropy가 상승한 숫자 step의 비율이다.",5.8)
        ax=axis(fig,[.103,.215,.36,.525],"A    GT-SFT − Zero-shot    /    mIoU points")
        ax.set_ylim(4.5,-.5)
        ax.axvline(0,color=slate,lw=1)
        values=_take(t["base_paired"],bin_rule="q")
        ax.set_yticks(range(5),[f"Q{r.q}   n={r.n}" for r in values.itertuples()])
        ax.set_xlabel("Change in mIoU (points)",color=slate,fontsize=9)
        for r in values.to_dict("records"):
            interval(ax,r["q"]-1,r,"delta","lo","hi",blue if r["delta"]>=0 else rust,"o")
        ax.margins(x=.13)
        bx=axis(fig,[.624,.215,.327,.525],"B    Entropy rise    /    numeric steps (%)")
        bx.set_xlim(0,103);bx.set_ylim(3.5,-.5)
        bx.set_xticks(range(0,101,20))
        bx.set_yticks(range(4),[f"{LABEL[tag]}\n{region}" for tag in TAGS for region in ("integer","fractional")])
        for i,(tag,region) in enumerate((t0,r0) for t0 in TAGS for r0 in ("integer","fractional")):
            r=_take(t["entropy_rates"],tag=tag,basis="token",region=region).iloc[0]
            for field,offset,color,marker in (("sensitivity",-.105,rust,"D"),("false_alarm",.105,blue,"o")):
                if math.isfinite(r[field]):
                    bx.plot([0,r[field]*100],[i+offset]*2,color=color,alpha=.34,lw=2)
                    bx.plot(r[field]*100,i+offset,marker,ms=6,color=color)
        text(fig,.05,.074,"영상 단위 paired 95% 구간. 0은 평균 변화 없음.",9,slate)
        text(fig,.59,.074,"◆  최초 오류 때 상승",9,rust)
        text(fig,.787,.074,"●  정답 가능 유지 때 상승",9,blue)
        finish(fig,"paired_entropy")


def _render(run,out,t,rules,mixes):
    def link(p):return os.path.relpath(run/p,out)
    def chart(stem,alt):
        return [f'![{alt}]({link("figures/"+stem+".png")})',"",f'[인쇄용 PDF]({link("figures/"+stem+".pdf")})',""]
    q,contrast,per=t["quintiles"],t["contrasts"],t["per_query"]
    sample_n=len(per)//2
    def take(tag,mode="raw",score="continuous"):
        return _take(q,tag=tag,mode=mode,score=score)
    def gap(tag,mode):
        v=_take(contrast,tag=tag,score="continuous",mode=mode,metric="miss").iloc[0]
        return _bound(v.q5_minus_q1,v.lo,v.hi)
    summaries=[]
    for tag in TAGS:
        r=take(tag)
        summaries.append(f'{LABEL[tag]}의 보정 전 오답률은 Q1 {_pct(r.iloc[0].miss)}%, Q5 {_pct(r.iloc[4].miss)}%다. '
                         f'공통 GT 길이층으로 보정한 Q5−Q1 차이는 {gap(tag,"stratum")}%p다.')
    lines=[f"# Confidence와 시간 구간 오류 · Charades-TimeLens pilot {sample_n}","",
           " ".join(summaries)+" 대괄호는 영상 단위 95% 구간이다.",
           "",
           f"Test {sample_n}개 영상에 한 query씩 고정했다. 같은 초기 B 입력에 대한 Zero-shot과 GT-SFT epoch 5의 응답 "
           f"{2*sample_n}개를 재사용했다. 모델별 분위가 서로 다른 영상을 포함할 수 있어, 학습 전후의 변화는 아래에서 Zero-shot 분위로 다시 짝지어 비교했다.",
           "",
           "## Confidence별 오답률과 tIoU 분포","",
           "각 시작·종료 정수부 숫자를 생성하기 직전의 raw top-30 확률을 합이 1이 되도록 재정규화했다. "
           "분포의 entropy H₃₀ = −Σ qᵢ ln qᵢ를 구하고 정수부 token별 1 − H₃₀/ln(30) 중 최솟값을 구간 confidence로 썼다. "
           "Q1은 가장 낮은 분위, Q5는 가장 높은 분위다. 0.8은 정답 확률 80%라는 뜻이 아니다.",
           "",
           "연속 초 단위 예측과 GT의 교집합 길이를 합집합 길이로 나눈 tIoU를 사용했다. 임의 clipping과 반올림은 하지 않았다. "
           "tIoU < 0.5이면 오답이며 구간이 맞닿기만 하거나 비양수 구간이면 0점이다. 파싱 실패와 EOS 미도달도 0점으로 유지한다. "
           "지원되지 않는 시간 표기는 confidence 분석에서 별도로 제외하고 아래에 그 수를 밝혔다.",""]
    lines+=chart("confidence_distribution","모델별 confidence 5분위의 연속 tIoU 분포와 길이 보정 전후 오답률")
    for tag in TAGS:
        x=per[per.tag==tag]
        valid=x.confidence.notna()
        r=take(tag)
        adj=take(tag,"stratum")
        q5=x[(x.q==5)&(x.miss==1)]
        part=int((q5.miou>0).sum())
        count=int((x.q==5).sum())
        excluded=collections.Counter(x.loc[~valid,"excluded"])
        desc=" · ".join(f"{k} {n}개" for k,n in excluded.items()) or "없음"
        lines += [f"### {LABEL[tag]}","",
                  f"전체 {len(x)}개 중 {valid.sum()}개를 분석했다. 제외 사유는 {desc}. "
                  f"보정 전 Q5의 {count}개 중 오답은 {len(q5)}개이며, 그중 {part}개는 GT와 일부 겹쳤고 {len(q5)-part}개는 tIoU가 0이었다.",
                  "",
                  "| 분위 | confidence 범위 | n | 0 | (0, .3) | [.3, .5) | [.5, .7) | [.7, 1] | 오답률 [95%] | 보정 n | 보정 오답률 [95%] |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for a,b in zip(r.itertuples(),adj.itertuples()):
            lines.append(f"| Q{a.q} | {_num(a.c_low,1,4)}–{_num(a.c_high,1,4)} | {a.n} | "+
                         " | ".join(_pct(getattr(a,k)) for k in SCORES[:5])+
                         f" | {_bound(a.miss,a.miss_lo,a.miss_hi)} | {b.n} | {_bound(b.miss,b.miss_lo,b.miss_hi)} |")
        lines+=["","다섯 tIoU 구간과 오답률의 단위는 %다. 구간 분포는 보정 전 빈도다. 보정 n은 공통 층에 남은 관측 수다.",""]
    lines+=["## 같은 Zero-shot 분위에서 학습 전후 비교","",
            "동일 영상의 두 결과를 짝지었다. Zero-shot confidence를 산출할 수 있으면 GT-SFT의 confidence 지원 여부와 무관하게 채점에 포함했다. "
            "mIoU는 tIoU 평균의 100배다. 양수 차이는 GT-SFT가 개선됐다는 뜻이다. 교정과 훼손은 tIoU 0.5를 기준으로 오답에서 정답, 정답에서 오답으로 바뀐 건수다.",
            "","| Zero-shot 분위 | n | Zero-shot mIoU | GT-SFT mIoU | 차이(점) [95%] | 교정 | 훼손 |",
            "|---|---:|---:|---:|---:|---:|---:|"]
    for r in _take(t["base_paired"],bin_rule="q").itertuples():
        lines.append(f"| Q{r.q} | {r.n} | {_num(r.base,100)} | {_num(r.tuned,100)} | {_bound(r.delta,r.lo,r.hi)} | {r.recovered} | {r.harmed} |")
    lines += [""]+chart("paired_entropy","Zero-shot 고정 분위의 학습 효과와 숫자 step의 entropy 상승")
    lines+=["## Entropy 상승과 최초 오류","",
            "지원 표기로 GT를 초 단위 반올림한 값까지 완성할 수 없게 된 첫 step을 endpoint 최초 오류로 정의했다. "
            "최초 오류까지 이전 prefix가 정답 가능성을 유지한 숫자만 비교했다. 아래는 바로 전 decoding token보다 H₃₀가 커진 비율이다. "
            "민감도와 오경보율이 함께 높을 수 있어 상승 자체를 구간 오답의 판정 기준으로 사용할 수 없다.",
            "","| 모델 | 위치 | 최초 오류 수 | 민감도(%) | 유지 수 | 오경보율(%) |","|---|---|---:|---:|---:|---:|"]
    for r in _take(t["entropy_rates"],basis="token").itertuples():
        if r.region=="format":continue
        lines.append(f"| {LABEL[r.tag]} | {r.region} | {r.first_errors} | {_pct(r.sensitivity)} | {r.safe} | {_pct(r.false_alarm)} |")
    lines+=["","## 고신뢰 오답 사례","",
            "Q5 오답 중 모델별 confidence 상위 두 건을 표시했다. 전체 목록은 CSV에 있다. 구간만으로 같은 사건을 지목했는지는 알 수 없다.",
            "","| 모델 | Video ID | confidence | GT(s) | 예측(s) | tIoU |","|---|---|---:|---:|---:|---:|"]
    for tag in TAGS:
        subset=_take(t["high_confidence_errors"],tag=tag).head(2)
        if not len(subset):lines.append(f"| {LABEL[tag]} | 해당 없음 | — | — | — | — |")
        for r in subset.itertuples():
            lines.append(f"| {LABEL[tag]} | {r.video_id} | {r.confidence:.4f} | {r.gt_start:g}–{r.gt_end:g} | {r.pred_start:g}–{r.pred_end:g} | {r.iou:.3f} |")
    lines+=["","## 해석 범위","",
            "기존 full 분석은 세 데이터셋 9,404개 중 Qwen3의 지원 표기 9,187개를 사용했다. 이번 결과는 Charades-TimeLens의 별도 고정 표본이다. "
            "기존 분위 경계나 보정 비중을 옮기지 않았다. top-30 밖의 확률 질량과 소수부를 제외한 최솟값은 숫자가 길수록 낮아질 기회가 많다. "
            "길이 보정은 관측된 구성 차이 일부만 줄인다. confidence의 인과효과나 확률 보정을 입증하지 않는다.",
            "","[보정·반올림·최초 오류 상세 분석](APPENDIX.md) · "
            f'[분위별 수치]({link("metrics/quintiles.csv")}) · [Q5 오답]({link("metrics/high_confidence_errors.csv")})',
            "","프로젝트 루트에서 `bash run.sh entropy`로 저장한 응답을 다시 분석한다.",""]
    write(out/"REPORT.md","\n".join(lines))
    labels=", ".join(BINS[i] for i in mixes["stratum"]) or "없음"
    appendix=[f"# 시간 구간 오류 검산 · pilot {sample_n}","","## 분위와 GT 길이 구성","",
        "기존 full Qwen3 구현과 같이 모델마다 pandas.qcut으로 confidence를 다섯 분위로 나눴다. 같은 경계가 반복되면 "
        "동률을 분할하지 않는 평균 순위로 대체한다. 추가 관찰 분석의 평균 순위는 p=(평균 순위−0.5)/n, Q=1+floor(5p)다. "
        "두 방식은 표본 수와 경계 동률에 따라 같은 값에 서로 다른 분위 번호를 줄 수 있다.",
        ""]
    for tag in TAGS:
        x=per[(per.tag==tag)&per.confidence.notna()]
        appendix.append(f"- {LABEL[tag]}에서 적용한 규칙은 {rules[tag]}이며 평균 순위와 배정이 다른 영상은 {int((x.q!=x.rank_q).sum())}/{len(x)}개다.")
    appendix+=["",
        "기존 Charades 길이층은 GT 기준 1초 이하, 1초 초과~2초, 2초 초과~4초, 4초 초과~8초, 8초 초과~16초, 16초 초과다. "
        "두 모델의 5개 분위 모두에서 표본이 있는 길이층만 보정했다. 다른 층의 추정값을 채우지 않았다. 각 분위에서 각 층의 평균에 "
        "해당 층이 고정 Test 공통 범위에서 차지하는 비중을 곱해 합했다. 기존 full에서는 모든 층이 관측됐지만 여기서는 공통 범위가 좁아질 수 있다.",
        "",f"보정 대상 길이층(초)은 {labels}. 정확한 초 길이로 재검산할 때는 {len(mixes['exact'])}개 길이가 공통으로 관측됐다.",
        "","| 모델 | GT 길이(s) | Q1 | Q2 | Q3 | Q4 | Q5 | 목표 비중(%) |","|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in t["support"].itertuples():
        appendix.append(f"| {LABEL[r.tag]} | {r.gt_length} | {r.Q1} | {r.Q2} | {r.Q3} | {r.Q4} | {r.Q5} | {_pct(r.target_share)} |")
    appendix+=["",
        "분위와 목표 비중을 고정하고 영상별 Exp(1) 가중치를 독립적으로 생성해 한 영상의 두 모델 결과에 함께 적용했다. "
        "양수 가중치로 희소층을 유지하는 multiplier bootstrap 1,000회(seed 42)의 2.5·97.5 백분위수를 제시했다. "
        "표본 하나인 층에서는 해당 관측치에 대한 불확실성을 충분히 반영하기 어렵다. 공통 범위가 없거나 분모가 0이면 NA를 표시했다.",
        "","## 반올림과 길이 보정 민감도","",
        "주 결과는 연속 초다. 보조 결과는 이전 full과 같이 예측 양 끝을 초 단위로 반올림했다. 정확한 .5는 짝수 쪽으로 보낸다. "
        "MAE는 두 경계 절대 오차의 평균이다. 1초 허용 오류는 tIoU < 0.5이면서 경계 하나라도 절대 오차가 1초를 넘거나 무효인 경우다.",
        "","| 모델 | 방식 | Q | n | 원 오답률(%) | 초 반올림(%) | 길이 보정(%) | 정확한 길이 보정(%) | MAE(s) | 1초 허용 오류(%) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for tag in TAGS:
        for i in range(5):
            raw=take(tag).iloc[i]
            rounded=take(tag,"raw","rounded").iloc[i]
            adj=take(tag,"stratum").iloc[i]
            exact=take(tag,"exact").iloc[i]
            appendix.append(f"| {LABEL[tag]} | 연속 기준 | Q{i+1} | {int(raw.n)} | {_pct(raw.miss)} | {_pct(rounded.miss)} | {_pct(adj.miss)} | {_pct(exact.miss)} | {_num(raw.mae)} | {_pct(raw.tolerant_error)} |")
    appendix+=["","## 신호별 오류 판별","",
        "오답 또는 tIoU 0을 양성으로 두고 confidence의 부호를 반대로 바꿔 AUROC를 계산했다. 1에 가까울수록 오류의 순위를 잘 구분한다. "
        "confidence는 정수부 최솟값, mean_conf는 평균, start_conf와 end_conf는 각 경계 최솟값, first_start는 첫 숫자, "
        "incl_tenths는 소수 첫째 자리까지 포함한 최솟값이다. c_int는 전 어휘 정수부 entropy를 시작·종료별로 평균한 후 "
        "두 값을 같은 비중으로 평균해 10⁻⁸을 더한 역수다. 두 클래스가 모두 없으면 AUROC를 정의할 수 없다.",
        "","| 모델 | 신호 | n | 오답 AUROC | 0점 AUROC |","|---|---|---:|---:|---:|"]
    for r in t["signal_auc"].itertuples():
        appendix.append(f"| {LABEL[r.tag]} | {r.measure} | {r.n} | {_num(r.miss_auc,1,3)} | {_num(r.zero_auc,1,3)} |")
    appendix+=["","## Endpoint별 최초 오류","",
        "시작과 종료를 별도로 추적했다. 정수 또는 소수 한 자리 양식에서 GT로 반올림 가능한 숫자 문자열을 열거하고, "
        "현재 prefix에서 가능한 완성이 처음 사라진 step을 최초 오류로 뒀다. 소수점과 종료 서식에서도 최초 오류가 생길 수 있다. "
        "이후 step은 제외했다. 반올림 endpoint 불일치와 연속 구간의 tIoU 오답은 서로 다른 사건이다.",
        "",
        "Δtoken은 현재 H₃₀에서 직전 decoding token의 H₃₀를 뺀 값이다. Δnumeric은 같은 경계에서 직전 정답 가능 숫자를 기준으로 삼아 "
        "첫 숫자와 서식을 제외한다. Cpath는 최초 오류의 Δ에서 앞선 정답 가능 step들의 평균 Δ를 뺀 값이다. "
        "양수는 오류 시점의 상대적 상승 폭이 컸다는 뜻이다. 두 값을 모두 계산할 수 있는 경로만 포함했다. "
        "both 행은 영상 내부의 두 endpoint를 먼저 평균했다. 영상 복원 추출 1,000회(seed 42)로 95% 구간을 구했다.",
        "","| 모델 | 기준 | 경계 | 경로 | 영상 | Cpath(nat) [95%] |","|---|---|---|---:|---:|---:|"]
    for r in t["path_contrasts"].itertuples():
        appendix.append(f"| {LABEL[r.tag]} | {r.basis} | {r.side} | {r.paths} | {r.videos} | {_bound(r.mean,r.lo,r.hi,1)} |")
    appendix+=["","오류·유지 step이 함께 있는 경로에서 Δ를 최초 오류 여부, 숫자 역할, 직전 token 종류, 숫자 순서에 회귀했다. "
               "기존 구현대로 경로 평균을 제거하고 경로별 총 가중치를 1로 맞췄다. 영상 군집 표준오차와 t 분포로 95% 구간을 구했다. "
               "오류 계수가 선형 종속으로 식별되지 않으면 NA로 두었다. 다중비교 보정은 하지 않았다.",
               "","| 모델 | 기준 | 경로 | 최초 오류 계수(nat) [95%] |","|---|---|---:|---:|"]
    for r in t["adjusted_paths"].itertuples():
        appendix.append(f"| {LABEL[r.tag]} | {r.basis} | {r.paths} | {_bound(r.beta,r.lo,r.hi,1)} |")
    appendix+=["","## 코드와 원자료","",
        "기존 zero-shot의 `_lib/confidence_overlap.py`, `_lib/token_uncertainty_metrics.py`, "
        "`_lib/timelens_digit_correctness.py`, `_lib/entropy_error_appendix.py`에서 계산 규칙을 확인하고 "
        "GT 길이층, AUROC, entropy, prefix 판정, 경로 보정 함수를 재사용했다. 파일 해시는 검증 기록에 남겼다. "
        "CSV의 tIoU와 비율은 0~1, 차이는 −1~1이다. 위험 집합과 보정 전후의 실제 분모를 분리해 기록했다.",""]
    appendix += [f'- [{name}.csv]({link("metrics/"+name+".csv")})' for name in t]
    write(out/"APPENDIX.md","\n".join(appendix)+"\n")


def _produce(run,out,rows,risk,source):
    t,rules,mixes=analyze(rows,risk)
    for name,data in t.items():
        write(run/"metrics"/(name+".csv"),data.to_csv(index=False,na_rep="NA"))
    figures(run/"figures",t)
    _render(run,out,t,rules,mixes)
    sources=[ZERO/"_lib"/n for n in ("confidence_overlap.py","timelens_digit_correctness.py",
              "token_uncertainty_metrics.py","entropy_error_appendix.py")]
    sources += [OLD_REPORTS/n/"REPORT.md" for n in ("entropy_error","confidence_error")]
    records=dict(passed=True,queries=len(rows)//2,responses=len(rows),risk_steps=len(risk),
                 scoring="continuous tIoU, rounded endpoints as sensitivity",seed=SEED,draws=REPS,
                 quintile_rules=rules,reference_mix={str(k):v for k,v in mixes["stratum"].items()},
                 sources={str(p.relative_to(SHARED)):sha(p) for p in sources},**source)
    save(run/"validation/report.json",records)
    return records


def generate(run,out,split):
    rows,risk,source=_read_source(split)
    return _produce(Path(run),Path(out),rows,risk,source)


def self_test():
    """Synthetic scores and saved step distributions, with no real inference records."""
    rows,risk=[],[]
    for i in range(100):
        for tag in TAGS:
            start=1+i%4
            gt=[start,start+[1,2,3,6,11][i%5]]
            shift=(i%7)-3+int(tag=="epoch_5")
            interval=[max(0,start+shift)+.5,max(0,gt[1]+shift)+.5]
            text=f"The event happens in {interval[0]:.1f} - {interval[1]:.1f} seconds."
            steps=[]
            for j,ch in enumerate(text):
                mass=.1+.85*((i*31+j*7+(tag=="Base")*13)%100)/100
                probs=[mass]+[(1-mass)/29]*29
                h=-math.fsum(p*math.log(p) for p in probs)
                steps.append(dict(piece=ch,offset=[j,j+1],token_id=j,h30=h,top30_probs=probs,entropy=h+.7))
            ix=[list(range(m["start"],m["start"]+len(m["text"].split(".")[0]))) for m in time_matches(text)]
            c=min(1-steps[j]["h30"]/math.log(30) for j in sum(ix,[]))
            h=sum(np.mean([steps[j]["entropy"] for j in a]) for a in ix)/2
            r=dict(tag=tag,sample_key=f"synthetic_{i}",video_id=f"v{i}",gt=gt,interval=interval,
                   duration=30.,ids=list(range(len(steps))),answer=text,failure=None,iou=_iou(interval,gt),
                   confidence=c,c_int=1/(h+1e-8),start_indices=ix[0],end_indices=ix[1],input_hash="fixture")
            v,events=extract(r,steps,i)
            rows.append(v)
            risk.extend(events)
    with tempfile.TemporaryDirectory() as tmp:
        run,out=Path(tmp)/"run",Path(tmp)/"out"
        rec=_produce(run,out,rows,risk,dict(fixture=True))
        tab=pd.read_csv(run/"metrics/quintiles.csv")
        raw=_take(tab,score="continuous",mode="raw")
        need(raw.n.sum()==200 and len(raw)==10,"fixture counts")
        need(np.allclose(raw[SCORES[:5]].sum(axis=1),1) and
             np.allclose(raw[SCORES[:3]].sum(axis=1),raw.miss),"fixture distribution")
        need((out/"REPORT.md").stat().st_size>1000 and (out/"APPENDIX.md").stat().st_size>1000,"text")
        need(len(list((run/"figures").glob("*.pdf")))==len(list((run/"figures").glob("*.png")))==2,"figures")
        need(all(p.stat().st_size>10000 for p in (run/"figures").iterdir()),"small figure")
        need(len(pd.read_csv(run/"metrics/base_paired.csv"))==10,"pairing")
        check=pd.DataFrame([dict(r,confidence=1.) for r in rows if r["tag"]=="Base"])
        need(_bind_quintiles(check)[1]=="average rank","tie fallback")
        print("PASS synthetic CPU analysis",rec["responses"],"responses",rec["risk_steps"],"risk steps")


if __name__=="__main__":
    if sys.argv[1:]!=["--self-test"]:
        raise SystemExit("Use --self-test for synthetic inputs. Use bash run.sh entropy for the final study.")
    self_test()
