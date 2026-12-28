
const methodMode=$("comparison").dataset.view==="method";
const fileCache=new Map();
let view,bundle;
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
function requestedSplit(){
 return new URLSearchParams(location.hash.slice(1)).get("split")==="val"?"val":"test";
}
async function init(){
 view=JSON.parse(await read($("comparison").dataset.sources));
 bundle=JSON.parse(await read(view.registry));
 data=bundle[requestedSplit()];
 $("split").replaceChildren(...["test","val"].map(k=>new Option((k==="val"?"Val ":"Test ")+bundle[k].queries,k)));
 $("split").value=data.scope;
 $("split").onchange=()=>{
  const url=new URL(location.href);
  const next=bundle[$("split").value],h=new URLSearchParams();
  if(next.scope==="val")h.set("split","val");
  if(methodMode){
   const target=methods[pair[0]].id;
   h.set("method",next.methods.some(m=>m.id===target)?target:target.startsWith("epoch_")?"GT-SFT-B":"B");
  }else if(pair && pair.every(i=>next.methods.some(m=>m.id===methods[i].id))){
   h.set("ref",methods[pair[0]].id);h.set("vs",methods[pair[1]].id);
  }
  url.hash=h.toString();
  history.replaceState(null,"",url);
  window.dispatchEvent(new Event("rollout:context"));
  location.reload();
 };
 methods=data.methods.filter(m=>!methodMode||m.baseline);
 const used=new Set(methods.map(m=>m.source));
 const raw=Object.fromEntries(await Promise.all(Object.entries(data.files).filter(([id])=>used.has(id)).map(async ([id,f])=>
   [id,(await verified(f)).trim().split(/\r?\n/).filter(Boolean).map(s=>JSON.parse(s))])));
 const candidates=new Map(),info=new Map(),valid=new Set(data.order);
 for(const m of methods){m.byKey=new Map();m.file=data.files[m.source].path;}
 const index=new Map(methods.map(m=>[m.id,m]));
 for(const r of raw.responses){
   const key=r.sample_key;
   if(!valid.has(key))continue;
   const id=r.tag==="Base"?r.condition:(r.tag==="epoch_5"?"GT-SFT":r.tag)+"-"+r.condition;
   if(!index.has(id))throw Error("등록되지 않은 비교 조건");
   if(!info.has(key))info.set(key,{sample_key:key,query:r.query,gt:r.gt,video_id:r.video_id,duration:r.duration});
   const value=original(r);
   if(r.tag==="Base")candidates.set(key+"/"+r.condition,value);
   const method=index.get(id);
   if(!method.byKey.has(key))method.byKey.set(key,{free:value});
 }
 for(const m of methods.filter(m=>m.policy)){
   for(const r of raw[m.source]){
    const src=info.get(r.sample_key);
    if(!src||r.method!==m.policy||r.scope!==data.scope||r.video_id!==src.video_id||
       r.query!==src.query||JSON.stringify(r.gt)!==JSON.stringify(src.gt)||m.byKey.has(r.sample_key))
       throw Error(m.label+"의 평가 조건이 다릅니다.");
    const val=original(r,m.id,m.id);
    val.timeline={...r,D:r.duration,frames:r.frame_ids.length,condition:m.id,rgb_ids:r.frame_ids,
      duplicate:r.added.map(()=>false),pair_ids:r.centers.map((_,i)=>r.frame_ids.slice(i*2,i*2+2).join("-"))};
    m.byKey.set(r.sample_key,{free:val});
   }
   if(m.byKey.size!==data.queries)throw Error(m.label+"의 표본이 누락됐습니다.");
 }
 for(const m of methods.filter(m=>m.tag)){
   for(const r of raw[m.source]){
    if(r.tag!==m.tag||r.condition!==m.condition)continue;
    const src=info.get(r.sample_key);
    if(!src||r.scope!==data.scope||r.video_id!==src.video_id||r.query!==src.query||
       JSON.stringify(r.gt)!==JSON.stringify(src.gt)||m.byKey.has(r.sample_key)||
       candidates.get(r.sample_key+"/"+r.condition)?.input_hash!==r.input_hash)
       throw Error(m.label+"의 평가 조건이 다릅니다.");
    m.byKey.set(r.sample_key,{free:original(r)});
   }
   if(m.byKey.size!==data.queries)throw Error(m.label+"의 표본이 누락됐습니다.");
 }
 cohort=data.order.map(k=>info.get(k)).filter(Boolean);
 const choices=[...view.tables,...view.figures];
 $("downloads").hidden=!choices.length;
 $("asset-list").replaceChildren(...choices.map(f=>link(f.label,f.path)));
 if(methodMode)return initBaseline();
 for(const id of [...cols,"board-ref"]){
  const groups=new Map();
  for(const m of methods){
   if(!groups.has(m.group)){
    const group=el("optgroup");group.label=m.group;groups.set(m.group,group);
   }
   groups.get(m.group).append(new Option(m.label,m.id));
  }
  $(id).replaceChildren(...groups.values());
 }
 $("board-ref").onchange=()=>changePair(byId($("board-ref").value),pair[1]);
 $("board-export").onclick=exportBoard;
 $("show-controls").onchange=()=>drawBoard({left:methods[pair[0]].id,right:methods[pair[1]].id});
 $("scope-count").textContent="pilot "+data.queries+" query";
 $("population").textContent=(data.scope==="val"?"Val":"Test")+" "+data.queries+"개 영상 (영상당 1 query)";
 $("board").hidden=false;
 $("scope").textContent="Qwen3-VL-8B-Instruct, 영상 "+data.queries+"개 및 "+methods.length+"개 조건";
 $("status").hidden=true;$("layout").hidden=false;
 restore();document.body.dataset.split=data.scope;document.body.dataset.ready="true";
 addEventListener("hashchange",()=>{if(requestedSplit()!==data.scope)location.reload();else restore();});
}
function observationName(id){
 if(id==="B")return "uniform 2 FPS";
 if(id==="U")return "uniform 추가 (평균 약 3 FPS)";
 if(id==="P")return "프레임 재사용 (평균 약 3 FPS)";
 if(/^L[1-4]$/.test(id))return id.slice(-1)+"사분구간 증량 (평균 약 3 FPS)";
 return methods.find(m=>m.id===id)?.label||id;
}
let boardRows=[];
function drawBoard(selected){
 const ref=methods[pair[0]],other=methods[pair[1]],tb=$("methods-table").tBodies[0];
 $("board-ref").value=ref.id;
 const group=methods.filter(m=>$("show-controls").checked||m.primary||m===ref||m===other);
 const all=Array.from(ref.byKey.values(),r=>r.free.iou);
 const baseline=[all.reduce((a,b)=>a+b,0),...[.3,.5,.7].map(t=>all.filter(x=>x>=t).length)].map(x=>(100*x/all.length).toFixed(2));
 const list=[];
 boardRows=group.map(m=>{
  const base=m===ref,active=m===other,stats=base?null:data.pairs.find(p=>p.left===ref.id&&p.right===m.id);
  const values=stats?stats.values[1]:baseline,delta=stats?stats.delta[0]:"—";
  let corrected=0,harmed=0;
  for(const [k,row] of ref.byKey){
   const y=m.byKey.get(k)?.free.iou;
   if(y==null)continue;
   if(row.free.iou<.5&&y>=.5)corrected++;
   if(row.free.iou>=.5&&y<.5)harmed++;
  }
  const tr=el("tr");tr.dataset.method=m.id;tr.className=base?"is-ref":active?"is-vs":"";
  const th=el("th");th.scope="row";
  tr.dataset.group=m.group;
  if(list.at(-1)?.dataset.group!==m.group){
   tr.classList.add("group-start");
   th.append(el("span",m.group,"group-caption"));
  }
  const choose=el("button",m.label,"pick-method");
  choose.type="button";choose.disabled=base;
  choose.setAttribute("aria-pressed",String(active));
  choose.onclick=()=>{
   changePair(pair[0],byId(m.id));
   Array.from(tb.querySelectorAll("tr")).find(x=>x.dataset.method===m.id)?.querySelector("button").focus({preventScroll:true});
  };
  th.append(choose);
  if(active||base)th.append(el("span",base?"기준":"비교","role-tag"));
  const count=stats?.n??all.length;
  const confidence=stats?"["+stats.ci.join(", ")+"]":"—";
  tr.append(th,el("td",count,"extra"),el("td",values[0],"main-score"),
    el("td",delta,stats?color(Number(delta)):""),el("td",confidence,"extra ci"),
    el("td",values[1]),el("td",values[2]),el("td",values[3]),el("td",base?"—":corrected+" / "+harmed,"extra"));
  if(!base)tr.onclick=e=>{if(!e.target.closest("button"))choose.click();};
  list.push(tr);
  return [data.scope,ref.label,m.label,count,stats?stats.values[0][0]:baseline[0],values[0],base?"":delta,
      ...(stats?stats.ci:["",""]),values[1],values[2],values[3],base?"":corrected,base?"":harmed];
 });
 tb.replaceChildren(...list);
 $("board").dataset.pair=selected.left+"/"+selected.right;
}
function exportBoard(){
 const rows=[["split","기준","방법","공통 query","기준 mIoU","mIoU","ΔmIoU","95% 하한","95% 상한","R@0.3 (%)","R@0.5 (%)","R@0.7 (%)","교정 수","훼손 수"],...boardRows];
 const csv=rows.map(r=>r.map(x=>'"'+String(x).replaceAll('"','""')+'"').join(",")).join("\r\n");
 const url=URL.createObjectURL(new Blob(["\ufeff",csv],{type:"text/csv;charset=utf-8"}));
 const a=el("a");a.href=url;a.download="charades-timelens_"+data.scope+"_comparison.csv";
 a.click();setTimeout(()=>URL.revokeObjectURL(url),10000);
}
