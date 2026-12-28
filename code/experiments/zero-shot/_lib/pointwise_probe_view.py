"""Pointwise probe · sample browser (results tab), laid out like the Fine-tuning sample browsers.

The page skeleton, sample list, time lanes and dialogue cards reuse the Fine-tuning viewer sources at build time
(`fine-tuning/_lib`): the shared list/lane script, its style sheets and the resizable sample pane. Only the parts
specific to this experiment are written here: the 64 answer cells per condition and the per-probe input and answer.
Stored records, images and existing video copies are referenced, never copied.
"""
import os, re
from pathlib import Path
from urllib.parse import quote
import pointwise_probe_analysis as an
from pointwise_probe_core import ROOT, OUT, RESULTS, SOURCE, CONDITIONS, RULES, SUBSETS, PROMPTS, read, write, sha, stamp

VIDEO_CACHE = ROOT / 'artifacts/runs/uncertainty/token_analysis/full/9404/media'
FT = ROOT.parent / 'fine-tuning/_lib'
SHARED_STYLE = ['image_reasoning_frozen/view.css', 'image_reasoning_frozen/interim.css', 'proposal_guided_image_reasoning/view.css',
                'free_single_grid/dialogue.css', 'free_single_grid/view.css', 'sample_pane.css']
DATASETS, DATASET_TITLE = an.DATASETS, an.DATASET_LABEL
WHAT = {'C-single': '그 시각의 프레임 한 장', 'C-grid': '그 시각 전후 아홉 칸 이미지 한 장', 'B': '영상 전체와 글로 준 시각'}

CSS = '''
#source>header #run{width:150px}
#source>header #split{width:214px}
#source>header #rule{width:120px}
#source>header #n{width:70px}
#source .lane.strip{padding-top:0}
#source .lane.strip .name{font-weight:500;color:#4a6073;padding-left:10px}
#source .track .cell{position:absolute;top:9px;bottom:9px;border:0;padding:0;min-width:0;min-height:0;height:auto;border-radius:1px;background:#9fb0bf;cursor:pointer;box-shadow:inset -1px 0 #eef3f7}
#source .track .cell.y{top:3px;bottom:3px;background:var(--base)}
#source .track .cell.u,#source .track .cell.f{top:5px;bottom:5px;background:repeating-linear-gradient(45deg,#8a6d1c 0 2px,#f3e6b8 2px 4px)}
#source .track .cell.off{opacity:.22}
#source .track .cell[aria-pressed=true]{outline:2px solid #142c3e;outline-offset:0;z-index:2;opacity:1}
#source .track .cell:hover{filter:brightness(.82)}
#source .legend .y{color:var(--base)}
#source #inspect #score{align-items:center}
#source #novideo{padding:10px 0}
#source .sg-dialogue .sg-card[data-arm=C-grid]{--sg-brand:#00685b;--sg-fill:#e5f5f0}
#source .sg-dialogue .sg-card[data-arm=B]{--sg-brand:#8f4312;--sg-fill:#fbeee3}
#source .sg-dialogue .sg-verdict{font-size:13px;font-weight:650}
#source .sg-dialogue .sg-verdict.ok{color:#0b6b4f}
#source .sg-dialogue .sg-verdict.bad{color:#a6392f}
#source .sg-dialogue .sg-stage.sg-three{grid-template-columns:minmax(0,1fr)}
@container sg (min-width:880px){#source .sg-dialogue .sg-stage.sg-three{grid-template-columns:repeat(3,minmax(0,1fr))}}
#source #prompts pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px;margin:4px 0 12px}
@media(max-width:680px){#source>header nav{grid-template-columns:repeat(2,minmax(0,1fr))!important}#source>header nav label:last-child{display:grid!important}#source>header #rule,#source>header #n,#source>header #run,#source>header #split{width:100%!important}}
'''

JS = r'''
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
'''

