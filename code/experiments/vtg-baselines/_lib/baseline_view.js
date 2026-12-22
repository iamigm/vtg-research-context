
"use strict";
const $=id=>document.getElementById(id);
const score=n=>n.toFixed(3), sign=n=>(n>0?"+":"")+score(n);
const clip=x=>Math.max(0,Math.min(1,x));
const stamp=t=>Number(t.toFixed(2)).toString();
const color=d=>d>0?"positive":d<0?"negative":"";
const video=$("video");
let data,rows,visible,current,stopAt,pending,cohort,methods,pair;
const cols=["reference","candidate"];
const keys=["all","gain","loss","tie"];
const byId=id=>methods.findIndex(m=>m.id===id);
const options=Array.from($("filter").options, opt=>[opt.value,opt.textContent]);
const filters={all:()=>true,gain:r=>r.delta>0,loss:r=>r.delta<0,tie:r=>!r.delta,
  correct:r=>r.a<.5&&r.b>=.5,damage:r=>r.a>=.5&&r.b<.5,invalid:r=>r.outputs.some(o=>o.failure),over:r=>r.outputs.some(o=>o.over)};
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
async function loadMethod(m){
 const body=await read(m.file);
 if(window.crypto?.subtle){
  const bytes=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(body));
  const hash=Array.from(new Uint8Array(bytes),b=>b.toString(16).padStart(2,"0")).join("");
  if(hash!==m.sha256)throw Error(m.label+" 원자료가 변경되었습니다. 비교 페이지를 갱신하세요.");
 }
 const records=body.trim().split(/\r?\n/).filter(Boolean).map(line=>JSON.parse(line));
 m.byKey=new Map(records.map(r=>[r.sample_key,r]));
 if(records.length!==data.queries||m.byKey.size!==data.queries)throw Error(m.label+"의 query 수가 다릅니다.");
}
async function init(){
 data=JSON.parse(await read($("comparison").dataset.sources));
 methods=data.methods;
 await Promise.all(methods.map(loadMethod));
 cohort=Array.from(methods[0].byKey.values());
 for(const r of cohort){
  for(const m of methods){
   const v=m.byKey.get(r.sample_key);
   if(!v||v.condition!==m.id||v.scope!=="Pilot"||v.video_id!==r.video_id||v.query!==r.query||
      v.duration!==r.duration||v.gt[0]!==r.gt[0]||v.gt[1]!==r.gt[1]||
      Object.keys(r.input_hashes).some(k=>v.input_hashes[k]!==r.input_hashes[k]))
      throw Error(m.label+"의 입력이 "+r.sample_key+"와 일치하지 않습니다.");
  }
 }
 for(const id of cols)$(id).replaceChildren(...methods.map(m=>new Option(m.label,m.id)));
 $("scope").textContent="Qwen3-VL-8B-Instruct · "+Object.keys(data.media).length+"개 영상 · "+cohort.length*methods.length+"개 응답";
 $("status").hidden=true;$("layout").hidden=false;
 restore();document.body.dataset.ready="true";
 addEventListener("hashchange",restore);
}
function setPair(l,r){
 pair=[l,r];
 cols.forEach((name,i)=>{$(name).value=methods[pair[i]].id;});
 rows=cohort.map((row,i)=>{
  const outputs=pair.map(n=>methods[n].byKey.get(row.sample_key).free);
  const [a,b]=outputs.map(o=>o.iou);
  return {...row,i,a,b,delta:Math.abs(b-a)<=1e-10?0:b-a,outputs,words:[row.query,row.video_id,row.sample_key].join(" ").toLowerCase()};
 });
 const stats=data.pairs.find(p=>p.left===l&&p.right===r);
 const table=$("scores").tBodies[0];
 table.replaceChildren();
 function add(name,values,change=false){
  const line=table.insertRow(),title=el("th",name);
  title.scope="row";title.title=name;line.append(title);
  for(const value of values)line.append(el("td",value,change?color(Number(value)):""));
 }
 for(const m of pair.map(i=>methods[i]))add(m.label+" %",m.values);
 add("Δ %p",stats.delta,true);
 $("ci").textContent="ΔmIoU 95% 구간 ["+stats.ci.join(", ")+"] %p";
 $("ci").title="전체 pilot 96 query · 영상 단위 paired bootstrap 5,000회";
 const counts=Object.fromEntries(options.map(([k])=>[k,rows.filter(filters[k]).length]));
 for(const [k,text] of options){
  const opt=$("filter").querySelector('option[value="'+k+'"]');
  opt.textContent=keys.includes(k)?"상세 필터":text+" "+counts[k];
  opt.hidden=["gain","loss","tie"].includes(k);
 }
 $("quick").replaceChildren(...options.filter(([k])=>keys.includes(k)).map(([k,text])=>{
  const btn=el("button",text);
  btn.dataset.key=k;btn.append(el("b",counts[k],k==="gain"?"positive":k==="loss"?"negative":""));
  btn.onclick=()=>{$("filter").value=k;refresh(current?.sample_key);};
  return btn;
 }));
}
function changePair(left,right){
 const [l,r]=pair;
 if(left===right){left=r;right=l;}
 const key=current?.sample_key;
 const f=$("filter").value;
 setPair(left,right);
 if(left===r&&right===l){
  $("filter").value=({gain:"loss",loss:"gain",correct:"damage",damage:"correct"})[f]||f;
 }else if(key&&!filters[f](rows.find(row=>row.sample_key===key))){
  $("filter").value="all";
 }
 refresh(key);
}
function restore(){
 const h=new URLSearchParams(location.hash.slice(1));
 const left=byId(h.get("ref")),right=byId(h.get("vs"));
 if(!h.has("ref")&&!h.has("vs"))setPair(0,1);
 else if(left>=0&&right>=0&&left!==right)setPair(left,right);
 else {
  $("layout").hidden=true;$("status").hidden=false;
  $("status").textContent="해당 비교 방법을 찾을 수 없습니다. ";
  const reset=el("a","기본 비교로 돌아가기");reset.href="#";$("status").append(reset);
  return;
 }
 $("layout").hidden=false;$("status").hidden=true;
 $("search").value=h.get("q")||"";
 $("filter").value=Object.hasOwn(filters,h.get("filter"))?h.get("filter"):"all";
 $("sort").value=Object.hasOwn(sorters,h.get("sort"))?h.get("sort"):"original";
 refresh(h.get("sample"));
}
function sync(){
 const h=new URLSearchParams();
 if(current)h.set("sample",current.sample_key);
 if(pair[0]!==0||pair[1]!==1){
  h.set("ref",methods[pair[0]].id);h.set("vs",methods[pair[1]].id);
 }
 if($("filter").value!=="all")h.set("filter",$("filter").value);
 if($("sort").value!=="original")h.set("sort",$("sort").value);
 if($("search").value)h.set("q",$("search").value);
 history.replaceState(null,"","#"+h);
 window.dispatchEvent(new Event("rollout:context"));
}
function refresh(key){
 const q=$("search").value.trim().toLowerCase();
 visible=rows.filter(r=>filters[$("filter").value](r)&&r.words.includes(q)).sort(sorters[$("sort").value]);
 $("count").textContent="query "+visible.length+" / "+rows.length;
 $("export").textContent="목록 "+visible.length+"개 CSV";
 for(const b of $("quick").children)b.setAttribute("aria-pressed",String(b.dataset.key===$("filter").value));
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
 if(previous?.sample_key!==current?.sample_key){video.pause();stopAt=pending=null;}
 if(!current){delete $("detail").dataset.sample;sync();return;}
 $("picker").value=String(i);
 const list=$("samples");
 Array.from(list.children).forEach((b,j)=>b.setAttribute("aria-current",String(i===j)));
 const a=list.children[i].getBoundingClientRect(),b=list.getBoundingClientRect();
 if(a.top<b.top)list.scrollTop+=a.top-b.top;
 if(a.bottom>b.bottom)list.scrollTop+=a.bottom-b.bottom;
 if(previous!==current)render(previous?.sample_key!==current.sample_key);
 sync();
}
function render(changed){
 const r=current,d=r.duration,media=data.media[r.video_id];
 $("detail").dataset.sample=r.sample_key;
 $("id").textContent=r.video_id+" · "+r.sample_key.split("_").pop()+" · "+stamp(d)+"초";
 $("query").textContent=r.query;
 const flip=filters.correct(r)?"교정 @0.5 · ":filters.damage(r)?"훼손 @0.5 · ":"";
 $("delta").textContent=flip+"ΔIoU "+sign(r.delta);$("delta").className=color(r.delta);
 if(changed){$("videoError").hidden=true;video.src=media;}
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
  const label=i?methods[pair[i-1]].label:"GT",v=o.interval,track=el("button",null,"track"),line=el("div",null,"lane");
  const range=v?v.map(stamp).join("–"):"—";
  track.setAttribute("aria-label",label+" "+range+"초 재생");
  const tint=["var(--gt)","var(--ref)","var(--test)"][i];
  line.style.setProperty("--color",tint);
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
    answer.style.setProperty("--color",tint);answer.append(el("b",label),value);$("answers").append(answer);
  }
 });
 $("hint").textContent="옅은 띠는 GT입니다. "+(r.outputs.some(o=>o.over)?"표시 구간만 영상 길이로 제한하고 IoU는 원래 예측으로 계산했습니다.":"IoU는 0~1 범위이며 높을수록 GT와 더 많이 겹칩니다.");
 $("links").replaceChildren(link("영상",media),...pair.map(i=>link(methods[i].label+" JSONL",methods[i].file)));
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
function exportRows(){
 const [a,b]=pair.map(i=>methods[i]);
 const header=["sample_key","video_id","query","gt_start_s","gt_end_s","reference","candidate",
   "ref_start_s","ref_end_s","ref_IoU","vs_start_s","vs_end_s","vs_IoU","delta_IoU","ref_answer","vs_answer"];
 const records=visible.map(r=>{
  const [x,y]=r.outputs;
  return [r.sample_key,r.video_id,r.query,...r.gt,a.id,b.id,...(x.interval||[null,null]),r.a,
          ...(y.interval||[null,null]),r.b,r.delta,x.answer,y.answer];
 });
 const field=v=>{
  const str=String(v??"");
  const escaped=typeof v==="string"&&/^[\s]*[=+@-]/.test(str)?"'"+str:str;
  return '"'+escaped.replaceAll('"','""')+'"';
 };
 const csv=[header,...records].map(r=>r.map(field).join(",")).join("\r\n");
 const url=URL.createObjectURL(new Blob(["\ufeff",csv],{type:"text/csv;charset=utf-8"}));
 const download=el("a");
 download.href=url;download.download="charades-timelens_"+a.id+"_vs_"+b.id+"_"+visible.length+".csv";
 download.click();setTimeout(()=>URL.revokeObjectURL(url),10000);
}
$("export").onclick=exportRows;
$("swap").onclick=()=>changePair(pair[1],pair[0]);
$("reference").onchange=()=>changePair(byId($("reference").value),pair[1]);
$("candidate").onchange=()=>changePair(pair[0],byId($("candidate").value));
video.addEventListener("loadedmetadata",()=>{if(pending)play(pending);progress();});
video.addEventListener("timeupdate",progress);
video.addEventListener("error",()=>{$("videoError").hidden=false;});
$("prev").onclick=()=>select(Number($("picker").value)-1);
$("next").onclick=()=>select(Number($("picker").value)+1);
$("picker").onchange=()=>select(Number($("picker").value));
$("search").oninput=$("filter").onchange=$("sort").onchange=()=>refresh(current?.sample_key);
$("reset").onclick=()=>{$("search").value="";$("filter").value="all";$("sort").value="original";refresh();};
init().catch(err=>{$("status").hidden=false;$("status").textContent="결과를 열지 못했습니다. "+err.message;console.error(err);});
