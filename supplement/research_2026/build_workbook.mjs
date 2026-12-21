import fs from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';

const read=async name=>JSON.parse(await fs.readFile(new URL(name,import.meta.url),'utf8'));
const data=await read('./papers.json'), evidence=await read('./presentation_sources_20261028.json'), order=await read('./review_order.json');
const out=new URL('../outputs/initial/',import.meta.url);
await fs.mkdir(out,{recursive:true});
const allOrder=[...order.top10,...Object.values(order.quartiles).flat()];
if(allOrder.length!==70||new Set(allOrder).size!==70||data.some(p=>!allOrder.includes(p.id)))throw Error('Reading order must contain each of 70 papers exactly once');
const byId=new Map(data.map(p=>[p.id,p]));
for(const p of data){
 const top=order.top10.indexOf(p.id);
 p.readingPriority=top>=0?`${top+1}위`:Object.keys(order.quartiles).find(q=>order.quartiles[q].includes(p.id));
 p.grade='미확인';p.presentation='미확인';p.selectionSource=p.official;
 p.selectionNote='공식 채택 근거는 확보했으나 발표 형식·상위 선정 등급의 추가 근거는 미확인.';
 if(p.category==='2027 제출·심사'){p.grade='미정';p.presentation='미정';p.selectionNote='2027 제출·심사 중. 채택과 발표 선정은 아직 확인되지 않음.';}
 if(p.category==='학회 미확인'){p.grade='해당 없음';p.presentation='미정';p.selectionNote='학회 제출·채택이 미확인이므로 학회 선정 등급을 부여하지 않음.';}
 if(p.venue==='NeurIPS'&&p.category==='트랙 미확인'){p.presentation='Poster';p.selectionNote='공식 Poster 채택 확인. Main 등 세부 트랙과 Oral·Spotlight 선정 여부는 미확인.';}
 if(evidence.cvpr.posterIds[p.id]){
  p.grade=evidence.cvpr.highlightIds.includes(p.id)?'Highlight':'Poster';p.presentation='Poster';
  p.selectionSource=`https://cvpr.thecvf.com/virtual/2026/poster/${evidence.cvpr.posterIds[p.id]}`;
  p.selectionNote=p.grade==='Highlight'?'공식 개별 페이지의 Highlight 배지와 Poster 일정 확인.':'공식 개별 페이지의 Poster 일정 확인. 상위 선정 배지 없음. 공식 Oral 전체 141건과 제목 대조: 해당 없음.';
  p.selectionSource+='\n'+evidence.cvpr.oralList;
 }
 if(evidence.eccv.ids.includes(p.id)){p.grade='Poster';p.presentation='Poster';p.selectionSource=p.official+'\n'+evidence.eccv.oralList+'\n'+evidence.eccv.spotlightList;p.selectionNote=evidence.eccv.method;}
 if(evidence.icml.ids.includes(p.id)){p.grade='Poster';p.presentation='Poster';p.selectionSource=p.official+'\n'+evidence.icml.oralList+'\n'+evidence.icml.spotlightList;p.selectionNote=evidence.icml.method;}
 if(evidence.iclr.ids.includes(p.id)){p.presentation='Poster';p.selectionSource=p.official+'\n'+evidence.iclr.oralList;p.selectionNote=evidence.iclr.method;}
 if(evidence.aaai.posterIds.includes(p.id)){
  const oral=evidence.aaai.oralIds.includes(p.id);p.grade=oral?'Oral':'Poster';p.presentation=oral?'Oral + Poster':'Poster';
  p.selectionSource=evidence.aaai.posterList+(evidence.aaai.posterPages[p.id]?'#page='+evidence.aaai.posterPages[p.id]:'')+'\n'+evidence.aaai.oralList;
  p.selectionNote=oral?'공식 Main Track Oral PDF p.1, Poster PDF p.29에 동일 논문 수록.':`공식 Main Track Poster PDF p.${evidence.aaai.posterPages[p.id]} 수록. 공식 Oral PDF에서 해당 제목은 확인되지 않음.`;
 }
 if(evidence.wacv.ids.includes(p.id)){p.presentation='Poster';p.selectionSource=evidence.wacv.posterList;p.selectionNote=evidence.wacv.method;}
 if(evidence.acmmm.posterIds.includes(p.id)){const oral=evidence.acmmm.oralIds.includes(p.id);p.grade=oral?'Oral':'미확인';p.presentation=oral?'Oral + Poster':'Poster';p.selectionSource=evidence.acmmm.programme;p.selectionNote=evidence.acmmm.method;}
}

