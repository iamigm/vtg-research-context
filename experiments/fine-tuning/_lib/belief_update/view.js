let useSingle=false;
const source=$("source").dataset.url,scope=()=>$("split").value,route=()=>scope()==="train"?+$("rollout").value-1:0,epoch=()=>$("run").value;
const title=e=>e==="Single"?"기존 Single":+e?"epoch "+e:"학습 전";
function currentView(){
 const args=new URLSearchParams({split:scope(),epoch:epoch()});
 if(scope()==="train")args.set("rollout",route()+1);
 return args;
}
function refreshRows(preserve=false){
 const e=epoch(),n=route();
 setSampleRows(db.splits[scope()].filter(x=>e==="Single"||x.groups[e]),x=>e==="Single"?
  {a:x.base,b:x.single,invalid:!x.single_interval,over:Math.max(...(x.single_interval||[0]))>x.duration}:
  {a:x.base,b:x.groups[e].scores[n],invalid:x.groups[e].failures[n],over:x.groups[e].over[n]},preserve);
}
function choose(hash=new URLSearchParams()){
 const train=scope()==="train", rows=db.splits[scope()];
 $("rollout").parentElement.hidden=!train;
 $("rollout").replaceChildren(...[1,2,3,4].map(i=>new Option(i,i)));
 $("rollout").value=String(Math.max(1,Math.min(4,Number(hash.get("rollout"))||1)));
 const tags=Array.from(new Set(rows.flatMap(x=>Object.keys(x.groups)))).sort().reverse();
 if(!train)tags.push("Single");
 $("run").replaceChildren(...tags.map(e=>new Option(title(e)+" · "+rows.filter(x=>e==="Single"||x.groups[e]).length+"개",e)));
 const row=rows.find(x=>x.key===hash.get("sample")),e=hash.get("epoch");
 const best=db.selection?.BeliefUpdate?.epoch;
 if(!train&&Number.isInteger(best)&&tags.includes(String(best))){
  const option=[...$("run").options].find(x=>x.value===String(best));
  option.textContent+=" · 선택";
  $("run").value=String(best);
 }
 if(tags.includes(e))$("run").value=e;
 else if(row&&!row.groups[$("run").value])$("run").value=tags.find(x=>x==="Single"||row.groups[x]);
 selected=hash.get("sample");
 resetSearch();
 $("search").value=hash.get("q")||"";
 if(Object.hasOwn(sampleTests,hash.get("filter")))$("filter").value=hash.get("filter");
 if(Object.hasOwn(sampleOrders,hash.get("sort")))$("sort").value=hash.get("sort");
 refreshRows();
}
function branches(g,n){
 const box=$("branch");box.hidden=g.split!=="train";box.replaceChildren();
 if(box.hidden)return;
 const table=el("table"),head=table.createTHead().insertRow(),body=table.createTBody();
 for(const name of ["경로","가설 · EVPI","관측 · EIG (bit)","판단 · ΔtIoU","최종 tIoU"])head.append(el("th",name));
 const v=x=>Number.isFinite(x)?x.toPrecision(5):"제외";
 for(const [i,r] of g.rollouts.entries()){
  const h=r.rounds[g.branch_turn-1],row=body.insertRow(),btn=el("button",String(i+1));
  btn.onclick=()=>{$("rollout").value=i+1;refreshRows(true)};
  row.classList.toggle("focus",i===n);row.insertCell().append(btn);
  for(const field of ["G","a","B"]){
   const cell=row.insertCell(),node=g.nodes.find(a=>a.field===field&&a.id===h.nodes?.[field]);
   cell.textContent=node?v(node.reward)+" / "+v(node.advantage):field==="G"?"공통 greedy":"greedy";
   if(node)cell.title=String(node.reason||"")+" · "+node.tokens+"개 토큰";
  }
  row.insertCell().textContent=f(r.final.iou,4);
 }
 const c=g.candidates||{},current=g.rollouts[n].rounds[g.branch_turn-1],selectedNodes=g.nodes.filter(x=>current.nodes[x.field]===x.id);
 const explanations={insufficient_candidates:"유효 후보 부족",missing_joint:"결합분포 없음",missing_hypothesis:"가설 형식 누락",identical_hypotheses:"동일 가설",insufficient_evidence:"증거 부족",contradictory:"검증 결과 모순",refuted:"전제 반박",neither:"둘 다 아님",invalid_action:"질문 또는 요청 시각 무효",duplicate:"동일한 형제",duplicate_pair:"중복 형제 쌍",tie:"동률",active:"유효한 비교",insufficient:"유효 형제 부족"};
 const explain=selectedNodes.map(x=>({G:"가설",a:"관측",B:"판단"})[x.field]+" · "+(explanations[x.reason]||explanations[x.comparison]||"평가 제외")).join("　");
 const short={intervals:c.intervals,p0:c.p0,reason:c.reason,verification_fps:c.verification_input?.actual_fps};
 const chosen=selectedNodes.map(x=>({field:x.field,reward:x.reward,advantage:x.advantage,reason:x.reason,comparison:x.comparison,evpi:x.evpi,jsd:x.jsd,gate:x.gate,q:x.q,likelihood:x.likelihood,eig:x.eig}));
 box.append(el("h3",g.branch_turn+"회 학습 분기 · "+(g.branch_type==="Ga"?"가설 2개와 질문·시각 각 2개":"질문·시각 2개와 판단 각 2개")),
  el("p","각 칸은 보상 / advantage입니다. 같은 부모를 공유하는 경로의 부모 손실은 한 번만 셉니다. 배경색은 선택한 경로입니다."),table,
  el("p","경로 "+(n+1)+" · "+explain),
  el("p","공통 후보 "+(c.intervals||[]).length+"개 · 정규화 전 질량 "+v(c.mass)),
  details("평가 전용 후보와 분포, 제외 사유",el("pre",JSON.stringify({candidates:short,nodes:chosen},null,2))));
}
async function load(){
 const id=++rev,row=subset.find(x=>x.key===$("picker").value),e=epoch(),n=route();
 delete document.body.dataset.sample;
 if(!row){noSamples();return}
 selected=row.key;
 const single=e==="Single",path=single?row.single_path:row.groups[e].path;
 try{
  const g=await get(path);
  if(id!==rev)return;
  if(g.sample_key!==row.key||g.split!==scope()||(!single&&g.epoch!==+e))throw Error("선택한 영상과 응답 기록이 다릅니다.");
  useSingle=single;
  const init=g.initial_input,r=g.rollouts[n],d=row.duration;
  active={video_id:row.id,gt:row.gt,duration:d};
  $("id").textContent=row.id+" / "+f(d,2)+"초 / 원본 "+f(row.src,2)+" FPS";
  $("query").textContent=row.query;
  if(video.dataset.id!==row.id){video.pause();video.src=row.media;video.dataset.id=row.id;stop=null}
  $("budget").textContent="영상 전체에서 목표 2 FPS로 "+init.frame_ids.length+"장, 실제 "+f(init.frame_ids.length/d,2)+" FPS · "+init.hw[1]+" × "+init.hw[0]+" px · 인접 2장씩 병합";
  $("focused").textContent=title(e)+(scope()==="train"?" · 경로 "+(n+1):"");
  $("score").replaceChildren(el("span","첫 예측 대비 tIoU "),delta(tinyDelta(row.base,r.final.iou)));
  $("note").textContent=single?"기존 Single에서 저장한 최종 예측입니다. 새 방법의 완료 배치는 실행 메뉴에서 선택할 수 있습니다.":"막대를 누르면 해당 구간을 재생합니다. 축은 영상 시작부터 끝까지의 시간(초)입니다.";
  const head=el("div",undefined,"lane"),axis=el("div",undefined,"axis");
  axis.append(el("span","0초"),el("span","영상 시간"),el("span",f(d,1)+"초"));
  head.append(el("b","구분"),axis,el("b","구간 (초)"),el("b","tIoU"));
  $("lanes").replaceChildren(head);
  lane("GT",row.gt,null);lane("Zero-shot",g.initial.failure?null:g.initial.interval,row.base);
  if(row.single!==undefined)lane("기존 Single",row.single_interval,row.single);
  if(!single)for(const h of r.rounds)lane(h.turn+"회 후",h.prediction.failure?null:h.prediction.interval,h.prediction.iou,[h]);
  const prompt=(g.prompt||db.prompt).replace("{}",row.query).replace("{query}",row.query);
  $("baseline").replaceChildren(prediction("첫 예측",g.initial),lazyGallery("첫 입력 "+init.frame_ids.length+"장",init,false),details("질문 원문",el("pre",prompt)));
  const opt={rawURL,seek:(t,b)=>{cue("",t,b).click();video.scrollIntoView({block:"center"})}};
  if(single)window.renderGridDialogue($("rounds"),[{g,n,title:"기존 Single",jsonUrl:path}],opt);
  else window.renderBeliefDialogue($("rounds"),g,n,opt);
  branches(g,n);
  const hash=currentView();hash.set("sample",row.key);saveNavigation(hash);
  $("sources").replaceChildren(link("이 샘플 링크","../../viewer.html#"+hash),link("원본 영상",row.media),link("응답 JSON",path));
  if(scope()!=="train")$("sources").append(link("기존 Single","../../../free-single-grid/viewer.html#"+new URLSearchParams({split:scope(),method:"Single",epoch:row.single_epoch,sample:row.key})));
  if(db.final&&scope()!=="train")$("sources").append(link("방법 비교","../../../method-comparison/viewer.html#"+new URLSearchParams({split:scope(),ref:"free-single",vs:"belief-update",sample:row.key})));
  $("status").textContent="";$("record").hidden=false;
  Object.assign(document.body.dataset,{sample:row.key,split:scope(),run:e,rollout:n+1});
  window.dispatchEvent(new Event("rollout:context"));
 }catch(err){if(id===rev){$("status").textContent="기록 열기 실패 · "+err.message;$("record").hidden=true;console.error(err)}}
}
function install(data,hash){
 db=data;
 const scopes=["val","test","train"].filter(s=>db.splits[s]?.length);
 $("split").replaceChildren(...scopes.map(s=>new Option(({val:"Val",test:"Test",train:"Train"})[s]+" · "+db.counts[s],s)));
 $("split").value=scopes.includes(hash.get("split"))?hash.get("split"):scopes[0];
 $("state").textContent=data.status.phase;
 $("progress").textContent=data.status.text;
 const labels={summary:"분할별 성능",samples:"샘플별 예측",nodes:"분기별 보상",candidates:"후보 수와 확률 질량",steps:"학습 기록"};
 $("downloads").replaceChildren(...db.csv.map(file=>link((labels[file.name]||file.name)+" CSV",file.url)));
 $("exports").hidden=!db.csv.length;
 choose(hash);
}
async function poll(){
 try{
  if(!document.hidden){
   const news=await get(new URL("latest.json",new URL(source,location.href)));
   $("state").textContent=news.status.phase;$("progress").textContent=news.status.text;
   if(news.version!==db.version){
    if(!db.splits.val.some(row=>Object.keys(row.groups).length)&&!$("search").value&&$("filter").value==="all"&&video.paused){
     const fresh=await get(source);
     if(fresh.splits.val.some(row=>Object.keys(row.groups).length)){
      install(fresh,new URLSearchParams("split=val"));$("updates").replaceChildren();return;
     }
    }
    const btn=el("button","새 결과 반영");
    btn.onclick=async()=>{install(await get(source),new URLSearchParams(location.hash.slice(1)));$("updates").replaceChildren()};
    $("updates").replaceChildren(el("small","새로 저장된 기록이 있습니다."),btn);
   }
  }
 }catch(e){console.warn(e)}
 finally{if(!db.final)setTimeout(poll,6000)}
}
(async()=>{
 initNavigation();
 $("split").onchange=()=>choose();
 $("run").onchange=$("rollout").onchange=()=>refreshRows(true);
 $("go-talk").onclick=()=>$("rounds").scrollIntoView({block:"start"});
 install(await get(source),h);
 if(!db.final)setTimeout(poll,6000);
})().catch(e=>{$("status").textContent=e.message;console.error(e)});
