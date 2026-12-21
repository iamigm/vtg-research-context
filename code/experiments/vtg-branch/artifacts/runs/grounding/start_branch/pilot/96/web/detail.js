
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