const workbook=Workbook.create(), reading=workbook.worksheets.add('읽기 순서'), guide=workbook.worksheets.add('집계와 기준');
const specs=[
 {name:'Main Conference',table:'MainPapers',rows:data.filter(p=>p.category==='Main Conference'),color:'#243B53'},
 {name:'Findings·Workshop·기타',table:'OtherPublishedPapers',rows:data.filter(p=>['Findings','Workshop','기타 트랙'].includes(p.category)),color:'#65528A'},
 {name:'2027 제출·심사',table:'Submissions2027',rows:data.filter(p=>p.category==='2027 제출·심사'),color:'#245C8A'},
 {name:'트랙·학회 미확인',table:'UnconfirmedPapers',rows:data.filter(p=>['트랙 미확인','학회 미확인'].includes(p.category)),color:'#657686'}
];
const font='Arial',ink='#243447',navy='#243B53',muted='#526777',locations=new Map();
const setFont=(range,size=12,bold=false,color=ink)=>{range.format.font={name:font,size,bold,color};};
const band=(s,range,color=navy,height=30)=>{s.getRange(range).format={fill:color,font:{name:font,size:12,bold:true,color:'#FFFFFF'},rowHeight:height,verticalAlignment:'center',wrapText:true};};
const merged=(s,range,text,size=12,bold=false,color=ink)=>{s.mergeCells(range);const r=s.getRange(range);r.values=[[text]];setFont(r,size,bold,color);r.format.wrapText=true;r.format.verticalAlignment='center';return r;};

for(const spec of specs){
 spec.rows.sort((a,b)=>allOrder.indexOf(a.id)-allOrder.indexOf(b.id));
 const s=workbook.worksheets.add(spec.name),last=spec.rows.length+1;spec.sheet=s;spec.last=last;
 const headers=['읽기 우선','논문 전체 제목','학회','선정 등급','발표 형식','과제','관련도','핵심 기여','참고할 이유','세부 트랙','채택 상태',spec.name==='2027 제출·심사'?'제출 대상 연도':'학회 연도','분류','분류 근거','선정·발표 근거 URL','선정·발표 확인 메모','공식·상태 근거 URL','논문 URL','코드·데이터·프로젝트 URL','확인일'];
 const rows=spec.rows.map((p,i)=>{locations.set(p.id,{sheet:spec.name,row:i+2});return [p.readingPriority,p.title,p.venue,p.grade,p.presentation,p.task,p.relation,p.summary,p.why,p.track,p.acceptance,p.submissionTargetYear||p.publicationYear||'미확인',p.category,p.classificationNote,p.selectionSource||'미확인',p.selectionNote,p.official||'미확인',p.paper||'공개 원문 미확인',p.code||'공개 링크 미확인','2026-10-28'];});
 s.getRange('A1:T'+last).values=[headers,...rows];s.showGridLines=false;s.tabColor=spec.color;
 setFont(s.getRange('A1:T'+last));s.getRange('A1:T'+last).format.verticalAlignment='center';
 s.getRange('A2:T'+last).format.rowHeight=85;s.getRange('A1:T'+last).format.wrapText=true;
 const widths={A:11,B:84,C:12,D:15,E:18,F:27,G:10,H:68,I:65,J:30,K:29,L:15,M:24,N:78,O:70,P:83,Q:70,R:70,S:65,T:15};
 for(const [c,w]of Object.entries(widths))s.getRange(c+'1:'+c+last).format.columnWidth=w;
 const table=s.tables.add('A1:T'+last,true,spec.table);table.style='TableStyleLight1';table.showFilterButton=true;
 band(s,'A1:T1',spec.color,40);s.getRange('A1:T1').format.horizontalAlignment='center';
 setFont(s.getRange('B2:B'+last),13,true);s.getRange('A2:A'+last).format.horizontalAlignment='center';
 s.getRange('C2:G'+last).format.horizontalAlignment='center';s.getRange('L2:L'+last).format.horizontalAlignment='center';s.getRange('L2:L'+last).setNumberFormat('0');
 for(const c of ['O','Q','R','S'])setFont(s.getRange(c+'2:'+c+last),12,false,'#245C8A');
 for(const [label,color]of [['Oral','#DDE9F5'],['Highlight','#FFF0C2'],['Spotlight','#E9DFF5']])s.getRange('D2:D'+last).conditionalFormats.add('containsText',{text:label,format:{fill:color,font:{bold:true,color:navy}}});
 s.freezePanes.freezeRows(1);s.freezePanes.freezeColumns(2);
}

