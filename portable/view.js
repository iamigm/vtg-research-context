'use strict';
const $=s=>document.getElementById(s);
function node(p,tag,txt){const n=document.createElement(tag);if(txt!=null)n.textContent=txt;p.append(n);return n}
function href(p,t,url){const u=new URL(url,location.href);if(u.origin!==location.origin)throw Error('외부 주소');const a=node(p,'a',t);a.href=u.href;return a}
async function get(url){const r=await fetch(url);if(!r.ok)throw Error('자료 불러오기 실패');return r.text()}
function parse(s){
 const lines=s.split(/\r?\n/),out=[];let label='';
 const cells=l=>l.trim().replace(/^\||\|$/g,'').split(/(?<!\\)\|/).map(x=>x.trim().replace(/\\\|/g,'|').replace(/<br\s*\/?>/gi,' ').replace(/\*\*|`+/g,''));
 for(let i=0;i<lines.length-1;i++){
  const line=lines[i].trim();if(/^#+\s/.test(line))label=line.replace(/^#+\s*/,'');
  if(!line.startsWith('|')||!cells(lines[i+1]).every(x=>/^:?-{2,}:?$/.test(x)))continue;
  const cols=cells(line),rows=[];i++;
  while(i+1<lines.length&&lines[i+1].trim().startsWith('|'))rows.push(cells(lines[++i]));
  if(rows.length)out.push({cols,rows,name:(out.length+1)+' · '+(label||cols.slice(0,3).join(' / '))});
 }
 return out;
}
function num(v){let s=String(v??'').trim().replace(/−/g,'-').replace(/[,%]/g,'');if(!/^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/i.test(s))return null;let n=Number(s);return Number.isFinite(n)?n:null}
function explore(tables,source='보고서 표'){
 $('pick').replaceChildren();
 let t,rows,sort=-1,dir=1,page=0;const size=25;
 function draw(){
  const n=rows.length,k=+$('field').value,pages=Math.max(1,Math.ceil(n/size));let lo=0,hi=0;
  for(let row of rows){let v=num(row[k]);if(v!=null){lo=Math.min(lo,v);hi=Math.max(hi,v)}}
  const span=hi-lo||1,zero=-lo/span*100;
  $('status').textContent=source+' '+tables.length+'개 · 선택한 표 '+t.rows.length+'행 · 검색 결과 '+n+'행';
  $('head').replaceChildren();const tr=node($('head'),'tr');
  t.cols.forEach((c,j)=>{const th=node(tr,'th');th.scope='col';if(sort===j)th.setAttribute('aria-sort',dir===1?'ascending':'descending');const b=node(th,'button',c+(j===sort?(dir===1?' ↑':' ↓'):' ↕'));b.onclick=()=>{dir=sort===j?-dir:1;sort=j;filter()}});
  $('rows').replaceChildren();if(!n)node(node($('rows'),'tr'),'td','일치하는 행이 없습니다.').colSpan=t.cols.length;
  rows.slice(page*size,(page+1)*size).forEach(r=>{const tr=node($('rows'),'tr');t.cols.forEach((_,j)=>{
   const td=node(tr,'td',r[j]??''),v=num(r[j]);if(j!==k||v==null)return;
   td.className='metric';const track=node(td,'div');track.className='axis';const bar=node(track,'i');bar.style.left=Math.min(zero,(v-lo)/span*100)+'%';bar.style.width=Math.abs(v)/span*100+'%';if(v<0)bar.style.background='#cf642e';node(track,'b').style.left=zero+'%'
  })});
  $('page').textContent=(page+1)+' / '+pages;$('next').disabled=page+1>=pages;$('prev').disabled=!page;document.querySelector('.scroll').scrollTop=0
 }
 function filter(){
  const terms=$('q').value.trim().toLowerCase().split(/\s+/);
  rows=t.rows.filter(r=>terms.every(q=>r.join(' ').toLowerCase().includes(q)));
  if(sort>=0)rows.sort((a,b)=>{const x=num(a[sort]),y=num(b[sort]);return dir*(x!=null&&y!=null?x-y:String(a[sort]||'').localeCompare(b[sort]||'','ko',{numeric:true}))});
  page=0;draw()
 }
 function pick(){
  t=tables[+$('pick').value];sort=-1;dir=1;$('q').value='';
  $('field').replaceChildren(new Option('막대 숨기기',-1));
  t.cols.forEach((c,i)=>{if(t.rows.filter(r=>num(r[i])!=null).length>=t.rows.length/2)$('field').add(new Option(c,i))});
  $('field').selectedIndex=$('field').length>1?1:0;filter()
 }
 if(!tables.length){$('panel').hidden=true;return}
 tables.forEach((t,i)=>$('pick').add(new Option(t.name,i)));$('pick').onchange=pick;$('field').onchange=draw;$('q').oninput=filter;$('next').onclick=()=>{page++;draw()};$('prev').onclick=()=>{page--;draw()};pick();$('panel').hidden=false
}
function csvRows(text,done=true){
 text=text.replace(/^\uFEFF/,'');const records=[];let field='',row=[],quoted=false;
 function add(){row.push(field);field=''}
 function flush(){add();if(row.length>1||row[0])records.push(row);row=[]}
 for(let i=0;i<text.length;i++){
  const c=text[i];
  if(c==='"'){if(quoted&&text[i+1]==='"'){field+='"';i++}else quoted=!quoted}
  else if(!quoted&&c===',')add();
  else if(!quoted&&(c==='\n'||c==='\r')){if(c==='\r'&&text[i+1]==='\n')i++;flush();if(records.length>=502)break}
  else field+=c;
 }
 if(done&&!quoted&&(row.length||field))flush();
 return {cols:records.shift(),rows:records.slice(0,500),limited:records.length>500||!done||quoted}
}
async function main(){
 const tree=JSON.parse(await get('views.json')),id=new URL(location.href).searchParams.get('id');
 const all=new URL(location.href).searchParams.get('all')==='1';
 if(!id&&!all){$('csv').parentElement.hidden=true;$('list').hidden=false;for(const [key,x] of Object.entries(tree))href($('cases'),x.title+' · '+key,'?id='+encodeURIComponent(key));return}
 const d=all?{title:'전체 실험 결과표',images:[],csv:JSON.parse(await get('tables.json'))}:Object.hasOwn(tree,id)&&tree[id];if(!d)throw Error('등록되지 않은 결과입니다.');
 document.title=$('title').textContent=d.title;$('path').textContent=id||'VTG · CSV';
 if(!all){href($('links'),'보고서 열기','../'+d.report);href($('links'),'PDF 보기','../'+d.pdf)}
 let files=d.csv,shown=0;
 function more(){
  for(const f of files.slice(shown,shown+50)){const item=node($('tables'),'div');const a=href(item,f,'files/'+f);a.download=f.split('/').pop();const b=node(item,'button','표 미리보기');b.onclick=()=>preview(f,b)}
  shown+=50;$('more').hidden=shown>=files.length;
 }
 function list(){
  const terms=$('filename').value.trim().toLowerCase().split(/\s+/);files=d.csv.filter(f=>terms.every(t=>f.toLowerCase().includes(t)));
  shown=0;$('tables').replaceChildren();$('csv').textContent='원본 결과표 '+d.csv.length+'개 · 검색 결과 '+files.length+'개';more()
 }
 $('more').onclick=more;$('filename').oninput=list;list();$('csv').parentElement.hidden=!d.csv.length;
 if(all)$('csv').parentElement.open=true;
 for(const f of d.images){const a=href($('gallery'),'','../'+f),im=node(a,'img');im.src=a.href;im.alt=f.split('/').pop();im.loading='lazy'}
 $('fig').hidden=!d.images.length;
 const original=all?[]:parse(await get('../'+d.md));
 function reset(){explore(original);$('reset').hidden=true;$('feedback').textContent=all?'표 미리보기를 누르면 결과를 검색하고 정렬할 수 있습니다.':original.length?'':'보고서 본문에서 결과를 확인하세요.'}
 let epoch=0;
 $('reset').onclick=()=>{epoch++;reset()};
 async function preview(f,b){
  const turn=++epoch;b.disabled=true;
  $('feedback').textContent='결과표를 불러오는 중입니다.';
  try{
   const r=await fetch('files/'+f);if(!r.ok)throw Error('결과표를 열 수 없습니다.');
   let stream=r.body;
   if(f.endsWith('.gz')&&!r.headers.get('Content-Encoding')){
    if(!('DecompressionStream' in window))throw Error('이 브라우저에서는 압축 파일을 직접 열어 주세요.');
    stream=stream.pipeThrough(new DecompressionStream('gzip'))
   }
   const reader=stream.pipeThrough(new TextDecoderStream()).getReader();
   let text='',done=false;
   try{while(text.length<2000000){const chunk=await reader.read();if(chunk.done){done=true;break}text+=chunk.value}}finally{await reader.cancel().catch(()=>{})}
   if(epoch!==turn)return;
   const {cols,rows,limited}=csvRows(text,done);
   if(!cols||!rows.length)throw Error('미리 볼 수 있는 행이 없습니다. 원본 표를 확인하세요.');
   explore([{cols,rows,name:f.split('/').pop()}],'CSV');
   $('feedback').textContent=limited?'미리보기에는 처음 '+rows.length+'행만 포함됩니다. 전체 자료는 파일 링크에서 열 수 있습니다.':'전체 '+rows.length+'행을 표시합니다.';
   $('reset').hidden=all;$('panel').scrollIntoView({block:'start'});
  }catch(e){if(epoch===turn)$('feedback').textContent='표 미리보기 실패. 아래의 원본 파일을 이용하세요.'}
  finally{b.disabled=false}
 }
 reset();
}
main().catch(e=>{$('notice').textContent=e.message;$('notice').setAttribute('role','alert')});
