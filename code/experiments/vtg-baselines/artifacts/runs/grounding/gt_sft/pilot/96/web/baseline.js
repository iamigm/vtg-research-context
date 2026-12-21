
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