// A reading queue is a distinct output view; the four tables above own the paper records.
reading.showGridLines=false;reading.tabColor='#167D8D';setFont(reading.getRange('A1:F93'),13);
for(const [c,w]of Object.entries({A:9,B:75,C:17,D:20,E:16,F:44}))reading.getRange(c+'1:'+c+'93').format.columnWidth=w;
merged(reading,'A1:F1','VTG · MR · HD  |  읽어볼 순서',20,true,navy).format.rowHeight=39;
merged(reading,'A2:F2','2026 채택·2027 제출 포함 · 70편 · 2026-10-28 기준',13,false,muted).format.rowHeight=26;
merged(reading,'A3:F3','먼저 1–10위를 읽고, 나머지는 Q1 → Q2 → Q3 → Q4 순서로 검토합니다. Q마다 15편이며, Q 내부에는 개별 등수가 없습니다.',12,false,muted).format.rowHeight=31;
merged(reading,'A4:F4','선정 등급과 실제 발표 형식을 구분했습니다. Poster 일정만 확인했지만 상위 선정 여부가 불명확하면 등급을 ‘미확인’으로 남겼습니다.',12,false,muted).format.rowHeight=31;
const shortCategory={'Main Conference':'Main','Findings':'Findings','Workshop':'Workshop','기타 트랙':'기타 트랙','2027 제출·심사':'제출·심사','트랙 미확인':'세부 트랙 미확인','학회 미확인':'학회 미확인'};
const sections=[{key:'Top 10',title:'상위 10편 — 1위부터 10위까지',ids:order.top10,color:navy},...Object.entries(order.quartiles).map(([key,ids])=>({key,title:`${key}  |  ${order.sectionLabels[key]}`,ids,color:{Q1:'#167D8D',Q2:'#3B7197',Q3:'#65528A',Q4:'#657686'}[key]}))];
let r=6;const sectionRanges=[];
for(const section of sections){
 const start=r;merged(reading,`A${r}:F${r}`,section.title,14,true,'#FFFFFF');band(reading,`A${r}:F${r}`,section.color,33);r++;
 reading.getRange(`A${r}:F${r}`).values=[[section.key==='Top 10'?'순위':'구간','논문 전체 제목','학회·트랙','주제','선정·발표','읽어볼 이유']];
 reading.getRange(`A${r}:F${r}`).format={fill:'#E7EDF3',font:{name:font,size:12,bold:true,color:navy},rowHeight:31,horizontalAlignment:'center',verticalAlignment:'center',wrapText:true};r++;
 for(const id of section.ids){
  const p=byId.get(id),loc=locations.get(id),ref=c=>`='${loc.sheet}'!${c}${loc.row}`;
  const designation=p.grade==='미확인'?(p.presentation==='미확인'?'등급·형식 미확인':`등급 미확인\n${p.presentation}`):p.grade==='Poster'?'Poster':p.grade==='미정'?'심사 중·미정':p.grade==='해당 없음'?'사전공개':p.grade==='Oral'?p.presentation:`${p.grade}\n${p.presentation}`;
  reading.getRange(`A${r}:F${r}`).values=[[p.readingPriority,'',`${p.venue} ${p.submissionTargetYear||p.publicationYear||''}\n${shortCategory[p.category]}`,'',designation,'']];
  reading.getRange('B'+r).formulas=[[ref('B')]];reading.getRange('D'+r).formulas=[[ref('F')+(p.relation==='인접'?'&" (인접)"':'')]];
  if(section.key==='Top 10')reading.getRange('F'+r).values=[[order.topReasons[id].replace(/^\d+위 · /,'')]];else reading.getRange('F'+r).formulas=[[ref('I')]];
  const row=reading.getRange(`A${r}:F${r}`);row.format={fill:(r%2===0?'#F3F6F9':'#FFFFFF'),font:{name:font,size:13,color:ink},rowHeight:84,wrapText:true,verticalAlignment:'center'};
  reading.getRange('A'+r).format.horizontalAlignment='center';setFont(reading.getRange('A'+r),section.key==='Top 10'?15:12,true,section.color);
  setFont(reading.getRange('B'+r),13,true);setFont(reading.getRange('C'+r+':F'+r),12);
  if(['Oral','Spotlight','Highlight'].includes(p.grade))reading.getRange('E'+r).format.fill=p.grade==='Highlight'?'#FFF0C2':'#DDE9F5';
  r++;
 }
 sectionRanges.push({key:section.key,start,end:r-1});reading.getRange(`A${r}:F${r}`).format.rowHeight=12;r++;
}
reading.freezePanes.freezeRows(2);reading.freezePanes.freezeColumns(2);

