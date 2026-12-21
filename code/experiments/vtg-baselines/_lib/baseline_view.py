"""Generate a small per-query comparison using the two evaluation files in place."""
from __future__ import annotations

import json
import math
import os
import re
from pathlib import Path
from urllib.parse import quote

PROJECT = Path(__file__).resolve().parents[1]
SHARED = PROJECT.parent
FAMILY = Path("grounding/gt_sft")
SCOPE = Path("pilot/96")
RESULT = PROJECT / "results" / FAMILY
OUT = RESULT / SCOPE
RUN = PROJECT / "artifacts/runs" / FAMILY / SCOPE
MEDIA = SHARED / "similarity/artifacts/runs/frame_query/cosine_2fps/full/9404"
MODELS = ["Base", "GT-SFT"]


def write(path, data):
    if not path.resolve().is_relative_to(PROJECT):
        raise ValueError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.pending")
    try:
        tmp.write_bytes(data if isinstance(data,bytes) else data.encode())
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=2) + "\n"


def href(path):
    if not path.resolve().is_relative_to(SHARED):
        raise ValueError(path)
    return quote(os.path.relpath(path, OUT), safe="/")


def load_rows(path):
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    assert len(rows) == len(set(r["sample_key"] for r in rows)) == 96, path
    for r in rows:
        assert math.isfinite(r["duration"]) and r["duration"] > 0
        assert len(r["gt"]) == 2 and r["gt"][0] < r["gt"][1], r["sample_key"]
        assert 0 <= r["free"]["iou"] <= 1
    return rows


def sources():
    files = [RUN / "evaluation" / (m + ".jsonl") for m in MODELS]
    base, tuned = map(load_rows, files)
    other = {r["sample_key"]: r for r in tuned}
    catalog = json.loads((MEDIA / "media_manifest.json").read_text())
    media = {}
    for r in base:
        key, video_id = r["sample_key"], r["video_id"]
        assert all(r[k] == other[key][k] for k in ("video_id","query","duration","gt")), key
        assert re.fullmatch(r"[A-Za-z0-9_-]+", video_id)
        source = "/data/video/MR/TimeLens/TimeLens-Bench/videos/charades/" + video_id + ".mp4"
        ref = catalog[source]
        name = Path(ref["media"]).name
        mp4 = MEDIA / "media" / name
        assert re.fullmatch(r"[0-9a-f]+\.mp4", name) and ref["source"] == source
        assert ref["codec"] == "h264" and ref["conversion"].startswith("stream copy")
        assert abs(r["duration"] - ref["duration"]) <= .01, video_id
        assert mp4.is_file() and mp4.stat().st_size == ref["size"], video_id
        media[video_id] = href(mp4)
    return dict(models=MODELS, files=list(map(href,files)), media=media)


def generate():
    index = sources()
    web = RUN / "web"
    page = HTML
    for name, data in (("baseline.css", STYLE), ("baseline.js", SCRIPT), ("sources.json", encode(index))):
        write(web / name, data)
        page = page.replace("@" + name + "@", href(web / name))
    write(OUT / "detail.html", page)
    return index


