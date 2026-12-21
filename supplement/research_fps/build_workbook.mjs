import fs from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';

const read=async name=>JSON.parse(await fs.readFile(new URL(name,import.meta.url),'utf8'));
const grounding=(await read('./grounding_candidates.json')).records;
const vlm=await read('./vlm_candidates.json');
const adaptive=(await read('./adaptive_candidates.json')).papers;
const root=await read('./root_candidates.json');
const config=await read('./review_config.json'),cases=await read('./numeric_cases.json');
const old=await read('../research_2026/reviewed_papers.json');
const norm=s=>s.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]/gu,'');
const all=new Map();
const put=p=>{const k=norm(p.title);all.set(k,{...(all.get(k)||{}),...p});};
for(const g of grounding){
 const sources=g.primarySources.map(s=>s.url),src=(type)=>g.primarySources.find(s=>s.type.includes(type))?.url;
 const quant=g.quantitativeEvidence.map(q=>q.settings&&q.values?`${q.dataset} · ${q.metric}: ${q.settings.join('/')} → ${q.values.join('/')}.`:[q.dataset,q.model,q.metric,q.result||q.finding||q.note].filter(Boolean).join(' · ')).filter(Boolean).join(' ');
 const finding=g.title.startsWith('GroundVTS:')?'낮은 FPS와 과도하게 높은 FPS에서 모두 성능 저하를 관찰한다. 저자는 과밀 입력의 하락을 중복 토큰의 영향으로 해석하며 query-guided token 선택으로 보완한다.':g.finding;
 put({title:g.title,year:g.year,firstPublicYear:g.firstPublicYear,venue:g.venue,track:g.track,status:g.acceptance,task:g.tasks,method:g.samplingFocus,evidence:finding+(quant?' '+quant:''),sampling:g.samplingSetup,caveat:g.limitation,location:g.evidenceLocation,url:src('HTML')||src('paper')||sources[0],officialUrl:src('publisher')||sources[0],code:src('code')||src('project')||'',selection:g.selection,reason:g.samplingFocus,evidenceType:g.evidenceType.join(' · ')});
}
for(const v of vlm)put({...v,reason:v.method});
for(const a of adaptive)put({title:a.title,year:a.year,venue:a.venue,track:a.track,status:'공식 논문집 확인; 수치의 사용 버전은 확인 위치·해석 주의에 명시',task:a.task,method:a.method,evidence:a.verified_result,sampling:a.sampling_controls,caveat:a.limitation,location:a.evidence_location,url:a.evidence_url,officialUrl:a.official_url,code:a.code_url||a.project_url||'',selection:a.presentation,reason:a.method,evidenceType:a.evidence_type});
for(const p of root)put({...p,reason:p.method});
const papers=[...all.values()];
const find=prefix=>{const matches=papers.filter(p=>p.title.startsWith(prefix));if(matches.length!==1)throw Error('Ambiguous prefix: '+prefix+' '+matches.length);return matches[0];};
const ordered=config.sections.flatMap(s=>s.prefixes.map((prefix,i)=>{const p=find(prefix);p.group=s.key;p.priority=s.key==='Top 10'?`${i+1}위`:s.key;if(s.key==='Top 10')p.reason=config.topReasons[i];return p;}));
if(ordered.length!==46||new Set(ordered.map(p=>p.title)).size!==46||papers.length!==46)throw Error('Expected 46 unique papers');
for(const [prefix,cls,variable]of config.classification){const p=find(prefix);p.evidenceClass=cls;p.variable=variable;}
const venueShort=v=>v.startsWith('arXiv')?'arXiv':(/^(CVPR|ICCV|ECCV|WACV|ICLR|ICML|NeurIPS|AAAI|EMNLP|ACL)\b/.exec(v)?.[1]||v);
for(const p of ordered){
 p.venueDetail=p.venue;p.venue=venueShort(p.venue);
 if(p.track.startsWith('Main Conference'))p.track='Main Conference';
 if(p.track==='Datasets and Benchmarks Track')p.track='Datasets & Benchmarks';
 const previous=old.find(o=>norm(o.title)===norm(p.title));
 p.inPrevious=previous?'기존 70편에 포함':'이번 조사 추가';
 p.selectionSource=p.selectionSource||'';
 if(previous){p.selection=previous.grade;p.selectionSource=previous.selectionSource||previous.official;}
 p.selection=p.selection||'미확인';
 if(p.track==='Preprint'||p.track==='Journal')p.selection='해당 없음';
 if(p.title.startsWith('FPS-Bench:')){p.verification='공식 초록·저자 정밀값';p.code=p.projectUrl||'';}
 else if(p.title.startsWith('Real-time temporal shaping'))p.verification='저자 초록 중심';
 else if(p.title.startsWith('Summarize Before Grounding'))p.verification='초록·방법 개요';
 else p.verification='원문 방법·실험 위치 확인';
 if(!p.evidenceClass||!p.variable||!p.url)throw Error('Missing evidence fields for '+p.title);
}
const observations=[];
for(const c of cases){const p=find(c.paper);if(c.settings.length!==c.values.length)throw Error('Mismatched numeric case');for(let i=0;i<c.settings.length;i++)observations.push({paper:p.title,name:c.name,model:c.model,dataset:c.dataset,metric:c.metric,variable:c.variable,setting:c.settings[i],score:c.values[i],unit:c.unit,controls:c.controls,location:c.location,url:p.url});}