guide.showGridLines=false;guide.tabColor=navy;setFont(guide.getRange('A1:G54'));guide.getRange('A1:G54').format.verticalAlignment='center';
for(const[c,w]of Object.entries({A:29,B:14,C:15,D:16,E:16,F:16,G:17}))guide.getRange(c+'1:'+c+'54').format.columnWidth=w;
merged(guide,'A1:G1','집계와 읽기 기준',20,true,navy).format.rowHeight=40;
merged(guide,'A2:G2','Main·Findings·Workshop·기타 트랙·2027 제출을 별도 집계합니다. 2026-10-28 기준.',12,false,muted).format.rowHeight=29;
guide.getRange('A4:B4').values=[['분류','논문 수']];merged(guide,'C4:G4','집계 범위',12,true,'#FFFFFF');band(guide,'A4:G4');
const cats=[['Main Conference','본회의 연구 트랙으로 확인한 채택 논문'],['Findings','본회의와 별도 출판 분류'],['Workshop','워크숍명과 채택 상태를 따로 기록'],['기타 트랙','Evaluations & Datasets 등'],['2027 제출·심사','공개적으로 제출·심사 중임을 확인한 후보'],['트랙 미확인','채택은 확인했으나 Main/다른 트랙 구분 미확인'],['학회 미확인','공개 원문은 있으나 제출·채택 학회 미확인']];
const countCat=(cat)=>'='+specs.map(s=>`COUNTIFS('${s.name}'!$M$2:$M$${s.last},"${cat}")`).join('+');
cats.forEach(([cat,note],i)=>{const row=5+i;guide.getRange('A'+row).values=[[cat]];guide.getRange('B'+row).formulas=[[countCat(cat)]];merged(guide,`C${row}:G${row}`,note);guide.getRange(`A${row}:G${row}`).format.rowHeight=34;});
guide.getRange('A12:B12').values=[['전체 논문','']];guide.getRange('B12').formulas=[['=SUM(B5:B11)']];merged(guide,'C12:G12','상세 표 기준으로 각 논문을 한 번씩 집계. 읽기 목록은 같은 논문의 추천 순서 보기.');setFont(guide.getRange('A12:G12'),12,true);guide.getRange('A12:G12').format.rowHeight=38;
merged(guide,'A14:G14','Main Conference  |  선정 등급별 집계',14,true,'#FFFFFF');band(guide,'A14:G14');
guide.getRange('A15:G15').values=[['학회','Main 합계','Oral','Spotlight','Highlight','Poster','등급 미확인']];band(guide,'A15:G15','#526777',36);
const venues=['CVPR','AAAI','ECCV','NeurIPS','ICLR','ICML','WACV','ACM MM','SIGIR'];
const main=specs[0],vRange=`'Main Conference'!$C$2:$C$${main.last}`,gRange=`'Main Conference'!$D$2:$D$${main.last}`;
venues.forEach((v,i)=>{const row=16+i;guide.getRange('A'+row).values=[[v]];guide.getRange('B'+row).formulas=[[`=COUNTIFS(${vRange},A${row})`]];for(const [col,label]of [['C','Oral'],['D','Spotlight'],['E','Highlight'],['F','Poster'],['G','미확인']])guide.getRange(col+row).formulas=[[`=COUNTIFS(${vRange},A${row},${gRange},"${label}")`]];guide.getRange(`A${row}:G${row}`).format.rowHeight=30;});
guide.getRange('A25').values=[['합계']];for(const c of ['B','C','D','E','F','G'])guide.getRange(c+'25').formulas=[[`=SUM(${c}16:${c}24)`]];guide.getRange('A25:G25').format.fill='#E7EDF3';setFont(guide.getRange('A25:G25'),12,true);guide.getRange('A25:G25').format.rowHeight=32;
merged(guide,'A27:G27','이 표는 조사 목록 중 Main 52편만 집계합니다. Oral·Spotlight·Highlight·Poster는 가장 높은 확인 등급 하나로 세어 중복을 피했습니다.',12,false,muted).format.rowHeight=38;
merged(guide,'A28:G28','Poster 일정만 확인되고 상위 선정 여부를 확정하지 못한 경우는 ‘등급 미확인’입니다. NeurIPS 7편의 세부 트랙 미확인과 E&D 1편은 Main 수에 포함하지 않습니다.',12,false,muted).format.rowHeight=43;
merged(guide,'A30:G30','추천 순서의 기준',14,true,'#FFFFFF');band(guide,'A30:G30');
const priorityNotes=[['상위 10편','1위–10위는 이 조사에서 제안하는 개별 읽기 순서. 데이터·평가의 출발점, MR·HD 핵심 방법, 새로운 과제 설정을 고르게 포함.'],['Q1 · 15편','핵심 후속 후보. 상위 10편을 읽은 뒤 일반화·데이터·벤치마크·응용 연결을 먼저 확장.'],['Q2 · 15편','직접 관련 기법 비교. 구조·학습·효율화·추론 방식의 차이를 체계적으로 검토.'],['Q3 · 15편','관심 확장. 인접 과제, 새 평가 설정, 공개된 2027 제출 중 참고할 방향을 포함.'],['Q4 · 15편','선택·추적. 응용 관심에 따라 읽거나 원문·코드·채택의 추가 공개를 기다릴 후보.'],['등급의 해석','Q1–Q4는 남은 60편을 나눈 읽기 우선순위. 저널 사분위가 아니며, 각 Q 내부는 동순위. 선정 등급은 보조 지표이고 학회 간 같은 비율·품질을 뜻하지 않음.']];
priorityNotes.forEach(([a,b],i)=>{const row=31+i;guide.getRange('A'+row).values=[[a]];merged(guide,`B${row}:G${row}`,b);guide.getRange(`A${row}:G${row}`).format.rowHeight=49;});
merged(guide,'A38:G38','조사 범위와 확인 상태',14,true,'#FFFFFF');band(guide,'A38:G38');
const notes=[
 ['포함 범위','2026 채택 논문 및 공개 근거가 있는 2027 제출·심사 후보. CVPR·AAAI·ECCV·NeurIPS 외 ICLR·ICML·WACV·ACM MM·SIGIR도 검색.'],
 ['연도 구분','학회 연도는 채택 연도, 2027 제출·심사 시트에서는 제출 대상 연도. arXiv 공개 연도를 학회 채택 연도로 간주하지 않음.'],
 ['선정과 발표','선정 등급과 발표 형식을 별도 열로 기록. CVPR의 Highlight처럼 학회 원래 명칭을 보존하며, Poster URL만으로 일반 Poster 등급을 추정하지 않음.'],
 ['선정 근거','CVPR는 개별 선정 배지와 전체 Oral 141건, ECCV는 Oral 28건·Spotlight 135건, ICML은 Oral 169건·Spotlight Poster 574건을 대조. 각 상세 표에 근거 URL 수록.'],
 ['미확인 등급','ICLR 4편은 Poster 일정과 Oral 목록을 확인했지만 Spotlight를 확정할 근거가 부족함. WACV 2편과 SIGIR 1편도 상위 선정 등급 미확인.'],
 ['Findings·Workshop','ConfDiff는 CVPR Findings. How Should Video LLMs Output Time?은 CVPR ECV Workshop. HAPACT는 NeurIPS Evaluations & Datasets. Main 집계와 분리.'],
 ['세부 트랙 미확인','NeurIPS 7편과 ACM MM SurgScope는 채택을 확인했으나 Main/다른 트랙을 확정할 근거가 부족함. 선정·발표와 별개로 분류.'],
 ['2027 제출','EviDETR·COVER는 arXiv 제출 표기. 나머지 3편은 저자 페이지의 under review 표기. 채택이나 Main 발표를 뜻하지 않음.'],
 ['공개 원문 미확인','When Agreement Lies·VERDICT·Cultural VCMR은 공개 원문 링크 미확보. 해당 설명은 제목·저자 소개 수준으로 제한.'],
 ['사전공개','CoSTL·SuperClip Pyramid는 제출 학회가 미확인. 2027 제출로 추정하지 않음.'],
 ['직접·인접 관련','주된 출력과 평가 과제로 분류. 인접은 저자가 VTG·MR·HD라는 표현을 본문에서 전혀 쓰지 않았다는 뜻이 아님.'],
 ['검토 깊이','서지·초록·공개 상태 중심의 선별. 모든 원문 정독·코드 재현은 수행하지 않음. 비공개·익명 2027 제출의 전수 목록은 아님.'],
 ['검토 기준일','2026-10-28 (Asia/Seoul). 이후 채택·트랙·선정 등급·공개 상태는 달라질 수 있음.']
];
notes.forEach(([a,b],i)=>{const row=39+i;guide.getRange('A'+row).values=[[a]];merged(guide,`B${row}:G${row}`,b);guide.getRange(`A${row}:G${row}`).format.rowHeight=59;});
guide.getRange('A4:G51').format.wrapText=true;guide.getRange('B5:B12').format.horizontalAlignment='center';guide.getRange('B5:B12').setNumberFormat('0');guide.getRange('B16:G25').format.horizontalAlignment='center';guide.getRange('B16:G25').setNumberFormat('0');
guide.freezePanes.freezeRows(2);

