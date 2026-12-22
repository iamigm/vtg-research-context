"""Publish completed VTG TimeLens results through the existing, persistent catalog.

The four families share one registry of source paths. Browser-side comparisons
read the original JSONL and actual, validated input records in place. Publishing
another family updates the available pair choices without rerunning inference.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import itertools
import json
import math
import os
import re
import sys
from pathlib import Path
from urllib.parse import quote

import numpy as np

from provenance import ROOT, SHARED, COM, LIB, read, encode, save, sha, write
from confidence_analysis import boot_weights

SHARED_LIB = SHARED / "_lib"
OLD_LIB = SHARED / "vtg-baselines/_lib"
sys.path[:0] = [str(SHARED_LIB),str(OLD_LIB)]
import build_index
import family_catalog
import baseline_view

GT,CONF,ABL,HIST = ("gt_sft","confidence_observation","observation_policy","confidence_error")
DEFAULTS = {GT:("B","GT-SFT"),CONF:("B","U"),ABL:("V","E"),HIST:("B","GT-SFT")}
LABELS = {"B":"B · Base","GT-SFT":"GT-SFT","U":"U · 전역","P":"P · 복제",
          **{f"L{i}":f"L{i} · 지역" for i in range(1,5)},
          "S":"S","V":"S+V","E":"S+E","E_shuffle":"E 셔플","Pa":"Pa · 사후"}
MEDIA = baseline_view.MEDIA
CATALOG = SHARED / "artifacts/maintenance/family_catalog.json"
INDEX = SHARED / "index.html"
BASE = "http://127.0.0.1:8780/"
PILOT = COM / "split_manifest.json"


def require(condition, message):
    if not condition:
        raise ValueError("TimeLens publication: "+str(message))


def run(family,n):
    return ROOT/"artifacts/runs/grounding"/family/"pilot"/str(n)


def out(family,n):
    return ROOT/"results/grounding"/family/"pilot"/str(n)


def marker(family):
    return ROOT/"artifacts/runs/grounding"/family/"overview/web/view_groups.json"


def href(path,base):
    require(path.resolve().is_relative_to(SHARED.resolve()),"asset outside the experiment tree")
    return quote(os.path.relpath(path,base),safe="/")


def lines(path):
    with path.open() as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def _media(samples,location):
    refs = read(MEDIA/"media_manifest.json")
    media = {}
    for sample in samples:
        src = sample["video_path"]
        ref = refs[src]
        name = Path(ref["media"]).name
        mp4 = MEDIA/"media"/name
        require(re.fullmatch(r"[0-9a-f]+\.mp4",name) and ref["source"]==src,src)
        require(ref["codec"]=="h264" and ref["conversion"].startswith("stream copy"),name)
        require(abs(sample["duration"]-ref["duration"])<=.01,name+" duration")
        require(mp4.is_file() and mp4.stat().st_size==ref["size"],name+" media size")
        media[sample["video_id"]] = href(mp4,location)
    require(len(media)==len(samples),"expected one query per video")
    return media


def _match(row,s):
    require(row["video_id"]==s["video_id"] and row["query"]==s["query"] and
            np.allclose(row["gt"],s["span"][0],atol=1e-6,rtol=0) and
            abs(row["duration"]-s["D"])<1e-6,s["sample_key"]+" query/GT/PTS mismatch")


def _iou(row,gt):
    if row.get("failure"):
        return 0.
    start,end = row["interval"]
    overlap = max(0.,min(end,gt[1])-max(start,gt[0]))
    total = end-start+gt[1]-gt[0]-overlap
    require(total>0 and end>start and row.get("eos",True),"unmarked invalid interval")
    return overlap/total


def _measure(a):
    return [float(np.mean(x)*100) for x in (a,a>=.3,a>=.5,a>=.7)]


def _pairs(scores,keys):
    """Paired resampling with fixed video order and seed, also for arbitrary UI pairs."""
    widths,output = {},[]
    for left,right in itertools.combinations(scores,2):
        common = [k for k in keys if k in scores[left] and k in scores[right]]
        n = len(common)
        require(n>0,f"empty comparison {left} / {right}")
        a,b = [np.array([scores[m][k] for k in common],dtype=float) for m in (left,right)]
        if n not in widths:
            widths[n] = boot_weights(n)
        lo,hi = np.percentile((widths[n]@(b-a))*(100/n),[2.5,97.5])
        aa,bb = _measure(a),_measure(b)
        for u,v,base,test,ci in ((left,right,aa,bb,[lo,hi]),(right,left,bb,aa,[-hi,-lo])):
            output.append(dict(left=u,right=v,n=n,values=[[f"{x:.2f}" for x in side] for side in (base,test)],
                               delta=[f"{y-x:+.2f}" for x,y in zip(base,test)],ci=[f"{x:.2f}" for x in ci]))
    return output


def _registry(active,n,location):
    samples = read(PILOT)["test"][:n]
    sample = {s["sample_key"]:s for s in samples}
    require(len(sample)==n,"cohort size")
    files,methods,scores,direct,meta_paths,placebos = {},{}, {},{}, {},{}
    def source(name,path):
        files[name] = dict(path=href(path,location),sha256=sha(path))
    def method(name,source_id):
        methods.setdefault(name,dict(id=name,label=LABELS[name],source=source_id))
        scores.setdefault(name,{})
    def check_input(row,key,c):
        if (key,c) not in meta_paths:
            path = COM/"inputs"/key/(c+".json")
            m = read(path)
            require(m["sample_key"]==key and m["condition"]==c and m["video_id"]==sample[key]["video_id"],
                    f"wrong input identity {key}/{c}")
            require(len(m["time_strings"])==m["frames"]//2==len(m["pair_ids"]) and
                    m["time_strings"]==[f"<{z:.1f} seconds>" for z in m["centers"]],f"bad time labels {key}/{c}")
            meta_paths[key,c] = m["input_hash"]
        require(row["input_hash"]==meta_paths[key,c],f"input digest mismatch {key}/{c}")
    for family in (GT,CONF):
        if family not in active:
            continue
        path = run(family,n)/"evaluation/responses.jsonl"
        source(family,path)
        for row in lines(path):
            if row.get("scope","test").lower() not in ("test","pilot"):
                continue
            key,c = row["sample_key"],row["condition"]
            if key not in sample:
                continue
            _match(row,sample[key])
            tag = row.get("tag","Base")
            if family==GT:
                require(c=="B" and tag in ("Base","epoch_5"),"unexpected GT-SFT test response")
                name = "B" if tag=="Base" else "GT-SFT"
            else:
                require(tag=="Base" and c in ("B","U","P","L1","L2","L3","L4"),"unknown input condition")
                name = c
            check_input(row,key,c)
            require(abs(_iou(row,row["gt"])-row["iou"])<1e-7,"unverified tIoU "+key)
            if (name,key) in direct:
                old = direct[name,key]
                require(name=="B" and methods[name]["source"]!=family and
                        all(old[k]==row[k] for k in ("ids","input_hash","iou","interval","failure")),
                        "inconsistent shared B or repeated row "+key)
                continue
            method(name,family)
            direct[name,key] = row
            scores[name][key] = float(row["iou"])
    if ABL in active:
        path = run(ABL,n)/"evaluation/decisions.jsonl"
        source(ABL,path)
        seen = set()
        for row in lines(path):
            key = row["sample_key"]
            if key not in sample or row.get("scope","test").lower() not in ("test","pilot"):
                continue
            require(key not in seen,"duplicate decision "+key)
            seen.add(key)
            _match(row,sample[key])
            action = row["action"]
            for m in ("S","V","E","E_shuffle","Pa"):
                val = row["scores"].get(m)
                if val is None:
                    continue
                method(m,ABL)
                if m=="Pa":
                    c = "P" if action=="U" else "P_"+action
                    path = COM/"responses/Base"/key/(c+".json")
                    response = read(path)["response"]
                    check_input(response,key,c)
                    require(response["sample_key"]==key and response["condition"]==c,"wrong Pa input")
                    placebos[key] = dict(path=href(path,location),sha256=sha(path))
                else:
                    pred = action if m=="S" else row["decision"][m]
                    require(pred in ("B",action) and (pred,key) in direct,f"absent decision candidate {key}/{m}")
                    response = direct[pred,key]
                require(abs(float(val)-_iou(response,row["gt"]))<1e-7,"mismatched decision score "+key+"/"+m)
                scores[m][key] = float(val)
    require("B" in scores and scores["B"],"B not ready")
    for name in active:
        require(all(k in methods for k in DEFAULTS[name]),"default comparison not ready for "+name)
    return dict(queries=n, order=list(sample), files=files, methods=[methods[k] for k in LABELS if k in methods],
                pairs=_pairs(scores,sample),media=_media(samples,location),placebos=placebos,
                inputs=href(COM/"inputs",location),checked_inputs=len(meta_paths))


def _assets(family,n):
    base,folder = out(family,n),run(family,n)
    def listfiles(exts):
        return [dict(label=p.relative_to(folder).as_posix(),path=href(p,base)) for p in sorted(folder.rglob("*"))
                if p.is_file() and p.suffix.lower() in exts and "validation" not in p.relative_to(folder).parts]
    return dict(family=family,default=list(DEFAULTS[family]),tables=listfiles({".csv"}),
                figures=listfiles({".svg",".png",".pdf"}),registry=href(COM/"viewer"/f"pilot_{n}.json",base))


def generate(family,n):
    """Reuse the baseline viewer's accessible HTML, controls, player, filters and export."""
    require(family in DEFAULTS and n in (96,256),"unsupported scope")
    location = out(family,n)
    for doc in ("REPORT.md","SPECIFICATION.md"):
        require((location/doc).read_text().strip(),doc)
    active = {f for f in DEFAULTS if (out(f,n)/"detail.html").is_file() and marker(f).is_file()} | {family}
    registry = _registry(active,n,location)
    assets = _assets(family,n)
    web = COM/"viewer"
    html = (baseline_view.HTML.replace("pilot 96",f"pilot {n}").replace("전체 96",f"공통 {n}")
            .replace('<div id="answers"></div>','<div id="answers"></div><div id="observation" aria-live="polite"></div>')
            .replace('</main>','<details id="downloads"><summary>결과표와 그림</summary><div id="asset-list"></div></details></main>'))
    js = (OLD_LIB/"baseline_view.js").read_text()
    # Keep the stable baseline interactions and replace its fixed 96-query loader.
    js = js[:js.index("async function loadMethod")] + (LIB/"compare.js").read_text() + "\n" + js[js.index("function setPair"):]
    substitutions = [
      ("cohort.map((row,i)=>","cohort.filter(r=>pair.every(n=>methods[n].byKey.has(r.sample_key))).map((row,i)=>"),
      ("p.left===l&&p.right===r","p.left===methods[l].id&&p.right===methods[r].id"),
      ('for(const m of pair.map(i=>methods[i]))add(m.label+" %",m.values);',
       'if(stats.n!==rows.length)throw Error("공통 query 수가 다릅니다.");$("scores").tHead.rows[0].cells[0].textContent="공통 "+stats.n;pair.forEach((x,i)=>add(methods[x].label,stats.values[i]));'),
      ('add("Δ %p"','add("Δ 점 / %p"'),
      ('+"] %p"','+"]점"'),
      ('"전체 pilot 96 query · 영상 단위 paired bootstrap 5,000회"','"공통 query · 영상 단위 paired bootstrap 2,000회 · seed 42"'),
      ("!filters[f](rows.find(row=>row.sample_key===key))","!rows.some(r=>r.sample_key===key&&filters[f](r))"),
      ('$("links").replaceChildren(link("영상",media),','observe(r);$("links").replaceChildren(link("영상",media),'),
      ("function exportRows(){","async function exportRows(){await resolveCopies(visible);"),
      ('"ref_answer","vs_answer"','"ref_answer","vs_answer","ref_observation","vs_observation","ref_output","vs_output"'),
      ('r.delta,x.answer,y.answer','r.delta,x.answer,y.answer,x.observed,y.observed,x.prediction,y.prediction'),
    ]
    for before,after in substitutions:
        require(js.count(before)==1,"changed upstream comparison script: "+before)
        js = js.replace(before,after)
    style = (OLD_LIB/"baseline_view.css").read_text()+"\n"+(LIB/"compare.css").read_text()
    write(web/"compare.js",js)
    write(web/"compare.css",style)
    save(web/f"pilot_{n}.json",registry)
    source = run(family,n)/"web/sources.json"
    save(source,assets)
    for name,path in (("baseline.js",web/"compare.js"),("baseline.css",web/"compare.css"),("sources.json",source)):
        html = html.replace("@"+name+"@",href(path,location))
    write(location/"detail.html",html)
    save(marker(family),dict(open_in_new_tab=True,report_only_appendix=True))
    return registry,assets


def publish(family,n=256):
    """Publish and check in place. Never spawn or replace a server."""
    path = COM/"publication.lock"
    with path.open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        before = read(CATALOG)
        registry,assets = generate(family,n)
        families = build_index.build(project=ROOT.name)
        unrelated = lambda rows:[f for f in rows if f["project"]!=ROOT.name]
        require(unrelated(families)==unrelated(before["families"]),"unrelated catalog entries changed")
        [entry] = [f for f in families if f["project"]==ROOT.name and f["family"]==family]
        from validate_view import verify
        result = verify(family,n,entry,registry,assets,unrelated(families))
        save(run(family,n)/"validation/viewer.json",result)
        return result


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family",choices=DEFAULTS)
    parser.add_argument("--n",type=int,default=256)
    args=parser.parse_args()
    print(encode(publish(args.family,args.n)))