const workbook=Workbook.create(),reading=workbook.worksheets.add('읽기 순서'),numeric=workbook.worksheets.add('수치 비교');
const specs=[
 {name:'Main 연구·근거',table:'MainResearch',rows:ordered.filter(p=>p.track==='Main Conference'),color:'#243B53'},
 {name:'Findings·Workshop·기타',table:'OtherResearch',rows:ordered.filter(p=>!['Main Conference','Preprint'].includes(p.track)),color:'#65528A'},
 {name:'사전공개',table:'Preprints',rows:ordered.filter(p=>p.track==='Preprint'),color:'#245C8A'}
];
for(const s of specs)s.sheet=workbook.worksheets.add(s.name);
const guide=workbook.worksheets.add('범위·비교 기준');
const out=new URL('../outputs/initial/',import.meta.url);await fs.mkdir(out,{recursive:true});
const font='Arial',ink='#243447',navy='#243B53',muted='#526777',locations=new Map();
const setFont=(r,size=12,bold=false,color=ink)=>{r.format.font={name:font,size,bold,color};};
const band=(s,r,color=navy,h=34)=>{s.getRange(r).format={fill:color,font:{name:font,size:12,bold:true,color:'#FFFFFF'},rowHeight:h,verticalAlignment:'center',wrapText:true};};
const merge=(s,r,text,size=12,bold=false,color=ink)=>{s.mergeCells(r);s.getRange(r).values=[[text]];setFont(s.getRange(r),size,bold,color);s.getRange(r).format.wrapText=true;s.getRange(r).format.verticalAlignment='center';return s.getRange(r);};
const sourceHeaders=['읽기 우선','논문 전체 제목','연도','학회·저널','발표 분류','선정 등급','주된 근거','비교 변수','확인된 실험·관찰','방법·연구 질문','샘플링 조건','해석 주의','원문 확인 위치','실험 원문 URL','학회·공개 상태 URL','코드·프로젝트 URL','발표 상태 확인 근거','기존 목록과의 관계','세부 학회·트랙','검토 수준','선정 근거 URL','확인일'];
for(const spec of specs){
 const s=spec.sheet,last=spec.rows.length+1;spec.last=last;s.showGridLines=false;s.tabColor=spec.color;
 const rows=spec.rows.map((p,i)=>{locations.set(p.title,{sheet:spec.name,row:i+2});return [p.priority,p.title,p.year,p.venue,p.track,p.selection,p.evidenceClass,p.variable,p.evidence,p.method,p.sampling,p.caveat,p.location,p.url,p.officialUrl||p.url,p.code||'공개 링크 미확보',p.status,p.inPrevious,p.venueDetail,p.verification,p.selectionSource||'별도 선정 근거 미확인','2026-10-28'];});
 s.getRange('A1:V'+last).values=[sourceHeaders,...rows];setFont(s.getRange('A1:V'+last));s.getRange('A1:V'+last).format.verticalAlignment='center';s.getRange('A1:V'+last).format.wrapText=true;
 const widths={A:11,B:82,C:10,D:18,E:25,F:22,G:27,H:31,I:83,J:76,K:80,L:90,M:63,N:74,O:74,P:64,Q:71,R:24,S:57,T:31,U:74,V:15};for(const[c,w]of Object.entries(widths))s.getRange(c+'1:'+c+last).format.columnWidth=w;
 const table=s.tables.add('A1:V'+last,true,spec.table);table.style='TableStyleLight1';table.showFilterButton=true;band(s,'A1:V1',spec.color,43);s.getRange('A1:V1').format.horizontalAlignment='center';
 for(let i=0;i<spec.rows.length;i++){const r=i+2,p=spec.rows[i],height=Math.max(90,...[p.evidence,p.method,p.sampling,p.caveat,p.status].map(t=>Math.ceil((t||'').length/42)*15+16));s.getRange(`A${r}:V${r}`).format.rowHeight=Math.min(170,height);s.getRange(`A${r}:V${r}`).format.fill=i%2===0?'#F0F4F8':'#FFFFFF';}
 setFont(s.getRange('B2:B'+last),13,true);s.getRange('A2:H'+last).format.horizontalAlignment='center';s.getRange('B2:B'+last).format.horizontalAlignment='left';s.getRange('C2:C'+last).setNumberFormat('0');
 for(const c of ['N','O','P','U'])setFont(s.getRange(c+'2:'+c+last),12,false,'#245C8A');
 s.getRange('G2:G'+last).conditionalFormats.add('containsText',{text:'FPS 직접 비교',format:{fill:'#DDEEF0',font:{bold:true,color:'#166E7C'}}});
 s.freezePanes.freezeRows(1);s.freezePanes.freezeColumns(2);
}

