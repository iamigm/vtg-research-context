// The common gallery, playback controls and raw-text cards are loaded by interim_view.py.
const scope=()=>$("split").value, sides=["left","right"], keys=()=>sides.map(id=>$(id).value);
const routes=()=>sides.map(id=>scope()==="train"?Number($(id+"-rollout").value)-1:0);
const methods=()=>db.methods[scope()];
const nameOf=key=>methods()[key].name+" · "+(methods()[key].epoch?"epoch "+methods()[key].epoch:"학습 전");
const pathName=(key,k)=>nameOf(key)+(scope()==="train"?" · 경로 "+(k+1):"");
const methodTag=(key,k)=>methods()[key].name.split("-")[0]+" · "+(methods()[key].epoch?"epoch "+methods()[key].epoch:"학습 전")+(scope()==="train"?" · 경로 "+(k+1):"");
const tag=(index)=>index?"비교":"기준";
let boardMethods;
function failure(e){$("status").textContent="기록을 열 수 없습니다. "+e.message}
function choose(left,right,i=1,j=1,preserve=true){
 $("left").value=left;$("right").value=right;
 $("left-rollout").value=String(i);$("right-rollout").value=String(j);
 filter(preserve);
}
function switching(first=false){
 const train=scope()==="train",codes=Object.keys(methods()),post=codes.filter(k=>methods()[k].arm==="A");
 const best=train?post.at(-1):post.filter(k=>k!=="A0").sort((a,b)=>methods()[b].miou-methods()[a].miou)[0]||post.at(-1);
 for(const id of sides){
   $(id).replaceChildren(...codes.map(k=>new Option(nameOf(k),k)));
   const route=$(id+"-rollout");
   route.parentNode.hidden=!train;
   route.replaceChildren(...[1,2,3,4].map(k=>new Option(k,k)));
 }
 $("quick").replaceChildren();
 function shortcut(text,key1,key2,i=1,j=1){
   if(!codes.includes(key1)||!codes.includes(key2))return;
   const btn=el("button",text);
   btn.onclick=()=>choose(key1,key2,i,j);$("quick").append(btn);
 }
 if(train){
   shortcut("첫 epoch과 마지막 epoch",post[0],post.at(-1));
   shortcut("같은 epoch의 두 경로",post.at(-1),post.at(-1),1,2);
 }else{
   shortcut("질문 방식 · 학습 전과 최고점","A0",best);
   if(best!==post.at(-1))shortcut("학습 전과 마지막 epoch","A0",post.at(-1));
   shortcut("학습 전 · 질문과 가설","A0","B0");
 }
 $("note").textContent=train?"학습 중 각 질문에서 만든 네 경로를 고를 수 있습니다. epoch이 다르면 같은 번호도 다른 경로입니다.":"평가를 마친 시점별로 영상마다 greedy 경로 1개를 표시합니다.";
 resetSearch(first);
 const preferred=first?h:new URLSearchParams();
 const valid=(opt,fallback)=>codes.includes(preferred.get(opt))?preferred.get(opt):fallback;
 const rollout=id=>[1,2,3,4].includes(+preferred.get(id))?+preferred.get(id):1;
 choose(valid("left",post[0]),valid("right",best),rollout("rollout"),rollout("other"),false);
}
function currentView(){
 const ks=keys(),rs=routes();
 const hash=new URLSearchParams({split:scope(),left:ks[0],right:ks[1]});
 if(scope()==="train"){hash.set("rollout",rs[0]+1);hash.set("other",rs[1]+1)}
 return hash;
}
function filter(preserve=false){
 const ks=keys(),rs=routes();
 setSampleRows(db.splits[scope()],x=>({
   a:x.groups[ks[0]].scores[rs[0]],b:x.groups[ks[1]].scores[rs[1]],
   invalid:ks.some((k,i)=>x.groups[k].failures[rs[i]]),
   over:ks.some((k,i)=>x.groups[k].over[rs[i]])
 }),preserve);
}
async function load(){
 const id=++rev,ks=keys(),rs=routes();
 delete document.body.dataset.sample;
 const item=subset.find(x=>x.key===$("picker").value);
 if(!item){noSamples();return}
 if(selected!==item.key){video.pause();stop=null}
 selected=item.key;$("status").textContent="관측 기록을 읽고 있습니다…";
 try{
   const requests=new Map([...new Set(ks)].map(k=>[k,get(rawURL(item.groups[k].path))]));
   const groups=await Promise.all(ks.map(k=>requests.get(k)));
   if(id!==rev)return;
   if(groups.some((g,i)=>g.sample_key!==selected||g.arm+g.epoch!==ks[i]||g.split!==scope()))throw Error("원자료의 질문 또는 조건이 다릅니다.");
   show(groups,item,ks,rs);
 }catch(e){if(id===rev){$("record").hidden=true;failure(e)}}
}
function metrics(g,r,k){
 const group=scope()==="train";
 const box=el("div"),cost=g.timing;
 box.append(el("p",group?"한 질문에서 네 경로를 함께 처리한 시간입니다.":"한 질문에서 단일 경로를 처리한 시간입니다."));
 const times=[
   ["준비와 첫 예측",cost.preparation+cost.initial],["질문 또는 가설과 시각 생성",cost.policy],
   ["추가 화면 준비",cost.frames],["이미지 답변",cost.reasoner],
   ["화면 병합과 최종 예측",cost.merge+cost.reader]
 ];
 if(group)times.push(["채점과 역전파",cost.backward]);
 for(const [label,t] of times)box.append(el("p",label+" · "+f(t,2)+"초"));
 box.append(el("p","최대 GPU 할당량 "+f(g.peak_gib,2)+" GiB"));
 if(group){
   box.append(el("p","네 경로의 보상 "+g.rewards.map((v,j)=>j===k?"["+f(v)+"]":f(v)).join(" · ")));
   box.append(el("p","대괄호는 현재 경로입니다. 최종 tIoU를 네 경로 안에서 표준화한 값이 advantage입니다."));
 }
 return details("실행 시간 "+f(g.wall_seconds,2)+"초"+(group?" · 네 경로 합계":""),box);
}
function show(groups,item,ks,rs){
 const g=active=groups[0],init=g.initial_input,baseN=init.frame_ids.length;
 const traj=groups.map((z,i)=>z.rollouts[rs[i]]),n=traj[0].merged_input.frame_ids.length;
 $("query").textContent=g.query;$("id").textContent=g.video_id+" · "+f(g.duration,2)+"초 · 원본 "+f(g.source_fps,2)+" FPS";
 $("budget").textContent="영상 전체에서 2 FPS로 "+baseN+"장 입력(실제 "+f(baseN/g.duration,2)+" FPS) · 모델이 "+(n-baseN)+"장 추가 후 전체 평균 "+f(n/g.duration,2)+" FPS · 가로 × 세로 "+init.hw[1]+" × "+init.hw[0]+" px";
 if(video.dataset.id!==g.video_id){stop=null;video.pause();video.src=item.media;video.dataset.id=g.video_id}
 const axis=el("div",undefined,"axis");axis.append(el("span","0초"),el("span","영상 시간"),el("span",f(g.duration,1)+"초"));
 const head=el("div",undefined,"lane");head.append(el("b","조건"),axis,el("b","구간 (초)"),el("b","tIoU"));
 $("lanes").replaceChildren(head);lane("정답",g.gt,null);
 lane("첫 예측",g.initial.failure?null:g.initial.interval,g.initial.iou);
 const gap=traj[1].final.iou-traj[0].final.iou;
 $("score").replaceChildren(el("b","비교 − 기준"),delta(gap),el("span","초록은 상승 · 주황은 하락 · 회색은 동점","small"));
 const final=el("section",undefined,"round");
 final.append(el("b","최종 예측 · 전체 화면과 세 번의 문답을 본 결과","round-title"));
 const rounds=[0,1,2].map(j=>{
   const row=el("section",undefined,"round");row.id="turn"+(j+1);
   row.append(el("b",(j+1)+"회차 · 모델이 확인한 내용","round-title"));
   return row;
 });
 for(let i=0;i<2;i++){
   const z=groups[i],r=traj[i],k=rs[i],card=header(z,z.arm),key=ks[i];
   const stamp=tag(i)+" · "+pathName(key,k);
   function caption(node){node.querySelector("h3").textContent=stamp;node.querySelector(".tag").remove();node.dataset.column=sides[i];return node}
   caption(card);
   lane(tag(i)+" · "+methodTag(key,k),r.final.failure?null:r.final.interval,r.final.iou,r.rounds);
   card.append(prediction("최종 예측",r.final,g.initial.iou));
   if(scope()==="train"){
     const t=el("p","최종 보상 "+f(z.rewards[k])+" · advantage "+f(z.advantages[k]));
     if(z.tied)t.append(" · 보상이 모두 같아 학습 기여 0");card.append(t);
   }
   card.append(metrics(z,r,k),details("최종 예측에 사용한 질문과 세 번의 기록",el("pre",db.question.replace("{}",z.query)+r.reader_history)));
   card.append(link("이 조건의 전체 기록 JSON",rawURL(item.groups[key].path)));final.append(card);
   rounds.forEach((row,j)=>row.append(caption(roundCard(z,z.arm,j,k))));
 }
 $("baseline").replaceChildren(prediction("첫 예측",g.initial),lazyGallery("초기 프레임 "+baseN+"장 보기",init,false),details("첫 예측에 사용한 질문",el("pre",db.question.replace("{}",g.query))));
 $("rounds").replaceChildren(...rounds,final);
 const hash=currentView();hash.set("sample",g.sample_key);
 saveNavigation(hash);
 $("sources").replaceChildren(link("현재 비교 링크","../../viewer.html?view=pilot%2F96%2Fdetail.html#"+hash),link("원본 영상",item.media));
 if(scope()==="val"){
   const board=new URLSearchParams({sample:g.sample_key,split:scope()}),ids=ks.map(k=>methods()[k].board);
   const other=link("기존 학습 방법과 비교",db.board+"#"+board);
   $("sources").append(other);
   boardMethods.then(registered=>{
     if(ks[0]!==ks[1]&&ids.every(id=>registered.has(id))){
       board.set("ref",ids[0]);board.set("vs",ids[1]);other.href=db.board+"#"+board;
     }
   });
 }
 $("status").textContent="";$("record").hidden=false;
 Object.assign(document.body.dataset,{sample:g.sample_key,split:scope(),left:ks[0],right:ks[1],rollout:rs[0]+1,other:rs[1]+1});
 window.dispatchEvent(new Event("rollout:context"));
}
(async()=>{
 db=await get($("source").dataset.url);
 boardMethods=get(db.registry).then(data=>new Set(data.val.methods.map(m=>m.id))).catch(()=>new Set());
 for(const file of db.csv)$("downloads").append(link(file.name+" CSV",file.url));
 $("split").value=h.get("split")==="train"?"train":"val";
 $("split").onchange=()=>switching();
 initNavigation();
 for(const id of ["left","right","left-rollout","right-rollout"])$(id).onchange=()=>filter(true);
 $("swap").onclick=()=>{
   const val=$("filter").value;
   $("filter").value=({better:"worse",worse:"better",correct:"damage",damage:"correct"})[val]||val;
   choose(...keys().reverse(),...routes().reverse().map(i=>i+1));
 };
 switching(true);
})().catch(failure);
