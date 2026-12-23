// The frozen reader's timeline, media controls and sample navigation are shared.
const scope=()=>$("split").value, sides=["left","right"], keys=()=>sides.map(id=>$(id).value);
const paths=()=>sides.map(id=>$(id+"-rollout").parentNode.hidden?0:+$(id+"-rollout").value-1);
const configs=["4-1","4-2","8-1","8-2","16-2","32-2"], mode=()=> $("km").value.split("-").map(Number);
const samples=()=>db.splits[scope()], methods=()=>db.methods[scope()], real=id=>Object.hasOwn(methods(),id);
const stages={train:"Train",val:"Val",test:"Test"};
const labels={greedy:"첫 예측",oracle:"선정 구간 상한",all:"전체 경로 상한"};
const tag=i=>i?"비교":"기준", showSpan=x=>x?x.map(t=>f(t,1)).join(" – ")+"초":"해석 실패";
const probability=n=>Number.isFinite(n)?(n>0&&n<.0001?n.toExponential(3):n.toFixed(5)):"—";
const overlap=(x,y)=>!x?0:Math.max(0,Math.min(x[1],y[1])-Math.max(x[0],y[0]))/(Math.max(x[1],y[1])-Math.min(x[0],y[0]));
const section=(name,children)=>{const box=el("section");box.append(...children);return details(name,box)};
const failure=e=>{$("record").hidden=true;$("status").textContent="저장된 기록을 열 수 없습니다. "+e.message};
const url=path=>new URL(path,new URL($("source").dataset.url,location.href)).href;
const loaded=new Map();
function fetchRecord(path){
 if(!loaded.has(path)){
   if(loaded.size>=7)loaded.delete(loaded.keys().next().value);
   loaded.set(path,get(rawURL(path)).catch(e=>{loaded.delete(path);throw e}));
 }
 return loaded.get(path);
}
function methodName(key,short=false){
 if(!real(key))return labels[key];
 const m=methods()[key];
 let name=(m.arm==="A"?"Free":"Guided")+" · "+(m.epoch?"epoch "+m.epoch:"학습 전");
 if(m.k&&m.arm==="B")name+=" · K"+m.k+" M"+m.m;
 return name+(!short&&m.count<db.counts[scope()]?" · "+m.count+"개 완료":"");
}
function currentView(){
 const [k,m]=mode(), [left,right]=keys(), [rollout,other]=paths();
 const hash=new URLSearchParams({split:scope(),left,right,k,m});
 if(scope()==="train"){hash.set("rollout",rollout+1);hash.set("other",other+1)}
 return hash;
}
function switchScope(hash=new URLSearchParams()){
 const group=samples(), train=scope()==="train", codes=Object.keys(methods()).sort();
 const kinds=group.flatMap(x=>Object.keys(x.oracle));
 const available=scope()==='test'?[db.locked.join('-')]:configs.filter(pair=>kinds.includes(pair));
 $("km").replaceChildren(...available.map(pair=>new Option("K = "+pair.replace("-"," · M = ")+(pair==="32-2"?" · 분석 전용":""),pair)));
 const id=hash.get("sample"), row=group.find(r=>r.key===id);
 const last=arm=>codes.filter(c=>c[0]===arm&&!c.includes("-")&&(!row||row.groups[c])).at(-1);
 const best=db.selected[scope()];
 const aims=best&&[best.A,best.B].every(c=>codes.includes(c)&&(!row||row.groups[c]))?[best.A,best.B]:[last("A")||"greedy",last("B")||last("A")||"oracle"];
 if(!last("B")&&last("A"))aims[0]="greedy";
 const menu=["greedy","oracle","all",...codes];
 for(const [i,side] of sides.entries()){
   const choices=$(side),route=$(side+"-rollout");
   choices.replaceChildren(...menu.map(c=>new Option(methodName(c),c)));
   const save=hash.get(side);
   choices.value=menu.includes(save)&&(!row||!real(save)||row.groups[save])?save:aims[i];
   route.replaceChildren(...[1,2,3,4].map(n=>new Option(n,n)));
   route.value=String(Math.min(4,Math.max(1,Number(hash.get(i?"other":"rollout"))||1)));
 }
 const cfg=methods()[$("right").value],pair=(hash.get("k")||cfg?.k||8)+"-"+(hash.get("m")||cfg?.m||2);
 $("km").value=available.includes(pair)?pair:available.includes("8-2")?"8-2":available[0];
 $("quick").replaceChildren();
 function shortcut(name,left,right){
   const btn=el("button",name);
   btn.onclick=()=>{$("left").value=left;$("right").value=right;filter(true)};
   $("quick").append(btn);
 }
 shortcut("첫 예측과 선정 구간","greedy","oracle");
 shortcut("전체 경로와 선정 구간","all","oracle");
 if(last("A"))shortcut("첫 예측과 Free","greedy",last("A"));
 if(last("A")&&last("B"))shortcut("Free와 Guided",...aims);
 resetSearch(hash===h);
 if(hash!==h){
   $("search").value=hash.get("q")||"";
   if(Object.hasOwn(sampleTests,hash.get("filter")))$("filter").value=hash.get("filter");
   if(Object.hasOwn(sampleOrders,hash.get("sort")))$("sort").value=hash.get("sort");
 }
 filter();
}
function filter(preserve=false){
 const pair=keys(),train=scope()==="train";
 for(const [i,side] of sides.entries())$(side+"-rollout").parentNode.hidden=!train||!real(pair[i]);
 const [k,m]=mode(),routes=paths();
 const items=samples().filter(x=>pair.every(c=>!real(c)||x.groups[c]));
 const oracle=pair.includes("oracle")||pair.includes("all");
 $("note").textContent=stages[scope()]+" · 두 조건이 모두 있는 "+items.length+" / "+db.counts[scope()]+"개. "+
   (oracle?"상한은 정답을 아는 경우 첫 예측까지 포함해 얻을 수 있는 최고 tIoU입니다. 실제 모델의 최종 점수와 구별하세요.":train?"네 경로는 같은 질문에서 독립적으로 생성했습니다.":"모델마다 한 번 생성한 결과입니다.");
 const listing=$("samples").parentElement.querySelector(".list-head span:last-child");
 listing.textContent="ΔtIoU · 비교 − 기준"+(oracle?" · K"+k+" M"+m:"");
 setSampleRows(items,x=>{
   const values=pair.map((c,i)=>real(c)?x.groups[c].scores[routes[i]]:c==="greedy"?x.base:
     (c==="all"?x.all[k]:x.oracle[k+"-"+m])??x.base);
   return {a:values[0],b:values[1],
      over:pair.some((c,i)=>real(c)?x.groups[c].over[routes[i]]:x.over),
      invalid:pair.some((c,i)=>real(c)?x.groups[c].failures[routes[i]]:x.invalid)};
 },preserve);
}
async function load(){
 const id=++rev,pair=keys(),routes=paths();
 delete document.body.dataset.sample;
 const item=subset.find(x=>x.key===$("picker").value);
 if(!item){noSamples();return}
 if(selected!==item.key){video.pause();stop=null}
 selected=item.key;$("status").textContent="관측 기록을 읽고 있습니다…";
 try{
   const [row,...groups]=await Promise.all([fetchRecord(item.branch),...pair.map(c=>real(c)?fetchRecord(item.groups[c].path):null)]);
   if(id!==rev)return;
   if(row.sample_key!==selected||groups.some((g,i)=>g&&(g.sample_key!==selected||g.arm!==pair[i][0]||g.split!==scope())))throw Error("선택한 영상과 기록이 다릅니다.");
   show(item,row,pair,groups,routes);
 }catch(e){if(id===rev)failure(e)}
}
function table(head,rows){
 const wrap=el("div",undefined,"scroll"),t=el("table"),hr=t.createTHead().insertRow();
 for(const k of head)hr.append(el("th",k));
 const body=t.createTBody();
 for(const cells of rows){
   const row=body.insertRow();
   for(const entry of cells)row.insertCell().append(entry instanceof Node?entry:document.createTextNode(entry??"—"));
 }
 wrap.append(t);return wrap;
}
function stepRole(s){
 const role=(s.roles||[])[0]||"";
 if(!role)return "출력 형식";
 const kind=role.includes("decimal_separator")?"소수점":role.includes("10^-")?"소수부":"정수부";
 return (role.startsWith("start.")?"시작 ":"종료 ")+kind;
}
function tokens(rec){
 return table(["순번","token","ID","역할","선택","유효 후보 내 확률","원래 확률","Top 30 entropy (nat)"],
    (rec.steps||[]).map((s,i)=>[i+1,JSON.stringify(s.piece),s.token_id,stepRole(s),
       s.prefix?"첫 답 유지":s.forced?"대안 강제":s.decision?("position" in rec?"확률 추출":"분기 대상"):"greedy",probability(s.probability),
       probability(Number.isFinite(s.logp)?Math.exp(s.logp):null),Number.isFinite(s.h30)?f(s.h30):"—"]));
}
function disagreement(condition,duration){
 const box=$("disagreement");box.replaceChildren();
 if(!condition?.disagreement?.length){box.append(el("p","유효한 첫 예측이 없어 시간별 차이를 계산할 수 없습니다."));return}
 const chart=el("div",undefined,"chart"),line=el("div",undefined,"mass-chart");
 const peak=Math.max(...condition.disagreement.map(r=>r[2]));
 const upper=peak>0?peak:1;
 for(const [a,b,v] of condition.disagreement){
   const segment=el("button");segment.title=f(a,2)+" – "+f(b,2)+"초 · "+probability(v);
   segment.setAttribute("aria-label",segment.title);segment.onclick=()=>cue("",a,b).click();
   segment.style.left=(a/duration*100)+"%";segment.style.width=((b-a)/duration*100)+"%";
   segment.style.setProperty("--size",100*clamp(v/upper)+"%");line.append(segment);
 }
 const axis=el("div",undefined,"axis");axis.append(el("span","0초"),el("b","영상 시간 (초)"),el("span",f(duration,2)+"초"));
 chart.append(el("span","불일치 확률질량 (0~1)","y-title"),el("span",probability(upper),"top-mark"),line,el("span","0","bottom-mark"),axis);
 const legend=el("div",undefined,"legend");
 legend.append(el("b","보라색 면적의 높이 · 첫 예측과 해당 시각의 포함 여부가 다른 경로의 가중치 합","purple"),
   el("span","그래프 위끝은 이 영상의 최댓값입니다. 값이 모두 0일 때는 1로 표시합니다. 각 구간을 누르면 재생됩니다."));
 box.append(chart,legend,details("정확한 시간별 값",table(["시작 (초)","종료 (초)","불일치 확률질량"],condition.disagreement.map(([a,b,v])=>[f(a,3),f(b,3),probability(v)]))));
}
function explain(row,item,cond,k,m){
 const list=cond?.selected||[],candidates=row.candidates||[],index=new Map(list.map(s=>[s.id,s])),byId=new Map(candidates.map(c=>[c.id,c]));
 const first=row.initial;
 const main=$("diagnosis");main.replaceChildren();
 main.append(el("p","첫 답의 confidence "+(row.confidence==null?"계산 불가":f(row.confidence))+" · 가능한 분기 "+candidates.length+"개 · 실제 생성 "+list.length+"개 · 서로 다른 유효 구간 "+(cond?.intervals?.length??0)+"개","summary-line"));
 if(row.supported===false)main.append(el("p","이 답의 시각 형식은 지원되지 않아 추가 후보를 만들지 못했습니다.","miss"));
 else if(cond)main.append(el("p","확정한 분기의 확률질량 "+probability(cond.fixed_mass)+" · 나머지 질량 "+probability(cond.residual_mass)+" · 해석에 실패한 경로의 가중치 "+probability(cond.invalid_mass),"small"));
 else main.append(el("p","지원되는 시각 형식이 없어 후보를 만들지 못했습니다.","miss"));
 disagreement(cond,item.duration);
 const choices=$("choices");
 choices.replaceChildren(el("h3","어떤 구간이 추가 후보로 남았나?"),el("p","첫 답과 같은 구간은 제외합니다. 같은 구간이 여러 번 나오면 해당 경로의 최초 이탈 확률을 더합니다. 이 합에 이미 고른 구간과 겹치지 않는 정도(1 − 최대 tIoU)를 곱해 매 단계 가장 높은 후보를 고릅니다.","small"));
 for(const [i,r] of (cond?.selection||[]).slice(0,m).entries()){
   const timeLine=el("div",undefined,"proposal-track"),bar=el("i"),truth=el("i");
   const track=(node,interval)=>{node.style.left=100*clamp(interval[0]/item.duration)+"%";node.style.width=100*(clamp(interval[1]/item.duration)-clamp(interval[0]/item.duration))+"%"};
   track(truth,item.gt);track(bar,r.interval);timeLine.append(truth,bar);
   timeLine.title=showSpan(r.interval)+" · 정답과 tIoU "+f(overlap(r.interval,item.gt));
   if(!i){
     const scale=el("div",undefined,"axis");scale.append(el("span","0초"),el("b","영상 시간 (초)"),el("span",f(item.duration,2)+"초"));
     const legend=el("div",undefined,"legend");legend.append(el("b","옅은 초록 · 정답","g"),el("b","파란 막대 · 선정 구간","b"),el("span","위에서부터 선정 순서"));
     choices.append(scale,legend);
   }
   choices.append(timeLine,section((i+1)+"순위 · "+showSpan(r.interval)+" · 선정 점수 "+probability(r.score),[
    table(["후보 구간 (초)","합산한 확률","최대 tIoU","선정 점수","같은 구간의 경로 수"],r.ranking.map(z=>[cue(showSpan(z.interval),...z.interval),probability(z.mass),f(z.max_iou),probability(z.score),z.branch_ids?.length??"—"]))]));
 }
 if(!(cond?.selection||[]).length)choices.append(el("p","추가로 제시할 수 있는 유효 구간이 없습니다.","small"));
 const trace=$("tokens");
 const showToken=(c)=>"위치 "+(c.position+1)+" · "+JSON.stringify(first.steps[c.position].piece)+" → "+JSON.stringify(c.piece);
 const roll=el("div");
 for(const selected of list){
   const c=byId.get(selected.id),r=row.branches[selected.id];
   const name=c.rank+"위 · "+showToken(c)+" · "+(r.failure?"해석 실패":showSpan(r.interval));
   const content=[el("p",selected.residual?"나머지 후보 중 확률에 따라 뽑은 경로입니다. 시간별 불일치를 계산할 때만 나머지 질량 전체를 사용합니다.":"최초 이탈 확률이 높은 순서로 확정한 경로입니다.","small"),
      el("p","최초 이탈 확률 "+probability(c.probability)+" · 불일치 가중치 "+probability(selected.weight)),field("생성 원문",r.answer)];
   if(!r.failure)content.push(cue("이 구간 재생",...r.interval));
   const detail=section(name,content);
   detail.ontoggle=()=>{if(detail.open&&!detail.querySelector("table"))detail.lastChild.append(tokens(r))};
   roll.append(detail);
 }
 const header=el("p","순번은 생성된 첫 token부터 1로 셉니다. 최초 이탈 확률은 앞선 분기 대상에서 첫 답의 선택을 모두 따를 확률과 이 위치에서 대안을 고를 확률을 곱한 값입니다. 소수부와 출력 형식은 이 곱에서 제외합니다.","small");
 trace.replaceChildren(details("실제로 생성한 "+list.length+"개 경로 · 원문 및 token별 확률",roll),
    section("가능한 분기 "+candidates.length+"개와 최초 이탈 확률",[
      header,table(["순위","첫 예측에서 바꾼 token","시작 / 종료","직전까지 첫 답 유지 확률","대안 확률","최초 이탈 확률","이번 예산에서 선택"],
       candidates.map(c=>[c.rank,showToken(c),c.side==="start"?"시작":"종료",probability(Math.exp(c.log_prefix)),probability(c.conditional),probability(c.probability),index.has(c.id)?index.get(c.id).residual?"확률 추출":"확정":"미선택"]))]),
    section("첫 예측의 token과 확률",[
       el("p","유효 후보 내 확률은 정수부와 소수점의 허용된 숫자 또는 소수점끼리 다시 계산한 값입니다. 원래 확률은 전체 어휘가 대상입니다. confidence는 정수부에서 가장 큰 Top 30 entropy를 ln(30)으로 나누고 1에서 뺀 값입니다.","small"),tokens(first)]),
    link("이 영상의 분기 원자료 JSON",rawURL(item.branch)));
}
function modelCard(g,r,j,heading){
 const s=r.rounds[j],o=s.observation;
 const card=el("article",undefined,"card "+g.arm);
 card.append(el("h3",heading),field("이미지에서 확인한 질문",s.task));
 const clock=el("div",undefined,"row");
 clock.append(el("b","모델이 고른 시각"),cue(f(s.requested,2)+"초",s.requested));
 card.append(clock,details("시각 생성 원문",el("pre",s.timestamp_raw)));
 if(o.in_range===false)card.append(el("p","영상 길이를 벗어나 가장 가까운 미관측 프레임을 가져왔습니다.","miss"));
 card.append(el("p","추가 "+o.frame_ids.length+"장 · 원본 표시 시각(초)","small"),gallery(o),
    field("해당 이미지만 보고 답한 내용",s.answer));
 if(r.qa?.turn===j+1){
   const q=r.qa,ce=el("div",undefined,"ce");
   ce.append(el("b","이 문답이 정답을 예측하는 데 얼마나 도움이 됐나?"),
     el("p","정답 시각의 정수부에 대한 평균 교차 엔트로피가 문답 추가 전 "+f(q.before)+"에서 추가 후 "+f(q.after)+"로 바뀌었습니다."),
     el("p","질문 보상 "+sign(q.reward)+" · "+(q.reward>0?"정답을 더 쉽게 예측했습니다.":q.reward<0?"정답을 예측하기 어려워졌습니다.":"차이가 없습니다.")),
     el("p","같은 프레임·이전 문답·관측 시각을 사용합니다. 양수는 개선을 뜻합니다. 단위는 정수부 token당 nat입니다.","small"));
   if(q.before_prompt&&q.after_prompt)ce.append(section("문답 추가 전과 후의 실제 입력",[
       field("추가 전",q.before_prompt),field("추가 후",q.after_prompt),
       table(["정답 정수부 token ID","추가 전 CE (nat)","추가 후 CE (nat)"],q.integer_indices.map((step,k)=>[
         q.target_ids[step],f(q.before_token_ce[k],5),f(q.after_token_ce[k],5)]))]));
   card.append(ce);
 }
 const context=[];
 for(const a of (r.actions||[]).filter(x=>x.turn===j+1)){
   context.push(field(a.field==="question"?"질문 생성 지시":"시각 선택 지시",a.prompt+(a.header||"")),field("생성 원문",a.text));
   if(a.advantages?.length){
     context.push(el("p",(a.qa_selected?"질문 보상 반영 · ":"")+"학습에 사용한 "+a.advantages.length+"개 token"),
       table(["위치 (0부터)","token ID","advantage"],a.advantages.map((value,n)=>[a.start+n,a.ids[n],f(value,6)])));
   }
 }
 context.push(field("이미지 판독 지시",s.reasoner_prompt));
 card.append(el("p","정책 "+s.policy_tokens+" tokens"+(s.policy_truncated?" · 길이 제한":"")+"  /  이미지 답변 "+s.answer_tokens+" tokens"+(s.answer_truncated?" · 길이 제한":""),"small"),
      section("실제 입력과 생성 원문"+(r.qa?" · token별 학습 가중치":""),context));
 return card;
}
function showDialogue(item,pair,groups,routes){
 const panels=groups.map((g,i)=>g&&{g,i,key:pair[i],r:g.rollouts[routes[i]],n:routes[i]}).filter(Boolean);
 const target=$("rounds");target.replaceChildren();$("dialogue").hidden=!panels.length;
 if(!panels.length)return;
 const lines=["모델이 실제로 받은 구간",...Array.from({length:3},(_,i)=>(i+1)+"회차 · 이미지 확인"),"최종 예측과 보상"].map((title,i)=>{
   const node=el("section",undefined,"round"+(panels.length<2?" solo":""));
   node.id=i<1?"presented":i<4?"turn"+i:"final";
   node.append(el("b",title,"round-title"));return node;
 });
 for(const {g,r,i,key,n} of panels){
   const title=tag(i)+" · "+methodName(key,true)+(scope()==="train"?" · 경로 "+(n+1):"");
   const intro=el("article",undefined,"card "+g.arm);
   intro.append(el("h3",title),el("p","첫 예측 "+showSpan(g.initial.interval)));
   if(g.arm==="A")intro.append(el("p","추가 후보 구간을 받지 않았습니다.","small"));
   else{
     intro.append(el("p","K = "+g.k+" · M = "+g.m+" · 실제 추가 후보 "+g.proposals.length+"개","small"));
     g.proposals.forEach((p,j)=>intro.append(cue("제시 순서 "+(j+1)+" · "+showSpan(p),...p)));
   }
   lines[0].append(intro);
   for(let j=0;j<3;j++)lines[j+1].append(modelCard(g,r,j,title));
   const card=el("article",undefined,"card "+g.arm);
   card.append(el("h3",title),prediction("최종 답변",r.final,item.base));
   if(scope()==="train"){
     card.append(el("p","경로 보상 "+f(g.rewards[n])+" · 네 경로 안에서 표준화한 값 "+sign(g.advantages[n])));
     if(g.tied)card.append(el("p","네 경로의 보상이 같습니다. 평가한 질문에만 별도 질문 보상이 반영됩니다.","small"));
   }
   card.append(details("최종 구간을 예측할 때 사용한 지시와 문답",el("pre",r.reader_prompt||r.reader_history)),
      lazyGallery("시간순으로 합친 모든 입력 프레임",r.merged_input,false),
      link("이 조건의 전체 기록 JSON",rawURL(item.groups[key].path)));
   lines[4].append(card);
 }
 target.append(...lines);
}
function show(item,row,pair,groups,routes){
 active={gt:item.gt,duration:item.duration};
 const init=row.initial_input,n=init.frame_ids.length,d=item.duration;
 const [k,m]=mode(), c=row.conditions[k], props=(c?.proposals||[]).slice(0,m), first=row.initial;
 $("id").textContent=item.id+" · "+f(d,2)+"초 · 원본 "+f(item.src,2)+" FPS";
 $("query").textContent=item.query;
 if(video.dataset.id!==item.id){video.pause();video.src=item.media;video.dataset.id=item.id;stop=null}
 const total=groups.find(Boolean)?.rollouts[0].merged_input.frame_ids.length;
 $("budget").textContent="영상 전체에서 목표 2 FPS로 "+n+"장 입력(실제 "+f(n/d,2)+" FPS)"+(total?" · "+(total-n)+"장 추가 후 전체 평균 "+f(total/d,2)+" FPS":"")+" · 가로 × 세로 "+init.hw[1]+" × "+init.hw[0]+" px";
 const axis=el("div",undefined,"axis");axis.append(el("span","0초"),el("span","영상 시간"),el("span",f(d,1)+"초"));
 const top=el("div",undefined,"lane");top.append(el("b","조건"),axis,el("b","구간 (초)"),el("b","tIoU"));
 $("lanes").replaceChildren(top);lane("정답",item.gt,null);
 const base=first.failure?null:first.interval;
 if(!pair.includes("greedy"))lane("첫 예측",base,item.base);
 const scores=pair.map((code,i)=>{
   const r=groups[i]?.rollouts[routes[i]];
   let span=base,v=item.base;
   if(r){span=r.final.failure?null:r.final.interval;v=r.final.iou}
   if(code==="oracle"||code==="all"){
     for(const p of (code==="all"?(c?.intervals||[]):props)){
       const score=overlap(p,item.gt);if(score>v){span=p;v=score}
     }
   }
   lane(tag(i)+" · "+methodName(code,true),span,v,r?.rounds||[]);return v;
 });
 const guided=groups.map((g,i)=>({g,i})).filter(({g})=>g?.arm==="B");
 for(const {g,i} of guided)g.proposals.forEach((p,j)=>lane(tag(i)+"에 제시 "+(j+1)+" · K"+g.k,p,overlap(p,item.gt)));
 if(!guided.length||pair.includes("oracle")||pair.includes("all"))
   props.forEach((p,i)=>lane("분석 후보 "+(i+1)+" · K"+k,p,overlap(p,item.gt)));
 $("score").replaceChildren(el("b","비교 − 기준"),delta(scores[1]-scores[0]),el("span","초록은 상승 · 주황은 하락 · 회색은 동률","small"));
 $("baseline").replaceChildren(prediction("첫 예측",first),lazyGallery("2 FPS 입력 "+n+"장",init,false),
    details("첫 예측에 사용한 질문",el("pre",row.prompt||db.prompt.replace("{}",item.query))));
 explain(row,item,c,k,m);
 showDialogue(item,pair,groups,routes);
 const hash=currentView();hash.set("sample",item.key);saveNavigation(hash);
 $("sources").replaceChildren(link("현재 비교 링크","../../viewer.html?view=pilot%2F256%2Fdetail.html#"+hash),link("원본 영상",item.media));
 if(db.final&&scope()!=="train"){
   const board=new URLSearchParams({sample:item.key,split:scope(),ref:db.ids.A,vs:db.ids.B});
   $("sources").append(link("기존 학습 방법과 비교",db.board+"#"+board));
 }
 $("status").textContent="";$("record").hidden=false;
 Object.assign(document.body.dataset,{sample:item.key,split:scope(),left:pair[0],right:pair[1],rollout:routes[0]+1,other:routes[1]+1,k,m});
 window.dispatchEvent(new Event("rollout:context"));
}
function csvLabel(name){
 const descriptions={"profile":"생성 시간과 메모리","proposal performance":"추가 후보 성능","proposal samples":"영상별 후보","proposal strata":"confidence 및 첫 예측 점수별 결과","proposal disagreement":"시간별 불일치"};
 const split=name.match(/^(train|val|test) /);
 const body=split?name.slice(split[0].length):name;
 return (split?stages[split[1]]+" · ":"")+(descriptions[body]||body);
}
function applyIndex(data,hash){
 db=data;
 const scopes=["test","val","train"].filter(s=>db.splits[s]?.length);
 $("split").replaceChildren(...scopes.map(s=>new Option(stages[s]+" "+db.splits[s].length+" / "+db.counts[s]+" query",s)));
 $("split").value=scopes.includes(hash.get("split"))?hash.get("split"):scopes[0];
 $("state").textContent=db.final?"평가 완료":"진행 중";
 $("downloads").replaceChildren(...db.csv.map(file=>link(csvLabel(file.name)+" CSV",file.url)));
 $("downloads").parentElement.hidden=!db.csv.length;
 if(!scopes.length){$("status").textContent="첫 영상의 결과를 처리하고 있습니다.";return}
 switchScope(hash);
}
async function poll(){
 if(db.final)return;
 try{
   if(!document.hidden){
     const update=await get(url("latest.json"));
     if(update.at!==lastSeen){
       const data=await get($("source").dataset.url);
       const action=el("button","새 결과 반영");
       action.onclick=()=>{
         const hash=new URLSearchParams(location.hash.slice(1));
         applyIndex(data,hash);
         $("updates").replaceChildren();
       };
       $("updates").replaceChildren(el("span",Object.entries(update.counts).map(([s,n])=>stages[s]+" "+n+"개").join(" · ")+"가 준비됐습니다. ","small"),action);
       lastSeen=update.at;
     }
   }
 }catch(e){console.warn("sample index",e)}
 finally{if(!db.final)setTimeout(poll,12000)}
}
let lastSeen;
(async()=>{
 const initial=await get(url("latest.json"));lastSeen=initial.at;
 initNavigation();
 $("split").onchange=()=>switchScope();
 for(const id of ["left","right","left-rollout","right-rollout"])$(id).onchange=()=>filter(true);
 $("km").onchange=()=>filter();
 $("swap").onclick=()=>{
   const val=$("filter").value;
   $("filter").value=({better:"worse",worse:"better",correct:"damage",damage:"correct"})[val]||val;
   for(const tail of ["","-rollout"]){
     const a=$("left"+tail),b=$("right"+tail),old=a.value;a.value=b.value;b.value=old;
   }
   filter(true);
 };
 applyIndex(await get($("source").dataset.url),h);
 if(!db.final)setTimeout(poll,12000);
})().catch(failure);