reading.showGridLines=false;reading.tabColor='#167D8D';setFont(reading.getRange('A1:F90'),13);
for(const[c,w]of Object.entries({A:9,B:75,C:19,D:24,E:24,F:50}))reading.getRange(c+'1:'+c+'90').format.columnWidth=w;
merge(reading,'A1:F1','프레임 샘플링 · FPS 연구  |  읽어볼 순서',20,true,navy).format.rowHeight=40;
merge(reading,'A2:F2','2010–2026 공개 문헌 46편 · 2026-10-28 기준 · Top 10 + Q1–Q4 각 9편',13,false,muted).format.rowHeight=29;
merge(reading,'A3:F3','입력 FPS, 후보 FPS, 최종 프레임 수, feature stride, token budget을 구분해 읽습니다. 실제 수치는 ‘수치 비교’, 조건과 원문은 뒤의 근거 표에 있습니다.',12,false,muted).format.rowHeight=34;
merge(reading,'A4:F4','추천 순서는 FPS 연구 질문에 대한 직접성과 실험 통제의 유용성 기준입니다. Q 안은 동순위이며 저널 사분위가 아닙니다. 사전공개·Workshop·Findings 등은 별도로 분류했습니다.',12,false,muted).format.rowHeight=36;
let r=6;const sectionRanges=[];
for(const section of config.sections){
 const start=r,color={"Top 10":navy,Q1:'#167D8D',Q2:'#3B7197',Q3:'#65528A',Q4:'#657686'}[section.key];
 merge(reading,`A${r}:F${r}`,(section.key==='Top 10'?'':section.key+'  |  ')+section.label,14,true,'#FFFFFF');band(reading,`A${r}:F${r}`,color,34);r++;
 reading.getRange(`A${r}:F${r}`).values=[[section.key==='Top 10'?'순위':'구간','논문 전체 제목','학회·분류','바꾼 변수','주된 근거','읽어볼 이유']];reading.getRange(`A${r}:F${r}`).format={fill:'#E7EDF3',font:{name:font,size:12,bold:true,color:navy},horizontalAlignment:'center',verticalAlignment:'center',wrapText:true,rowHeight:33};r++;
 for(const prefix of section.prefixes){const p=find(prefix),loc=locations.get(p.title),ref=c=>`='${loc.sheet}'!${c}${loc.row}`;
  const track={"Main Conference":"Main",Preprint:'사전공개',Workshop:'Workshop',Findings:'Findings','Datasets & Benchmarks':'Datasets & Benchmarks',Journal:'Journal'}[p.track]||p.track;
  reading.getRange(`A${r}:F${r}`).values=[[p.priority,'',`${p.venue} ${p.year}\n${track}`,'','',p.reason]];reading.getRange('B'+r).formulas=[[ref('B')]];reading.getRange('D'+r).formulas=[[ref('H')]];reading.getRange('E'+r).formulas=[[ref('G')]];
  reading.getRange(`A${r}:F${r}`).format={fill:r%2===0?'#F3F6F9':'#FFFFFF',font:{name:font,size:12,color:ink},wrapText:true,verticalAlignment:'center',rowHeight:section.key==='Top 10'?102:95};setFont(reading.getRange('B'+r),13,true);setFont(reading.getRange('A'+r),section.key==='Top 10'?15:13,true,color);reading.getRange('A'+r).format.horizontalAlignment='center';
  if(p.evidenceClass==='FPS 직접 비교')reading.getRange('E'+r).format.fill='#DDEEF0';r++;
 }
 sectionRanges.push({key:section.key,start,end:r-1});reading.getRange(`A${r}:F${r}`).format.rowHeight=13;r++;
}
reading.freezePanes.freezeRows(2);reading.freezePanes.freezeColumns(2);

