(async()=>{
'use strict';
const $=id=>document.getElementById(id),root=$('app').dataset.root;
const get=async p=>{const r=await fetch(root+'/'+p,{cache:'no-store'});if(!r.ok)throw Error(p+' · HTTP '+r.status);return r.json()};
const fill=(el,arr)=>el.replaceChildren(...arr.map(([value,label])=>new Option(label,value)));
const txt=(id,t)=>{$(id).textContent=t};
const fmt=x=>x==null?'—':Number(x).toFixed(3),pp=x=>(x>=0?'+':'')+(x*100).toFixed(2);
const span=p=>p?p.map(x=>Number(x).toFixed(2).replace(/(\.\d)0$/, '$1')).join('–'):'—';
const keyOf=q=>q.sample_key;
function iou(a,b){return a&&b?Math.max(0,Math.min(a[1],b[1])-Math.max(a[0],b[0]))/Math.max(1e-12,Math.max(a[1],b[1])-Math.min(a[0],b[0])):0}
const [data,config,st,cur,readable]=await Promise.all([get('metadata/queries.json'),get('metadata/config.json'),get('metadata/status.json'),get('web/choices.json'),get('web/readable.json')]);
const final=cur.final, methods=config.methods;
const args=new URLSearchParams(location.hash.slice(1));let active=args.get('key')||(!final&&st.stage==='main'&&!st.smoke_included?keyOf(data[0]):cur.first)||keyOf(data[0]),serial=0,shown=[],memo=new Map();
const mode=()=>$('method').value;
const rows=new Map(data.map(q=>[keyOf(q),q]));
$('state').textContent=final?'평가 완료 · 17,100개 응답':'검증·실행 중 · '+st.completed.toLocaleString()+' / 17,100개 평가 응답';
for(const ds of [...new Set(data.map(x=>x.dataset))])$('dataset').add(new Option(ds,ds));
function sourceName(c){
 switch(c){
  case 'none': return 'A 재실행';
  case 'truth': return 'GT label';
  case 'own-single': return 'C-single label';
  case 'own-B': return 'B label';
  case 'own-single-prob': return 'C-single P(yes)';
  case 'decoy': return '가짜 span의 label';
  default: return 'GT label 반전 확률 '+c.slice(4)+'%';
 }
}
function methodName(m){
 const [type,c]=m.split('+');
 if(c==='none')return 'V+none · 영상과 query만 (A 재실행)';
 return (type==='V'?'V · 영상':'T · 길이')+' + '+sourceName(c)+' ('+m+')';
}
fill($('method'),methods.map(m=>[m,methodName(m)]));
$('method').value=methods.includes(args.get('method'))?args.get('method'):'V+own-single';
$('sort').disabled=$('filter').disabled=!final;
function pick(){
 const ds=$('dataset').value,filter=$('filter').value,order=$('sort').value,t=$('search').value.toLowerCase().trim();
 const mi=methods.indexOf(mode());
 const compare=q=>cur.scores[keyOf(q)][mi],delta=q=>compare(q)[0]-cur.scores[keyOf(q)][0][0];
 shown=data.filter(q=>(!ds||ds===q.dataset)&&[q.query,keyOf(q),q.video_path.split('/').pop()].join(' ').toLowerCase().includes(t));
 if(final){
  if(filter)shown=shown.filter(q=>({up:delta(q)>=.05-1e-12,down:delta(q)<=-.05+1e-12,near:Math.abs(delta(q))<.05-1e-12,fail:!compare(q)[1],parse:!compare(q)[2]})[filter]);
  if(order!=='order'){const score=q=>({gain:-delta(q),loss:delta(q),low:compare(q)[0],high:-compare(q)[0]})[order];shown.sort((a,b)=>score(a)-score(b))}
 }
 fill($('sample'),shown.map(q=>[keyOf(q),keyOf(q)+' · '+q.query]));
 if(!shown.some(q=>keyOf(q)===active))active=shown.length?keyOf(shown[0]):'';
 $('sample').value=active;show();
}
function jump(step){const i=$('sample').selectedIndex+step;if(i<0||i>=shown.length)return;active=keyOf(shown[i]);$('sample').value=active;show()}
$('prev').onclick=()=>jump(-1);$('next').onclick=()=>jump(1);
$('sample').onchange=()=>{active=$('sample').value;show()};
for(const id of ['dataset','filter','sort','method'])$(id).onchange=pick;
let timer;$('search').oninput=()=>{clearTimeout(timer);timer=setTimeout(pick,150)};
const video=$('video');
async function fetchAnswers(key){
 if(memo.has(key))return memo.get(key);
 const path=final?'checkpoints':(cur.smoke.includes(key)&&!st.completed&&st.stage!=='main'?'validation/smoke_1':'checkpoints');
 const pairs=await Promise.all(methods.map(async m=>{
  const r=await fetch(root+'/'+path+'/'+m+'/'+key+'.json',{cache:'no-store'});
  if(!r.ok){if(!final&&r.status===404)return [m,null];throw Error('응답을 읽지 못했습니다. '+m+' (HTTP '+r.status+')')}
  const row=await r.json(),recovered=readable[key]?.[m];
  if(path==='checkpoints'&&recovered){row.pair=recovered;row.valid=true}
  return [m,row];
 }));
 const result=Object.fromEntries(pairs);if(final)memo.set(key,result);
 return result;
}
// Read the selected timestamps from the recorded R1 span, including boundary runs.
function explainGrouping(block,rule,isScore){
 const intro='Temporal grouping (R1) · '+(isScore?'decision threshold는 50%입니다. 초과는 yes, 미만은 no, 정확히 50%는 unclear입니다. ':'');
 if(!rule.pair)return intro+'합이 양수인 연속 구간이 없어 span 없이 tIoU 0으로 채점했습니다.';
 const items=block.trimEnd().split('\n').slice(1).map((line,i)=>{
   const [time,value]=line.split('s: ');
   const weight=isScore?Math.sign(parseInt(value,10)-50):({yes:1,no:-1,unclear:0})[value];
   return {index:i+1,t:Number(time),weight};
 });
 const chosen=items.filter(x=>x.t>=rule.pair[0]&&x.t<=rule.pair[1]);
 const total=chosen.reduce((v,x)=>v+x.weight,0);
 const from=chosen[0].index,to=chosen[chosen.length-1].index;
 return intro+'yes +1, no −1, unclear 0을 더해 합이 가장 큰 '+(from===to?from:from+'~'+to)+'번 timestamp를 선택했습니다. 합은 '+total+', span은 '+span(rule.pair)+'초입니다.';
}
function updateLink(){
 const params=new URLSearchParams({key:active,method:mode()});
 if($('first-stage').open){
   params.set('stage','1');
   const time=$('fs-time');
   if(time)params.set('timestamp',time.selectedIndex+1);
 }
 const hash='#'+params.toString();
 history.replaceState(null,'',location.pathname+location.search+hash);
 $('permalink').href='../../viewer.html?view=pilot%2F900%2Fdetail.html'+hash;
 window.dispatchEvent(new Event('rollout:context'));
}
$('first-stage').addEventListener('toggle',updateLink);
$('first-stage').addEventListener('first-stage-time',updateLink);
async function show(){
 const id=++serial,key=active,q=rows.get(key),m=mode(),c=m.split('+')[1],idx=$('sample').selectedIndex;
 $('prev').disabled=idx<=0;$('next').disabled=idx+1>=shown.length;
 $('record').hidden=true;txt('count',(idx+1)+' / '+shown.length);video.pause();
 $('permalink').hidden=true;
 if(!q){txt('message','조건에 맞는 query가 없습니다. 검색어나 비교 필터를 조정하세요.');return}
 txt('message','응답을 읽고 있습니다.');
 try{
 const [ans,notes]=await Promise.all([fetchAnswers(key),c==='none'?Promise.resolve(''):fetch(root+'/notes/'+c+'/'+key+'.txt').then(r=>{if(!r.ok)throw Error('prompt에 넣은 frame-level label 또는 score를 불러오지 못했습니다.');return r.text()})]);
 if(serial!==id)return;
 window.showFirstStage(q);
 updateLink();
 const r=ans[m],a=ans['V+none'],rule=q.rules[c],score=x=>x?iou(x.pair,q.gt):null;
 txt('message',final?'':(st.stage==='main'||st.completed?'본 실행 진행 중입니다. 완료한 응답을 표시합니다.':'검증 중입니다. 아래는 smoke 응답이며 최종 결과는 아직 없습니다.'));
 txt('query',q.query);txt('identity',key+' · '+q.video_path.split('/').pop()+' · '+q.duration.toFixed(2)+'초');
 if(video.dataset.key!==key){video.src=q.media;video.dataset.key=key}
 const isScore=c==='own-single-prob',type=m[0],kind=isScore?'frame-level score':'frame-level label';
 const fromVideo=type==='V', info=fromVideo?'영상 전체':'영상 없이 길이 '+q.duration.toFixed(1)+'초';
 const source={
   'none':'영상 전체와 query',
   'own-single':'C-single · 각 timestamp에 가장 가까운 frame 1장으로 분류',
   'own-B':'B · 영상 전체와 timestamp를 보고 각 시점의 사건 진행 여부를 분류',
   'own-single-prob':'C-single · frame 1장마다 첫 token의 P(yes)를 계산',
   'truth':'GT 안의 timestamp는 yes, 나머지는 no',
   'decoy':'GT와 길이가 같고 겹침을 최소화한 가짜 span으로 label 생성',
 }[c]||'각 timestamp의 GT label을 '+c.slice(4)+'% 확률로 반전';
 txt('source',source);
 txt('processTitle',rule?'2차 prompt':'A 재실행');
 txt('process',rule?info+' + '+kind+' 64개를 담은 text + query':'추가 label이나 score 없이 시작과 끝을 직접 질문');
 txt('outputTitle',m+' · 모델 출력');
 txt('output',!r?'응답 대기':(r.pair?'응답에서 읽은 span '+span(r.pair)+'초':r.parse_ok?'유효하지 않은 span':'응답에서 span을 찾지 못함')+' · tIoU '+fmt(score(r)));
 txt('videoInfo','A와 V · 목표 2 FPS · '+q.hw.join(' × ')+' px · 두 frame씩 병합 / T · 영상 없음');
 get('compute_cost/inputs/'+key+'.json').then(v=>{if(id===serial)txt('videoInfo','원본 '+v.fps.toFixed(2)+' FPS · A와 V는 균등 sampling, 목표 2 FPS · 실제 입력 '+(v.packed/q.duration).toFixed(2)+' FPS ('+v.packed+'장, 반복 '+(v.packed-v.unique)+'장) · '+v.hw.join(' × ')+' px · 두 frame씩 병합 · T는 영상 없음')}).catch(()=>{});
 $('lanes').replaceChildren();
 const lane=(name,p,color)=>{
   const b=document.createElement('button');b.className='lane';b.disabled=!p;
   const label=document.createElement('span');label.textContent='● '+name;label.style.color=color;
   const bg=document.createElement('span');bg.className='track';const val=document.createElement('span');val.textContent=span(p);
   if(p){const bar=document.createElement('span');bar.className='bar';bar.style.cssText='left:'+100*p[0]/q.duration+'%;width:'+100*(p[1]-p[0])/q.duration+'%;background:'+color;bg.append(bar);b.onclick=()=>{video.currentTime=Math.min(q.duration,p[0]);video.play().catch(()=>{})}}
   b.append(label,bg,val);$('lanes').append(b);
 };
 lane('GT',q.gt,'#11755e');lane('A · 저장 결과',q.greedy,'#586779');lane('V+none · 재실행',a?.pair,'#394958');
 if(rule){
   if(c==='decoy')lane('가짜 span',q.decoy,'#923c88');
   lane('R1 · temporal grouping',rule.pair,'#7650a0');
   lane('V · 영상 포함',ans['V+'+c]?.pair,'#155b9a');
   lane('T · text만',ans['T+'+c]?.pair,'#a54c10');
 }
 $('ticks').replaceChildren(...[0,.5,1].map(v=>{const s=document.createElement('span');s.textContent=(v*q.duration).toFixed(1);return s}));
 txt('laneKey','A와 V+none은 Direct span generation입니다.'+(rule?' R1, V, T는 같은 '+sourceName(c)+' 64개를 사용합니다.':''));
 txt('difference',r&&a?m+' · tIoU '+fmt(score(r))+' · V+none 대비 '+pp(score(r)-score(a))+' pp'+(rule?' · R1의 tIoU '+fmt(rule.iou)+' · 모델과 R1의 span 간 tIoU '+fmt(iou(r.pair,rule.pair)):'')+(c==='decoy'?' · 모델과 가짜 span 간 tIoU '+fmt(iou(r.pair,q.decoy)):''):'아직 생성되지 않은 응답입니다.');
 txt('grouping',rule?explainGrouping(notes,rule,isScore):'');
 const tbody=$('scores');tbody.replaceChildren();
 for(const name of methods){
   const v=ans[name],tr=document.createElement('tr');
   tr.setAttribute('aria-selected',String(name===m));tr.tabIndex=0;
   tr.onclick=()=>{$('method').value=name;pick()};tr.onkeydown=e=>{if(e.key==='Enter')tr.click()};
   const reason=!v?'대기':!v.parse_ok?'파싱 실패':!v.valid?'구간 무효':!v.eos?'미종료 · 채점':v.pair[1]>q.duration?'길이 초과':'유효';
   for(const text of [name,span(v?.pair),fmt(score(v)),v&&a?pp(score(v)-score(a)):'—',reason]){const td=document.createElement('td');td.textContent=text;
     if(text===name){
       const detail=document.createElement('small');detail.textContent=sourceName(name.split('+')[1]);td.append(detail);
     }
     tr.append(td)}
   tbody.append(tr);
 }
 txt('parseHint',r?.valid?'아래 응답에서 채점에 사용한 span은 '+span(r.pair)+'초입니다. 명시된 구간이 없으면 파서가 설명에 나온 첫 두 시각을 사용합니다.':'');
 txt('selected',m+' · 모델 응답 원문');txt('answer',r?.raw??'생성 대기');
 txt('evidence',r?'입력 '+r.input_tokens.toLocaleString()+' token · 출력 '+r.ids.length+' token · 응답에 배분한 forward 시간 '+r.seconds.toFixed(3)+'초':'');
 $('notePanel').hidden=!rule;
 txt('noteTitle','prompt에 text로 넣은 '+kind+' 64개');
 txt('noteHint',rule?(isScore?'P(yes)를 정수 %로 반올림했습니다. R1을 위해 변환한 label 중 ':'64개 label 중 ')+rule.errors+'개가 GT label과 다릅니다.':'');
 txt('notes',notes);
 const prompt=config.prompts[type].replace('{D:.1f}',q.duration.toFixed(1)).replace('{block}',()=>notes).replace(fromVideo?'{}':'{query}',()=>q.query);
 txt('promptText',prompt);
 txt('baseline','A · 저장 결과 · tIoU '+fmt(q.greedy_iou)+'\n'+q.greedy_answer+'\n\nV+none · 재실행 · tIoU '+fmt(score(a))+'\n'+(a?.raw??'대기'));
 $('permalink').hidden=false;
 $('record').hidden=false;
 }catch(err){if(serial===id)txt('message',err.message)}
}
pick();
})().catch(err=>{document.getElementById('message').textContent=err.message});