BODY = '''<header>
<div class="title"><h1>Pointwise probe</h1><span>Zero-shot pilot 900 query</span><b id="state" class="flag">기록 확인 중</b></div>
<nav><label>데이터 <select id="split" aria-label="데이터 범위"></select></label>
<label>실행 <select id="run" aria-label="질문 방식"></select></label>
<label>규칙 <select id="rule" aria-label="답을 구간으로 합치는 규칙"></select></label>
<label>probe <select id="n" aria-label="쓰는 probe 수"></select></label></nav>
</header>
<div id="updates" aria-live="polite"></div>
@navigation@
<div id="record" hidden>
<section id="summary" class="panel">
<div class="input-video">
<span id="id" class="small"></span><h2 id="query"></h2>
<video id="video" controls muted playsinline preload="metadata"></video><p id="novideo" class="small" hidden>이 영상의 재생용 사본이 없어 입력 이미지와 답만 표시합니다.</p><p id="budget" class="small note"></p>
<div id="sources"></div>
<p class="definition">“이 시각에 그 사건이 일어나고 있는가”를 시각마다 예/아니오로 물은 뒤 답을 규칙으로 합쳐 구간 하나를 만듭니다. B는 영상 전체와 시각을 글로 받고, C-single은 그 시각의 한 장면만, C-grid는 앞뒤 0.5초까지 아홉 칸에 담은 이미지 한 장만 봅니다. A greedy는 구간을 숫자로 직접 쓰게 한 기존 방식입니다.</p>
</div>
<div class="predictions"><h3>GT와 방식별 구간</h3><p class="small" id="note"></p><div id="lanes"></div>
<div class="legend"><b class="g">초록 막대와 배경은 GT</b><b class="b">파란 막대는 예측 구간</b><b class="y">굵은 파란 칸은 yes 답</b><b>가는 회색 칸은 no 답</b><b>빗금 칸은 unclear</b><b>흐린 칸은 고른 probe 수에서 쓰지 않는 시각</b><b>검은 선은 재생 위치</b></div>
<p class="small">tIoU는 GT와 예측 구간의 교집합 길이를 합집합 길이로 나눈 값입니다. 1이면 두 구간이 일치하고, 구간을 만들지 못하면 0입니다. ‘시각별 답’의 오른쪽 숫자는 쓴 probe 중 yes라고 답한 수입니다.</p></div>
</section>
<div id="inspect" class="panel"><strong id="focused"></strong><span id="score"></span><nav><label id="together-label"><input id="together" type="checkbox">세 조건 나란히 보기</label><button id="go-talk">시각별 입력과 답 ↓</button></nav></div>
<details class="panel"><summary>조건별 질문 원문</summary><div id="prompts"></div></details>
<div id="rounds"></div>
</div>
<details class="panel" id="exports"><summary>평가 결과와 통계 내려받기</summary><div id="downloads" class="links"></div></details>
'''


def shared_assets():
    """Same slices of the Fine-tuning viewer script that its own Free Single Grid page reuses."""
    script = (FT / 'image_reasoning_frozen/view.js').read_text()
    common = (script[:script.index('const scope=')] + script[script.index('const rawURL='):script.index('function methodName(')]
              + script[script.index('function lane('):script.index('function currentView()')])
    style = '\n'.join((FT / p).read_text() for p in SHARED_STYLE)
    return common, style, (FT / 'sample_pane.js').read_text()


def page(style, script, data):
    """Skeleton taken from the Fine-tuning sample browser: sample list and closing dialog."""
    source = (FT / 'image_reasoning_frozen/view.py').read_text()
    html = re.search(r'^HTML="""(.*?)"""', source, re.S | re.M).group(1)
    nav = html[html.index('<div id="sample-layout"'):html.index('<div id="record"')]
    nav = nav.replace('ΔtIoU · 비교 − 기준', 'A greedy 대비 ΔtIoU').replace('<option value="order">평가 순서', '<option value="order">cohort 순서')
    nav = nav.replace('<option value="invalid">무효 응답', '<option value="invalid">구간 없음').replace('<option value="over">영상 길이 초과', '<option value="over">영상 전체가 구간')
    nav = re.sub(r'(<p id="status" role="status">)[^<]*', r'\1호출 기록을 읽고 있습니다…', nav)
    for tag in ('initialCorrect', 'initialDamage'):
        start = nav.index(f'<option value="{tag}">')
        nav = nav[:start] + nav[nav.index('</option>', start) + 9:]
    assert '구간 없음' in nav and '영상 전체가 구간' in nav and 'cohort 순서' in nav and 'A greedy 대비' in nav, 'shared sample list markup changed'
    top = ('<!doctype html>\n<html lang="ko" data-family-default><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
           '<title>Pointwise probe · Zero-shot · pilot 900 query</title>\n'
           f'<link rel="stylesheet" href="{style}"><script defer src="{script}"></script></head>\n<body><main id="source" data-url="{data}">\n')
    return top + BODY.replace('@navigation@', nav) + html[html.index('</div></div></main>'):]