numeric.showGridLines=false;numeric.tabColor='#167D8D';setFont(numeric.getRange('A1:L'+(observations.length+5)));
for(const[c,w]of Object.entries({A:23,B:34,C:38,D:23,E:26,F:23,G:14,H:12,I:91,J:50,K:78,L:82}))numeric.getRange(c+'1:'+c+(observations.length+5)).format.columnWidth=w;
merge(numeric,'A1:H1','수치 비교  |  원문 실험값과 통제 조건',20,true,navy).format.rowHeight=41;
merge(numeric,'A2:H2','직접 재실험한 결과가 아닙니다. 같은 연구·모델·평가셋 안에서 비교하세요. FPS와 N, 정확도와 mIoU를 섞어 순위를 만들지 않습니다.',12,false,muted).format.rowHeight=40;
const numHead=['연구','모델·방법','평가셋','지표','바꾼 변수','설정값','성능 값','성능 단위','고정·연동 조건','원문 표·그림','실험 원문 URL','논문 전체 제목'];
const numRows=observations.map(o=>[o.name,o.model,o.dataset,o.metric,o.variable,o.setting,o.score,o.unit,o.controls,o.location,o.url,o.paper]);
const nl=observations.length+4;numeric.getRange('A4:L'+nl).values=[numHead,...numRows];const nt=numeric.tables.add('A4:L'+nl,true,'ReportedExperiments');nt.style='TableStyleLight1';nt.showFilterButton=true;band(numeric,'A4:L4','#167D8D',42);numeric.getRange('A4:L'+nl).format.wrapText=true;numeric.getRange('A4:L'+nl).format.verticalAlignment='center';
for(let i=5;i<=nl;i++){numeric.getRange(`A${i}:L${i}`).format.rowHeight=86;numeric.getRange(`A${i}:L${i}`).format.fill=i%2===0?'#F0F4F8':'#FFFFFF';}
numeric.getRange('G5:G'+nl).setNumberFormat('0.0#');numeric.getRange('G5:G'+nl).format.horizontalAlignment='right';numeric.getRange('F5:F'+nl).format.horizontalAlignment='center';setFont(numeric.getRange('K5:K'+nl),12,false,'#245C8A');numeric.freezePanes.freezeRows(4);numeric.freezePanes.freezeColumns(1);