HTML = r'''<!doctype html>
<html lang="ko" data-experiment-detail data-family-default>
<head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Base와 GT-SFT 구간 비교 · Charades-TimeLens pilot 96 query</title>
<link rel="stylesheet" href="@baseline.css@">
<script defer src="@baseline.js@"></script></head>
<body>
<main id="comparison" data-sources="@sources.json@">
<div class="title"><div><div class="kicker">CHARADES-TIMELENS &nbsp; / &nbsp; PILOT 96 QUERY</div>
<h1>Base와 GT-SFT 구간 비교</h1></div><div id="scope"></div></div>
<p id="status" role="status">평가 결과를 불러오는 중입니다.</p>
<div id="layout" hidden>
<div class="filters">
<label>검색<input type="search" id="search" placeholder="query 또는 video ID" autocomplete="off"></label>
<label>변화<select id="filter">
<option value="all">전체 query</option><option value="gain">IoU 상승</option><option value="loss">IoU 하락</option>
<option value="tie">IoU 동률</option><option value="correct">0.5 기준 교정</option><option value="damage">0.5 기준 훼손</option>
<option value="invalid">무효 응답</option></select></label>
<label>정렬<select id="sort"><option value="original">평가 순서</option><option value="desc">상승 폭 순</option>
<option value="asc">하락 폭 순</option><option value="video">video ID 순</option></select></label>
<div id="count" aria-live="polite"></div><button id="reset" type="button">초기화</button>
</div>
<div class="columns">
<div class="selection">
<div class="pager"><button id="prev" aria-label="이전 query">←</button><strong id="position"></strong>
<button id="next" aria-label="다음 query">→</button></div>
<select id="picker" aria-label="query 선택"></select>
<div class="list-head"><span>video ID · query</span><span>ΔIoU</span></div>
<div id="samples" aria-label="query 목록"></div></div>
<section id="detail">
<div class="row"><span id="id"></span><span id="delta"></span></div>
<h2 id="query" lang="en"></h2>
<video id="video" controls playsinline muted preload="metadata" aria-label="평가 영상"></video>
<div id="videoError" role="alert" hidden>영상을 열 수 없습니다. 아래 원본 영상 링크를 확인하세요.</div>
<div class="row small"><span>막대를 누르면 해당 구간이 재생됩니다.</span><span id="clock"></span></div>
<div id="lanes"></div>
<p class="small" id="hint"></p>
<div id="answers"></div>
<div class="footer"><span class="small">ΔIoU = GT-SFT IoU − Base IoU</span><nav id="links" aria-label="원자료"></nav></div>
</section>
<section id="empty" hidden>조건과 일치하는 query가 없습니다.</section>
</div></div>
</main>
</body></html>'''

