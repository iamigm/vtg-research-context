// The cross-method board imports this renderer too. All generated text is untrusted.
window.renderBeliefDialogue=(target,g,n,{rawURL,seek})=>{
 const make=(tag,cls,txt)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(txt!=null)e.textContent=txt;return e};
 const field=(name,body)=>{const e=make("div","bu-field");e.append(make("b","",name),make("p","",body||"출력 없음"));return e};
 const t=v=>Number.isFinite(v)?v.toFixed(3)+"초":"해석 불가";
 const cards=g.rollouts[n].rounds.map(h=>{
  const card=make("article","bu-card"),top=make("h3","",h.turn+"회 관측"),m=h.observation,p=h.prediction;
  if(g.branch_turn===h.turn)top.append(make("small","","　학습 분기"));
  const head=make("div","bu-sides"),ideas=make("div"),action=make("div");
  const labels={C:"잠정적인 공통 전제",U:"남은 의문",H1:"가설 1",H2:"가설 2"};
  for(const [key,name] of Object.entries(labels))ideas.append(field(name,h.G?.[key]));
  const raw=make("details");raw.append(make("summary","","가설 생성 원문"),make("p","",h.G_raw));ideas.append(raw);
  const photo=make("img","sg-image");photo.alt=h.turn+"회 실제 입력 이미지";photo.src=rawURL(m.image);photo.loading="lazy";
  const a=make("a");a.href=photo.src;a.target="_blank";a.rel="noopener";a.append(photo);
  const pts=m.source_pts[0],b=make("button","","실제 PTS "+t(pts));
  b.type="button";b.disabled=!Number.isFinite(pts);b.onclick=()=>seek(pts);
  action.append(field("관측 질문",h.task),make("p","","요청 "+t(h.requested)+" · 생성 원문 "+(h.timestamp_raw||"없음")),a,b,
    make("small","","　"+m.hw[1]+" × "+m.hw[0]+" px · visual token "+m.visual_tokens+"개"));
  if(!Number.isFinite(pts))action.append(make("p","miss","요청에 해당하는 원본 프레임이 없어 빈 입력으로 처리했습니다."));
  head.append(ideas,action);
  const result=make("button","bu-pred",p.failure?"해석 실패":p.interval.map(t).join(" – "));
  result.disabled=!!p.failure;result.onclick=()=>seek(...p.interval);
  card.append(top,head,field("이미지 판독과 근거 · 동결 모델",h.answer),field("지지·반박·미해결 내용과 판단 · LoRA",h.assessment),
    field("갱신한 구간 · 동결 모델",p.answer),result,make("b","","　tIoU "+p.iou.toFixed(4)));
  return card;
 });
 target.replaceChildren(...cards);
};