guide.showGridLines=false;guide.tabColor=navy;setFont(guide.getRange('A1:G50'));guide.getRange('A1:G50').format.verticalAlignment='center';for(const[c,w]of Object.entries({A:34,B:14,C:16,D:17,E:17,F:17,G:18}))guide.getRange(c+'1:'+c+'50').format.columnWidth=w;
merge(guide,'A1:G1','범위·비교 기준',20,true,navy).format.rowHeight=42;
merge(guide,'A2:G2','VTG·MR·HD에서 출발해 long-video QA, 고속 사건, action recognition, 시간 aliasing 기초까지 확장했습니다.',12,false,muted).format.rowHeight=35;
guide.getRange('A4:B4').values=[['발표 분류','편수']];merge(guide,'C4:G4','분리 원칙',12,true,'#FFFFFF');band(guide,'A4:G4');
const count=(col,value)=>'='+specs.map(s=>`COUNTIFS('${s.name}'!$${col}$2:$${col}$${s.last},"${value}")`).join('+');
const tracks=[['Main Conference','본회의 연구 논문'],['Findings','본회의 Main과 별개'],['Workshop','워크숍명은 원문·세부 트랙 열에서 확인'],['Datasets & Benchmarks','NeurIPS Datasets & Benchmarks'],['Journal','기초 인접 저널 문헌'],['Preprint','학회 제출·채택을 추정하지 않음']];
tracks.forEach(([t,note],i)=>{let rr=5+i;guide.getRange('A'+rr).values=[[t]];guide.getRange('B'+rr).formulas=[[count('E',t)]];merge(guide,`C${rr}:G${rr}`,note);guide.getRange(`A${rr}:G${rr}`).format.rowHeight=34;});
guide.getRange('A11').values=[['전체 논문']];guide.getRange('B11').formulas=[['=SUM(B5:B10)']];merge(guide,'C11:G11','각 논문은 근거 표에서 한 번만 집계하며, 읽기 목록은 추천 순서 보기입니다.');guide.getRange('A11:G11').format.rowHeight=38;setFont(guide.getRange('A11:G11'),12,true);
guide.getRange('A13:B13').values=[['주된 근거 유형','편수']];merge(guide,'C13:G13','유형의 의미',12,true,'#FFFFFF');band(guide,'A13:G13');
const classes=[['FPS 직접 비교','실제 입력 FPS 또는 selector 후보 FPS를 바꾼 실험. 어떤 FPS인지 반드시 구분.'],['프레임 수·간격 비교','총 N·출력 K·후보 M·stride를 바꾼 실험. FPS와 동일하지 않음.'],['선택 정책·가변 예산','query-aware sampling, coarse-to-fine, tree/caption 예산, 조기 종료 등. 모든 논문이 FPS sweep을 한 것은 아님.'],['시간 해상도·표현 방법','계층 표현·encoder·시간 좌표·공간 token 압축·multi-rate 경로 등.'],['문제 진단·평가 설계','근거 누락, 길이에 따른 유효 밀도, 고정 FPS의 미검증 한계 등.']];
classes.forEach(([c,note],i)=>{let rr=14+i;guide.getRange('A'+rr).values=[[c]];guide.getRange('B'+rr).formulas=[[count('G',c)]];merge(guide,`C${rr}:G${rr}`,note);guide.getRange(`A${rr}:G${rr}`).format.rowHeight=50;});
merge(guide,'A20:G20','비교할 때 따로 기록할 값',14,true,'#FFFFFF');band(guide,'A20:G20');
const terms=[
 ['원본 FPS / 입력 FPS','촬영·원본 재생률과 실제로 decode해 모델에 전달한 시간 밀도는 다릅니다. 원본30FPS라고 모델이30FPS를 본 것은 아닙니다.'],
 ['후보 FPS / 최종 K','selector가 보는 후보 밀도와 downstream 모델에 들어가는 최종 장수는 구분합니다. AKS·Frame-Voyager·VideoITG가 이 구분에 유용합니다.'],
 ['고정 N / 유효 FPS','고정 N을 길이 T 전체에 뿌리면 유효 FPS는 대략N/T. 10분 영상32장은 평균18.75초당1장입니다(설명용 산술 예시; 원문 측정값 아님).'],
 ['frame / token / 해상도','동일 프레임 수라도 pixels·vision tokens·patch merge 비율이 다를 수 있습니다. Q-Frame·UniTime·MotionBench의 통제 조건을 함께 확인합니다.'],
 ['이력 길이 / context budget','고정 메모리에서 FPS를 높이면 과거 관측 범위가 짧아질 수 있습니다. FastBench의30FPS 하락은 이런 trade-off 안에서 읽습니다.'],
 ['feature stride / timestamp','frame 추출 FPS와 encoder의 clip 길이·stride·pooling 뒤 feature 간격은 다릅니다. sparse frame index를 실제 초 단위 시간으로 해석하지 않습니다.'],
 ['end-to-end 비용','후보 decoding·feature 추출·selector·captioner·downstream inference 비용을 합칩니다. 최종8장만 쓴다고 전체 시스템이8장만 처리한 것은 아닙니다.'],
 ['정답 근거·진단 slice','짧은 moment, 빠른 동작, 긴 영상, 복수 이벤트, 경계 정밀도와 retrieval coverage를 분리해 결과를 읽습니다. 평균 정확도 하나만으로 FPS를 정하지 않습니다.']
];terms.forEach(([a,b],i)=>{const rr=21+i;guide.getRange('A'+rr).values=[[a]];merge(guide,`B${rr}:G${rr}`,b);guide.getRange(`A${rr}:G${rr}`).format.rowHeight=68;});
merge(guide,'A30:G30','자료와 추천 순서의 한계',14,true,'#FFFFFF');band(guide,'A30:G30');
const notes=[
 ['범위·기준일','2010–2026 공개 연구를2026-10-28 기준으로 선별. 관련 고전·Findings·Workshop·D&B·저널·사전공개를 포함. 전수 목록을 보장하지 않음.'],
 ['Top 10 / Q1–Q4','직접성, 통제 실험의 유용성, 방법의 다양성을 중심으로 추천. Top10은 개별 등수, 나머지36편은Q마다9편·Q내동순위. 성능 순위와 저널 사분위 등급이 아님.'],
 ['선정 등급','확인한 Oral·Highlight 등만 보존. 많은 논문의 선정 등급은 미확인. 선정과 FPS 근거의 강도는 다른 값이며, 서지로 선정 등급을 추정하지 않음.'],
 ['버전 구분','수치는 원문 확인 위치에 적힌 최종본 또는 arXiv 버전 기준. LSDBench·APVR·LongVU 등 최종본과 재대조하지 못한 수치는 해석 주의에 명시.'],
 ['FPS-Bench','공식 CVF Main·초록 확인. 정밀한31.8/72.2는 저자 프로젝트·학위논문 근거이며 최종 학회 PDF 표를 재대조하지 못함. 프로젝트의 평균 minFPS 표기 차이는 수치표에서 제외.'],
 ['보조 관련 연구','TimeLens·MomentMix·NumPro·encoder study는 시간 좌표·짧은 이벤트·비교 설계에 유용하지만 직접 FPS sweep의 증거로 인용하지 않음.'],
 ['배제한 용어 혼동','SnAG의 video-centric sampling은 학습 batching 방식이며 frame FPS sampling과 다릅니다. 공간 토큰 압축만 하는 논문도 실제 프레임 추출 FPS 개선으로 분류하지 않았습니다.'],
 ['사전공개 상태','학회가 명시되지 않은 arXiv를 임의로2027제출 또는 Main채택으로 분류하지 않음. 프리프린트는 최신 공개 후보로 별도 수록.'],
 ['검토 깊이','서지·본문의 관련 부분·표·그림·저자 공개 자료 중심. 모든 원문 전체 정독·코드 재현을 수행하지 않음. 수치 비교는 문헌 재전사이며 신규 실험이 아님.']
];notes.forEach(([a,b],i)=>{const rr=31+i;guide.getRange('A'+rr).values=[[a]];merge(guide,`B${rr}:G${rr}`,b);guide.getRange(`A${rr}:G${rr}`).format.rowHeight=68;});
guide.getRange('A4:G39').format.wrapText=true;guide.getRange('B5:B18').format.horizontalAlignment='center';guide.getRange('B5:B18').setNumberFormat('0');guide.freezePanes.freezeRows(2);