STYLE = r'''
#comparison {padding:18px clamp(12px,2vw,28px); max-width:1480px;margin:auto;font-variant-numeric:tabular-nums}
#comparison :is(h1,h2,p){margin:0}
#comparison .title,.row,.footer,.list-head,.pager {display:flex;align-items:center;justify-content:space-between;gap:10px}
#comparison .title,.footer {flex-wrap:wrap}
#comparison .title{margin-bottom:15px}
#comparison h1{font-size:clamp(21px,2vw,26px)}
#comparison h2{font-size:clamp(17px,1.55vw,21px);margin:5px 0 13px}
#scope,.small,.list-head,.kicker,#count,.pager,#id,.filters label,#links {font-size:13px;color:var(--ui-muted)}
.kicker{font-size:11px;letter-spacing:.085em;font-weight:700}
.filters{display:grid;grid-template-columns:minmax(160px,1fr) 160px 150px auto auto;align-items:end;gap:12px;margin-bottom:14px}
.filters label{display:grid;gap:3px}
#comparison :is(select,input,button:not(.sample,.track)){height:38px;padding:5px 11px;font-size:14px;min-width:0}
#count{line-height:38px}
.columns{display:grid;grid-template-columns:minmax(250px,27%) minmax(0,1fr);gap:17px;align-items:start}
.selection,#detail,#empty{background:var(--ui-surface);padding:17px;min-width:0;border:1px solid var(--ui-line);border-radius:12px}
.selection{padding:10px;position:sticky;top:8px}
#samples{max-height:calc(100vh - 275px);min-height:165px;overflow:auto;overscroll-behavior:contain;scrollbar-gutter:stable}
#comparison .sample{display:block;width:100%;height:auto;border-color:transparent;padding:9px 10px;text-align:left;background:transparent}
#comparison .sample:hover,#comparison .sample[aria-current=true]{background:var(--ui-soft)}
#comparison .sample[aria-current=true]{border-color:var(--ui-accent)}
.sample b{font-size:13px}.snippet{display:block;font-size:13px;line-height:1.5;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.positive{color:#126549}.negative{color:#ae4126}
#delta,.change{font-size:14px;font-weight:700}
.list-head{padding:10px;border-bottom:1px solid var(--ui-line)}
#picker{display:none}
#video{display:block;width:100%;height:clamp(190px,36vh,370px);background:#141918;border-radius:9px;object-fit:contain}
#comparison #videoError {color:#a83920}
#clock{white-space:nowrap}
.row.small{margin:8px 0 4px}
#lanes{--time:0%}
.lane{display:grid;grid-template-columns:70px minmax(30px,1fr) 108px 52px;align-items:center;gap:10px;min-height:34px;font-size:14px}
.lane span:nth-child(n+3){text-align:right}
.axis{font-size:12px;color:var(--ui-muted);min-height:21px}
.ticks{display:flex;justify-content:space-between}
#comparison button.track{position:relative;display:block;height:22px;padding:0;background:#edf1ef;border:0;border-radius:4px;overflow:hidden}
.track i{position:absolute;inset-block:0;pointer-events:none}
.track .bar{background:var(--color);inset-block:3px;border-radius:2px}
.track .ghost{background:#ccdbd1}
.track .head{left:var(--time);width:2px;background:#1f2825}
#comparison #hint{margin:6px 0 13px}
.answer{display:grid;grid-template-columns:78px minmax(0,1fr);gap:6px;padding:8px 0;border-top:1px solid var(--ui-line);font-size:14px;overflow-wrap:anywhere}
.answer small{display:block;color:var(--ui-muted)}
.footer{border-top:1px solid var(--ui-line);margin-top:6px;padding-top:9px}
#links{display:flex;flex-wrap:wrap;gap:12px}
@media(max-width:850px){
 .columns{grid-template-columns:minmax(0,1fr);gap:10px}
 .filters{grid-template-columns:1fr 1fr auto;gap:6px}
 .filters label:first-child{grid-column:span 2}
 .filters label:nth-child(2){grid-row:2;grid-column:1}
 .filters label:nth-child(3){grid-row:2;grid-column:2}
 .filters #count{grid-row:1;grid-column:3;text-align:center}
 .selection{position:static;display:flex;flex-direction:row-reverse;align-items:center;gap:7px}
 #picker{display:block;min-width:0;flex:1}
 #samples,.list-head{display:none}
 .pager{gap:6px;white-space:nowrap}
 #detail{padding:13px}
 #video{height:clamp(160px,31vh,310px)}
}
@media(max-width:540px){
 #comparison{padding:10px}
 #comparison .title{gap:2px;margin-bottom:8px}
 #comparison :is(select,input,button:not(.sample,.track)){padding:3px 6px;font-size:13px;height:34px}
 .filters{margin-bottom:8px}
 .lane{grid-template-columns:48px minmax(26px,1fr) 82px 41px;gap:5px;min-height:30px;font-size:12px}
 .axis{font-size:11px}
 .small,.answer,#id,.pager,#links,#delta,.filters label,#count,#scope{font-size:12px}
 .answer{grid-template-columns:55px minmax(0,1fr)}
 .selection{padding:6px}
 .ticks span:nth-child(2){display:none}
}
'''