workbook.recalculate();
console.log((await workbook.inspect({kind:'table',range:'집계와 기준!A15:G25',include:'values,formulas',tableMaxRows:11,tableMaxCols:7,maxChars:3000})).ndjson);
console.log((await workbook.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:30}})).ndjson);
const previews=[
 ['읽기 순서','A1:F11','reading_preview.png'],['읽기 순서','A19:F24','quartile_preview.png'],
 ['집계와 기준','A14:G28','selection_preview.png'],['집계와 기준','A30:G36','method_preview.png'],
 ['Main Conference','A1:G5','papers_preview.png'],['Findings·Workshop·기타','A1:G4','tracks_preview.png'],
 ['2027 제출·심사','A1:G6','submissions_preview.png'],['트랙·학회 미확인','A1:G6','unconfirmed_preview.png']
];
for(const[name,range,file]of previews){const p=await workbook.render({sheetName:name,range,scale:1.1,format:'png'});await fs.writeFile(new URL(file,out),new Uint8Array(await p.arrayBuffer()));}
const output=await SpreadsheetFile.exportXlsx(workbook),destination=fileURLToPath(new URL('2026_VTG_MR_HD_논문목록.xlsx',out));await output.save(destination);
await fs.writeFile(new URL('./reviewed_papers.json',import.meta.url),JSON.stringify(data,null,2)+'\n');
console.log(JSON.stringify({output:destination,total:data.length,top10:order.top10,quartileCounts:Object.fromEntries(Object.entries(order.quartiles).map(([q,ids])=>[q,ids.length])),sections:sectionRanges,sheets:specs.map(s=>({name:s.name,rows:s.rows.length}))}));
