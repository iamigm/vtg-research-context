"use strict";
const $=id=>document.getElementById(id);
const el=(tag,txt,cls)=>{const n=document.createElement(tag);if(txt!==undefined)n.textContent=txt;if(cls)n.className=cls;return n};
const h=new URLSearchParams(location.hash.slice(1)), video=$("video"), modes=["A","B"];
let db, subset=[], selected=h.get("sample"), rev=0, stop=null, active;
const f=(x,d=3)=>Number(x).toFixed(d), clamp=x=>Math.min(1,Math.max(0,x));
const sign=x=>(x>0?"+":"")+f(x), delta=x=>el("span",sign(x),"diff "+(x>0?"plus":x<0?"minus":"zero"));
const scope=()=>$("split").value, epoch=()=>scope()==="test"?"best":$("epoch").value;
const pick=()=>scope()==="train"?Number($("rollout").value)-1:0;
const rawURL=path=>db.run+"/"+path;
async function get(url){const r=await fetch(url,{cache:"no-cache"});if(!r.ok)throw Error("HTTP "+r.status+" · "+url);return r.json()}
function link(label,url){let a=el("a",label);a.href=url;a.target="_blank";a.rel="noopener";return a}
function cue(name,t,end){
 const b=el("button",name,"cue");b.type="button";
 if(!Number.isFinite(t)){b.disabled=true;return b}
 b.onclick=()=>{video.pause();stop=end??null;video.currentTime=Math.max(0,Math.min(video.duration||t,t));
   if(stop!=null)video.play().catch(e=>{if(e.name!=="AbortError")$("status").textContent=e.message})};
 return b;
}
video.ontimeupdate=()=>{
 if(stop!==null&&video.currentTime>=stop){video.pause();stop=null}
 if(active)$("lanes").style.setProperty("--clock",100*clamp(video.currentTime/active.duration)+"%");
};
function field(title,text){
 const part=el("div",undefined,"field");part.append(el("b",title),el("p",text||"출력 없음","verbatim"));return part;
}
function details(title,child){
 const part=el("details");part.append(el("summary",title));if(child)part.append(child);return part;
}
function gallery(meta,extraOnly=false){
 const grid=el("div",undefined,"gallery");
 grid.style.setProperty("--aspect",meta.hw[1]+"/"+meta.hw[0]);
 for(let j=0;j<meta.frame_ids.length;j+=2){
   if(extraOnly&&!meta.added[j/2])continue;
   const pair=el("div",undefined,"pair");
   for(const i of [j,j+1]){
     const t=meta.source_pts[i], id=meta.frame_ids[i], src=rawURL(meta.images[i]);
     const btn=el("button"),im=el("img");
     im.src=src;im.loading="lazy";im.alt="프레임 "+id+" · "+f(t)+"초";
     im.onerror=()=>{$("status").textContent="이미지를 읽을 수 없습니다. "+src};
     btn.title=im.alt+" · 크게 보기";btn.append(im,el("span",f(t)+"초"));
     btn.onclick=()=>{
       $("full").src=src;$("full").alt=im.alt;
       $("photo").textContent=active.video_id+" · 원본 "+id+"번 · "+f(t,5)+"초";
       $("actions").replaceChildren(link("원본 크기 PNG",src));
       const seek=el("button","영상에서 보기");
       seek.onclick=()=>{$("preview").close();video.pause();stop=null;video.currentTime=t;video.scrollIntoView({block:"center"})};
       $("actions").append(seek);$("preview").showModal();
     };
     pair.append(btn);
   }
   pair.append(el("small","모델 표기 "+meta.time_strings[j/2]));grid.append(pair);
 }
 return grid;
}
function lazyGallery(label,meta,extra){
 let d=details(label);d.ontoggle=()=>{if(d.open&&d.childElementCount===1)d.append(gallery(meta,extra))};return d;
}
function prediction(label,p,before){
 const d=el("div",undefined,"prediction"),row=el("div",undefined,"row");
 row.append(el("b",label),el("span","tIoU "+f(p.iou)));
 d.append(row);
 if(!p.failure&&p.interval)d.append(cue(p.interval.map(v=>f(v,2)).join(" – ")+"초",...p.interval));
 else d.append(el("span","구간 해석 실패","miss"));
 if(before!==undefined)d.append("　변화 ",delta(p.iou-before));
 d.append(details("생성 원문",el("pre",p.answer||"출력 없음")));
 return d;
}
function methodName(m){return db.labels[m]}
function header(g,arm){
 const card=el("article",undefined,"card "+arm),row=el("div",undefined,"row");
 row.append(el("h3",methodName(arm)),el("span",g.epoch?"epoch "+g.epoch:"학습 전","tag"));
 card.append(row);return card;
}
function roundCard(g,arm,j){
 const card=header(g,arm), r=g.rollouts[pick()], s=r.rounds[j], m=s.observation;
 const goal=el("div",undefined,"row");
 card.append(field(arm==="A"?"이미지에 던진 질문":"검증할 시각적 가설",s.task));
 goal.append(el("b","모델이 고른 시각"),cue(String(s.requested)+"초",s.requested));
 goal.classList.add("field");card.append(goal,details("시각 생성 원문",el("pre",s.timestamp_raw||"출력 없음")));
 if(m.in_range===false)card.append(el("p","영상 길이를 벗어난 시각입니다. 가장 가까운 미관측 화면을 확인했습니다.","miss"));
 card.append(el("p","실제로 본 "+m.frame_ids.length+"장 · 원본 표시 시각(PTS)","small"),gallery(m));
 const v=field(arm==="A"?"새 화면만 보고 한 답":"가설 검증과 근거",s.answer);
 if(arm==="B")v.firstChild.append("　",el("span",s.verdict,"verdict"));
 card.append(v,details("이미지 판독에 사용한 문장",el("pre",s.reasoner_prompt)));
 const stats=el("div",undefined,"small");
 stats.append("정책이 생성한 토큰 "+(Array.isArray(s.policy_tokens)?s.policy_tokens.length:s.policy_tokens)+"개");
 stats.append(" · 이미지 판독 "+s.answer_tokens+"개"+(s.policy_truncated?" · 정책 길이 제한":"")+(s.answer_truncated?" · 판독 길이 제한":"")); card.append(stats);
 if(r.actions?.length){
   const log=el("div");
   for(const a of r.actions.filter(x=>x.turn===j+1)){
     log.append(field("입력",a.prompt+"\n"+a.header),field(a.eos?"생성 원문":"생성 원문 · 길이 한도 도달",a.text));
   }
   card.append(details("질문과 답변 전체 보기",log));
 }
 return card;
}
function lane(name,span,iou,turns=[]){
 const line=el("div",undefined,"lane"),track=el("button",undefined,"track"),dur=active.duration;
 const mark=(x,end,cls)=>{let b=el("i",undefined,cls);b.style.left=clamp(x/dur)*100+"%";if(end!==null)b.style.width=Math.max(0,clamp(end/dur)-clamp(x/dur))*100+"%";track.append(b)};
 mark(...active.gt,"truth");if(span)mark(...span,iou===null?"gt":"bar");
 for(const turn of turns){
   if(turn.requested>=0&&turn.requested<=dur)mark(turn.requested,null,"request");
   for(const t of turn.observation.source_pts)mark(t,null,"extra");
 }
 track.append(el("i",undefined,"needle"));track.setAttribute("aria-label",name+" 예측 구간 재생");
 if(span)track.onclick=()=>cue("",...span).click();else track.disabled=true;
 line.append(el("b",name,"name"),track,el("span",span?span.map(v=>f(v,1)).join(" – "):"해석 실패"),el("span",iou===null?"—":f(iou)));
 $("lanes").append(line);
}
// The final and interim views share one list and selection state. Each view
// supplies the two displayed trajectory scores, never a hidden checkpoint.
const sampleTabs={all:"전체",better:"상승",worse:"하락",equal:"동률"};
const sampleTests={
 all:()=>true,better:r=>r.diff>0,worse:r=>r.diff<0,equal:r=>r.diff===0,
 correct:r=>r.a<.5&&r.b>=.5,damage:r=>r.a>=.5&&r.b<.5,
 initialCorrect:r=>r.item.base<.5&&r.b>=.5,initialDamage:r=>r.item.base>=.5&&r.b<.5,
 invalid:r=>r.invalid,over:r=>r.over
};
const sampleOrders={order:(a,b)=>a.i-b.i,desc:(a,b)=>b.diff-a.diff,
 asc:(a,b)=>a.diff-b.diff,gap:(a,b)=>Math.abs(b.diff)-Math.abs(a.diff),
 id:(a,b)=>a.item.id.localeCompare(b.item.id)};
