const scope=()=>$("split").value,methods=()=>db.methods[scope()],route=()=>scope()==="train"?+$("rollout").value-1:0;
const stages={train:"Train",val:"Val",test:"Test"}, source=$("source").dataset.url;
let run, together=false,focusEpoch=false;
const url=path=>new URL(path,new URL(source,location.href)).href;
const fail=e=>{$("status").textContent="기록 열기 실패. "+e.message;$("record").hidden=true};
const cache=new Map();
function record(path){
 if(!cache.has(path)){
  if(cache.size>=8)cache.delete(cache.keys().next().value);
  cache.set(path,get(rawURL(path)).catch(e=>{cache.delete(path);throw e}));
 }
 return cache.get(path);
}
function caption(k,full=true){
 const m=methods()[k];
 return (full?m.arm+" ":"")+(m.epoch?"epoch "+m.epoch:"학습 전");
}
function currentView(){
 const m=methods()[run],o=new URLSearchParams({split:scope(),method:m.arm,epoch:m.epoch});
 if(scope()==="train")o.set("rollout",route()+1);
 if(together)o.set("both","yes");
 return o;
}
function scopeMenu(hash=new URLSearchParams()){
 const s=scope(),records=db.splits[s],choice=hash.get("method")?.toLowerCase()||"";
 const req=choice.includes("grid")?"Grid":"Single", train=s==="train";
 const opts=$("rollout");
 opts.parentElement.hidden=!train;
 opts.replaceChildren(...[1,2,3,4].map(k=>new Option(k,k)));
 opts.value=String(Math.max(1,Math.min(4,+hash.get("rollout")||1)));
 const row=records.find(x=>x.key===hash.get("sample"));
 const codes=Object.keys(methods()).sort((a,b)=>methods()[a].arm===methods()[b].arm?methods()[a].epoch-methods()[b].epoch:methods()[a].arm==="Single"?-1:1);
 const allowed=codes.filter(k=>!row||row.groups[k]);
 const picked=allowed.filter(k=>methods()[k].arm===req);
 run=picked.find(k=>String(methods()[k].epoch)===hash.get("epoch"))||picked.at(-1)||allowed[0];
 $("run").replaceChildren(...codes.map(k=>new Option(caption(k)+" ("+methods()[k].n+")",k)));
 $("note").textContent=(train?"학습 중 생성한 네 경로 중 하나를 선택하세요. ":"")+"행을 누르면 아래 대화가 바뀝니다. 막대를 누르면 해당 구간도 재생됩니다.";
 together=hash.get("both")==="yes";$("together").checked=together;
 resetSearch(hash===h);
 if(hash!==h){
  if(hash.has("sample"))selected=hash.get("sample");
  $("search").value=hash.get("q")||"";
  if(Object.hasOwn(sampleTests,hash.get("filter")))$("filter").value=hash.get("filter");
  if(Object.hasOwn(sampleOrders,hash.get("sort")))$("sort").value=hash.get("sort");
 }
 refreshRows();
}
function refreshRows(preserve=false){
 const c=run,n=route();
 $("run").value=run;
 setSampleRows(db.splits[scope()].filter(x=>x.groups[c]),x=>({a:x.base,b:x.groups[c].scores[n],over:x.groups[c].over[n],invalid:x.groups[c].failures[n]}),preserve);
}
async function load(){
 const id=++rev, row=subset.find(x=>x.key===$("picker").value),c=run,n=route(),m=methods()[c];
 delete document.body.dataset.sample;
 if(!row){noSamples();return}
 if(selected!==row.key){video.pause();stop=null}
 selected=row.key;
 const mate=Object.keys(row.groups).find(k=>methods()[k].arm!==m.arm&&(scope()==="test"||methods()[k].epoch===m.epoch));
 $("together-label").hidden=!mate;
 const codes=mate&&together?[c,mate].sort((a,b)=>methods()[a].arm==="Single"?-1:1):[c];
 $("record").setAttribute("aria-busy","true");
 try{
  const groups=await Promise.all(codes.map(k=>record(row.groups[k].path)));
  if(id!==rev)return;
  const panels=groups.map((g,i)=>{
   const k=codes[i],choice=methods()[k],rec=row.groups[k];
   if(g.sample_key!==selected||g.arm!==choice.arm||g.epoch!==choice.epoch||g.split!==scope()||
      Math.abs(g.rollouts[n].final.iou-rec.scores[n])>2e-7)throw Error("선택한 영상과 실행 기록이 일치하지 않습니다.");
   return {g,n,title:caption(k),jsonUrl:rawURL(rec.path)};
  });
  show(row,panels,n);
 }catch(e){if(id===rev)fail(e)}
 finally{if(id===rev)$("record").removeAttribute("aria-busy")}
}
function timeline(row,first,n){
 const head=el("div",undefined,"lane"),axis=el("div",undefined,"axis");
 axis.append(el("span","0초"),el("span","영상 시간"),el("span",f(row.duration,1)+"초"));
 head.append(el("b","구분"),axis,el("b","구간 (초)"),el("b","tIoU"));
 const lanes=$("lanes");lanes.replaceChildren(head);
 lane("GT",row.gt,null);
 if(row.baseline!==undefined&&(Math.abs(row.baseline_iou-row.base)>2e-7||JSON.stringify(first.interval)!==JSON.stringify(row.baseline)))
   lane("Zero-shot",row.baseline,row.baseline_iou);
 lane("첫 예측",first.failure?null:first.interval,row.base);
 for(const arm of ["Single","Grid"]){
  const keys=Object.keys(row.groups).filter(k=>methods()[k].arm===arm).sort();
  if(!keys.length)continue;
  lanes.append(el("div",arm,"arm-label"));
  for(const key of keys){
   const rec=row.groups[key];
   lane(caption(key,false),rec.intervals[n],rec.scores[n]);
   const line=lanes.lastElementChild,btn=el("button",caption(key,false),"epoch-select");
   line.dataset.code=key;line.classList.toggle("is-active",key===run);
   btn.type="button";btn.setAttribute("aria-pressed",String(key===run));btn.setAttribute("aria-label",caption(key)+"의 대화 보기");
   line.querySelector(".name").replaceWith(btn);
   line.querySelector(".track").setAttribute("aria-label",caption(key)+" 구간 재생");
   line.onclick=e=>{
    if(key===run)return;
    focusEpoch=!!e.target.closest(".epoch-select");run=key;refreshRows(true);
   };
  }
 }
 if(focusEpoch){lanes.querySelector(".is-active .epoch-select")?.focus({preventScroll:true});focusEpoch=false}
}
function show(row,panels,n){
 const g=panels.find(x=>x.g.arm===methods()[run].arm).g,init=g.initial_input,r=g.rollouts[n],d=row.duration;
 active={video_id:row.id,gt:row.gt,duration:d};
 $("id").textContent=row.id+" / "+f(d,2)+"초 / 원본 "+f(row.src,2)+" FPS";
 $("query").textContent=row.query;
 if(video.dataset.id!==row.id){video.pause();video.src=row.media;video.dataset.id=row.id;stop=null}
 $("budget").textContent="목표 2 FPS로 "+init.frame_ids.length+"장을 입력했습니다(실제 "+f(init.frame_ids.length/d,2)+" FPS). 초기 영상은 "+init.hw[1]+" × "+init.hw[0]+" px이고, 세 번에 걸쳐 한 장씩 보는 이미지는 각각 "+(2*init.hw[1])+" × "+(2*init.hw[0])+" px입니다.";
 timeline(row,g.initial,n);
 $("focused").textContent=caption(run)+(scope()==="train"?" / rollout "+(n+1):"");
 $("score").replaceChildren(el("span","첫 예측 대비 tIoU "),delta(tinyDelta(row.base,r.final.iou)));
 const prompt=(g.prompt||db.prompt).replace("{}",row.query).replace("{query}",row.query);
 $("baseline").replaceChildren(prediction("첫 예측",g.initial),lazyGallery("처음 본 영상 "+init.frame_ids.length+"장",init,false),details("질문 원문",el("pre",prompt)));
 window.renderGridDialogue($("rounds"),panels,{rawURL,seek:(t,b)=>{cue("",t,b).click();video.scrollIntoView({block:"center"})}});
 const hash=currentView();hash.set("sample",row.key);saveNavigation(hash);
 $("sources").replaceChildren(link("이 샘플 링크","../../viewer.html?view=pilot%2F256%2Fdetail.html#"+hash),link("원본 영상",row.media));
 if(db.final&&scope()!=="train"){
  const target=new URLSearchParams({sample:row.key,split:scope(),ref:"free-single",vs:"free-grid"});
  $("sources").append(link("방법 비교 열기",db.board+"#"+target));
 }
 $("status").textContent="";$("record").hidden=false;
 Object.assign(document.body.dataset,{sample:row.key,split:scope(),run,rollout:n+1});
 window.dispatchEvent(new Event("rollout:context"));
}
function install(data,hash){
 db=data;
 const scopes=["val","test","train"].filter(s=>db.splits[s]?.length);
 $("split").replaceChildren(...scopes.map(s=>new Option(stages[s]+" "+db.splits[s].length+"/"+db.counts[s],s)));
 $("split").value=scopes.includes(hash.get("split"))?hash.get("split"):scopes[0];
 $("state").textContent=db.final?"평가 완료":db.failed?"중단됨":"실행 중";
 const labels={zero_shot:"Zero-shot 성능",summary:"분할별 성능",samples:"샘플별 예측",paired:"방법 간 차이",training:"학습 step별 기록"};
 $("downloads").replaceChildren(...db.csv.map(file=>link((labels[file.name]||file.name)+" CSV",file.url)));
 $("exports").hidden=!db.csv.length;$("waiting").hidden=!!scopes.length;
 $("sample-layout").hidden=!scopes.length;$("split").closest("nav").hidden=!scopes.length;
 if(!scopes.length){if(db.failed)$("waiting").textContent="평가 기록이 저장되기 전에 실행이 중단됐습니다.";return}
 scopeMenu(hash);
}
async function poll(){
 if(db.final||db.failed)return;
 try{
  if(!document.hidden){
   const news=await get(url("latest.json"));
   if(news.version!==db.version){
    const data=await get(source);
    if(!db.splits[scope()]?.length){install(data,h);return}
    const btn=el("button","새 결과 반영");
    btn.onclick=()=>{install(data,new URLSearchParams(location.hash.slice(1)));$("updates").replaceChildren()};
    $("updates").replaceChildren(el("small","새로 저장된 기록이 있습니다. "),btn);
   }
  }
 }catch(e){console.warn(e)}
 finally{if(!db.final&&!db.failed)setTimeout(poll,6500)}
}
(async()=>{
 initNavigation();
 $("split").onchange=()=>scopeMenu();
 $("run").onchange=()=>{run=$("run").value;refreshRows(true)};
 $("rollout").onchange=()=>refreshRows(true);
 $("together").onchange=()=>{together=$("together").checked;load()};
 $("go-talk").onclick=()=>$("rounds").scrollIntoView({block:"start"});
 install(await get(source),h);
 if(!db.final&&!db.failed)setTimeout(poll,6500);
})().catch(fail);