workbook.recalculate();
console.log((await workbook.inspect({kind:'table',range:'범위·비교 기준!A4:B18',include:'values,formulas',tableMaxRows:15,tableMaxCols:2,maxChars:2500})).ndjson);
console.log((await workbook.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:30}})).ndjson);
const previews=[['읽기 순서','A1:F10','fps_reading_preview.png'],['읽기 순서','A19:F23','fps_q1_preview.png'],['수치 비교','A1:H9','fps_numeric_preview.png'],['Main 연구·근거','A1:H5','fps_main_preview.png'],['Findings·Workshop·기타','A1:H5','fps_other_preview.png'],['사전공개','A1:H5','fps_preprint_preview.png'],['범위·비교 기준','A4:G18','fps_scope_preview.png']];
for(const[name,range,file]of previews){const b=await workbook.render({sheetName:name,range,scale:1.1,format:'png'});await fs.writeFile(new URL(file,out),new Uint8Array(await b.arrayBuffer()));}
const output=await SpreadsheetFile.exportXlsx(workbook),destination=fileURLToPath(new URL('Frame_Sampling_FPS_Review.xlsx',out));await output.save(destination);
await fs.writeFile(new URL('./papers.json',import.meta.url),JSON.stringify(ordered,null,2)+'\n');await fs.writeFile(new URL('./numeric_observations.json',import.meta.url),JSON.stringify(observations,null,2)+'\n');
console.log(JSON.stringify({output:destination,total:ordered.length,experiments:observations.length,groups:sectionRanges,sheets:specs.map(s=>({name:s.name,rows:s.rows.length})),evidenceCounts:ordered.reduce((a,p)=>(a[p.evidenceClass]=(a[p.evidenceClass]||0)+1,a),{}),previous:ordered.filter(p=>p.inPrevious.startsWith('기존')).length}));
