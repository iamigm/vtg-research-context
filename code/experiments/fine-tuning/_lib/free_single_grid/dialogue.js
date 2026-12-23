// Shared by Free Single Grid and the cross-method board. The model input PNG
// is never drawn on. Cell descriptions and PTS are separate HTML elements.
(() => {
 const make=(tag,cls,value)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(value!=null)e.textContent=value;return e};
 const note=text=>make("p","sg-note",text), seconds=t=>Number.isFinite(t)?t.toFixed(3)+"초":"없음";
 const reason={invalid:"시각 해석 실패",outside_video:"영상 밖",no_pts_in_window:"범위에 프레임 없음",duplicate:"중복 프레임"};
 function link(label,url){
  const a=make("a","",label); a.target="_blank"; a.rel="noopener"; a.href=url; return a;
 }
 function message(kind,label,content){
  const e=make("div","sg-bubble sg-"+kind);e.append(make("b","sg-role",label));
  if(content instanceof Node)e.append(content);else e.append(make("p","sg-raw",content||"출력 없음"));
  return e;
 }
 function prompt(short,raw){
  const e=message("instruction","지시",short);
  if(raw){const d=make("details","sg-prompt");d.append(make("summary","","지시 원문"),make("p","sg-raw",raw));e.append(d)}
  return e;
 }
 function image(meta,arm,opt){
  const area=make("div","sg-evidence"),a=link("",opt.rawURL(meta.image)),photo=make("img","sg-image");
  photo.src=a.href;photo.alt=arm+"에 입력한 이미지 원본";photo.width=meta.hw[1];photo.height=meta.hw[0];photo.loading="lazy";
  a.append(photo);a.title="원본 PNG를 새 탭에서 열기";
  const grid=arm==="Grid",cells=make("div",grid?"sg-cells sg-grid":"sg-cells");
  const text=grid?"왼쪽 위부터 시간순입니다. 중앙이 요청 시각에 가장 가까운 장면입니다.":"요청 시각에 가장 가까운 장면입니다.";
  area.append(make("b","","대화에 추가한 이미지 1장"),note(text),a,
    note("실제 프레임 시각(PTS)을 누르면 원본 영상에서 볼 수 있습니다. 아래 표시는 입력 이미지에 포함되지 않습니다."));
  meta.cells.forEach((cell,i)=>{
   const middle=grid&&i===4;
   const label=cell.blank?(reason[cell.reason]||"빈칸"):seconds(cell.pts);
   const btn=make("button",middle?"sg-middle":"",(middle?"중앙 ":"")+label);
   btn.type="button";btn.title="목표 "+seconds(cell.target)+(cell.blank?"":" / 원본 프레임 "+cell.frame_id);
   btn.disabled=cell.blank||!opt.seek;
   btn.onclick=()=>opt.seek(cell.pts);
   cells.append(btn);
  });
  area.append(cells,note(meta.hw[1]+" × "+meta.hw[0]+" px, 시각 토큰 "+meta.visual_tokens+"개"));
  return area;
 }
 function panel(record,stage,opt){
  const {g,n,title,jsonUrl}=record,r=g.rollouts[n];
  const card=make("article","sg-card");card.dataset.arm=g.arm;card.dataset.epoch=g.epoch;
  card.append(make("h4","sg-title",title));
  if(!stage){
   card.append(message("instruction","2 FPS 영상과 원래 query",g.query),
    message("reply","첫 예측",g.initial.answer));
  }else if(stage<4){
   const h=r.rounds[stage-1],actions=r.actions.filter(a=>a.turn===stage);
   const q=actions.find(a=>a.field!=="timestamp")||r.actions[(stage-1)*2];
   const t=actions.find(a=>a.field==="timestamp")||r.actions[(stage-1)*2+1];
   const asked=message("reply","모델이 만든 질문",h.task);
   const when=message("reply","모델이 고른 시각의 생성 원문",h.timestamp_raw);
   when.append(note("해석한 요청 시각 "+seconds(h.requested)));
   card.append(prompt("사건이 일어난 구간을 더 정확하게 찾으려면 무엇을 확인해야 할까요? 새 이미지로 답할 질문을 하나 만드세요.",q?.prompt),asked,
      prompt("이 질문을 확인할 시각을 한 개 고르세요.",t?.prompt),when,image(h.observation,g.arm,opt),
      prompt("새 이미지에 보이는 근거로 질문에 한 문장으로 답하세요.",h.answer_prompt),
      message("reply","모델의 답변",h.answer),
      note("질문 "+q.ids.length+"개, 시각 "+t.ids.length+"개, 답변 "+h.answer_tokens+"개의 토큰을 생성했습니다."+
        ((q.truncated||t.truncated||h.answer_truncated)?" 길이 한도에 도달한 응답이 있습니다.":"")));
   if(r.qa?.turn===stage)card.append(note("학습용 문답 보상 계산에서 GT 정수부의 평균 교차 엔트로피가 "+r.qa.before.toFixed(4)+"에서 "+r.qa.after.toFixed(4)+" nat으로 바뀌었습니다. 이 값은 대화에 포함되지 않습니다."));
  }else{
   card.append(prompt("원래 질문과 세 차례의 관측을 모두 반영해 사건의 전체 시간 구간을 예측하세요.",r.final_prompt),message("reply","최종 예측",r.final.answer),
    make("b","sg-change","tIoU "+g.initial.iou.toFixed(3)+" → "+r.final.iou.toFixed(3)));
   if(g.split==="train")card.append(note("경로 보상 "+g.rewards[n].toFixed(4)+", 같은 query 안에서 표준화한 값 "+g.advantages[n].toFixed(4)));
   if(jsonUrl)card.append(link("이 실행의 원자료 JSON",jsonUrl));
  }
  return card;
 }
 window.renderGridDialogue=(target,panels,opt)=>{
  const root=make("div","sg-dialogue");
  const head=make("div","sg-top");
  const toggle=make("button","","모든 지시 원문 펼치기");toggle.type="button";
  toggle.onclick=()=>{const open=!!root.querySelector(".sg-prompt:not([open])");root.querySelectorAll(".sg-prompt").forEach(d=>d.open=open);toggle.textContent=open?"지시 원문 접기":"모든 지시 원문 펼치기"};
  head.append(note("같은 대화가 아래 순서로 이어집니다. 지시는 한국어로 요약했고 모델의 응답은 원문입니다."),toggle);
  root.append(head);
  ["처음 입력과 구간 예측","첫 번째 관측","두 번째 관측","세 번째 관측","최종 구간 예측"].forEach((label,i)=>{
   const section=make("section","sg-stage"+(panels.length===2?" sg-side":""));
   section.dataset.stage=i;section.append(make("h3","sg-label",label));
   for(const p of panels)section.append(panel(p,i,opt));
   root.append(section);
  });
  target.replaceChildren(root);
 };
})();
