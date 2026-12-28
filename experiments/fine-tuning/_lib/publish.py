"""Verified comparison for one frozen Val/Test holdout study, served on the shared catalog."""
from __future__ import annotations

import fcntl
import itertools
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import quote

import numpy as np

from provenance import ROOT, SHARED, COM, LIB, read, save, sha, write
from confidence_analysis import boot_weights

SHARED_LIB = SHARED / "_lib"
SHARED_TOOLS = SHARED / "_shared/timelens/_lib"
sys.path[:0] = [str(SHARED_LIB),str(SHARED_TOOLS)]
import build_index
import family_catalog
import baseline_view

FAMILY = "zero-shot-gt-sft"
COMPARISON = "method-comparison"
from presentation import LABELS, CORE, BASELINES, group, display_order
MEDIA = baseline_view.MEDIA
CATALOG = SHARED / "artifacts/maintenance/family_catalog.json"
INDEX = SHARED / "index.html"
BASE = "http://127.0.0.1:8780/"
def require(condition, message):
    if not condition:
        raise ValueError("TimeLens publication: "+str(message))


def marker(family):
    return ROOT/"artifacts/runs/charades-timelens"/family/"overview/web/view_groups.json"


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
    total = max(end,gt[1])-min(start,gt[0])
    require(total>0 and end>start and row.get("eos",True),"unmarked invalid interval")
    return overlap/total


def _measure(a):
    return [float(np.mean(x)*100) for x in (a,a>=.3,a>=.5,a>=.7)]


def _pairs(scores,keys,draw_counts=None):
    """Paired resampling with fixed video order and seed, also for arbitrary UI pairs."""
    widths,output = {},[]
    draw_counts=draw_counts or {}
    for left,right in itertools.combinations(scores,2):
        common = [k for k in keys if k in scores[left] and k in scores[right]]
        n = len(common)
        require(n>0,f"empty comparison {left} / {right}")
        a,b = [np.array([scores[m][k] for k in common],dtype=float) for m in (left,right)]
        draws=max(draw_counts.get(k,2000) for k in (left,right))
        if (n,draws) not in widths:
            widths[n,draws]=boot_weights(n,draws=draws)
        lo,hi = np.percentile((widths[n,draws]@(b-a))*(100/n),[2.5,97.5])
        aa,bb = _measure(a),_measure(b)
        for u,v,base,test,ci in ((left,right,aa,bb,[lo,hi]),(right,left,bb,aa,[-hi,-lo])):
            output.append(dict(left=u,right=v,n=n,values=[[f"{x:.2f}" for x in side] for side in (base,test)],
                               delta=[f"{y-x:+.2f}" for x,y in zip(base,test)],ci=[f"{x:.2f}" for x in ci]))
            if draws!=2000:output[-1]["bootstrap_draws"]=draws
    return output


