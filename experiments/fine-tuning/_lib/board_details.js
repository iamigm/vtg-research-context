/* Expand the recorded inference steps for the selected sample in place. */
const openTraces=new Map();
function traceLink(method,output,r) {
 const args=new URLSearchParams({split:data.scope,sample:r.sample_key});
 if(output.trajectory){
  if(method.family==="proposal-guided-image-reasoning"){
   const url=new URL(output.trajectory,location.href);
   const saved=new URLSearchParams(url.hash.slice(1));
   const expected=method.policy+(data.scope==="test"?"":String(output.epoch));
   const code=[saved.get("left"),saved.get("right")].find(x=>x===expected||x?.startsWith(expected+"-k"))||expected;
   args.set("epoch",code);
   url.hash=args.toString();return url.href;
  }
  return output.trajectory;
 }
 if(method.family==="entropy-rl-tiou-rl"){
  if(data.scope!=="test")return null;
  args.set("method",method.id);
 }else if(method.baseline){
  args.set("method",method.id);
  return "../../../zero-shot-gt-sft/viewer.html#"+args;
 }
 return method.family?"../../../"+method.family+"/viewer.html#"+args:null;
}
function checkpointName(epoch){
 return epoch===0?"학습 전 가중치":"epoch "+epoch+" 가중치";
}
async function dialogueForSample(target,m,o,r){
 if(o.conversation){
  const rawURL=path=>new URL(frameRoot+o.conversation.root+path,location.href).href;
  const jsonUrl=rawURL(o.conversation.path);
  const g=JSON.parse(await read(jsonUrl)),t=g.rollouts?.[0];
  const equal=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
  if(g.sample_key!==r.sample_key||g.arm!==m.policy||g.split!==data.scope||g.epoch!==o.epoch||
     g.video_id!==r.video_id||g.query!==r.query||!equal(g.gt,r.gt)||g.rollouts.length!==1||
     !equal(t.final.interval,o.interval)||t.final.answer!==o.answer||Math.abs(t.final.iou-o.iou)>1e-7||
     !equal(g.initial_input.frame_ids,o.frame_ids)||!equal(t.rounds.map(v=>v.requested),o.conversation.requested)||
     !equal(t.rounds.map(v=>v.observation.source_pts),o.conversation.pts))
      throw Error("한 대화의 시각 정보와 평가 기록이 다릅니다.");
  if(!target.isConnected||current!==r)return;
  const seek=start=>{video.pause();stopAt=pending=null;video.currentTime=Math.max(0,Math.min(r.duration,start));video.scrollIntoView({block:"center"})};
  if(m.policy==="BeliefUpdate")window.renderBeliefDialogue(target,g,0,{rawURL,seek});
  else window.renderGridDialogue(target,[{g,n:0,title:m.label+" ("+checkpointName(g.epoch)+")",jsonUrl}],{rawURL,seek});
  target.dataset.ready=r.sample_key;
  return;
 }
 const root=frameRoot+o.image_root.replace(/media\/$/,"");
 const opt=new URLSearchParams(new URL(o.trajectory,location.href).hash.slice(1));
 const selection=m.policy==="B"&&opt.has("k")?"k"+Number(opt.get("k"))+"-m"+Number(opt.get("m")):"";
 let path="evaluation/"+data.scope+"/"+m.policy+"/";
 if(data.scope==="val"){
  path+="epoch_"+o.epoch+"/";
  if(selection&&selection!=="k8-m2")path+=selection+"/";
 }
 const rawURL=p=>new URL(root+p,location.href).href;
 const jsonUrl=rawURL(path+"groups/"+encodeURIComponent(r.sample_key)+".json");
 const g=JSON.parse(await read(jsonUrl)),t=g.rollouts?.[0];
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 if(g.sample_key!==r.sample_key||g.video_id!==r.video_id||g.query!==r.query||!equal(g.gt,r.gt)||
    g.arm!==m.policy||g.split!==data.scope||g.epoch!==o.epoch||g.rollouts.length!==1||
    t?.final.answer!==o.answer||Math.abs(t.final.iou-o.iou)>1e-7||!equal(t.final.interval,o.interval)||
    !equal(t.rounds.map(x=>x.requested),o.timestamps)||!equal(t.rounds.map(x=>x.observation.frame_ids),o.request_frames)||
    !equal(t.merged_input.frame_ids,o.frame_ids))throw Error("관측 기록이 선택한 방법의 예측과 일치하지 않습니다.");
 if(!target.isConnected||current!==r)return;
 const host=el("div"),label=m.label+" ("+checkpointName(g.epoch)+")";
 const seek=(start,end)=>{
  if(Number.isFinite(end)&&end>start)play([start,end]);
  else{video.pause();pending=stopAt=null;video.currentTime=Math.max(0,Math.min(r.duration,start));}
  video.scrollIntoView({block:"center",behavior:"smooth"});
 };
 window.renderObservationDialogue(host,[{g,n:0,title:label,jsonUrl}],{rawURL,seek,compact:true});
 const caption=el("p",null,"trace-caption");
 if(m.family==="proposal-guided-image-reasoning"){
  caption.textContent=(g.arm==="A"?"Free는 다른 후보 구간을 받지 않습니다.":"Proposal-Guided는 첫 예측의 숫자 토큰을 바꿔 얻은 후보 중 "+g.proposals.length+"개를 추가로 받았습니다.");
 }else caption.textContent=m.label+"의 관측 기록입니다.";
 target.replaceChildren(caption,host);
 target.dataset.ready=r.sample_key;
}
function recordDetails(target,m,o,r){
 const base=methods[byId("B")].byKey.get(r.sample_key).free;
 const context=el("dl",null,"trace-facts");
 const add=(label,value)=>context.append(el("dt",label),el("dd",value));
 const description=()=>{
  if(m.id==="entropy-rl")return "추가 관측 뒤 답변의 token entropy가 얼마나 줄었는지로 관측 시각을 선택하는 정책을 학습했습니다.";
  if(m.id==="tiou-rl")return "추가 관측 뒤 GT와 겹치는 정도가 얼마나 늘었는지로 관측 시각을 선택하는 정책을 학습했습니다.";
  if(m.id==="untrained")return "학습 전 모델이 첫 예측과 영상을 보고 추가할 시각을 골랐습니다.";
  if(m.id.startsWith("GT-SFT")||m.id.startsWith("epoch_"))return "Train 256개에서 GT 구간을 예측하도록 학습했습니다. 이 영상에는 "+checkpointName(Number(o.tag.split("_").pop()))+"를 사용했습니다.";
  if(m.baseline)return "별도 학습 없이 원본 Qwen3-VL-8B-Instruct에 영상과 query를 한 번 입력했습니다.";
  return m.label+"의 저장된 입력과 예측입니다.";
 };
 if(o.timestamps?.length){
  add("첫 예측",base.answer+", tIoU "+score(o.initial_iou??base.iou));
  add("모델이 고른 시각",o.timestamps.map(stamp).join(", ")+"초");
  add("추가 프레임",o.requested_pairs.flat().length+"장 (시각별로 가장 가까운 미사용 프레임 2장씩)");
  if(Number.isFinite(o.initial_H)&&Number.isFinite(o.H))add("Token entropy",o.initial_H.toFixed(4)+" → "+o.H.toFixed(4)+" nat");
 } else {
  add("Frame sampling",observationName(o.observed));
  add("입력 내용",r.query);
 }
 add("모델 입력",o.frame_ids.length+"장, 영상 전체 평균 "+(o.frame_ids.length/r.duration).toFixed(2)+" FPS, "+o.hw[1]+" × "+o.hw[0]+" px");
 if(Number.isFinite(o.input_tokens))add("입력 토큰",o.input_tokens.toLocaleString()+"개 (시각 토큰 "+o.visual_tokens.toLocaleString()+"개 포함)");
 add("최종 예측",o.answer||"응답 없음");
 add("GT와 겹친 정도","tIoU "+score(o.iou));
 if(Number.isFinite(o.confidence))add("Confidence",o.confidence.toFixed(4));
 if(data.scope==="val"&&m.group.startsWith("GT-SFT")&&o.condition==="B"){
  for(const key of ["epoch_1-B","epoch_2-B","epoch_3-B","epoch_4-B","GT-SFT-B"]){
   const ep=methods[byId(key)]?.byKey.get(r.sample_key)?.free;
   if(ep)add(ep.tag.replace("_"," "),ep.answer+", tIoU "+score(ep.iou));
  }
 }
 target.replaceChildren(el("p",description(),"trace-caption"),context);
 target.dataset.ready=r.sample_key;
}
function showTraces(r){
 const container=$("method-traces");
 container.replaceChildren();
 const a=methods[pair[0]];
 const compare=link("같은 영상에서 다른 방법과 비교","../../../method-comparison/viewer.html#"+new URLSearchParams({
  split:data.scope,sample:r.sample_key,ref:a.id,vs:a.id==="B"?"GT-SFT-B":"B"}));
 if(methodMode)$("links").prepend(compare);
 if(!methodMode){
  const toggle=el("button",null,"trace-toggle");
  const header=el("div",null,"trace-header");
  header.append(el("b","방법별 예측 과정"),toggle);container.append(header);
  const panels=()=>Array.from(container.querySelectorAll(".method-trace"));
  function reflect(){
   const expanded=panels().every(p=>p.open);
   toggle.textContent=expanded?"두 방법 모두 접기":"두 방법 모두 펼치기";
   toggle.setAttribute("aria-expanded",String(expanded));
  }
  toggle.type="button";
  toggle.onclick=()=>{const open=panels().some(p=>!p.open);for(const p of panels())p.open=open;reflect();};
  header.addEventListener("trace:change",reflect);
  queueMicrotask(reflect);
 }
 for(const [i,o] of r.outputs.entries()){
  const m=methods[pair[i]],dialogue=Boolean(o.conversation||(o.trajectory&&o.request_frames&&o.image_root));
  const wrap=el("details",null,"method-trace");
  wrap.dataset.method=m.id;
  wrap.style.setProperty("--trace-tone",i?"var(--test)":"var(--ref)");
  const title=el("summary");
  const heading=el("span",m.label,"trace-name");
  title.append(heading,el("span",dialogue?"첫 예측부터 세 번의 관측 대화와 이미지, 최종 예측까지":o.timestamps?.length?"첫 예측, 관측 시각과 최종 예측":"모델 입력과 예측 과정","trace-kind"));
  const target=el("div",null,"trace-content");
  wrap.append(title,target);
  const url=traceLink(m,o,r);
  if(!methodMode&&url)wrap.append(link("이 영상의 "+m.label+" 상세 페이지",url));
  let loaded=false;
  wrap.ontoggle=async()=>{
   if(!wrap.isConnected)return;
   openTraces.set(m.id,wrap.open);
   container.querySelector(".trace-header")?.dispatchEvent(new Event("trace:change"));
   if(!wrap.open||loaded)return;
   loaded=true;
   try {
    if(dialogue){
     target.textContent="저장된 관측 기록을 불러오고 있습니다.";
     await dialogueForSample(target,m,o,r);
    }else recordDetails(target,m,o,r);
   }catch(err){
    loaded=false;
    target.textContent="이 영상의 기록을 확인할 수 없습니다. "+err.message+" 다시 열어 주세요.";
   }
  };
  container.append(wrap);
  wrap.open=openTraces.get(m.id)??methodMode;
 }
}
