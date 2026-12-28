// One selected run drives the whole inspector. Scores and intervals for all epochs
// live in the small index, and only the active trajectory is loaded on demand.
const scope=()=>$("split").value,stages={train:"Train",val:"Val",test:"Test"};
const samples=()=>db.splits[scope()],methods=()=>db.methods[scope()];
const configs=["4-1","4-2","8-1","8-2","16-2","32-2"];
const probability=n=>Number.isFinite(n)?(n>0&&n<.0001?n.toExponential(3):n.toFixed(5)):"—";
const names={A:"Free",B:"Proposal-Guided"};
const route=()=>scope()==="train"?+$("rollout").value-1:0;
let code,override,loadingEpoch=false;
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
function csvLabel(name){
 const descriptions={"profile":"생성 시간과 메모리","proposal performance":"추가 후보 성능","proposal samples":"영상별 후보","proposal strata":"confidence 및 첫 예측 점수별 결과","proposal disagreement":"시간별 불일치"};
 const split=name.match(/^(train|val|test) /);
 const body=split?name.slice(split[0].length):name;
 return (split?stages[split[1]]+" ":"")+(descriptions[body]||body);
}
function caption(c,full=true){
 const m=methods()[c];
 const variant=c.includes("-")?" (K="+m.k+", M="+m.m+")":"";
 return (full?names[m.arm]+" ":"")+(m.epoch?"epoch "+m.epoch:"학습 전")+variant;
}
function currentView(){
 const hash=new URLSearchParams({split:scope(),epoch:code});
 if(scope()==="train")hash.set("rollout",route()+1);
 if(override)hash.set("analysis",override);
 return hash;
}
function switchScope(hash=new URLSearchParams()){
 const group=samples(), codes=Object.keys(methods()), train=scope()==="train";
 const menu=$("rollout");
 menu.parentElement.hidden=!train;
 menu.replaceChildren(...[1,2,3,4].map(n=>new Option(n,n)));
 let wanted=hash.get("epoch")||hash.get("right")||hash.get("left");
 const arm=hash.get("method")===db.ids.A?"A":hash.get("method")===db.ids.B?"B":code?.[0]||"B";
 const row=group.find(x=>x.key===hash.get("sample"));
 const usable=c=>codes.includes(c)&&(!row||Object.hasOwn(row.groups,c));
 const normal=codes.filter(c=>usable(c)&&!c.includes("-"));
 code=usable(wanted)?wanted:(normal.find(c=>c[0]===arm&&methods()[c].epoch===1)||normal.find(c=>c[0]===arm)||normal[0]);
 if(!code){failure(Error("완료된 관측 기록이 없습니다."));return}
 menu.value=String(Math.max(1,Math.min(4,Number(hash.get(wanted===hash.get("right")&&hash.has("other")?"other":"rollout"))||1)));
 override=hash.get("analysis");
 $("note").textContent=(train?"학습 중 생성한 경로입니다. 상단에서 네 경로 중 하나를 고를 수 있습니다. ":
   scope()==="test"?"Test에서는 두 실행 기록만 있습니다. 전체 epoch는 Val의 다른 영상에서 볼 수 있습니다. ":"")+
   "행을 누르면 아래 토큰 분포와 대화가 바뀝니다. 막대를 누르면 해당 구간도 재생됩니다.";
 resetSearch(hash===h);
 if(hash!==h&&hash.has("sample"))selected=hash.get("sample");
 filter();
}
function filter(preserve=false){
 const n=route(),choice=code;
 const items=samples().filter(x=>x.groups[choice]);
 $("samples").parentElement.querySelector(".list-head span:last-child").textContent="첫 예측 대비 ΔtIoU";
 setSampleRows(items,x=>({a:x.base,b:x.groups[choice].scores[n],over:x.groups[choice].over[n],invalid:x.groups[choice].failures[n]}),preserve);
}
async function load(){
 const id=++rev,c=code,n=route();
 delete document.body.dataset.sample;
 const item=subset.find(x=>x.key===$("picker").value);
 if(!item){noSamples();return}
 if(selected!==item.key){video.pause();stop=null}
 selected=item.key;
 $("status").textContent="";$("record").setAttribute("aria-busy","true");
 try{
   const [row,g]=await Promise.all([fetchRecord(item.branch),fetchRecord(item.groups[c].path)]);
   if(id!==rev)return;
   const m=methods()[c],group=item.groups[c];
   if(row.sample_key!==selected||g.sample_key!==selected||g.split!==scope()||g.arm!==m.arm||g.epoch!==m.epoch||
      g.k!==group.k||g.m!==group.m||Math.abs(g.rollouts[n].final.iou-group.scores[n])>2e-7)throw Error("영상과 선택한 실행의 기록이 다릅니다.");
   show(item,row,g,n);
 }catch(e){if(id===rev)failure(e)}
 finally{if(id===rev)$("record").removeAttribute("aria-busy")}
}
function drawEpochs(item,first,n){
 const head=el("div",undefined,"lane time-heading"),axis=el("div",undefined,"axis");
 axis.append(el("span","0초"),el("span","영상 시간"),el("span",f(item.duration,1)+"초"));
 head.append(el("b","구분"),axis,el("b","구간 (초)"),el("b","tIoU"));
 const lanes=$("lanes"),extra=$("extra-lanes");
 lanes.replaceChildren(head);extra.replaceChildren();
 lane("GT",item.gt,null);
 lane("첫 예측",first.failure?null:first.interval,item.base);
 function add(key,variant=false){
   const r=item.groups[key];
   lane(caption(key,false),r.intervals[n],r.scores[n]);
   const row=lanes.lastElementChild,btn=el("button",caption(key,false),"epoch-select");
   row.dataset.code=key;row.classList.toggle("is-active",key===code);
   btn.type="button";btn.setAttribute("aria-pressed",String(key===code));
   btn.setAttribute("aria-label",caption(key)+" 토큰 분포와 관측 대화 보기");
   row.querySelector(".name").replaceWith(btn);
   row.querySelector(".track").setAttribute("aria-label",caption(key)+" 구간 재생");
   row.onclick=e=>{
     if(key===code&&!override)return;
     loadingEpoch=e.target.closest(".epoch-select")!==null;
     code=key;override=null;filter(true);
   };
   if(variant)extra.append(row);
 }
 for(const arm of ["A","B"]){
   const rows=Object.keys(item.groups).filter(c=>c[0]===arm&&!c.includes("-")).sort();
   if(!rows.length)continue;
   const label=el("div",names[arm],"arm-label");
   lanes.append(label);
   rows.forEach(c=>add(c));
 }
 for(const key of Object.keys(item.groups).filter(c=>c.includes("-")).sort((a,b)=>methods()[a].k-methods()[b].k||methods()[a].m-methods()[b].m))add(key,true);
 $("variants").hidden=!extra.children.length;
 if(code.includes("-"))$("variants").open=true;
 if(loadingEpoch){$("summary").querySelector(".is-active .epoch-select")?.focus({preventScroll:true});loadingEpoch=false}
}
function show(item,row,g,n){
 active={gt:item.gt,duration:item.duration,video_id:item.id};
 const init=row.initial_input,count=init.frame_ids.length,d=item.duration,run=g.rollouts[n],path=item.groups[code].path;
 const total=run.merged_input.frame_ids.length,first=row.initial;
 $("id").textContent=item.id+" / "+f(d,2)+"초 / 원본 "+f(item.src,2)+" FPS";
 $("query").textContent=item.query;
 if(video.dataset.id!==item.id){video.pause();video.src=item.media;video.dataset.id=item.id;stop=null}
 $("budget").textContent="2 FPS로 "+count+"장을 추출했습니다(실제 "+f(count/d,2)+" FPS). "+(total-count)+"장을 추가해 전체 평균은 "+f(total/d,2)+" FPS입니다. 입력 해상도는 "+init.hw[1]+" × "+init.hw[0]+" px입니다.";
 drawEpochs(item,first,n);
 const title=caption(code)+(scope()==="train"?" / rollout "+(n+1):"");
 $("focused").textContent=title;
 $("score").replaceChildren(el("span","첫 예측 대비 tIoU "),delta(tinyDelta(item.base,run.final.iou)));
 $("baseline").replaceChildren(prediction("첫 예측",first),lazyGallery("2 FPS 입력 "+count+"장",init,false),
   details("첫 예측에 사용한 질문",el("pre",row.prompt||db.prompt.replace("{}",item.query))));
 const actual=g.arm==="B"?g.k+"-"+g.m:"8-2";
 const available=scope()==="test"?[db.locked.join("-")]:configs.filter(c=>c in item.oracle);
 if(!available.includes(override)||override===actual)override=null;
 const km=override||actual;
 $("km").replaceChildren(...available.map(c=>new Option("K="+c.replace("-"," / M=")+(c===actual&&g.arm==="B"?" (실제 입력)":c==="32-2"?" (분석용)":""),c)));
 $("km").value=km;$("km").parentNode.hidden=available.length<2;
 const [k,m]=km.split("-").map(Number);
 explain(row,item,row.conditions[k],k,m,g.arm==="B"?g:null);
 $("branch-run").textContent=title;
 $("dialogue").hidden=false;$("dialogue").querySelector("h3").textContent=title+"의 세 번의 관측과 최종 예측";
 $("rounds").replaceChildren();
 window.renderObservationDialogue($("rounds"),[{g,n,title,jsonUrl:rawURL(path)}],{rawURL,seek:(a,b)=>{cue("",a,b).click();video.scrollIntoView({block:"center"})}});
 const hash=currentView();hash.set("sample",item.key);saveNavigation(hash);
 $("sources").replaceChildren(link("이 샘플 링크","../../viewer.html?view=pilot%2F256%2Fdetail.html#"+hash),link("원본 영상",item.media));
 if(db.final&&scope()!=="train"){
   const board=new URLSearchParams({sample:item.key,split:scope(),ref:db.ids.A,vs:db.ids.B});
   $("sources").append(link("방법 비교 열기",db.board+"#"+board));
 }
 $("status").textContent="";$("record").hidden=false;
 Object.assign(document.body.dataset,{sample:item.key,split:scope(),epoch:code,rollout:n+1,k,m});
 window.dispatchEvent(new Event("rollout:context"));
}
function applyIndex(data,hash){
 db=data;
 const scopes=["val","test","train"].filter(s=>db.splits[s]?.length);
 $("split").replaceChildren(...scopes.map(s=>new Option(stages[s]+" "+db.splits[s].length+" query",s)));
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
 $("rollout").onchange=()=>filter(true);
 $("km").onchange=()=>{override=$("km").value;load()};
 for(const [button,target] of [["to-tokens","branches"],["to-dialogue","dialogue"]])
   $(button).onclick=() => $(target).scrollIntoView({block:"start"});
 applyIndex(await get($("source").dataset.url),h);
 if(!db.final)setTimeout(poll,12000);
})().catch(failure);
