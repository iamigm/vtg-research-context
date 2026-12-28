"use strict";
const $=id=>document.getElementById(id);
const el=(tag,txt,cls)=>{const n=document.createElement(tag);if(txt!==undefined)n.textContent=txt;if(cls)n.className=cls;return n};
const h=new URLSearchParams(location.hash.slice(1)), video=$("video"), modes=["A","B"];
let db, subset=[], selected=h.get("sample"), rev=0, stop=null, active;
const f=(x,d=3)=>Number(x).toFixed(d), clamp=x=>Math.min(1,Math.max(0,x));
const sign=x=>(x>0?"+":"")+f(x), delta=x=>el("span",sign(x),"diff "+(x>0?"plus":x<0?"minus":"zero"));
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



const source=$("source").dataset.url,scope=()=>$("split").value;
const WORD={y:"yes",n:"no",u:"unclear",f:"파싱 실패"};
let run,together=false,probe=0,detail=null;
const rule=()=>$("rule").value,count=()=>+$("n").value,part=(row,c)=>row.c[c].s[rule()+"_"+count()];
const fail=e=>{$("status").textContent="기록 열기 실패. "+e.message;$("record").hidden=true};
const cache=new Map();
function record(path){
 if(!cache.has(path)){
  if(cache.size>=12)cache.delete(cache.keys().next().value);
  cache.set(path,get(rawURL(path)).catch(e=>{cache.delete(path);throw e}));
 }
 return cache.get(path);
}
const scopeRows=()=>{const s=scope();return db.rows.filter(r=>s==="all"||(s==="p300"?r.p3:r.ds===s))};
function currentView(){
 const o=new URLSearchParams({split:scope(),method:run,rule:rule(),n:count()});
 if(together)o.set("both","yes");
 if(probe)o.set("probe",probe);
 return o;
}
function refreshRows(preserve=false){
 $("run").value=run;
 setSampleRows(scopeRows(),r=>{const s=part(r,run);return {a:r.base,b:s?s[2]:0,invalid:!s,over:!!s&&s[0]<=0&&s[1]>=r.duration-1e-6}},preserve); $("sort").options[0].textContent="cohort 순서";
}
function scopeMenu(hash=new URLSearchParams()){
 const wanted=hash.get("method");
 run=db.conditions.includes(wanted)?wanted:(run||db.conditions[0]);
 if(db.rules.includes(hash.get("rule")))$("rule").value=hash.get("rule");
 if(db.subsets.includes(+hash.get("n")))$("n").value=hash.get("n");
 together=hash.get("both")==="yes";$("together").checked=together;
 probe=Math.max(0,Math.min(64,+hash.get("probe")||0));
 $("note").textContent="조건 이름을 누르면 아래에 표시하는 조건이 바뀝니다. 막대를 누르면 그 구간이 재생되고, ‘시각별 답’의 칸을 누르면 그 시각의 입력과 답을 봅니다.";
 resetSearch(hash===h);
 if(hash!==h){
  if(hash.has("sample"))selected=hash.get("sample");
  $("search").value=hash.get("q")||"";
  if(Object.hasOwn(sampleTests,hash.get("filter")))$("filter").value=hash.get("filter");
  if(Object.hasOwn(sampleOrders,hash.get("sort")))$("sort").value=hash.get("sort");
 }
 refreshRows();
}
function nearest(row){
 const mid=(row.gt[0]+row.gt[1])/2,step=64/count();let best=0;
 row.t.forEach((t,i)=>{if(Math.abs(t-mid)<Math.abs(row.t[best]-mid))best=i});
 return Math.min(64-step,Math.round(best/step)*step)+1;
}
async function load(){
 const id=++rev,row=subset.find(x=>x.key===$("picker").value);
 delete document.body.dataset.sample;
 if(!row){noSamples();return}
 if(selected!==row.key){video.pause();stop=null;if(detail)probe=0}
 selected=row.key;
 if(!probe)probe=nearest(row);
 show(row);
 if(detail&&detail.key===row.key){dialogue(row);return}
 detail=null;dialogue(row);
 $("record").setAttribute("aria-busy","true");
 try{
  const [obs,...recs]=await Promise.all([record("observations/"+row.key+".json"),...db.conditions.map(c=>record("probes/"+c+"/"+row.key+".json"))]);
  if(id!==rev)return;
  recs.forEach((r,i)=>{if(r.sample_key!==row.key||r.condition!==db.conditions[i]||r.answer.map(a=>a[0]==="p"?"f":a[0]).join("")!==row.c[db.conditions[i]].a)throw Error("선택한 query와 호출 기록이 일치하지 않습니다.")});
  detail={key:row.key,obs,recs:Object.fromEntries(db.conditions.map((c,i)=>[c,recs[i]]))};
  dialogue(row);
 }catch(e){if(id===rev)fail(e)}
 finally{if(id===rev){$("record").removeAttribute("aria-busy");document.body.dataset.detail=detail?detail.key:""}}
}
function cells(row,c){
 const line=el("div",undefined,"lane strip"),track=el("div",undefined,"track cells"),dur=row.duration,x=row.c[c],step=64/count();
 const truth=el("i",undefined,"truth");truth.style.left=clamp(row.gt[0]/dur)*100+"%";truth.style.width=Math.max(0,clamp(row.gt[1]/dur)-clamp(row.gt[0]/dur))*100+"%";track.append(truth);
 let yes=0,used=0;
 [...x.a].forEach((a,i)=>{
  const b=el("button",undefined,"cell "+a+(i%step?" off":""));b.type="button";
  if(!(i%step)){used++;if(a==="y")yes++}
  b.style.left=i/64*100+"%";b.style.width=100/64+"%";
  b.title=c+" · probe "+(i+1)+" · "+f(row.t[i],1)+"초 · "+WORD[a]+" · p(yes) "+f(x.p[i]/100,2);
  b.setAttribute("aria-label",b.title);b.setAttribute("aria-pressed",String(probe===i+1));
  b.onclick=e=>{e.stopPropagation();probe=i+1;const changed=run!==c;run=c;if(changed)refreshRows(true);else{show(row);dialogue(row)}};
  track.append(b);
 });
 track.append(el("i",undefined,"needle"));
 line.append(el("b","시각별 답","name"),track,el("span","yes "+yes+" / "+used),el("span",""));
 $("lanes").append(line);
}
function timeline(row){
 const head=el("div",undefined,"lane"),axis=el("div",undefined,"axis");
 axis.append(el("span","0초"),el("span","영상 시간"),el("span",f(row.duration,1)+"초"));
 head.append(el("b","구분"),axis,el("b","구간 (초)"),el("b","tIoU"));
 const lanes=$("lanes");lanes.replaceChildren(head);
 lane("GT",row.gt,null);
 lane("A greedy",row.greedy,row.base);
 if(!row.greedy)lanes.lastElementChild.children[2].textContent="구간 없음";
 lanes.append(el("div","64번 물어 합친 구간 · 규칙 "+rule()+" · probe "+count()+"개","arm-label"));
 for(const c of db.conditions){
  const s=part(row,c);
  lane(c,s?[s[0],s[1]]:null,s?s[2]:0);
  const line=lanes.lastElementChild,btn=el("button",c,"epoch-select");
  if(!s)line.children[2].textContent="구간 없음";
  line.dataset.code=c;line.classList.toggle("is-active",c===run);
  btn.type="button";btn.setAttribute("aria-pressed",String(c===run));btn.setAttribute("aria-label",c+"의 입력과 답 보기");
  line.querySelector(".name").replaceWith(btn);
  line.querySelector(".track").setAttribute("aria-label",c+" 구간 재생");
  line.onclick=()=>{if(c===run)return;run=c;refreshRows(true)};
  cells(row,c);
 }
 lanes.append(el("div","정답 label에 같은 규칙을 적용한 경우","arm-label"));
 const u=row.u["R1_"+count()];
 lane("규칙 상한 (R1)",u?[u[0],u[1]]:null,u?u[2]:0);
 if(!u)lanes.lastElementChild.children[2].textContent="구간 없음";
}
function show(row){
 const d=row.duration,s=part(row,run);
 active={video_id:row.id,gt:row.gt,duration:d};
 $("id").textContent=row.id+" / "+f(d,2)+"초 / 원본 "+f(row.src,2)+" FPS / "+db.datasets[row.ds]+(row.p3?" / pilot 300 포함":"");
 $("query").textContent=row.query;
 if(row.media){if(video.dataset.id!==row.key){video.pause();video.src=row.media;video.dataset.id=row.key;stop=null}video.hidden=false;$("novideo").hidden=true}
 else{video.pause();video.removeAttribute("src");video.dataset.id="";video.hidden=true;$("novideo").hidden=false}
 $("budget").textContent="영상 길이를 64등분한 칸의 가운데 시각 64개를 각각 따로 묻습니다. C-single과 C-grid는 시각마다 "+row.canvas[1]+" × "+row.canvas[0]+" px 이미지 한 장을, B는 목표 2 FPS로 뽑은 영상 전체 "+row.frames+"장(실제 "+f(row.frames/d,2)+" FPS, "+row.hw[1]+" × "+row.hw[0]+" px)과 시각을 글로 받습니다.";
 timeline(row);
 $("focused").textContent=run+" / 규칙 "+rule()+" / probe "+count()+"개";
 $("score").replaceChildren(el("span","A greedy 대비 tIoU "),delta(tinyDelta(row.base,s?s[2]:0)));
 const texts=el("div");
 for(const c of db.conditions)texts.append(el("b",c+" · "+db.what[c]),el("pre",db.prompts[c].replace("{query}",row.query)));
 texts.append(el("p","B의 {t}에는 probe 시각을 소수 첫째 자리까지 넣습니다. A greedy는 같은 2 FPS 영상과 문장으로 구간을 직접 생성한 기존 결과입니다.","small"));
 $("prompts").replaceChildren(texts);
 const hash=currentView();hash.set("sample",row.key);saveNavigation(hash);
 $("sources").replaceChildren(link("이 샘플 링크","../../viewer.html?view=pilot%2F900%2Fdetail.html#"+hash));
 if(row.media)$("sources").append(link("원본 영상",row.media));
 $("status").textContent="";$("record").hidden=false;
 Object.assign(document.body.dataset,{sample:row.key,split:scope(),run,rule:rule(),probes:count(),probe});
}
function dialogue(row){
 const make=(tag,cls,value)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(value!=null)e.textContent=value;return e};
 const note=text=>make("p","sg-note",text),i=probe-1,t=row.t[i],inside=t>=row.gt[0]&&t<=row.gt[1],truth=inside?"yes":"no";
 const message=(kind,label,content)=>{const e=make("div","sg-bubble sg-"+kind);e.append(make("b","sg-role",label),make("p","sg-raw",content||"출력 없음"));return e};
 const root=make("div","sg-dialogue"),head=make("div","sg-top");
 head.append(note("probe마다 서로 독립인 대화입니다. 질문은 모델에 넣은 원문이고, 모델은 답을 생성하지 않고 첫 답 위치의 확률만 계산했습니다."));
 root.append(head);
 const codes=together?db.conditions:[run];
 const section=make("section","sg-stage"+(codes.length>1?" sg-three":""));
 section.dataset.stage=probe;
 section.append(make("h3","sg-label","probe "+probe+" / "+f(t,1)+"초 / 참 label "+truth+" (GT "+f(row.gt[0],1)+" – "+f(row.gt[1],1)+"초)"));
 for(const c of codes){
  const card=make("article","sg-card");card.dataset.arm=c;
  card.append(make("h4","sg-title",c+" · "+db.what[c]));
  card.append(message("instruction","질문 원문",db.prompts[c].replace("{query}",row.query).replace("{t}",f(t,1))));
  const a=row.c[c].a[i],rec=detail?.recs[c],obs=detail?.obs.observations[c]?.[i];
  if(c==="B"){
   const area=make("div","sg-evidence"),go=cue("영상에서 "+f(t,1)+"초 보기",t);
   area.append(make("b","","함께 입력한 영상"),note("A greedy와 같은 2 FPS 영상 전체 "+row.frames+"장을 넣었습니다. 이 시각의 이미지를 따로 넣지 않고 시각을 질문에 글로 적었습니다."),go);
   if(rec)area.append(note("이 호출의 입력 토큰 "+rec.input_tokens[i].toLocaleString()+"개"));
   card.append(area);
  }else if(obs){
   const area=make("div","sg-evidence"),shot=link("",rawURL(obs.image)),photo=make("img","sg-image"),grid=obs.cell_pts.length>1;
   photo.src=shot.href;photo.alt=c+"에 입력한 이미지 원본";photo.width=obs.hw[1];photo.height=obs.hw[0];photo.loading="lazy";
   shot.append(photo);shot.title="원본 PNG를 새 탭에서 열기";
   const box=make("div",grid?"sg-cells sg-grid":"sg-cells");
   area.append(make("b","","입력한 이미지 1장"),note(grid?"왼쪽 위부터 시간순입니다. 중앙이 probe 시각에 가장 가까운 장면이고 나머지는 0.125초 간격입니다. 시각은 글로 알려 주지 않았습니다.":"probe 시각에 가장 가까운 장면입니다. 시각은 글로 알려 주지 않았습니다."),shot,
    note("실제 프레임 시각(PTS)을 누르면 원본 영상에서 볼 수 있습니다. 아래 표시는 입력 이미지에 포함되지 않습니다."));
   obs.cell_pts.forEach((pts,k)=>{
    const middle=grid&&k===4,blank=pts==null;
    const b=make("button",middle?"sg-middle":"",(middle?"중앙 ":"")+(blank?(obs.reasons[k]==="duplicate"?"중복 프레임":"영상 밖"):f(pts,3)+"초"));
    b.type="button";b.title="목표 "+f(obs.cell_targets[k],3)+"초";b.disabled=blank;
    b.onclick=()=>{cue("",pts).click();video.scrollIntoView({block:"center"})};
    box.append(b);
   });
   area.append(box,note(obs.hw[1]+" × "+obs.hw[0]+" px, 시각 토큰 "+obs.visual_tokens+"개"+(rec?", 이 호출의 입력 토큰 "+rec.input_tokens[i]+"개":"")));
   card.append(area);
  }else card.append(note("입력 이미지 기록을 읽고 있습니다…"));
  card.append(message("reply","첫 답 위치에서 확률이 가장 큰 token",rec?JSON.stringify(rec.top_token[i])+" → "+WORD[a]:WORD[a]));
  const good=a===truth[0];
  card.append(make("b","sg-verdict "+(good?"ok":"bad"),"참 label "+truth+" · "+(a==="u"||a==="f"?"yes도 no도 아님":good?"맞음":"틀림")));
  card.append(note(rec?"p(yes) "+f(rec.p_yes[i],4)+" / p(no) "+f(rec.p_no[i],4)+" / p(unclear) "+f(rec.p_unclear[i],4):"p(yes) "+f(row.c[c].p[i]/100,2)));
  if(rec)card.append(link("이 query의 호출 기록 JSON",rawURL("probes/"+c+"/"+row.key+".json")));
  section.append(card);
 }
 root.append(section);
 $("rounds").replaceChildren(root);
}
function install(data,hash){
 db=data;
 const scopes=[["all","전체"],...Object.entries(db.datasets),["p300","pilot 300 (앞 300개)"]];
 $("split").replaceChildren(...scopes.map(([k,label])=>new Option(label+" "+db.counts[k]+"/"+db.counts[k],k)));
 $("split").value=scopes.some(x=>x[0]===hash.get("split"))?hash.get("split"):"all";
 $("run").replaceChildren(...db.conditions.map(c=>new Option(c+" ("+db.counts.all+")",c)));
 $("rule").replaceChildren(...db.rules.map(r=>new Option(r==="R1"?"R1 (주 규칙)":r==="R0"?"R0 (참고용)":r,r)));
 $("n").replaceChildren(...db.subsets.map(n=>new Option(n,n)));
 $("state").textContent="평가 완료";
 $("downloads").replaceChildren(...db.csv.map(file=>link(file.name,file.url)));
 scopeMenu(hash);
}
(async()=>{
 initNavigation();
 $("split").onchange=()=>{selected=null;probe=0;const keep=currentView();keep.delete("probe");scopeMenu(keep)};
 $("run").onchange=()=>{run=$("run").value;refreshRows(true)};
 $("rule").onchange=$("n").onchange=()=>{probe=0;refreshRows(true)};
 $("together").onchange=()=>{together=$("together").checked;load()};
 $("go-talk").onclick=()=>$("rounds").scrollIntoView({block:"start"});
 install(await get(source),h);
})().catch(fail);

