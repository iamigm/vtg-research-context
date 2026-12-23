// The original path, sampled continuations and proposal rankings come from the same run.
// Do not substitute samples from a different branch budget or recompute winners from GT.
function explain(row,item,cond,k,m,guidedGroup=null){
 const first=row.initial, steps=first.steps||[], all=row.candidates||[], picked=cond?.selected||[];
 const chosen=(cond?.selection||[]).slice(0,m), selectedById=new Map(picked.map(v=>[v.id,v]));
 const byId=new Map(all.map(v=>[v.id,v])), paths=picked.map(v=>byId.get(v.id)).filter(Boolean);
 const body=$("diagnosis"), choices=$("choices"), more=$("tokens");
 const box=cls=>el("div",undefined,"bx-"+cls), text=s=>el("p",s,"small");
 const fmt=(n,d=2)=>Number.isFinite(n)?n>0&&n<.5*10**-d?n.toExponential(1):f(n,d):"—";
 const pct=(n,d=2)=>Number.isFinite(n)?fmt(100*n,d)+"%":"—";
 const unit=x=>Number.isInteger(x)?f(x,1):String(x);
 const span=v=>v?v.map(unit).join("–")+"초":"구간 해석 실패";
 const side=c=>c.side==="start"?"시작":"종료";
 const change=c=>steps[c.position].piece+" → "+c.piece;
 const label=c=>side(c)+" 시각의 "+(c.position+1)+"번째 token "+change(c);
 const result=c=>row.branches[c.id], rank=id=>chosen.findIndex(p=>p.branch_ids.includes(id))+1;
 const via=c=>!selectedById.has(c.id)?"미선택":selectedById.get(c.id).residual?"확률에 따라 추출":"확률 상위";
 const lead=chosen[0]?.branch_ids?.[0]||paths[0]?.id;
 const legend=items=>{
   const group=box("legend");
   for(const [cls,name] of items)group.append(el("span",name,"bx-"+cls));
   return group;
 };
 function fold(title,...nodes){const content=box("more");content.append(...nodes);return details(title,content)}
 function action(name,cls,click){
   const node=el("button",name,cls);node.type="button";node.onclick=click;return node;
 }
 const play=interval=>cue(span(interval),...interval);
 const firstChoices=cond?.selection?.[0]?.ranking||[], tail=picked.filter(v=>v.residual).length;
 const fixed=picked.length-tail;
 body.replaceChildren();choices.replaceChildren();more.replaceChildren();
 $("bx-title").textContent=guidedGroup?"첫 예측에서 어떤 구간을 추가로 제안했나?":"첫 예측에서 각 token의 확률은 얼마였나?";
 $("bx-intro").textContent=guidedGroup?"숫자 한 자리나 소수점을 바꾸고 그 뒤부터 모델이 다시 답을 생성합니다. 이렇게 다른 답으로 갈라지는 위치가 분기점(Branch point)입니다.":"Free는 추가 제안을 받지 않습니다. 아래에는 공통 첫 예측의 token별 확률을 표시합니다. 분기 표시는 Proposal-Guided에서 같은 첫 예측을 어떻게 활용하는지 보여 주는 참고 정보입니다.";
 const actual=box("actual");
 if(guidedGroup){
   const gs=guidedGroup.proposals||[], same=+guidedGroup.k===+k&&+guidedGroup.m===+m;
   actual.append(el("b","Proposal-Guided에 실제로 전달한 순서"),el("span",gs.length?gs.map((v,i)=>(i+1)+". "+span(v)).join("　"):"추가 제안 없음"));
   if(!same)actual.append(text("실제 입력은 K = "+guidedGroup.k+", M = "+guidedGroup.m+" 설정입니다. 아래는 선택한 다른 설정의 분석입니다."));
   else if(gs.length>1&&gs.some((v,i)=>span(v)!==span(chosen[i]?.interval)))actual.append(text("선정 후 순서를 섞어서 전달했습니다. 아래에는 고른 순서대로 표시합니다."));
 }
 if(guidedGroup)body.append(el("h4","1. 첫 예측에서 어느 token을 바꿨나?"));
 body.append(el("p",first.answer,"bx-answer"));
 const sites=box("sites"), controls=new Map(), detail=box("explore");
 detail.id="bx-explore";
 for(const [key,name] of [["start","시작"],["end","종료"]]){
   const group=box("time"), parts=box("parts");
   group.append(el("b",name+" 시각 (초)"),parts);
   steps.forEach((s,index)=>{
     if(!s.roles?.some(r=>r.startsWith(key+".")))return;
     const trials=paths.filter(c=>c.position===index).length;
     const prob=s.decision?s.probability:Number.isFinite(s.logp)?Math.exp(s.logp):null;
     const btn=s.decision?action(undefined,"bx-site",()=>inspect(index)):el("div",undefined,"bx-static");
     if(s.decision){
       controls.set(index,btn);btn.setAttribute("aria-controls",detail.id);
       btn.setAttribute("aria-pressed","false");
       if(trials)btn.classList.add("bx-fork");
     }
     const status=trials?"분기 "+trials+"개":s.decision?"분기 없음":"소수부";
     btn.append(el("strong",s.piece),el("span",pct(prob,1)),el("small",status));
     btn.setAttribute("aria-label",name+" 시각, "+(index+1)+"번째 token "+s.piece+", "+pct(prob)+", "+status);
     parts.append(btn);
   });
   if(parts.childElementCount)sites.append(group);
 }
 if(sites.childElementCount)body.append(sites,
   legend([["new","실제로 분기한 위치"],["current","지금 보는 위치"],["muted","이 설정에서 분기하지 않은 위치"]]),
   text("숫자나 소수점을 누르면 해당 위치의 후보별 확률이 나옵니다. 정수와 소수점은 그 위치에 허용된 token만으로 확률을 다시 계산했습니다. 소수부는 분기 대상에서 제외했으며 전체 어휘에서의 확률을 표시합니다."));
 const rule=tail?"확률 상위 "+fixed+"개를 먼저 고르고, 나머지 중 1개를 분기 확률에 비례해 뽑았습니다.":picked.length?"가능한 분기를 모두 생성했습니다.":"생성한 분기가 없습니다.";
 body.append(el("h4",guidedGroup?"2. 다른 token을 고르면 뒤의 답은 어떻게 달라지나?":"첫 예측의 token 분포와 참고용 분기"),
   text("가능한 분기 "+all.length+"개 중 "+picked.length+"개를 생성했습니다(K = "+k+"). "+rule),detail);
 if(!cond||!row.supported)detail.append(text("첫 예측에서 분기할 수 있는 형식의 시각을 찾지 못했습니다."));
 function pathLink(id){
   const c=byId.get(id);
   return action(label(c),"bx-jump",()=>{
     inspect(c.position,id);
     controls.get(c.position)?.focus({preventScroll:true});
     sites.scrollIntoView({block:"start",behavior:"auto"});
   });
 }
 function inspect(pos,id){
   const s=steps[pos], here=all.filter(c=>c.position===pos);
   const original={piece:s.piece,conditional:s.probability};
   const records=[original,...here].sort((a,b)=>b.conditional-a.conditional);
   const focus=byId.get(id)||here.find(c=>rank(c.id))||here.find(c=>selectedById.has(c.id));
   for(const [i,btn] of controls)btn.setAttribute("aria-pressed",String(i===pos));
   const dist=box("dist"), resultBox=box("continuation"), options=new Map();
   detail.replaceChildren(dist,resultBox);
   dist.append(el("b",stepRole(s)+" ("+(pos+1)+"번째 token)의 확률"),
      legend([["old","첫 예측"],["new","다시 생성"],["muted","미선택"]]));
   const scale=box("scale"), marks=box("ticks");
   marks.append(el("span","0"),el("span","50"),el("span","100"));
   scale.append(el("span","token"),marks,el("span","확률 (%)"));dist.append(scale);
   for(const c of records){
     const use=selectedById.has(c.id), kind=c===original?"old":use?"new":"muted";
     const bar=use?action(undefined,"bx-bar bx-new bx-route",()=>preview(c)):box("bar bx-"+kind);
     const rail=box("rail"), ink=el("i");
     ink.style.width=100*c.conditional+"%";rail.append(ink);
     if(use){options.set(c.id,bar);bar.setAttribute("aria-label",label(c)+", "+pct(c.conditional)+", 다시 생성한 답 보기")}
     bar.append(el("b",c.piece),rail,el("span",pct(c.conditional)));dist.append(bar);
   }
   if(options.size)dist.append(text("초록색 행을 누르면 해당 token으로 이어 쓴 답을 볼 수 있습니다."));
   function preview(c){
     for(const [key,btn] of options)btn.setAttribute("aria-pressed",String(key===c.id));
     const r=result(c), place=rank(c.id);
     resultBox.replaceChildren(el("b",stepRole(s)+"의 분기점　"+change(c)));
     const diff=box("diff");
     for(const [title,answer] of [["첫 예측",first],["분기 후",r]]){
        const line=box("line"), raw=el("samp");
        const prefix=answer.steps.slice(0,pos).map(d=>d.piece).join("");
        const piece=answer.steps[pos].piece;
        const rest=answer.steps.slice(pos+1).map(d=>d.piece).join("");
        raw.append(document.createTextNode(prefix),el("mark",piece),el("span",rest));
        line.append(el("b",title),raw);diff.append(line);
     }
     resultBox.append(diff,legend([["old","첫 예측 token"],["new","바꾼 token과 새로 생성한 뒷부분"]]));
     const why=box("math");
     why.append(el("b","분기 확률 "+pct(c.probability,3)),
       el("p",pct(Math.exp(c.log_prefix),3)+" × "+pct(c.conditional,3)+" ≈ "+pct(c.probability,3)),
       text("앞선 분기 대상에서 첫 예측을 모두 따를 확률에, 여기서 ‘"+c.piece+"’을 고를 확률을 곱했습니다."));
     const outcome=box("outcome");
     outcome.append(el("b","분기 확률 "+c.rank+"위 ("+via(c)+")"));
     if(!r.failure&&r.interval)outcome.append(play(r.interval));
     outcome.append(el("span",r.failure?"구간 해석 실패로 제외":place?"제안 "+place+"에 선정":span(first.interval)===span(r.interval)?"첫 예측과 같아 제외":"최종 제안에 미선정"));
     resultBox.append(why,outcome);
   }
   if(focus)preview(focus);
   else resultBox.append(el("b","첫 예측 token ‘"+s.piece+"’의 확률은 "+pct(s.probability)+"입니다."),
       text(here.length?"이번 설정에서는 이 위치에서 다른 token으로 이어 쓴 경로가 없습니다. 분기 수가 표시된 위치를 선택하세요.":"이 위치는 허용된 token이 하나여서 다른 경로로 갈라질 수 없습니다."));
 }
 if(controls.size)inspect(byId.get(lead)?.position??controls.keys().next().value,lead);
 if(guidedGroup)choices.append(el("h4","3. 어떤 구간을 최종 제안으로 골랐나?"));
 choices.append(
   text("생성한 "+picked.length+"개 경로 중 유효한 구간이 나온 경로는 "+(cond?.valid_count??0)+"개입니다. 같은 구간은 하나로 합치고 첫 예측과 같은 구간은 제외해 후보 "+firstChoices.length+"개가 남았습니다. 이 중 최대 "+m+"개를 고릅니다(M = "+m+")."));
 if(chosen.length){
   const timeline=box("timeline");
   const axis=box("axis");
   axis.append(el("span","0"),el("b","영상 시간 (초)"),el("span",f(item.duration,2)));
   timeline.append(legend([["gt","GT (비교용)"],["old","첫 예측"],["new","선정한 제안"]]), axis);
   let cropped=false;
   const rows=[["GT",item.gt,"gt"],["첫 예측",first.interval,"old"],...chosen.map((p,i)=>["제안 "+(i+1),p.interval,"new"])];
   for(const [name,v,cls] of rows){
     if(!v)continue;
     const line=box("track bx-"+cls), rail=box("rail"), ink=el("i");
     const clip=t=>Math.max(0,Math.min(1,t/item.duration));
     ink.style.left=100*clip(v[0])+"%";ink.style.width=100*(clip(v[1])-clip(v[0]))+"%";
     if(v[1]>item.duration||v[0]<0)cropped=true;
     rail.append(ink);line.append(el("b",name),rail,play(v));timeline.append(line);
   }
   if(cropped)timeline.append(text("막대는 영상 길이까지만 그렸습니다. 시각과 점수는 원래 예측값을 사용합니다."));
   choices.append(timeline,
     text("점수 = 같은 구간으로 이어진 분기 확률의 합 × (1 − 최대 tIoU). tIoU는 두 구간이 겹친 길이를 합집합의 길이로 나눈 값입니다. 첫 예측과 이미 고른 제안 중 가장 많이 겹친 값으로 매번 점수를 다시 계산해 가장 높은 구간을 고릅니다. GT는 선정에 쓰지 않습니다."));
   const cards=box("picks");
   for(const [i,r] of chosen.entries()){
     const card=box("pick"), why=box("links");
     why.append(el("span","이 구간을 만든 분기"));
     for(const id of r.branch_ids)why.append(pathLink(id));
     card.append(el("b","제안 "+(i+1)+"　"+span(r.interval)),
       el("p","점수 "+fmt(r.score,5)+" ≈ "+fmt(r.mass,5)+" × (1 − "+fmt(r.max_iou,4)+")","bx-score"),
       text("비교 대상은 "+(i?"첫 예측과 제안 1":"첫 예측")+"입니다. "+(r.ranking.length>1?"차순위는 "+span(r.ranking[1].interval)+"로 점수는 "+fmt(r.ranking[1].score,5)+"입니다.":"남은 후보가 하나입니다.")),why);
     const rows=r.ranking.map((z,j)=>{
       const links=box("links");
       for(const id of z.branch_ids)links.append(pathLink(id));
       return [j+1,play(z.interval),fmt(z.mass,6),fmt(z.max_iou,5),fmt(z.score,6),links];
     });
     card.append(fold((i+1)+"차 후보 "+rows.length+"개의 점수 비교",table(["순위","구간 (초)","분기 확률 합","최대 tIoU","점수","분기점 보기"],rows)));
     cards.append(card);
   }
   choices.append(cards);
 } else choices.append(text("첫 예측과 다른 유효한 제안이 없습니다."));
 if(actual.childElementCount)choices.append(actual);
 choices.append(text("K는 다시 생성할 경로 수, M은 제안할 구간 수의 상한입니다. 분기 설정을 바꿔도 저장된 학습·평가 입력은 바뀌지 않습니다."));
 if(!guidedGroup){
   const summary=fold("참고용 분석 열기 — Proposal-Guided의 구간 선정 과정",...choices.childNodes);
   choices.append(summary);
 }
 const roll=box("raw");
 for(const c of paths){
   const r=result(c), p=rank(c.id);
   const panel=fold(c.rank+"위　"+label(c)+"　"+span(r.failure?null:r.interval)+(p?" (제안 "+p+")":""),
      text("분기 확률 "+pct(c.probability,5)+" ("+via(c)+")"),el("p",r.answer,"bx-answer"),pathLink(c.id));
   panel.ontoggle=()=>{if(panel.open&&!panel.querySelector("table"))panel.lastChild.append(tokens(r))};
   roll.append(panel);
 }
 const header=text("순번은 첫 예측의 맨 앞 token부터 1로 셉니다. 앞선 분기 대상에서 첫 예측을 계속 따를 확률에 해당 위치의 대안 확률을 곱하면 분기 확률입니다. 소수부와 출력 형식은 이 계산에서 제외합니다.");
 more.append(details("다시 생성한 "+paths.length+"개 경로의 원문과 token별 확률",roll),
   fold("가능한 분기 "+all.length+"개와 선택 결과",header,
     table(["순위","첫 예측에서 바꾼 token","앞선 선택 유지 확률","대안 확률","분기 확률","생성 여부"],
       all.map(c=>[c.rank,selectedById.has(c.id)?pathLink(c.id):label(c),pct(Math.exp(c.log_prefix),5),pct(c.conditional,5),pct(c.probability,5),via(c)]))),
   fold("첫 예측의 모든 token과 확률",text("유효 후보 내 확률은 각 위치에서 허용된 token끼리 다시 계산한 값입니다. 원래 확률은 전체 어휘를 대상으로 합니다."),tokens(first)),
   link("이 영상의 분기 원자료 JSON",rawURL(item.branch)));
}
