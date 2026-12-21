"""Build the pilot's per-query viewer from completed observations, without inference.

All browser URLs are relative to the detail document. Stream-copy media and the
original evaluation JSONL stay in place. No video, predictions or source paths
are embedded in the small navigation manifest.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from urllib.parse import quote

from report import ROOT, OUT, R, MODELS, read, lines, keyed, require, save

EXPERIMENTS = ROOT.parent
SHARED = EXPERIMENTS / "similarity/artifacts/runs/frame_query/cosine_2fps/full/9404"


def href(path):
    target = path.resolve()
    require(target.is_relative_to(EXPERIMENTS.resolve()), "asset outside server root")
    return quote(os.path.relpath(target, OUT.resolve()), safe="/")


def shared_videos(samples):
    """Check source identity, H.264 stream copies, lengths, and served paths."""
    catalog = read(SHARED / "media_manifest.json")
    media = {}
    for key, sample in samples.items():
        entry = catalog[sample["video_path"]]
        name = Path(entry["media"]).name
        require(re.fullmatch(r"[0-9a-f]+\.mp4", name), f"unexpected media name for {key}")
        path = SHARED / "media" / name
        require(entry["source"] == sample["video_path"] and entry["codec"] == "h264" and
                entry["conversion"].startswith("stream copy") and
                abs(entry["duration"] - sample["duration"]) <= .01 and
                path.is_file() and path.stat().st_size == entry["size"], f"media mismatch for {key}")
        media[key] = href(path)
    return media


def sources():
    require(read(R / "validation/report.json", {}).get("complete"), "finish report validation first")
    samples = keyed(read(R / "metadata/split_manifest.json")["eval"])
    require(len(samples) == 96, "expected pilot96")
    cases = keyed(read(R / "metadata/plan.json")["cases"])
    require(set(cases) <= set(samples), "unrecognized intervention")
    vocab = read(Path(read(R / "metadata/config.json")["model"]) / "tokenizer.json")["model"]["vocab"]
    tokens = {str(i): s for s, i in vocab.items() if re.fullmatch(r"[0-9.]+", s)}
    index = {"models": MODELS, "media": shared_videos(samples), "tokens": {}, "files": {}}

    def register(name, path, expect):
        records = keyed(lines(path))
        require(set(records) == set(expect), f"incomplete observations in {path.name}")
        if not records:
            return
        for key, row in records.items():
            sample = samples[key]
            require(row["video_id"] == sample["video_id"] and row["query"] == sample["query"],
                    f"mismatched input for {key}")
            if "candidates" in row:
                for action in row["action_ids"]:
                    index["tokens"][str(action)] = tokens[str(action)]
        index["files"][name] = href(path)

    register("rollout", R / "rollouts/eval.jsonl", samples)
    for model in MODELS:
        register("eval/" + model, R / "evaluation" / f"{model}.jsonl", samples)
        register("mechanism/" + model, R / "mechanism" / f"{model}.jsonl", cases)
    return index


def generate():
    data = sources()
    web = R / "web"
    page = HTML.replace("@THEME@", href(EXPERIMENTS / "_lib/experiment_theme.css"))
    for name in ("style.css", "detail.js", "sources.json"):
        page = page.replace("@" + name + "@", href(web / name))
    save(web / "style.css", STYLE)
    save(web / "detail.js", SCRIPT)
    save(web / "sources.json", json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    save(OUT / "detail.html", page)
    return {"detail": "detail.html", "queries": len(data["media"]), "sources": len(data["files"]),
            "models": len(MODELS), "media": "similarity full/9404 H.264 stream copy"}


HTML = r'''<!doctype html>
<html lang="ko" data-experiment-detail>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>시작 시각 분기 · Charades-TimeLens pilot 96 query</title>
<link data-experiment-theme rel="stylesheet" href="@THEME@">
<link rel="stylesheet" href="@style.css@">
<script defer src="@detail.js@"></script>
</head>
<body>
<main id="viewer" data-sources="@sources.json@">
  <div class="page-top">
    <div><div class="kicker">CHARADES-TIMELENS &nbsp; / &nbsp; PILOT 96 QUERY</div>
    <h1>시작 시각 선택과 종료 예측</h1></div>
    <div class="pair"><span>비교 기준</span>
      <strong>Branch-RFT − Branch-SFT</strong><small>ΔIoU · %p</small></div>
  </div>
  <div id="status" role="status">평가 기록을 불러오는 중입니다.</div>
  <div class="layout" id="layout" hidden>
    <aside id="browse">
      <div class="tools">
        <label for="search" class="browse-title"><b>Query 탐색</b><span id="total"></span></label>
        <input id="search" type="search" placeholder="영상 ID 또는 query 검색" autocomplete="off">
        <select id="filter" aria-label="비교 결과와 진단 필터"></select>
        <select id="picker" aria-label="Query 이동"></select>
      </div>
      <div id="samples" aria-label="Query 목록"></div>
    </aside>
    <div id="empty" class="surface" hidden><h2>조건에 맞는 query가 없습니다.</h2>
      <button id="reset">검색 조건 지우기</button></div>
    <div id="detail" hidden>
      <div class="surface">
        <div class="title-row"><div id="identity"></div>
          <div class="steps"><button id="prev" aria-label="이전 query">← 이전</button>
          <span id="at"></span><button id="next" aria-label="다음 query">다음 →</button></div>
        </div>
        <h2 id="query" lang="en"></h2>
        <div class="comparison">
          <div class="screen">
            <video id="video" aria-label="원본 영상, 음성 제외" muted playsinline controls preload="metadata"></video>
            <div class="caption"><span>원본 영상 · 음성 제외</span><output id="clock"></output></div>
            <div id="videoError" role="alert" hidden>영상을 재생하지 못했습니다. 구간과 수치는 아래에서 확인할 수 있습니다.</div>
          </div>
          <div id="timing">
            <div class="score-row"><b>자유 생성</b><span id="delta"></span></div>
            <div id="lanes"></div>
            <div class="caption"><span>구간을 누르면 해당 시각부터 재생합니다.</span>
              <span id="quality"></span></div>
          </div>
        </div>
        <details id="raw"><summary>모델별 원문과 생성 상태</summary><div id="answers"></div></details>
      </div>
      <div class="surface diagnostic">
        <nav class="tabs" aria-label="선택 query 진단">
          <button data-tab="branch" aria-controls="panel">분기 선택</button>
          <button data-tab="forced" aria-controls="panel">시작 고정</button>
          <button data-tab="mechanism" aria-controls="panel">영상 개입</button>
        </nav>
        <div id="panel"></div>
      </div>
      <div class="foot">GT는 평가용 정답 구간입니다. IoU는 예측과 GT의 교집합 길이를 합집합 길이로 나눈 값입니다.
        수치가 클수록 일치도가 높습니다. Δ는 반올림하기 전 두 IoU의 차이입니다.</div>
    </div>
  </div>
</main>
</body>
</html>
'''


STYLE = r'''
#viewer {
  --line:var(--ui-line); --paper:var(--ui-surface); --muted:var(--ui-muted);
  --accent:var(--ui-accent); --soft:var(--ui-soft); --ink:var(--ui-ink);
  --gain:#126349; --harm:#ae4234;
  max-width:1630px; padding:22px clamp(14px,2.2vw,38px) 36px;
  margin:0 auto; font-size:14px; font-variant-numeric:tabular-nums;
  word-break:keep-all; overflow-wrap:anywhere;
}
#viewer h1,#viewer h2,#viewer h3,#viewer p { margin:0 }
#viewer h1 { font-size:clamp(22px,2.1vw,28px); letter-spacing:-.04em }
#viewer h2 { font-size:clamp(18px,1.8vw,23px); letter-spacing:-.02em; line-height:1.45; margin:10px 0 18px }
#viewer h3 { font-size:16px; margin:0 0 6px }
#viewer button,#viewer select,#viewer input { color:var(--ink); padding:6px 10px; font-size:13px; line-height:1.5 }
#viewer button:hover:enabled { border-color:var(--accent); background:var(--soft) }
#viewer :is(button,input,select) { min-height:34px }
#viewer :is(.page-top,.pair,.steps,.title-row,.browse-title,.caption,.score-row,#identity,.tabs,.tag-row,.subhead,.panel-head) {
  display:flex; align-items:center; gap:8px; flex-wrap:wrap
}
#viewer :is(.page-top,.title-row,.browse-title,.caption,.score-row,.panel-head) { justify-content:space-between }
#viewer .page-top { margin-bottom:16px }
#viewer .kicker { color:var(--accent); font-size:11px; font-weight:750; letter-spacing:.12em; margin-bottom:2px }
#viewer .pair { font-size:13px; color:var(--muted) }
#viewer .pair strong { color:var(--ink) }
#viewer :is(.pair small,.chip,#at,.caption,#total,.hint,summary,.foot,#videoError,.quiet) { font-size:12px; color:var(--muted) }
#viewer .pair small,#viewer .chip { display:inline-block; font-weight:600; border-radius:6px; padding:3px 7px; background:#edf1f0 }
#viewer #status { padding:32px; text-align:center }
#viewer .layout { display:grid; grid-template-columns:245px minmax(0,1fr); align-items:start; gap:16px }
#viewer :is(#detail,.comparison>*,#panel,.screen,.surface) { min-width:0 }
#viewer :is(.surface,#browse) { border:1px solid var(--line); border-radius:14px; background:var(--paper) }
#viewer .surface { padding:clamp(14px,1.5vw,22px) }
#viewer #browse { position:sticky; top:12px; overflow:hidden; display:flex; flex-direction:column; max-height:calc(100dvh - 26px) }
#viewer .tools { display:grid; min-width:0; gap:8px; padding:14px; background:var(--paper); border-bottom:1px solid var(--line) }
#viewer .tools :is(input,select) { width:100%; min-width:0 }
#viewer #picker { display:none }
#viewer #samples { overflow:auto; overscroll-behavior:contain; scrollbar-width:thin; min-height:0 }
#viewer button.sample { width:100%; display:block; text-align:left; padding:12px 14px; border:0; border-bottom:1px solid var(--line); border-radius:0 }
#viewer button.sample[aria-current=true] { background:var(--soft); box-shadow:inset 3px 0 0 var(--accent) }
#viewer .sample .topline { display:flex; align-items:center; justify-content:space-between; gap:8px; margin-bottom:4px }
#viewer .sample .snippet { display:-webkit-box; -webkit-box-orient:vertical; -webkit-line-clamp:2; overflow:hidden; color:var(--muted); line-height:1.5 }
#viewer :is(.sample b,#identity b) { letter-spacing:.025em }
#viewer .steps button { padding:4px 9px; min-height:30px; font-size:12px }
#viewer #at { min-width:42px; text-align:center }
#viewer .gain { color:var(--gain) }
#viewer .harm,#viewer #videoError { color:var(--harm) }
#viewer .chip.gain { background:#e1f1e9 }
#viewer .chip.harm { background:#ffebe5 }
#viewer #identity b { color:var(--accent) }
#viewer .comparison { display:grid; grid-template-columns:minmax(240px, .92fr) minmax(420px,1.45fr); gap:clamp(15px,2vw,28px); align-items:start }
#viewer video { width:100%; max-height:420px; aspect-ratio:16/10; display:block; border-radius:9px; background:#101a18; object-fit:contain }
#viewer .caption { margin-top:7px; gap:4px }
#viewer .score-row { font-size:14px; margin-bottom:6px; gap:5px }
#viewer .lane { display:grid; grid-template-columns:82px minmax(65px,1fr) 94px 55px; align-items:center; gap:7px; min-height:34px; font-size:12px }
#viewer .lane>span:nth-child(3),#viewer .lane>span:last-child { text-align:right }
#viewer .lane>span:nth-child(3) { white-space:nowrap; font-size:11.5px }
#viewer .lane .name { font-weight:650; letter-spacing:-.015em }
#viewer .lane.axis { min-height:25px; color:var(--muted); font-size:11px }
#viewer .axis-ticks { display:flex; justify-content:space-between; align-items:center }
#viewer .lane.ground { margin-bottom:4px; padding-bottom:5px; border-bottom:1px solid var(--line) }
#viewer .lane .track { height:22px; min-height:0; position:relative; display:block; width:100%; overflow:hidden; padding:0; border:0; border-radius:4px;
 background:repeating-linear-gradient(to right,#f1f4f2 0,#f1f4f2 calc(25% - 1px),#dce5de calc(25% - 1px),#dce5de 25%) }
#viewer button.track:hover:enabled { box-shadow:0 0 0 1px var(--accent) }
#viewer .track .ghost,#viewer .track .segment { position:absolute; top:0; height:100%; min-width:1px }
#viewer .track .ghost { background:#20373018; border-inline:1px dashed #445e5570 }
#viewer .track .segment { top:5px; height:12px; border-radius:3px; background:var(--color) }
#viewer .track .now { position:absolute; top:0; bottom:0; left:var(--playhead,0%); width:1.5px; background:#142c22; box-shadow:0 0 0 1px #ffffff70 }
#viewer .track:disabled { opacity:1 }
#viewer #raw { margin-top:14px; padding-top:10px; border-top:1px solid var(--line) }
#viewer summary { cursor:pointer; width:fit-content; font-weight:600; color:var(--accent) }
#viewer details[open] summary { margin-bottom:8px }
#viewer .diagnostic { margin-top:14px; padding-top:0 }
#viewer .tabs { gap:16px; border-bottom:1px solid var(--line); margin-bottom:15px }
#viewer button[data-tab] { padding:13px 2px 11px; font-size:14px; font-weight:650; color:var(--muted); background:none; border-radius:0; border:0; border-bottom:3px solid transparent }
#viewer button[data-tab][aria-pressed=true] { color:var(--accent); border-bottom-color:var(--accent) }
#viewer #panel p { font-size:13px; color:var(--muted); margin:5px 0 10px; max-width:95ch }
#viewer .tag-row { margin:8px 0 13px }
#viewer .subhead { margin:17px 0 8px }
#viewer .scroller { overflow-x:auto; max-width:100%; margin:7px 0 12px; scrollbar-width:thin; border:1px solid var(--line); border-radius:8px }
#viewer table { border-collapse:collapse; width:100%; font-size:12.5px; text-align:right; white-space:nowrap }
#viewer :is(th,td) { padding:7px 10px; border-bottom:1px solid var(--line) }
#viewer th { font-size:12px; font-weight:600; color:#496357; background:#f2f6f3 }
#viewer td { color:var(--ink) }
#viewer tr:last-child td { border-bottom:0 }
#viewer :is(th,td):first-child,#viewer td.text { text-align:left }
#viewer .row-header { font-weight:650; color:var(--ink) }
#viewer td.text { white-space:normal; min-width:180px }
#viewer .spark { display:block; min-width:60px; background:linear-gradient(90deg,#e5eee9 var(--p),transparent var(--p)); border-radius:3px; padding:2px 4px }
#viewer .spark.picked { background:linear-gradient(90deg,#cbe6d6 var(--p),#f4faf6 var(--p)); color:var(--gain); font-weight:750; box-shadow:inset 0 0 0 1px #80b59a }
#viewer .jump { border:0; color:var(--accent); background:none; padding:0 2px; min-height:0; text-decoration:underline; text-underline-offset:3px; font-size:inherit; white-space:nowrap }
#viewer .subtle { color:var(--muted); font-size:11px }
#viewer .notice { padding:14px; border-radius:8px; background:var(--soft); color:var(--ink); font-size:13px; margin:8px 0 }
#viewer code { font-size:12px; font-family:ui-monospace,monospace }
#viewer .foot { padding:12px 4px 0; max-width:110ch }
#viewer .matrices { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:10px; margin:12px 0 }
#viewer .matrix { padding:10px 12px; border:1px solid var(--line); border-radius:9px; min-width:0 }
#viewer .matrix-grid { display:grid; grid-template-columns:24px 1fr 1fr; gap:3px; margin-top:6px; text-align:center; align-items:center; font-size:12px }
#viewer .matrix-grid b { padding:7px 1px; border-radius:4px; font-weight:600; min-width:0 }
#viewer .late { background:#dceee5; color:#184d3a }
#viewer .early { background:#e8eefb; color:#354d87 }
#viewer .zero { background:#f2f4f3 }
@media(max-width:1220px){
  #viewer .layout { grid-template-columns:210px minmax(0,1fr) }
  #viewer .matrices { grid-template-columns:repeat(2,minmax(0,1fr)) }
}
@media(max-width:1010px){
  #viewer .layout { grid-template-columns:minmax(0,1fr); gap:12px }
  #viewer #browse { position:static; max-height:none }
  #viewer .tools { display:grid; grid-template-columns:130px minmax(0,1fr) minmax(0,1fr) minmax(0,1.4fr); padding:10px; border:0 }
  #viewer #picker { display:block }
  #viewer #samples { display:none }
}
@media(max-width:795px){
  #viewer .comparison { grid-template-columns:minmax(0,1fr) }
  #viewer .tools { grid-template-columns:repeat(2,minmax(0,1fr)) }
  #viewer .tools .browse-title { grid-column:1/-1 }
  #viewer #picker { grid-column:1/-1 }
  #viewer video { aspect-ratio:16/9; max-height:315px }
  #viewer .pair { font-size:12px; gap:6px }
  #viewer .page-top { margin-bottom:10px }
  #viewer .steps { gap:4px }
}
@media(max-width:525px){
  #viewer { padding:12px 9px 25px }
  #viewer .surface { padding:12px }
  #viewer .diagnostic { padding-top:0 }
  #viewer .lane { grid-template-columns:72px minmax(40px,1fr) 79px 43px; gap:4px; font-size:11px }
  #viewer .lane>span:nth-child(3) { font-size:10.5px }
  #viewer .lane.axis { font-size:10px }
  #viewer .tabs { gap:12px }
  #viewer button[data-tab] { font-size:13px }
  #viewer .matrices { gap:6px }
  #viewer .matrix { padding:7px }
  #viewer .matrix-grid { grid-template-columns:18px 1fr 1fr; font-size:11px }
  #viewer .caption,#viewer .chip { font-size:11px }
}
@media(max-width:360px){
  #viewer .matrices { grid-template-columns:1fr }
  #viewer .lane { grid-template-columns:66px minmax(40px,1fr) 75px 39px }
  #viewer .lane .name { letter-spacing:-.04em }
}
'''


SCRIPT = r'''
"use strict";
const $ = id => document.getElementById(id);
const esc = s => String(s ?? "").replace(/[&<>"']/g, x => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[x]);
const fix = (x,n=2) => Number.isFinite(x) ? x.toFixed(n) : "—";
const sign = (x,n=2) => (x > 0 ? "+" : "") + fix(x,n);
const pct = (x,n=1) => Number.isFinite(x) ? fix(100*x,n)+"%" : "—";
const outcome = x => x > 1e-10 ? "gain" : x < -1e-10 ? "harm" : "";
const diff = x => `<b class="${outcome(x)}">${sign(100*x)}%p</b>`;
const time = n => Number.isFinite(n) ? String(+n.toFixed(2)) : "—";
const span = v => v ? time(v[0])+"–"+time(v[1]) : "—";
const clip = x => Math.max(0, Math.min(1, x));
const chip = (s,cls="") => `<span class="chip ${cls}">${esc(s)}</span>`;
const label = m => `<b class="row-header">${esc(m)}</b>`;
const table = (headers, rows) => `<div class="scroller" tabindex="0"><table><thead><tr>${headers.map(s=>"<th scope=\"col\">"+s+"</th>").join("")}</tr></thead>
<tbody>${rows.map(row=>"<tr>"+row.map((s,i)=>"<td>"+s+"</td>").join("")+"</tr>").join("")}</tbody></table></div>`;
const textcell = str => `<div style="text-align:left;white-space:normal;min-width:155px">${esc(str)}</div>`;
const jump = v => v && v[0] >= 0 && v[0] < current.roll.duration && v[1] > v[0] ?
  `<button class="jump" data-seek="${v[0]}" data-end="${v[1]}" title="원본 구간 재생">${span(v)}</button>` : span(v);
const reason = c => ({nonpositive:"비양수 구간",parse:"파싱 실패",truncated:"EOS 미도달"})[c.failure] || c.failure ||
  (c.over ? "영상 길이 초과" : c.clock ? "clock 형식" : "정상");
const toggle = (flag,yes,no) => flag ? yes : no;
const colors = ["#244537","#87968e","#6275ae","#b87338","#16816a"];
const video = $("video");
let models, index, records, subset, current, filters, tab, stopAt=null, pending=null;

async function response(path) {
  const url = new URL(path,document.baseURI);
  if (url.origin !== location.origin) throw Error("외부 경로는 읽을 수 없습니다.");
  const res = await fetch(url,{cache:"no-cache"});
  if (!res.ok) throw Error("HTTP "+res.status+" · "+url.pathname.split("/").pop());
  return res;
}
async function load() {
  index = await (await response($("viewer").dataset.sources)).json();
  models = index.models;
  const data = Object.fromEntries(await Promise.all(Object.entries(index.files).map(async ([name,url])=>{
    const text = await (await response(url)).text();
    const rows = text.trim().split(/\r?\n/).filter(Boolean).map(line=>JSON.parse(line));
    return [name,new Map(rows.map(r=>[r.sample_key,r]))];
  })));
  records = Object.entries(index.media).map(([key,media],i)=>{
    const roll=data.rollout.get(key);
    const ev=models.map(m=>data["eval/"+m].get(key));
    const mech=models.map(m=>data["mechanism/"+m]?.get(key));
    const a=ev[2].free.iou,b=ev[3].free.iou;
    return {i,key,media,roll,ev,mech,a,b,d:b-a,words:[key,roll.video_id,roll.query].join(" ").toLowerCase()};
  });
  filters=[
    ["all","전체 query",r=>true],
    ["gain","IoU 상승",r=>outcome(r.d)==="gain"],
    ["harm","IoU 하락",r=>outcome(r.d)==="harm"],
    ["tie","IoU 동률",r=>!outcome(r.d)],
    ["recover","0.5 기준 회복",r=>r.a<.5 && r.b>=.5],
    ["lost","0.5 기준 이탈",r=>r.a>=.5 && r.b<.5],
    ["branch","분기 비교 가능",r=>!!r.ev[0].branch],
    ["change","후보 선택 차이",r=>r.ev[2].branch?.selected!==r.ev[3].branch?.selected],
    ["forced","시작 고정 가능",r=>!!r.ev[0].forced],
    ["mechanism","영상 개입 대상",r=>!!r.mech[0]],
    ["issue","실패 또는 길이 초과",r=>r.ev.some(x=>x.free.failure || x.free.over)]
  ];
  $("filter").replaceChildren(...filters.map(([id,name,test])=>new Option(name+" · "+records.filter(test).length,id)));
  $("layout").hidden=false; $("status").hidden=true;
  restore();
  window.addEventListener("hashchange",restore);
  document.body.dataset.ready="true";
}
function restore() {
  const hash = new URLSearchParams(location.hash.slice(1));
  $("search").value=hash.get("q") || "";
  $("filter").value=filters.some(f=>f[0]===hash.get("filter")) ? hash.get("filter") : "all";
  tab=["branch","forced","mechanism"].includes(hash.get("tab")) ? hash.get("tab") : "branch";
  refresh(hash.get("sample"));
}
function sync() {
  const hash=new URLSearchParams();
  if (current) hash.set("sample",current.key);
  if ($("filter").value!=="all") hash.set("filter",$("filter").value);
  if ($("search").value) hash.set("q",$("search").value);
  if (tab!=="branch") hash.set("tab",tab);
  history.replaceState(null,"","#"+hash);
  window.dispatchEvent(new Event("rollout:context"));
}
function refresh(prefer) {
  const query=$("search").value.trim().toLowerCase();
  const predicate=filters.find(x=>x[0]===$("filter").value)[2];
  subset=records.filter(r=>predicate(r) && r.words.includes(query));
  $("total").textContent=subset.length+" / "+records.length;
  $("samples").innerHTML=subset.map((r,i)=>`<button class="sample" data-i="${i}">
    <span class="topline"><b>${esc(r.roll.video_id)}</b> ${diff(r.d)}</span>
    <span class="snippet" lang="en">${esc(r.roll.query)}</span></button>`).join("");
  $("picker").replaceChildren(...subset.map((r,i)=>new Option(`${r.roll.video_id} · ${sign(100*r.d)}%p · ${r.roll.query}`,String(i))));
  $("picker").disabled=!subset.length;
  select(Math.max(0,subset.findIndex(r=>r.key===prefer)));
}
function select(i) {
  const changed=current!==subset[i];
  current=subset[i];
  $("detail").hidden=!current; $("empty").hidden=!!current;
  if (changed) { video.pause(); stopAt=null; pending=null; }
  if (!current) { delete $("detail").dataset.sample; sync(); return; }
  $("detail").dataset.sample=current.key;
  $("picker").value=String(i);
  $("at").textContent=(i+1)+" / "+subset.length;
  $("prev").disabled=i===0; $("next").disabled=i===subset.length-1;
  const list=$("samples");
  list.querySelectorAll("button").forEach((node,k)=>node.setAttribute("aria-current",String(i===k)));
  const active=list.children[i];
  if (list.clientHeight && active) {
    const box=active.getBoundingClientRect(), frame=list.getBoundingClientRect();
    if (box.top<frame.top) list.scrollTop+=box.top-frame.top;
    if (box.bottom>frame.bottom) list.scrollTop+=box.bottom-frame.bottom;
  }
  if (changed) showVideo();
  showPanel(); sync();
}
function showVideo() {
  const {roll:r,ev,d,media,i}=current;
  $("identity").innerHTML=`<b>${esc(r.video_id)}</b> ${chip("No. "+String(i+1).padStart(2,"0"))} ${chip(fix(r.duration)+"초")}`;
  $("query").textContent=r.query;
  $("identity").title=current.key;
  $("videoError").hidden=true; $("raw").open=false;
  video.src=media;
  $("delta").innerHTML="ΔIoU &nbsp;"+diff(d);
  $("lanes").innerHTML=`<div class="lane axis"><span>조건</span>
    <div class="axis-ticks"><span>0</span><span>${fix(r.duration/2,1)}</span><span>${fix(r.duration,1)}</span></div><span>구간 (초)</span><span>IoU</span></div>`
    +[{interval:r.gt}, ...ev.map(e=>e.free)].map((v,j)=>{
      const name=j ? models[j-1] : "GT", iv=v.interval;
      const range=pair=>`left:${clip(pair[0]/r.duration)*100}%;width:${100*Math.max(0,clip(pair[1]/r.duration)-clip(pair[0]/r.duration))}%`;
      const valid=iv && !v.failure && iv[1]>iv[0] && iv[0]>=0 && iv[0]<r.duration;
      const attr=valid ? `data-seek="${iv[0]}" data-end="${iv[1]}"` : "disabled";
      const hint=esc(name+" · "+span(iv)+"초"+(j ? " · "+reason(v) : ""));
      return `<div class="lane ${j ? "" : "ground"}"><span class="name">${name}</span>
        <button class="track" ${attr} title="${hint}" aria-label="${hint}">
          <i class="ghost" style="${range(r.gt)}"></i>${valid ? `<i class="segment" style="${range(iv)};--color:${colors[j]}"></i>` : ""}<i class="now"></i>
        </button><span title="${hint}">${span(iv)}${v.failure || v.over ? '<b class="harm"> *</b>' : ""}</span>
        <span>${j ? pct(v.iou) : "—"}</span></div>`;
    }).join("");
  const issues=ev.some(x=>x.free.over || x.free.failure);
  $("quality").textContent=issues ? "* 생성 상태 확인 · 막대만 영상 길이로 제한" : "옅은 띠는 GT 구간";
  $("answers").innerHTML=table(["조건","자유 생성 원문","EOS","생성 상태"],ev.map((r,i)=>[
    label(models[i]),textcell(r.free.answer),r.free.eos ? "도달" : "미도달",esc(reason(r.free))]));
  progress();
}
function progress() {
  if (!current) return;
  const t=video.currentTime || 0, duration=current.roll.duration;
  $("clock").textContent=fix(t)+" / "+fix(duration)+"초";
  $("lanes").style.setProperty("--playhead",clip(t/duration)*100+"%");
  if (stopAt!==null && t>=stopAt && !video.seeking) {
    const limit=stopAt; stopAt=null; video.pause();
    if (t>limit+.02 && limit<video.duration) video.currentTime=limit;
  }
}
function playSegment(begin,end) {
  if (video.readyState<1) { pending=[begin,end]; video.preload="auto"; return; }
  pending=null; stopAt=Math.min(end,video.duration);
  video.currentTime=Math.min(begin,video.duration);
  video.play().catch(err=>{
    if (err.name!=="AbortError") {
      stopAt=null;
      $("videoError").textContent="구간으로 이동했습니다. 영상에서 재생을 눌러 주세요.";
      $("videoError").hidden=false;
    }
  });
}
video.addEventListener("loadedmetadata",()=>{ if (pending) playSegment(...pending); progress(); });
video.addEventListener("timeupdate",progress);
video.addEventListener("play",()=>{ $("videoError").hidden=true; });
video.addEventListener("error",()=>{
  $("videoError").textContent="영상 재생에 실패했습니다. 구간과 수치는 계속 확인할 수 있습니다.";
  $("videoError").hidden=false;
});
video.addEventListener("pause",()=>{ if (!video.seeking) stopAt=null; });
video.addEventListener("pointerdown",()=>{ stopAt=null; pending=null; });


function action(id) {
  if (id==null) return "—";
  const token=index.tokens[String(id)];
  return token ? `<b>“${esc(token)}”</b> <span class="subtle">#${id}</span>` : "#"+id;
}
function branchPanel() {
  const {roll:r,ev}=current, candidates=r.candidates, diagnostic=ev[0].branch;
  const max=Math.max(...candidates.map(c=>c.iou));
  let html=`<div class="panel-head"><h3>Base의 deterministic rollout</h3>
    ${chip("후보 "+candidates.length+"개")}</div>
    <p>첫 행은 greedy입니다. 나머지 행은 같은 prefix에서 시작 시각의 한 token을 바꾼 뒤 greedy로 완성했습니다. 후보 수집 후 GT로 IoU를 계산했습니다.</p>`;
  if (r.position!=null) html+=`<div class="tag-row">${chip("생성 위치 "+(r.position+1))}
    ${r.roles.map(s=>chip(s)).join("")}<span class="quiet">prefix IDs &nbsp;<code>${r.prefix_ids.join(" ")}</code></span></div>`;
  html+=table(["선택지","Token","Base 확률","후보 구간 (초)","IoU","상태","Base 응답"],candidates.map((c,j)=>[
    label(j===0 ? "Greedy" : "대안 "+j),action(r.action_ids[j]),pct(r.probs[j],2),c.failure ? span(c.interval) : jump(c.interval),
    Math.abs(c.iou-max)<=1e-9 && diagnostic ? `<b class="gain">${pct(c.iou)} ★</b>` : pct(c.iou),
    esc(reason(c)),textcell(c.answer)]));
  if (!diagnostic) {
    const why=candidates.length>1 ? "후보 간 IoU 차이가 0.000001 이하입니다." :
      (r.reason==="unparsed_start" ? "시작 시각을 파싱하지 못했습니다." : "선택 가능한 다른 시작 token이 없습니다.");
    return html+`<div class="notice">${why} 이 query는 분기 선택 비교에서 제외했습니다.</div>`;
  }
  html+=`<h3 class="subhead">같은 후보 집합에서의 선택</h3>
    <p>앞 표의 Base 확률은 전체 어휘 기준입니다. 아래는 후보 안에서 다시 계산한 확률입니다. 테두리는 후보 안에서 선택한 행동, ★는 Base 응답의 최고 IoU를 뜻합니다. 1위가 동률이면 후보 안에서는 첫 항목을, 전체 어휘에서는 token ID가 가장 작은 항목을 선택합니다.</p>`;
  html+=table(["조건",...r.action_ids.map((id,j)=>action(id)+(diagnostic.best_indices.includes(j) ? " ★" : "")),
    "최고 IoU 확률 합","전체 어휘 1위","후보 순위 변화","KL"],ev.map(({branch:b},i)=>[
      label(models[i]),...b.probs.map((p,j)=>`<span class="spark ${b.action_ids[j]===b.selected ? "picked" : ""}" style="--p:${100*p}%">${pct(p,2)}</span>`),
      pct(b.best_mass,2),action(b.full_argmax)+(b.full_in ? (b.full_argmax!==b.selected ? " · 동률" : "") : " · 후보 밖"),
      i===0 ? "기준" : b.top_changed ? "1위 변경" : b.rank_changed ? "순위 변경" : "유지",fix(b.kl,5)]));
  html+=`<p>KL은 고정된 prefix와 후보에서 계산한 KL(Base ∥ 현재)입니다. 값이 클수록 Base와 확률 분포가 다릅니다. 자유 생성에서는 prefix나 후속 응답도 달라질 수 있습니다.</p>`;
  return html;
}
function jumpFilter(id,text) {
  return `<button data-filter="${id}">${text}</button>`;
}
function forcedPanel() {
  const {roll:r,ev}=current;
  if (!ev[0].forced) return `<h3>시작 시각을 고정한 종료 예측</h3>
    <p>GT 종료 이전의 서로 다른 시작 시각 2개가 필요합니다. 같은 구분자 token을 쓰는 유효한 쌍이 없어 이 query는 제외했습니다.</p>
    ${jumpFilter("forced","시작 고정이 가능한 query 보기")}`;
  let output=`<h3>시작 시각을 고정한 종료 예측</h3><p>같은 시작 시각과 구분자까지 강제한 뒤 모델이 종료를 생성합니다.
    절대오차는 |예측 종료 − GT 종료|이며 작을수록 좋습니다. GT 종료는 <b>${time(r.gt[1])}초</b>입니다.</p>`;
  for (const key of ["near","far"]) {
    const pair=ev[0].forced[key];
    output+=`<div class="subhead"><b>${key==="near" ? "Near" : "Far"} · 시작 ${time(pair.start)}초</b>
      ${chip("GT 시작과 "+time(Math.abs(r.gt[0]-pair.start))+"초 차이")}</div>`;
    output+=table(["조건","생성 구간 (초)","종료 (초)","종료 − GT (초)","절대오차 (초)","원문"],ev.map((e,i)=>{
      const x=e.forced[key];
      return [label(models[i]),x.failure ? esc(reason(x)) : jump(x.interval),fix(x.end),
        x.end==null ? "—" : sign(x.end-r.gt[1]),fix(x.mae),textcell(x.answer)];
    }));
    output+=`<div class="quiet">고정 prefix IDs &nbsp; <code>${pair.prefix.join(" ")}</code></div>`;
  }
  return output;
}
function mechanismPanel() {
  const {mech:ms}=current, sample=ms[0];
  if (!sample) return `<h3>영상 위치와 시작 시각의 2×2 개입</h3>
    <p>이 query에는 2×2 개입 기록이 없습니다. 시간 정렬과 순서·반복 단서를 기준으로 평가 전용 표본을 따로 골랐습니다.</p>
    ${records.some(r=>r.mech[0]) ? jumpFilter("mechanism","영상 개입 대상만 보기") : ""}`;
  const original=sample.original_index, layers=sample.layers;
  let output=`<h3>영상 위치와 시작 시각의 2×2 개입</h3>
    <p>V0은 이른 영상, V1은 늦은 영상입니다. 열 s0과 s1은 각 영상의 GT 시작 시각을 강제합니다. 위 플레이어는 원본만 재생합니다.</p>
    <div class="tag-row">${sample.gt.map((gt,i)=>chip(`V${i} · ${span(gt)}초 · ${i===original ? "원본" : "이동"}`)).join("")}
    ${chip("위치 차이 "+fix(sample.shift_seconds)+"초")}</div>
    <p>m = logit(늦은 종료 token) − logit(이른 종료 token)입니다. 두 종료 문자열이 처음 달라지는 위치에서 측정합니다.
    <b class="early">음수는 이른 종료</b>, <b class="late">양수는 늦은 종료</b>를 지지합니다.</p>
    <div class="matrices">${ms.map((r,i)=>`<div class="matrix"><b>${models[i]}</b><div class="matrix-grid">
      <span></span><span>s0</span><span>s1</span>${r.m.map((row,k)=>`<span>V${k}</span>${row.map(v=>
        `<b class="${v<0 ? "early" : v>0 ? "late" : "zero"}" title="${v}">${sign(v,3)}</b>`).join("")}`).join("")}</div></div>`).join("")}</div>`;
  output+=table(["조건","영상 효과 V","시작 효과 S","방향 전환 s0 / s1","V0 자유 생성 · IoU","V1 자유 생성 · IoU","둘 다 ≥ 0.5"],
    ms.map((x,i)=>[label(models[i]),sign(x.V,3),sign(x.S,3),x.flip.map(b=>toggle(b,"예","아니요")).join(" / "),
                   ...x.free.map(c=>span(c.interval)+" · "+pct(c.iou)),toggle(x.both_hit,"예","아니요")]));
  output+=`<p>V는 열별 m(V1) − m(V0)의 평균이고 S는 행별 m(s1) − m(s0)의 평균입니다. 방향 전환은 m(V0) &lt; 0 &lt; m(V1)일 때만 표시합니다.</p>
    <h3 class="subhead">구분자 위치의 activation patch</h3>
    <p>한 축을 고정한 채 반대 조건에서 가져온 벡터로 바꿉니다. P는 양방향 차이의 평균입니다. 양수일수록 이른 조건에서 늦은 조건으로 옮길 때 m이 커지는 방향입니다. Layer는 0부터 셉니다.</p>`;
  output+=table(["조건",...["영상","시작"].flatMap(axis=>layers.map(layer=>axis+" · L"+layer))],
    ms.map((x,i)=>[label(models[i]),...["video","start"].flatMap(axis=>layers.map(k=>sign(x.patch[axis][k].P,3)))]));
  const patchRows=[];
  ms.forEach((x,i)=>{
    for (const axis of ["video","start"]) for (const l of layers) {
      x.patch[axis][l].by_fixed.forEach((v,j)=>{
        patchRows.push([label(models[i]),axis==="video" ? "영상" : "시작",(axis==="video" ? "s" : "V")+j,l,
          ...[v.m0,v.m0_from_1,v.d01,v.m1,v.m1_from_0,v.d10,v.P].map(z=>sign(z,3)),v.flips.map(b=>toggle(b,"예","아니요")).join(" / ")]);
      });
    }
  });
  output+=`<details><summary>양방향 patch 원자료와 배경 교환</summary>
    <p>d01 = m(0←1) − m0, d10 = m1 − m(1←0), P = (d01 + d10) / 2입니다. 위 표는 두 고정 조건의 P를 평균했습니다. 아래의 부호 전환은 각 방향에서 0을 가로지른 경우입니다.</p>
    ${table(["조건","축","고정","Layer","m0","m(0←1)","d01","m1","m(1←0)","d10","P","부호 전환"],patchRows)}
    <h3>원본의 배경 교환</h3><p>사건 밖 두 블록을 교환했습니다. Δ는 교환 후 m에서 원본 m을 뺀 값입니다. —는 교환할 블록 쌍이 없는 경우입니다.</p>
    ${table(["조건","m · s0","m · s1","Δ · s0","Δ · s1"],ms.map((r,i)=>[label(models[i]),
      ...(r.background ? [...r.background.m,...r.background.delta].map(x=>sign(x,3)) : ["—","—","—","—"])]))}
    </details><p>편집 경계와 반복 동작의 영향이 남을 수 있습니다. 한 위치에서의 효과만으로 모델이 사용하는 영상 근거 전체를 판단할 수 없습니다.</p>`;
  return output;
}
function showPanel() {
  document.querySelectorAll("[data-tab]").forEach(b=>b.setAttribute("aria-pressed", String(tab===b.dataset.tab)));
  $("panel").innerHTML=({branch:branchPanel,forced:forcedPanel,mechanism:mechanismPanel})[tab]();
}
$("picker").onchange=()=>select(Number($("picker").value));
$("prev").onclick=()=>select(subset.indexOf(current)-1);
$("next").onclick=()=>select(subset.indexOf(current)+1);
$("search").oninput=()=>refresh(current?.key);
$("filter").onchange=()=>{
  const f=$("filter").value;
  if (f==="mechanism" || f==="forced") tab=f;
  else if (f==="branch" || f==="change") tab="branch";
  refresh(current?.key);
};
function setFilter(id) {
  $("search").value=""; $("filter").value=id; $("filter").onchange();
}
$("reset").onclick=()=>setFilter("all");
$("viewer").addEventListener("click",e=>{
  const b=e.target.closest("button");
  if (!b || b.disabled) return;
  const d=b.dataset;
  if (d.i!==undefined) select(Number(d.i));
  else if (d.seek!==undefined) playSegment(Number(d.seek),Number(d.end));
  else if (d.tab) { tab=d.tab; showPanel(); sync(); }
  else if (d.filter) setFilter(d.filter);
});
load().catch(err=>{
  $("layout").hidden=true; $("status").hidden=false;
  $("status").textContent="평가 기록을 표시할 수 없습니다. "+err.message;
  document.body.dataset.ready="error"; console.error(err);
});
'''


if __name__ == "__main__":
    print(json.dumps(generate(), ensure_ascii=False))