def followups(run,scope,sample,check_input,register):
    """Accept complete results only after checking the locked sample and shared inputs."""
    cfg=read(run/'metadata/run.json')
    path=COM/'fine_tuning_methods.json'
    entries=read(path)['methods'] if path.exists() else []
    seen=set(LABELS)
    for item in entries:
        name=item['id']
        require(re.fullmatch(r'[a-z][a-z0-9_-]+',name) and name not in seen,'duplicate or invalid method ID')
        seen.add(name)
        if name in BASELINES:
            require(item.get('control') and item.get('baseline')==group(name),'invalid baseline registration')
        require(item['label'].strip() and item['label'] not in LABELS.values(),'descriptive method label required')
        require(set(item['splits']) and set(item['splits'])<={'val','test'},'invalid registered split')
        if scope not in item['splits']:continue
        folder=(ROOT/item['run']).resolve()
        require(folder.is_relative_to((ROOT/'artifacts/runs').resolve()),'unknown run directory')
        run_cfg=read(folder/'metadata/run.json')
        require(all(run_cfg[k]==cfg[k] for k in ('split_sha256','model','revision')),'split or base model mismatch')
        require(run_cfg['run_id']==item['run_id'],'different training run')
        if item.get('format') in ('image_reasoning','frozen_reasoner','frozen_reasoner_val','proposal_guided_image_reasoning','free_single_grid','belief_update'):
            if item['format']=='belief_update':
                from belief_update.board import checked_projection
            elif item['format']=='free_single_grid':
                from free_single_grid.board import checked_projection
            elif item['format']=='proposal_guided_image_reasoning':
                from proposal_guided_image_reasoning.board import checked_projection
            elif item['format']=='frozen_reasoner_val':
                from image_reasoning_frozen.interim_board import checked_projection
            elif item['format']=='frozen_reasoner':
                from image_reasoning_frozen.view import checked_projection
            else:
                from image_reasoning.view import checked_projection
            path,values=checked_projection(item,scope,list(sample.values()),folder)
            register(item,path,values)
            continue
        if item.get('format')=='timestamp_policy':
            src=folder/'evaluation'/scope
            path=(src/item['files'][scope]).resolve()
            require(path.is_relative_to(src.resolve()),'invalid policy path')
            gate=read(folder/'metadata/scored.json')
            require(gate['complete'] and sha(path)==item['splits'][scope]==gate['outputs'][str(path.relative_to(folder))],
                    'policy output digest mismatch')
            from voi.report import check_evaluation
            import cohort
            rows=check_evaluation(path,list(sample.values()),{k:cohort.load_plan(s) for k,s in sample.items()},item['method'])
            require(all(r['scope']==scope and r['method']==item['method'] and
                        r['epoch']==(0 if item.get('control') else run_cfg['epochs']) for r in rows),'wrong policy checkpoint')
            register(item,path,{r['sample_key']:r['iou'] for r in rows})
            continue
        path=folder/'evaluation'/scope/'responses.jsonl'
        require(sha(path)==item['splits'][scope],'response hash changed')
        condition=item['condition']
        require(condition in ('B','U'),'expected initial or uniformly extended frames')
        values={}
        for row in lines(path):
            if (row['tag'],row['condition'])!=(item['tag'],condition):continue
            key=row['sample_key']
            require(row['scope']==scope and key in sample and key not in values,'unexpected or repeated query')
            _match(row,sample[key])
            check_input(row,key,condition)
            require(abs(_iou(row,row['gt'])-row['iou'])<1e-7,'unverified tIoU')
            values[key]=float(row['iou'])
        require(set(values)==set(sample),'incomplete follow-up cohort')
        register(item,path,values)


def _registry(run,location,scope,samples):
    n = len(samples)
    sample = {s["sample_key"]:s for s in samples}
    require(n>0 and len(sample)==n,"wrong "+scope+" size")
    files,methods,scores,direct,meta_paths = {},{}, {},{}, {}
    def source(name,path):
        files[name] = dict(path=href(path,location),sha256=sha(path))
    def method(name,source_id):
        methods.setdefault(name,dict(id=name,label=LABELS[name],source=source_id,group=group(name),primary=name in CORE))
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
    path = run/"evaluation"/scope/"responses.jsonl"
    source("responses",path)
    for row in lines(path):
        key,c,tag = row["sample_key"],row["condition"],row["tag"]
        require(key in sample,scope+" response outside split "+key)
        _match(row,sample[key])
        if tag=="Base":
            require(c in ("B","U","P","L1","L2","L3","L4"),"unknown input condition")
            name = c
        elif tag=="epoch_5" and c in ("B","U"):
            name = "GT-SFT-"+c
        else:
            require(scope=="val" and c=="B" and tag in ("epoch_1","epoch_2","epoch_3","epoch_4"),
                    "unexpected adapter "+tag+"/"+c)
            name = tag+"-B"
        check_input(row,key,c)
        require(abs(_iou(row,row["gt"])-row["iou"])<1e-7,"unverified tIoU "+key)
        require((name,key) not in direct,"duplicate response "+key+"/"+name)
        method(name,"responses")
        direct[name,key] = row
        scores[name][key] = float(row["iou"])
    required = {"B","U","P","GT-SFT-B","GT-SFT-U","L1","L2","L3","L4"}
    require(required <= scores.keys() and all(set(v)==set(sample) for v in scores.values()),"incomplete baseline")
    def register(item,path,values):
        name=item['id']
        require(item['label'] not in [m['label'] for m in methods.values()],'duplicate method label')
        source_id="trained_"+name
        source(source_id,path)
        methods[name]=dict(id=name,label=item['label'],source=source_id,group=group(name) if name in BASELINES else ("추가 대조군" if item.get("control") else "후속 실험"),
                           tag=item.get('tag'),condition=item.get('condition'),run_id=item['run_id'],primary=True,
                           policy=item.get('method') if item.get('format') in ('timestamp_policy','image_reasoning','frozen_reasoner','frozen_reasoner_val','proposal_guided_image_reasoning','free_single_grid','belief_update') else None,
                           family=Path(item['run']).parts[-3],control=item.get('control',False))
        if item.get('format')=='image_reasoning' and item.get('control'):
            methods[name]['group']='Zero-shot'
            methods[name]['baseline']=True
        if item.get('bootstrap_draws'):
            methods[name]['bootstrap_draws']=int(item['bootstrap_draws'])
        scores[name]=values
    followups(run,scope,sample,check_input,register)
    ordered=[methods[k] for k in display_order(methods)]
    for m in ordered:
        m.setdefault('baseline',m['id'] in BASELINES or m['id'].startswith('epoch_'))
    # A fresh baseline which actually differs from the prior result stays with Zero-shot.
    ordered.sort(key=lambda m:0 if m['group']=='Zero-shot' else 1 if m['baseline'] else 2)
    return dict(scope=scope,queries=n,default=["B","GT-SFT-B"],order=list(sample),files=files,
                methods=ordered,pairs=_pairs(scores,sample,{m["id"]:m.get("bootstrap_draws",2000) for m in ordered}),
                media=_media(samples,location),inputs=href(COM/"inputs",location),
                checked_inputs=len(meta_paths))


