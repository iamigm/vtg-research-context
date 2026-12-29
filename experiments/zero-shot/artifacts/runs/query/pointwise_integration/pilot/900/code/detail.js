(async()=>{
'use strict';
const $=id=>document.getElementById(id),root=$('app').dataset.root;
const get=async p=>{const r=await fetch(root+'/'+p,{cache:'no-store'});if(!r.ok)throw Error(p+' · HTTP '+r.status);return r.json()};
const fill=(el,arr)=>el.replaceChildren(...arr.map(([value,label])=>new Option(label,value)));
const txt=(id,t)=>{$(id).textContent=t};
const fmt=x=>x==null?'—':Number(x).toFixed(3),pp=x=>(x>=0?'+':'')+(x*100).toFixed(2);
const span=p=>p?p.map(x=>Number(x).toFixed(1)).join('–'):'—';
const keyOf=q=>q.sample_key;
function iou(a,b){return a&&b?Math.max(0,Math.min(a[1],b[1])-Math.max(a[0],b[0]))/Math.max(1e-12,Math.max(a[1],b[1])-Math.min(a[0],b[0])):0}
const [data,config,st,cur,readable]=await Promise.all([get('metadata/queries.json'),get('metadata/config.json'),get('metadata/status.json'),get('web/choices.json'),get('web/readable.json')]);
const final=cur.final, methods=config.methods;
const args=new URLSearchParams(location.hash.slice(1));let active=args.get('key')||(!final&&st.stage==='main'&&!st.smoke_included?keyOf(data[0]):cur.first)||keyOf(data[0]),serial=0,shown=[],memo=new Map();
const mode=()=>$('method').value;
const rows=new Map(data.map(q=>[keyOf(q),q]));
$('state').textContent=final?'평가 완료 · 17,100개 응답':'검증·실행 중 · '+st.completed.toLocaleString()+' / 17,100개 평가 응답';
for(const ds of [...new Set(data.map(x=>x.dataset))])$('dataset').add(new Option(ds,ds));
fill($('method'),methods.map(m=>[m,m]));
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
async function show(){
 const id=++serial,key=active,q=rows.get(key),m=mode(),c=m.split('+')[1],idx=$('sample').selectedIndex;
 $('prev').disabled=idx<=0;$('next').disabled=idx+1>=shown.length;
 $('record').hidden=true;txt('count',(idx+1)+' / '+shown.length);video.pause();
 if(!q){txt('message','해당 조건의 query가 없습니다.');return}
 txt('message','응답을 읽고 있습니다.');
 try{
 const [ans,notes]=await Promise.all([fetchAnswers(key),c==='none'?Promise.resolve('메모 없음'):fetch(root+'/notes/'+c+'/'+key+'.txt').then(r=>{if(!r.ok)throw Error('메모 누락');return r.text()})]);
 if(serial!==id)return;
 const hash='#'+new URLSearchParams({key,method:m}).toString();
 history.replaceState(null,'',location.pathname+location.search+hash);
 $('permalink').href='../../viewer.html?view=pilot%2F900%2Fdetail.html'+hash;
 const r=ans[m],a=ans['V+none'],rule=q.rules[c],score=x=>x?iou(x.pair,q.gt):null;
 txt('message',final?'':(st.stage==='main'||st.completed?'본 실행 진행 중입니다. 완료한 응답을 표시합니다.':'검증 중입니다. 아래는 smoke 응답이며 최종 결과는 아직 없습니다.'));
 txt('query',q.query);txt('identity',key+' · '+q.video_path.split('/').pop()+' · '+q.duration.toFixed(2)+'초');
 if(video.dataset.key!==key){video.src=q.media;video.dataset.key=key}
 txt('videoInfo','V · 목표 2 FPS · '+q.hw.join(' × ')+' px · 두 frame씩 병합  /  T · 영상 없음');
 get('compute_cost/inputs/'+key+'.json').then(v=>{if(id===serial)txt('videoInfo','원본 '+v.fps.toFixed(2)+' FPS · V 목표 2 FPS · 실제 '+(v.packed/q.duration).toFixed(2)+' FPS ('+v.packed+'장, 반복 '+(v.packed-v.unique)+'장) · '+v.hw.join(' × ')+' px · 두 frame씩 병합 · T 영상 없음')}).catch(()=>{});
 $('lanes').replaceChildren();
 const lane=(name,p,color)=>{
   const b=document.createElement('button');b.className='lane';b.disabled=!p;
   const label=document.createElement('span');label.textContent='● '+name;label.style.color=color;
   const bg=document.createElement('span');bg.className='track';const val=document.createElement('span');val.textContent=span(p);
   if(p){const bar=document.createElement('span');bar.className='bar';bar.style.cssText='left:'+100*p[0]/q.duration+'%;width:'+100*(p[1]-p[0])/q.duration+'%;background:'+color;bg.append(bar);b.onclick=()=>{video.currentTime=Math.min(q.duration,p[0]);video.play().catch(()=>{})}}
   b.append(label,bg,val);$('lanes').append(b);
 };
 lane('GT',q.gt,'#11755e');lane('저장 Greedy',q.greedy,'#647487');lane('A 재실행',a?.pair,'#49586a');
 if(c!=='none'){if(c==='decoy')lane('가짜 구간',q.decoy,'#923c88');lane('R1',rule.pair,'#7650a0');lane('V+'+c,ans['V+'+c]?.pair,'#155b9a');lane('T+'+c,ans['T+'+c]?.pair,'#a54c10')}
 $('ticks').replaceChildren(...[0,.5,1].map(v=>{const s=document.createElement('span');s.textContent=(v*q.duration).toFixed(1);return s}));
 txt('difference',r&&a?m+' · tIoU '+fmt(score(r))+' · A 대비 '+pp(score(r)-score(a))+' pp'+(rule?' · R1과 '+fmt(iou(r.pair,rule.pair)):'')+(c==='decoy'?' · 가짜 구간과 '+fmt(iou(r.pair,q.decoy)):''):'아직 생성되지 않은 응답입니다.');
 const tbody=$('scores');tbody.replaceChildren();
 for(const name of methods){
   const v=ans[name],tr=document.createElement('tr');
   tr.setAttribute('aria-selected',String(name===m));tr.tabIndex=0;
   tr.onclick=()=>{$('method').value=name;pick()};tr.onkeydown=e=>{if(e.key==='Enter')tr.click()};
   const reason=!v?'대기':!v.parse_ok?'파싱 실패':!v.valid?'구간 무효':!v.eos?'미종료 · 채점':v.pair[1]>q.duration?'길이 초과':'유효';
   for(const text of [name,span(v?.pair),fmt(score(v)),v&&a?pp(score(v)-score(a)):'—',reason]){const td=document.createElement('td');td.textContent=text;tr.append(td)}
   tbody.append(tr);
 }
 txt('selected',m+' · 모델 원문');txt('answer',r?.raw??'생성 대기');
 txt('evidence',r?'입력 '+r.input_tokens.toLocaleString()+' token · 출력 '+r.ids.length+' token · 배분한 forward '+r.seconds.toFixed(3)+'초'+(rule?' · 메모 불일치 '+rule.errors+'/64개':''):'');
 txt('notes',notes);txt('baseline','재실행 A\n'+(a?.raw??'대기')+'\n\n저장 Greedy\n'+q.greedy_answer);
 $('record').hidden=false;
 }catch(err){if(serial===id)txt('message',err.message)}
}
pick();
})().catch(err=>{document.getElementById('message').textContent=err.message});