const searchOptions=Array.from($("filter").options,option=>[option,option.textContent]);
const tinyDelta=(a,b)=>Math.abs(b-a)<=1e-10?0:b-a;
let sampleRows=[];
function saveNavigation(hash){
 for(const [name,id,def] of [["q","search",""],["filter","filter","all"],["sort","sort","order"]]){
  if($(id).value!==def)hash.set(name,$(id).value);
 }
 history.replaceState(null,"","#"+hash);
}
function resetSearch(first=false){
 $("search").value=first?h.get("q")||"":"";
 $("filter").value=first&&Object.hasOwn(sampleTests,h.get("filter"))?h.get("filter"):"all";
 $("sort").value=first&&Object.hasOwn(sampleOrders,h.get("sort"))?h.get("sort"):"order";
}
function initNavigation(){
 for(const [key,label] of Object.entries(sampleTabs)){
   const btn=el("button",label);
   btn.dataset.key=key;
   btn.append(el("b","",key==="better"?"plus":key==="worse"?"minus":""));
   btn.onclick=()=>{$("filter").value=key;refreshSamples()};
   $("sample-quick").append(btn);
 }
 $("reset").onclick=()=>{resetSearch();selected=null;refreshSamples()};
 $("search").oninput=$("sort").onchange=$("filter").onchange=()=>refreshSamples();
 $("picker").onchange=()=>moveSample($("picker").selectedIndex);
 $("prev").onclick=()=>moveSample($("picker").selectedIndex-1);
 $("next").onclick=()=>moveSample($("picker").selectedIndex+1);
 $("samples").onkeydown=e=>{
   const at=$("picker").selectedIndex;
   const n=({ArrowUp:at-1,ArrowDown:at+1,Home:0,End:subset.length-1})[e.key];
   if(!Number.isInteger(n))return;
   e.preventDefault();moveSample(n,true);
 };
}
function setSampleRows(items,score,preserve){
 sampleRows=items.map((item,i)=>{
   const {a,b,invalid,over}=score(item);
   return {item,i,a,b,invalid,over,diff:tinyDelta(a,b),words:[item.key,item.id,item.query].join(" ").toLowerCase()};
 });
 const test=$("filter").value;
 if(preserve&&selected&&sampleRows.some(r=>r.item.key===selected&&!sampleTests[test](r)))$("filter").value="all";
 const counts=Object.fromEntries(Object.keys(sampleTests).map(k=>[k,sampleRows.filter(sampleTests[k]).length]));
 for(const [option,title] of searchOptions){
   const key=option.value;
   option.textContent=Object.hasOwn(sampleTabs,key)?"상세 필터":title+" "+counts[key];
 }
 for(const btn of $("sample-quick").children)btn.querySelector("b").textContent=counts[btn.dataset.key];
 $("sort").options[0].textContent=scope()==="train"?"고정 순서":"평가 순서";
 refreshSamples();
}
function refreshSamples(){
 const q=$("search").value.trim().toLowerCase(),key=$("filter").value;
 const visible=sampleRows.filter(r=>sampleTests[key](r)&&r.words.includes(q)).sort(sampleOrders[$("sort").value]);
 const list=$("samples");
 subset=visible.map(r=>r.item);
 $("count").textContent="query "+subset.length+" / "+sampleRows.length;
 for(const b of $("sample-quick").children)b.setAttribute("aria-pressed",String(b.dataset.key===key));
 list.replaceChildren(...visible.map(({item,diff},i)=>{
   const b=el("button",undefined,"sample"),top=el("span",undefined,"row");
   b.dataset.key=item.key;
   top.append(el("b",item.id),delta(diff));
   b.append(top,el("span",item.query,"snippet"));
   b.title=item.query;
   b.onclick=()=>moveSample(i);
   return b;
 }));
 $("picker").replaceChildren(...subset.map(x=>new Option(x.id+" · "+x.query,x.key)));
 moveSample(Math.max(0,subset.findIndex(x=>x.key===selected)));
}
function moveSample(i,focus=false){
 if(subset.length&&(i<0||i>=subset.length))return;
 const list=$("samples"),row=list.children[i],n=subset.length;
 $("picker").selectedIndex=n?i:-1;
 $("picker").disabled=!n;
 $("prev").disabled=!n||i===0;
 $("next").disabled=!n||i===n-1;
 $("position").textContent=(n?i+1:0)+" / "+n;
 for(const b of list.children){
   b.setAttribute("aria-current",String(b===row));
   b.tabIndex=b===row?0:-1;
 }
 if(row){
   const a=row.getBoundingClientRect(),b=list.getBoundingClientRect();
   if(a.top<b.top)list.scrollTop+=a.top-b.top;
   else if(a.bottom>b.bottom)list.scrollTop+=a.bottom-b.bottom;
   if(focus)row.focus({preventScroll:true});
   if(selected!==subset[i].key&&$("sample-layout").getBoundingClientRect().top< -10)
     $("sample-layout").scrollIntoView({block:"start"});
 }
 load();
}
function noSamples(){
 video.pause();$("record").hidden=true;
 $("status").textContent="현재 검색 조건에 맞는 영상이 없습니다.";
 const hash=currentView();
 saveNavigation(hash);
 window.dispatchEvent(new Event("rollout:context"));
}