def _assets(folder,base):
    def published(p):
        rel=p.relative_to(folder)
        if rel.parts[0]=="figures":
            return True
        if rel.parts[0]!="metrics":
            return False
        if len(rel.parts)==2:
            return rel.stem in {"gt_quarters","gt_focus_queries","gt_focus_matrix","gt_focus_contrasts",
                                "greedy_totals","generation_cost","sampling_queries","sampling_summary"}
        return rel.parent.name in ("confidence","baseline") or rel.name=="gt_sft_training.csv"
    def listfiles(exts):
        return [dict(label=p.relative_to(folder).as_posix(),path=href(p,base)) for p in sorted(folder.rglob("*"))
                if p.is_file() and p.suffix.lower() in exts and published(p)]
    return dict(tables=listfiles({".csv"}),figures=listfiles({".svg",".png",".pdf"}),
                registry=href(folder/"web/registry.json",base))


def render(run,location,split):
    n = len(split["test"])
    require(run.name==location.name==str(n),"pilot count mismatch")
    for doc in ("REPORT.md","SPECIFICATION.md"):
        require((location/doc).read_text().strip(),doc)
    require(not {s["video_id"] for s in split["test"]}&{s["video_id"] for s in split["val"]},
            "overlapping Val and Test")
    registry = {scope:_registry(run,location,scope,split[scope]) for scope in ("test","val")}
    assets = _assets(run,location)
    web = run/"web"
    html = (baseline_view.HTML.replace("pilot @count@",f"pilot {n}").replace("전체 @count@",f"공통 {n}")
            .replace('<div id="scope"></div>','<div class="split-row"><label>분할 <select id="split" aria-label="분할"></select></label><div id="scope"></div></div>')
            .replace('<div id="answers"></div>','<div id="answers"></div><div id="method-traces"></div><div id="observation" aria-live="polite"></div>')
            .replace('</main>','<details id="downloads"><summary>결과표와 그림</summary><div id="asset-list"></div></details></main>'))
    html = (html.replace('<div id="layout" hidden>',(LIB/'presentation/comparison.html').read_text()+'<div id="layout" hidden>')
            .replace('<h1>Charades-TimeLens <span>', '<h1>Charades-TimeLens <span id="scope-count">')
            .replace('구간 비교</title>','Fine-tuning 비교</title>'))
    js = (SHARED_TOOLS/"baseline_view.js").read_text()
    js = js[:js.index("async function loadMethod")] + (LIB/"compare.js").read_text() + "\n" + js[js.index("function setPair"):]
    if any(m.get('bootstrap_draws') for d in registry.values() for m in d['methods']):
        html=html.replace("95% 구간은 영상 단위 paired bootstrap 2,000회로 계산했습니다.",
           "95% 구간은 영상 단위 paired bootstrap으로 계산합니다. Free Image Reasoning이나 Proposal-Guided Image Reasoning이 포함된 비교는 5,000회, 그 밖의 비교는 2,000회를 사용합니다.")
        js=js.replace('paired bootstrap 2,000회 · seed 42','paired bootstrap "+(stats.bootstrap_draws||2000).toLocaleString("en-US")+"회 · seed 42')
    substitutions = [
      ('if(!h.has("ref")&&!h.has("vs"))setPair(0,1);',
       'if((!h.has("ref")&&!h.has("vs"))||[h.get("ref"),h.get("vs")].some(x=>["S","V","E","Pa","E_shuffle"].includes(x)))setPair(byId("B"),byId("GT-SFT-B"));'),
      ('const table=$("scores").tBodies[0];','drawBoard(stats);const table=$("scores").tBodies[0];'),
      ('if(pair[0]!==0||pair[1]!==1){','if(methodMode)h.set("method",methods[pair[0]].id);else {'),
      ('el("span",sign(r.delta),"change "+color(r.delta))','el("span",methodMode?score(r.a):sign(r.delta),"change "+(methodMode?"":color(r.delta)))'),
      ('const flip=filters.correct(r)?','if(methodMode){$("delta").textContent="tIoU "+score(r.a);$("delta").className="";}else {const flip=filters.correct(r)?'),
      ('$("delta").className=color(r.delta);','$("delta").className=color(r.delta);}'),
      (' progress();\n}', ' showTraces(r);progress();\n}'),
      ('const h=new URLSearchParams();','const h=new URLSearchParams();if(data.scope==="val")h.set("split","val");'),
      ('"charades-timelens_"+a.id','"charades-timelens_"+data.scope+"_"+a.id'),
      ('const header=["sample_key"','const header=["split","sample_key"'),
      ('return [r.sample_key,r.video_id','return [data.scope,r.sample_key,r.video_id'),
      ("cohort.map((row,i)=>","cohort.filter(r=>pair.every(n=>methods[n].byKey.has(r.sample_key))).map((row,i)=>"),
      ("p.left===l&&p.right===r","p.left===methods[l].id&&p.right===methods[r].id"),
      ('for(const m of pair.map(i=>methods[i]))add(m.label+" %",m.values);',
       'if(stats.n!==rows.length)throw Error("공통 query 수가 다릅니다.");$("scores").tHead.rows[0].cells[0].textContent="공통 "+stats.n;pair.forEach((x,i)=>add(methods[x].label,stats.values[i]));'),
      ('add("Δ %p"','add("Δ 점 / %p"'),
      ('+"] %p"','+"]점"'),
      ("!filters[f](rows.find(row=>row.sample_key===key))","!rows.some(r=>r.sample_key===key&&filters[f](r))"),
      ('$("links").replaceChildren(link("영상",media),','observe(r);$("links").replaceChildren(link("영상",media),'),

      ('"ref_answer","vs_answer"','"ref_answer","vs_answer","ref_observation","vs_observation","ref_output","vs_output","reference_name","candidate_name"'),
      ('r.delta,x.answer,y.answer','r.delta,x.answer,y.answer,observationName(x.observed),observationName(y.observed),observationName(x.prediction),observationName(y.prediction),a.label,b.label'),
      ('$("layout").hidden=true;$("status").hidden=false;', '$("layout").hidden=true;$("board").hidden=true;$("status").hidden=false;'),
      ('$("layout").hidden=false;$("status").hidden=true;', '$("layout").hidden=false;$("board").hidden=false;$("status").hidden=true;'),
    ]
    for before,after in substitutions:
        require(js.count(before)==1,"changed upstream comparison script: "+before)
        js = js.replace(before,after)
    style = (SHARED_TOOLS/"baseline_view.css").read_text()+"\n"+(LIB/"compare.css").read_text()
    from presentation.player import configure
    html,js,style=configure(html,js,style)
    save(web/"registry.json",registry)
    source = web/"sources.json"
    save(source,assets)
    comparison=location.parents[2]/COMPARISON/"pilot"/str(n)
    board_web=run.parents[2]/COMPARISON/"pilot"/str(n)/"web"
    # Both pages have the same depth. The signed method registry stays in one place.
    require(href(source,location)==href(source,comparison),"registry paths differ")
    code=(LIB/"baseline_detail.js").read_text()+"\n"+(LIB/"board_details.js").read_text()
    js=js.replace("async function init(){",code+"\nasync function init(){")
    js=js.replace('el("span","IoU")','el("span","tIoU")').replace("옅은 띠는 GT입니다.","옅은 녹색은 GT, 진한 막대는 왼쪽 이름과 같은 색의 구간, 검은 선은 재생 위치입니다.")
    js=js.replace('"교정 @0.5 · "','"교정 @0.5, "').replace('"훼손 @0.5 · "','"훼손 @0.5, "')
    js=js.replace('r.video_id+" · "+r.sample_key.split("_").pop()+" · "+stamp(d)+"초"','r.video_id+" ("+stamp(d)+"초)"')
    def output(page,dest,assets,code,css):
        write(assets/"compare.js",code)
        write(assets/"compare.css",css)
        for name,path in (("baseline.js",assets/"compare.js"),("baseline.css",assets/"compare.css"),("sources.json",source)):
            page=page.replace("@"+name+"@",href(path,dest))
        write(dest/"detail.html",page)
    # The baseline entry has one method selector, one timeline and single-method CSV.
    single=html[:html.index('<section id="board"')]+html[html.index('<div id="layout" hidden>'):]
    single=single.replace('<main id="comparison"','<main id="comparison" data-view="method"')
    single=single.replace('Fine-tuning 비교</title>','Zero-shot / GT-SFT</title>')
    single=single.replace('Charades-TimeLens <span id="scope-count">','<span id="method-title">Zero-shot</span> <span id="scope-count">')
    single=single.replace('<span class="key ref">기준</span>','<span class="key ref">방법</span>').replace('aria-label="기준 방법"','aria-label="방법과 frame sampling"')
    single=single.replace('<button id="swap"','<button hidden id="swap"').replace('<label><span class="key test">비교</span>', '<label hidden><span class="key test">비교</span>')
    single=single.replace('<table id="scores"','<p id="method-note"></p><table id="scores"').replace('pilot 전체 지표와 차이','전체 지표')
    single=single.replace('<div class="row small"><span>Δ = 비교 − 기준</span><span id="ci"></span></div>','')
    single=single.replace('IoU 변화로 필터링','tIoU로 필터링').replace('변화 필터','tIoU 필터').replace('>ΔIoU</span>','>tIoU</span>')
    output(single,location,web,js,style)
    board=html.replace('<section id="board"','<details id="aggregate"><summary>전체 방법의 성능표와 CSV</summary><section id="board"').replace('<div id="layout" hidden>','</details><div id="layout" hidden>')
    board=board.replace("Charades-TimeLens <span id=\"scope-count\">","Method Comparison <span id=\"scope-count\">").replace('Fine-tuning 비교</title>','Method Comparison</title>')
    board=board.replace("결과표와 그림","Zero-shot / GT-SFT 결과표와 그림")
    if any(m.get('family')=='free-single-grid' for m in registry['test']['methods']):
        still=LIB/'free_single_grid'
        js=(still/'dialogue.js').read_text()+'\n'+js
        style+='\n'+(still/'dialogue.css').read_text()
        board=board.replace('Free Image Reasoning이나 Proposal-Guided Image Reasoning이 포함된 비교는',
                            'Free Image Reasoning, Proposal-Guided Image Reasoning, Free Single, Free Grid 중 하나라도 포함된 비교는')
    if any(m.get('policy')=='BeliefUpdate' for m in registry['test']['methods']):
        belief=LIB/'belief_update'
        js=(belief/'dialogue.js').read_text()+'\n'+js
        style+='\n'+(belief/'view.css').read_text()
        board=board.replace('Free Single, Free Grid 중 하나라도 포함된 비교는',
                            'Free Single, Free Grid, BeliefUpdate 중 하나라도 포함된 비교는')
    dialogue=LIB/"proposal_guided_image_reasoning"
    output(board,comparison,board_web,(dialogue/"dialogue.js").read_text()+"\n"+js,style+"\n"+(dialogue/"dialogue.css").read_text())
    from comparison_report import render_report
    render_report(registry,comparison,board_web,href)
    for family in (FAMILY,COMPARISON):
        save(marker(family),dict(open_in_new_tab=True,report_only_appendix=True))
    return registry,assets


def generate(run,out,split):
    """Register this single completed family and verify the existing 8780 service."""
    run,out = Path(run),Path(out)
    with (COM/"publication.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        before = read(CATALOG)
        registry,assets = render(run,out,split)
        families = build_index.build(project=ROOT.name)
        unrelated = lambda rows:[f for f in rows if f["project"]!=ROOT.name]
        require(unrelated(families)==unrelated(before["families"]),"unrelated catalog entries changed")
        [entry] = [f for f in families if f["project"]==ROOT.name and f["family"]==FAMILY]
        from report_downloads import export
        export(entry,out)
        [board] = [f for f in families if f["project"]==ROOT.name and f["family"]==COMPARISON]
        board_out=out.parents[2]/COMPARISON/"pilot"/out.name
        export(board,board_out)
        from validate_view import verify
        result = verify(board_out,split,board,registry,assets,unrelated(families))
        save(run/"validation/viewer.json",result)
        return result