SCRIPT = r'''
"use strict";
const $=id=>document.getElementById(id);
const score=n=>n.toFixed(3), sign=n=>(n>0?"+":"")+score(n);
const clip=x=>Math.max(0,Math.min(1,x));
const stamp=t=>Number(t.toFixed(2)).toString();
const color=d=>d>0?"positive":d<0?"negative":"";
const video=$("video");
let data,rows,visible,current,stopAt,pending;
const filters={all:()=>true,gain:r=>r.delta>0,loss:r=>r.delta<0,tie:r=>!r.delta,
  correct:r=>r.a<.5&&r.b>=.5,damage:r=>r.a>=.5&&r.b<.5,invalid:r=>r.outputs.some(o=>o.failure)};
const sorters={original:(a,b)=>a.i-b.i,desc:(a,b)=>b.delta-a.delta,asc:(a,b)=>a.delta-b.delta,video:(a,b)=>a.video_id.localeCompare(b.video_id)};
function el(tag,text,cls){
 const node=document.createElement(tag);
 if(text!=null)node.textContent=text;
 if(cls)node.className=cls;
 return node;
}
function link(text,path){
 const node=el("a",text);
 node.href=path;node.target="_blank";node.rel="noopener";return node;
}
async function read(path){
 const url=new URL(path,document.baseURI);
 if(url.origin!==location.origin)throw Error("잘못된 원자료 경로");
 const res=await fetch(url,{cache:"no-cache"});
 if(!res.ok)throw Error("HTTP "+res.status);
 return res.text();
}
async function init(){
 data=JSON.parse(await read($("comparison").dataset.sources));
 const [base,tuned]=await Promise.all(data.files.map(async path=>(await read(path)).trim().split(/\r?\n/).filter(Boolean).map(line=>JSON.parse(line))));
 const others=new Map(tuned.map(r=>[r.sample_key,r.free]));
 if(others.size!==96||base.length!==96)throw Error("평가 자료 96개가 모두 필요합니다.");
 rows=base.map((r,i)=>{
  const outputs=[r.free,others.get(r.sample_key)];
  const [a,b]=outputs.map(o=>o.iou);
  return {...r,i,a,b,delta:Math.abs(b-a)<=1e-10?0:b-a,outputs,words:[r.query,r.video_id,r.sample_key].join(" ").toLowerCase()};
 });
 $("scope").textContent=Object.keys(data.media).length+"개 영상 · "+rows.length+"개 query · "+(rows.length*2)+"개 응답";
 $("status").hidden=true;$("layout").hidden=false;
 restore();document.body.dataset.ready="true";
 addEventListener("hashchange",restore);
}
function restore(){
 const h=new URLSearchParams(location.hash.slice(1));
 $("search").value=h.get("q")||"";
 $("filter").value=Object.hasOwn(filters,h.get("filter"))?h.get("filter"):"all";
 $("sort").value=Object.hasOwn(sorters,h.get("sort"))?h.get("sort"):"original";
 refresh(h.get("sample"));
}
function sync(){
 const h=new URLSearchParams();
 if(current)h.set("sample",current.sample_key);
 if($("filter").value!=="all")h.set("filter",$("filter").value);
 if($("sort").value!=="original")h.set("sort",$("sort").value);
 if($("search").value)h.set("q",$("search").value);
 history.replaceState(null,"","#"+h);
 window.dispatchEvent(new Event("rollout:context"));
}
function refresh(key){
 const q=$("search").value.trim().toLowerCase();
 visible=rows.filter(r=>filters[$("filter").value](r)&&r.words.includes(q)).sort(sorters[$("sort").value]);
 $("count").textContent=visible.length+" / "+rows.length;
 $("samples").replaceChildren(...visible.map((r,i)=>{
  const button=el("button",null,"sample"),top=el("span",null,"row");
  top.append(el("b",r.video_id),el("span",sign(r.delta),"change "+color(r.delta)));
  button.append(top,el("span",r.query,"snippet"));button.title=r.query;button.onclick=()=>select(i);
  return button;
 }));
 $("picker").replaceChildren(...visible.map((r,i)=>new Option(r.video_id+" · "+r.query,String(i))));
 select(Math.max(0,visible.findIndex(r=>r.sample_key===key)));
}
function select(i){
 const previous=current;
 current=visible[i];
 $("detail").hidden=!current;$("empty").hidden=!!current;
 $("picker").disabled=!current;
 $("prev").disabled=!current||i===0;$("next").disabled=!current||i>=visible.length-1;
 $("position").textContent=(current?i+1:0)+" / "+visible.length;
 if(previous!==current){video.pause();stopAt=pending=null;}
 if(!current){delete $("detail").dataset.sample;sync();return;}
 $("picker").value=String(i);
 const list=$("samples");
 Array.from(list.children).forEach((b,j)=>b.setAttribute("aria-current",String(i===j)));
 const a=list.children[i].getBoundingClientRect(),b=list.getBoundingClientRect();
 if(a.top<b.top)list.scrollTop+=a.top-b.top;
 if(a.bottom>b.bottom)list.scrollTop+=a.bottom-b.bottom;
 if(previous!==current)render();
 sync();
}
function render(){
 const r=current,d=r.duration,media=data.media[r.video_id];
 $("detail").dataset.sample=r.sample_key;
 $("id").textContent=r.video_id+" · "+r.sample_key.split("_").pop()+" · "+stamp(d)+"초";
 $("query").textContent=r.query;
 $("delta").textContent="ΔIoU "+sign(r.delta);$("delta").className=color(r.delta);
 $("videoError").hidden=true;video.src=media;
 const axis=el("div",null,"lane axis"),ticks=el("div",null,"ticks");
 for(const t of [0,d/2,d])ticks.append(el("span",t.toFixed(1)));
 axis.append(el("span","조건"),ticks,el("span","구간 (초)"),el("span","IoU"));
 $("lanes").replaceChildren(axis);$("answers").replaceChildren();
 const bar=(v,cls)=>{
   const item=el("i",null,cls);
   item.style.left=clip(v[0]/d)*100+"%";
   item.style.width=Math.max(0,clip(v[1]/d)-clip(v[0]/d))*100+"%";
   return item;
 };
 [{interval:r.gt},...r.outputs].forEach((o,i)=>{
  const label=i?data.models[i-1]:"GT",v=o.interval,track=el("button",null,"track"),line=el("div",null,"lane");
  const range=v?v.map(stamp).join("–"):"—";
  track.setAttribute("aria-label",label+" "+range+"초 재생");
  track.style.setProperty("--color",["#22684e","#6388c4","#af602a"][i]);
  track.append(bar(r.gt,"ghost"));
  if(v&&!o.failure&&v[0]>=0&&v[0]<d&&v[1]>v[0]){
   track.append(bar(v,"bar"));track.onclick=()=>play(v);
  }else track.disabled=true;
  track.append(el("i",null,"head"));
  line.append(el("b",label),track,el("span",range),el("span",i?score(o.iou):"—"));
  $("lanes").append(line);
  if(i){
    const answer=el("div",null,"answer"),value=el("div",o.answer||"응답 없음");
    const reason={parse:"파싱 실패",nonpositive:"종료가 시작 이하",truncated:"EOS 미도달"};
    const warnings=[reason[o.failure],o.over?"영상 길이 초과":""].filter(Boolean);
    if(warnings.length)value.append(el("small",warnings.join(" / ")));
    answer.append(el("b",label),value);$("answers").append(answer);
  }
 });
 $("hint").textContent="옅은 띠는 GT입니다. "+(r.outputs.some(o=>o.over)?"막대만 영상 길이에 맞춰 잘랐습니다.":"");
 $("links").replaceChildren(link("영상",media),...data.files.map((path,i)=>link(data.models[i]+" JSONL",path)));
 progress();
}
function progress(){
 if(!current)return;
 const t=video.currentTime||0;
 $("clock").textContent=t.toFixed(1)+" / "+current.duration.toFixed(1)+"초";
 $("lanes").style.setProperty("--time",clip(t/current.duration)*100+"%");
 if(stopAt!=null&&t>=stopAt&&!video.seeking){
  const end=stopAt;stopAt=null;video.pause();
  if(end<video.duration&&t-end>.02)video.currentTime=end;
 }
}
function play(v){
 if(video.readyState<1){pending=v;video.preload="auto";return;}
 pending=null;stopAt=Math.min(video.duration,v[1]);video.currentTime=Math.min(video.duration,v[0]);
 video.play().catch(e=>{if(e.name!=="AbortError")stopAt=null;});
}
video.addEventListener("loadedmetadata",()=>{if(pending)play(pending);progress();});
video.addEventListener("timeupdate",progress);
video.addEventListener("error",()=>{$("videoError").hidden=false;});
$("prev").onclick=()=>select(Number($("picker").value)-1);
$("next").onclick=()=>select(Number($("picker").value)+1);
$("picker").onchange=()=>select(Number($("picker").value));
$("search").oninput=$("filter").onchange=$("sort").onchange=()=>refresh(current?.sample_key);
$("reset").onclick=()=>{$("search").value="";$("filter").value="all";$("sort").value="original";refresh();};
init().catch(err=>{$("status").hidden=false;$("status").textContent="결과를 열지 못했습니다. "+err.message;console.error(err);});
'''