function currentView(){
 const hash=new URLSearchParams({split:scope()});
 if(scope()!=="test")hash.set("epoch",epoch());
 if(scope()==="train")hash.set("rollout",pick()+1);
 return hash;
}
function show(groups,item){
 const g=active=groups.A;
 const init=g.initial_input, k=pick();
 const baseN=init.frame_ids.length, n=g.rollouts[k].merged_input.frame_ids.length;
 $("query").textContent=g.query;$("id").textContent=g.video_id+" · "+f(g.duration,2)+"초 · 원본 "+f(g.source_fps,2)+" FPS";
 $("budget").textContent="uniform 2 FPS로 "+baseN+"장 입력(실제 "+f(baseN/g.duration,2)+" FPS) · "+(n-baseN)+"장 추가 후 전체 평균 "+f(n/g.duration,2)+" FPS · 입력 크기 "+init.hw[1]+" × "+init.hw[0]+" px";
 if(video.dataset.id!==g.video_id){stop=null;video.pause();video.src=item.media;video.dataset.id=g.video_id}
 const axis=el("div",undefined,"axis");axis.append(el("span","0초"),el("span","영상 시간"),el("span",f(g.duration,1)+"초"));
 const head=el("div",undefined,"lane");head.append(el("b","조건"),axis,el("b","구간 (초)"),el("b","tIoU"));
 $("lanes").replaceChildren(head);lane("GT",g.gt,null);
 function pred(m,p,turns){lane(methodName(m),p.failure?null:p.interval,p.iou,turns)}
 pred("initial",g.initial);
 const [a,b]=item.scores[k];
 $("score").replaceChildren(el("b","Pre − Post"),delta(tinyDelta(a,b)),el("span","기준 Post · 비교 Pre","small"));
 const final=el("div",undefined,"round");
 final.append(el("b","마지막에 원본 모델이 내놓은 답","round-title"));
 for(const a of modes){
   const z=groups[a],r=z.rollouts[k],card=header(z,a);
   lane(a==="A"?"기준 · Post":"비교 · Pre",r.final.failure?null:r.final.interval,r.final.iou,r.rounds);
   card.append(prediction("최종 예측",r.final,g.initial.iou));
   if(scope()==="train"){
     const t=el("p","최종 보상 "+f(z.rewards[k])+" · advantage "+f(z.advantages[k]));
     if(z.tied)t.append(" · 네 답의 보상이 같아 학습 기여 0");card.append(t);
   }
   if(r.reader_history)card.append(details("최종 예측에 제공한 관측 기록",el("pre",r.reader_history)));
   card.append(link("이 조건의 전체 기록 JSON",rawURL(item.groups[a])));final.append(card);
 }
 $("baseline").replaceChildren();
 $("baseline").append(prediction("첫 예측",g.initial),lazyGallery("초기 프레임 "+baseN+"장 보기",init,false));
 $("rounds").replaceChildren();
 for(let j=0;j<3;j++){
   const row=el("section",undefined,"round");row.id="turn"+(j+1);
   row.append(el("b",(j+1)+"회차 · 두 정책이 선택한 시각과 확인한 내용","round-title"));
   for(const a of modes)row.append(roundCard(groups[a],a,j));
   $("rounds").append(row);
 }
 $("rounds").append(final);
 const hash=currentView();hash.set("sample",g.sample_key);
 saveNavigation(hash);
 $("sources").replaceChildren(link("현재 샘플 링크","../../viewer.html#"+hash),link("원본 영상",item.media));
 if(scope()!=="train"){
   const sel=scope()==="val"?db.best:null;
   const eligible=modes.filter(a=>!sel||String(sel[a])===epoch());
   if(eligible.length)$("sources").append(link("다른 학습 방법과 비교","../../../method-comparison/viewer.html#"+new URLSearchParams({sample:g.sample_key,split:scope(),ref:"B",vs:db.ids[eligible.at(-1)]})));
 }
 $("status").textContent="";$("record").hidden=false;
 document.body.dataset.sample=g.sample_key;document.body.dataset.split=scope();document.body.dataset.epoch=epoch();document.body.dataset.rollout=k+1;
 window.dispatchEvent(new Event("rollout:context"));
}
function err(e){$("status").textContent="기록을 열 수 없습니다. "+e.message}
async function load(){
 const id=++rev;delete document.body.dataset.sample;
 const item=subset.find(x=>x.key===$("picker").value);
 if(!item){noSamples();return}
 if(selected!==item.key){video.pause();stop=null}
 selected=item.key;$("status").textContent="관측 기록을 읽고 있습니다…";
 try{
   const rows=await Promise.all(modes.map(a=>get(rawURL(item.groups[a]))));
   if(id!==rev)return;
   if(rows.some((g,i)=>g.sample_key!==selected||g.arm!==modes[i]||g.split!==scope()))throw Error("원자료의 질문 또는 조건이 다릅니다.");
   show(Object.fromEntries(modes.map((a,i)=>[a,rows[i]])),item);
 }catch(e){if(id===rev){$("record").hidden=true;err(e)}}
}
function filter(preserve=false){
 const k=pick();
 setSampleRows(db.splits[scope()][epoch()],x=>({
   a:x.scores[k][0],b:x.scores[k][1],invalid:x.invalid[k],over:x.over?.[k]
 }),preserve);
}
function changeSplit(first=false){
 const name=scope(), train=name==="train";
 $("epoch-label").hidden=name==="test";$("rollout-label").hidden=!train;
 const options=Object.keys(db.splits[name]);
 $("epoch").replaceChildren(...options.map(x=>new Option(x==="0"?"학습 전":"epoch "+x,x)));
 $("epoch").value=first&&options.includes(h.get("epoch"))?h.get("epoch"):options.at(-1);
 $("rollout").value=first&&["1","2","3","4"].includes(h.get("rollout"))?h.get("rollout"):"1";
 const info=modes.map(a=>db.labels[a]+" "+(db.best[a]?"epoch "+db.best[a]:"학습 전")).join(" · ");
 $("note").textContent=train?"같은 질문에서 정책별로 독립 생성한 네 경로입니다. 같은 번호가 같은 선택을 뜻하지는 않습니다.":name==="test"?"Val mIoU로 선택한 가중치 · "+info:"학습 전과 매 epoch 종료 후 동일한 검증 영상에서 greedy로 생성했습니다.";
 resetSearch(first);
 filter();
}
(async()=>{
 db=await get($("source").dataset.url);
 for(const f of db.csv)$("downloads").append(link(f.label,rawURL(f.path)));
 $("split").value=["val","train"].includes(h.get("split"))?h.get("split"):"test";
 $("split").onchange=()=>changeSplit();
 initNavigation();
 for(const id of ["epoch","rollout"])$(id).onchange=()=>filter(true);
 changeSplit(true);
})().catch(err);
