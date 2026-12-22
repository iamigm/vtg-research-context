
const fileCache=new Map(), inputCache=new Map();
let view;
async function verified(file) {
 if(!fileCache.has(file.path))fileCache.set(file.path, (async()=>{
  const body=await read(file.path);
  if(window.crypto?.subtle){
   const bytes=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(body));
   const hash=Array.from(new Uint8Array(bytes),b=>b.toString(16).padStart(2,"0")).join("");
   if(hash!==file.sha256)throw Error("원자료가 갱신됐습니다. 페이지를 새로고침하세요.");
  }
  return body;
 })());
 return fileCache.get(file.path);
}
function original(row,observed=row.condition,prediction=row.condition) {
 return {...row,observed,prediction,over:Boolean(row.interval&&Math.max(...row.interval)>row.duration)};
}
async function init(){
 view=JSON.parse(await read($("comparison").dataset.sources));
 data=JSON.parse(await read(view.registry));
 const priority=id=>view.default.includes(id)?view.default.indexOf(id):2;
 methods=data.methods.slice().sort((a,b)=>priority(a.id)-priority(b.id));
 const raw=Object.fromEntries(await Promise.all(Object.entries(data.files).map(async ([id,f])=>
   [id,(await verified(f)).trim().split(/\r?\n/).filter(Boolean).map(s=>JSON.parse(s))
    .filter(r=>["test","pilot"].includes((r.scope||"test").toLowerCase()))])));
 const candidates=new Map(),info=new Map(),valid=new Set(data.order);
 for(const m of methods){m.byKey=new Map();m.file=data.files[m.source].path;}
 const index=new Map(methods.map(m=>[m.id,m]));
 for(const name of ["gt_sft","confidence_observation"]){
  for(const r of raw[name]||[]){
   const key=r.sample_key;
   if(!valid.has(key))continue;
   const id=name==="gt_sft"&&r.tag==="epoch_5"?"GT-SFT":r.condition;
   if(!index.has(id))throw Error("등록되지 않은 비교 조건");
   if(!info.has(key))info.set(key,{sample_key:key,query:r.query,gt:r.gt,video_id:r.video_id,duration:r.duration});
   const value=original(r);
   if(id!=="GT-SFT")candidates.set(key+"/"+r.condition,value);
   const method=index.get(id);
   if(!method.byKey.has(key))method.byKey.set(key,{free:value});
  }
 }
 for(const r of raw.observation_policy||[]){
  const key=r.sample_key;
  if(!valid.has(key))continue;
  for(const id of ["S","V","E","E_shuffle","Pa"]){
   const iou=r.scores[id],method=index.get(id);
   if(iou==null||!method)continue;
   if(id==="Pa"){
    const condition=r.action==="U"?"P":"P_"+r.action;
    method.byKey.set(key,{free:{condition,iou,observed:condition,prediction:condition,action:r.action,
                              needsCopy:true,answer:"복제 입력 결과 확인 중…"}});
   }else{
    const pred=id==="S"?r.action:r.decision[id],source=candidates.get(key+"/"+pred);
    if(!source||Math.abs(source.iou-iou)>1e-7)throw Error("선택한 답이 원자료와 다릅니다.");
    method.byKey.set(key,{free:{...source,observed:r.action,prediction:pred,action:r.action}});
   }
  }
 }
 cohort=data.order.map(k=>info.get(k)).filter(Boolean);
 for(const id of cols)$(id).replaceChildren(...methods.map(m=>new Option(m.label,m.id)));
 $("scope").textContent="Qwen3-VL-8B-Instruct · "+Object.keys(data.media).length+"개 영상 · "+methods.length+"개 비교 방법";
 const choices=[...view.tables,...view.figures];
 $("downloads").hidden=!choices.length;
 $("asset-list").replaceChildren(...choices.map(f=>link(f.label,f.path)));
 $("status").hidden=true;$("layout").hidden=false;
 restore();document.body.dataset.ready="true";
 addEventListener("hashchange",restore);
}
async function resolveCopies(items){
 const jobs=[];
 for(const r of items)for(const o of r.outputs)if(o.needsCopy)jobs.push(async()=>{
  const ref=data.placebos[r.sample_key];
  const row=JSON.parse(await verified(ref)).response;
  if(row.sample_key!==r.sample_key||row.condition!==o.condition)throw Error("복제 입력 ID 불일치");
  Object.assign(o,original(row),{iou:o.iou,action:o.action,needsCopy:false});
 });
 async function worker(){while(jobs.length)await jobs.shift()();}
 await Promise.all(Array.from({length:Math.min(6,jobs.length)},worker));
}
function loadInput(k,c){
 const key=k+"/"+c;
 if(!inputCache.has(key))inputCache.set(key,read(data.inputs+"/"+encodeURIComponent(k)+"/"+encodeURIComponent(c)+".json").then(JSON.parse));
 return inputCache.get(key);
}
function tray(m,label,o,method){
 const line=el("div",null,"observation-line");
 const title=el("div",null,"observation-label");
 const estimated=o.prediction!==o.observed?" · 최종 답은 B":"";
 title.append(el("b",label),el("span",m.condition+" 관찰"+estimated+" · "+m.frames+"장 · "+m.visual_tokens.toLocaleString()+" visual tokens"));
 line.append(title);
 const track=el("div",null,"sampling");
 track.setAttribute("aria-label",label+" 시간순 입력 프레임");
 const detail=el("div",null,"pair-detail");
 function inspect(i){
  const j=2*i;
  const kind=m.duplicate[i]?"복제":m.added[i]?"추가":"B";
  const f=m.frame_ids.slice(j,j+2), images=m.rgb_ids.slice(j,j+2);
  detail.textContent=kind+" · 모델 표기 "+m.time_strings[i]+" · PTS "+
   m.source_pts.slice(j,j+2).map(t=>t.toFixed(3)).join(" / ")+"초 · ID "+f.join(", ")+
   (m.duplicate[i]?" · 복제 원본 ID "+images.join(", "):"");
 }
 for(let i=0;i<m.centers.length;i++){
  const btn=el("button",null,m.duplicate[i]?"repeat":m.added[i]?"add":"base");
  btn.type="button";btn.style.left=(100*clip(m.centers[i]/m.D))+"%";
  btn.title=label+" "+m.time_strings[i]+" · "+m.pair_ids[i];btn.setAttribute("aria-label",btn.title);
  btn.onmouseenter=btn.onfocus=()=>inspect(i);
  btn.onclick=()=>{inspect(i);video.pause();stopAt=null;video.currentTime=m.centers[i];};
  track.append(btn);
 }
 inspect(Math.max(0,m.added.indexOf(true)));
 line.append(track,detail);
 const precision=el("details",null,"times");
 precision.append(el("summary","모든 시간 표기와 원본 ID"));
 precision.addEventListener("toggle",()=>{
  if(!precision.open||precision.children.length>1)return;
  const table=el("table");
  const head=table.createTHead().insertRow();
  for(const h of ["종류","원본 ID","실측 PTS (초)","모델 표기","화상 ID"])head.append(el("th",h));
  const body=table.createTBody();
  for(let i=0;i<m.centers.length;i++){
   const fields=[m.duplicate[i]?"복제":m.added[i]?"추가":"B",m.pair_ids[i],
    m.source_pts.slice(i*2,i*2+2).map(x=>x.toFixed(4)).join(" / "),m.time_strings[i],m.rgb_ids.slice(i*2,i*2+2).join("-")];
   const row=body.insertRow();
   for(const f of fields)row.append(el("td",f));
  }
  precision.append(table);
 });
 line.append(precision);
 if(method==="Pa")line.append(el("p","Pa는 답변 결정 후 선택한 위치의 신규 화상을 B 쌍으로 바꾼 사후 진단입니다.","small"));
 if(method==="P")line.append(el("p","P는 U의 시간 표기를 유지하며 추가한 위치에서 B의 화상을 복제합니다.","small"));
 if(method==="E_shuffle")line.append(el("p","E 셔플은 영상별 근거 점수를 바꿔 넣은 보조 진단입니다.","small"));
 return line;
}
async function observe(r){
 const target=$("observation");
 delete target.dataset.ready;
 target.replaceChildren(el("p","입력 시간 확인 중…","small"));
 try{
  if(r.outputs.some(o=>o.needsCopy)){
   await resolveCopies([r]);
   if(current===r)render(false);
   return;
  }
  const inputs=await Promise.all(r.outputs.map(o=>loadInput(r.sample_key,o.observed)));
  if(current!==r)return;
  const head=el("div",null,"observation-heading");
  head.append(el("b","입력 시간"),el("span","B 쌍","base"),el("span","신규 쌍","add"),el("span","복제 쌍","repeat"));
  target.replaceChildren(head);
  inputs.forEach((m,i)=>{
   const o=r.outputs[i];
   if(m.sample_key!==r.sample_key||m.condition!==o.observed||m.time_strings.length*2!==m.frames)throw Error("입력 시간표 불일치");
   const method=methods[pair[i]];
   target.append(tray(m,method.label,o,method.id));
   const measure=document.querySelectorAll("#answers .answer")[i].lastElementChild;
   const confidence=Number.isFinite(o.confidence)?o.confidence.toFixed(4):"NA";
   measure.append(el("small","confidence "+confidence+" · "+o.input_tokens.toLocaleString()+" input tokens"));
  });
  target.dataset.ready=r.sample_key;
 }catch(err){
  if(current===r){target.textContent="입력 시간 확인 실패 · "+err.message;console.error(err);}
 }
}