// Installed by build_index.add_navigation on Fine-tuning sample browsers.
(() => {
 const grid=document.querySelector('#sample-layout, #layout'), aside=grid?.querySelector(':scope > aside');
 if(!aside || aside.querySelector('.pane-grip'))return;
 const desktop=matchMedia('(min-width:951px)'),storageKey='timelens.samplePanel.width';
 const grip=document.createElement('div'),toggle=document.createElement('button');
 grip.className='pane-grip';grip.tabIndex=0;grip.setAttribute('role','separator');
 grip.setAttribute('aria-orientation','vertical');grip.setAttribute('aria-label','샘플 목록 너비');
 grip.title='드래그하거나 ← → 키로 너비 조절, 두 번 클릭하면 기본 너비';
 aside.id ||= 'sample-pane';grip.setAttribute('aria-controls',aside.id);
 toggle.type='button';toggle.className='pane-toggle';toggle.setAttribute('aria-controls',aside.id);
 aside.append(grip,toggle);grid.classList.add('adjustable-pane');
 let wanted=0,collapsed=false,drag=null;
 try{wanted=Number(localStorage.getItem(storageKey))||0}catch{}
 function draw(){
   if(!desktop.matches)return;
   const w=grid.clientWidth;if(!w)return;
   const min=272,max=Math.max(min,Math.min(760,w-465,Math.floor(w*.55)));
   const px=Math.max(min,Math.min(max,wanted||Math.min(395,Math.round(w*.29))));
   grid.style.setProperty('--sidebar-width',(collapsed?24:px)+'px');
   grid.classList.toggle('pane-closed',collapsed);grid.classList.toggle('pane-narrow',px<390);
   grid.classList.toggle('body-narrow',w-(collapsed?24:px)<740);
   for(const [key,n] of Object.entries({now:collapsed?0:px,min,max}))grip.setAttribute('aria-value'+key,n);
   toggle.title=collapsed?'샘플 목록 펼치기':'샘플 목록 접기';
   toggle.setAttribute('aria-label',toggle.title);toggle.setAttribute('aria-expanded',String(!collapsed));
   toggle.textContent=collapsed?'›':'‹';
 }
 function commit(){try{localStorage.setItem(storageKey,String(wanted))}catch{}}
 function adjust(px){wanted=px;draw();wanted=Number(grip.getAttribute('aria-valuenow'))}
 toggle.onclick=()=>{collapsed=!collapsed;draw()};
 grip.ondblclick=()=>{wanted=0;draw();commit()};
 grip.onkeydown=e=>{
   const x=Number(grip.getAttribute('aria-valuenow'));
   const px={ArrowLeft:x-24,ArrowRight:x+24,Home:1,End:1e4}[e.key];
   if(px!==undefined){e.preventDefault();adjust(px);commit()}
 };
 grip.onpointerdown=e=>{
   if(e.button!==0)return;
   e.preventDefault();grip.setPointerCapture(e.pointerId);
   drag={x:e.clientX,w:aside.getBoundingClientRect().width};grid.classList.add('is-resizing');
 };
 grip.onpointermove=e=>{if(drag)adjust(Math.round(drag.w+e.clientX-drag.x))};
 grip.onlostpointercapture=()=>{drag=null;grid.classList.remove('is-resizing');commit()};
 new ResizeObserver(draw).observe(grid);desktop.addEventListener('change',draw);draw();
})();