def generate(root=OUT, results=RESULTS):
    root, results = Path(root), Path(results)
    rows, data = an.load(root)
    segs = an.segments(rows, data)
    videos = {}
    for f in VIDEO_CACHE.glob('*.json'):
        d = read(f)
        if f.with_suffix('.mp4').exists():
            videos[d['source']] = f.with_suffix('.mp4')

    def rel(p):
        return quote(os.path.relpath(p, results), safe='/')
    present = [c for c in CONDITIONS if data[c]]
    assert all(len(data[c]) == len(rows) for c in present), 'the sample browser lists queries evaluated in every shown condition'
    letter = dict(yes='y', no='n', unclear='u', parse_failure='f')
    out = []
    for r in rows:
        key = r['sample_key']
        obs = read(root / 'observations' / f'{key}.json')
        prior = read(SOURCE / 'inputs' / f'{key}.json')

        def found(c, rule, n):
            s = segs[c, rule, n][key]
            return None if s['no_segment'] else [round(s['start'], 3), round(s['end'], 3), s['iou']]
        entry = dict(key=key, id=Path(r['video']).stem, ds=r['dataset'], query=r['query'], duration=r['duration'], src=obs['source']['fps'],
                     gt=r['gt'], greedy=r['greedy'], base=r['greedy_iou'], p3=int(r['pilot300']), media=rel(videos[r['video']]) if r['video'] in videos else None,
                     t=r['times'], canvas=obs['canvas_hw'], frames=prior['plan']['unique_frames'], hw=prior['hw'],
                     u={f'R1_{n}': found('upper', 'R1', n) for n in SUBSETS}, c={})
        for c in present:
            rec = data[c][key]
            entry['c'][c] = dict(a=''.join(letter[a] for a in rec['answer']), p=[round(100 * v) for v in rec['p_yes']],
                                 s={f'{rule}_{n}': found(c, rule, n) for rule in RULES for n in SUBSETS})
        out.append(entry)
    web = root / 'web'
    web.mkdir(exist_ok=True)
    counts = dict(all=len(out), p300=sum(e['p3'] for e in out), **{d: sum(e['ds'] == d for e in out) for d in DATASETS})
    files = [('호출 단위 표 CSV', root / 'analyses/probe_table.csv.gz'), ('query 단위 표 CSV', root / 'analyses/query_table.csv.gz'),
             ('query 단위 비용 표 CSV', root / 'compute_cost/statistics/query_costs.csv.gz'), ('조건 단위 비용 요약 JSON', root / 'compute_cost/statistics/summary.json'),
             ('집계 원본 JSON', root / 'analyses/summary.json')]
    write(web / 'sources.json', dict(run=rel(root), final=True, conditions=present, rules=list(RULES), subsets=[int(n) for n in SUBSETS], counts=counts,
                                     datasets={d: DATASET_TITLE[d] for d in DATASETS}, what=WHAT, prompts={c: PROMPTS[c] for c in present},
                                     csv=[dict(name=n, url=rel(p)) for n, p in files if p.exists()], rows=out))
    common, style, pane = shared_assets()
    (web / 'view.js').write_text(common + '\n' + JS + '\n' + pane)
    (web / 'view.css').write_text(style + '\n' + CSS)
    for old in ('detail.js', 'detail.css', 'viewer_index.json'):
        (web / old).unlink(missing_ok=True)
    (results / 'detail.html').write_text(page(rel(web / 'view.css'), rel(web / 'view.js'), rel(web / 'sources.json')))
    write(root / 'metadata/viewer_provenance.json', dict(
        timestamp=stamp(), generator=str(Path(__file__).resolve().relative_to(ROOT.parent)), generator_sha256=sha(__file__), queries=len(out),
        videos_linked=sum(bool(e['media']) for e in out), video_source=str(VIDEO_CACHE.relative_to(ROOT)), inference_rerun=False,
        shared_viewer_sources={p: sha(FT / p) for p in ['image_reasoning_frozen/view.js', 'image_reasoning_frozen/view.py', 'sample_pane.js'] + SHARED_STYLE}))
    print('VIEW', results / 'detail.html', len(out), 'queries', sum(bool(e['media']) for e in out), 'videos', flush=True)


if __name__ == '__main__':
    import sys
    generate(*(sys.argv[1:3]))
