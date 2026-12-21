import json,re
from pathlib import Path
from bs4 import BeautifulSoup
ROOT=Path('research_2026_update'); SRC=ROOT/'other_sources'
out=[]
def norm(s):return re.sub(r'\s+',' ',s).strip()
def rec(title,venue,rel,task,summary,why,url,**kw):
 r=dict(title=title,venue=venue,year=2026,status='공식 논문집 확인',relation=rel,task=task,summary_ko=summary,why_ko=why,official_url=url,paper_url=url,code_url='',verification='2026-10-29 공식 출처 확인',source_urls=[url],authors=[],doi='',datasets='',track='Main Conference');r.update(kw);out.append(r);return r
# Anthology full-volume titles and abstracts. Individual URL is authoritative record.
notes={
'2026.acl-long.1644':('direct','VTG·다중 구간·RL','시각적 timestamp를 고려한 다중 구간 grounding과 단계적 보상 학습.','단일 정답 구간 가정을 확장하는 RL 설계.',''),
'2026.acl-long.2003':('direct','MR·temporal localization·embedding','생성·대조학습을 결합해 Video-LLM이 검색용 embedding을 출력.','텍스트 생성과 embedding 검색의 공동 학습을 비교.',''),
'2026.findings-acl.70':('direct','VTG·HD·dense captioning','겹치는 시간 창과 timestamp를 결합하고 BiLSTM으로 전체 문맥을 통합.','VTG와 HD를 함께 평가하는 장기 시간 표현.','IndustryASM'),
'2026.findings-acl.1730':('direct','VTG·시간 방향·RL','순방향·역방향 영상의 의미 변화 여부에 따라 다른 grounding 보상을 적용.','정적 외형에 의존하는 시간 이해의 편향을 줄이는 학습.',''),
'2026.findings-eacl.87':('direct','MR·프레임 압축','SMORE: 질의 기반 캡션과 중요도 조절, 적응적 프레임 압축.','메모리 예산 아래에서 높은 시간 해상도를 유지.','QVHighlights; Charades-STA; ActivityNet-Captions'),
'2026.emnlp-main.2112':('direct','VTG·hour-long benchmark','ExtremeWhenBench로 긴 영상의 검색 실패와 경계 예측 실패를 분해.','한 시간 이상 영상에서 retrieve-then-ground 구조를 검토.','ExtremeWhenBench'),
'2026.emnlp-main.2144':('direct','VTG·task-oriented localization','EviScan: 구간별 근거 학습과 DualKV·점진적 localization으로 긴 영상을 정밀 탐색.','유사한 장면과 실제 답변 근거를 구별하는 task-oriented MR.','ToMo-Pile; ToMo-Bench'),
'2026.findings-emnlp.581':('direct','VTG·audio-visual·dense captioning','SynAV: 계층적 모달 정렬과 timestamp가 있는 교차 배치로 grounding·captioning을 공동 학습.','오디오와 영상의 초기 상호작용을 활용하는 시간 정렬.',''),
'2026.emnlp-main.1913':('direct','문화 맥락·VTG benchmark','문화 개념의 명명·영상 인식·시작과 끝 localization을 단계별 평가.','제목에 VTG/MR/HD가 없어도 실제 시간 구간 검색을 평가.','Cultural Moment Benchmark'),
'2026.acl-long.56':('adjacent','이상 이벤트 구간 benchmark','이상 이벤트를 다섯 의미 수준으로 나누고 시간 경계·설명을 주석.','같은 이벤트의 핵심 순간과 후속 결과를 어디까지 정답으로 볼지 검토.','VALU'),
'2026.acl-long.1876':('adjacent','grounded VideoQA·agent','grounding agent가 질문 관련 구간을 찾고 vision agent가 세부 관찰을 제공.','긴 영상 MR을 QA 도구로 연결하는 효율적 탐색.','LongTVQA; LongTVQA+'),
'2026.findings-acl.8':('adjacent','질의 기반 영상 압축','EMCompress: 답변에 필요한 정보를 보존하는 영상·질의 압축 과제와 baseline.','프레임을 줄이면서 검색 질의의 의미를 보존하는 전처리.','EMC benchmark'),
'2026.findings-acl.1001':('adjacent','keyframe grounding·의료','심장 주기의 모호성을 고려한 keyframe grounding과 보고서 생성 학습.','반복 동작에서 한 프레임 정답과 여러 동등 정답을 구별하는 평가.','EchoMM-120k'),
'2026.emnlp-main.125':('adjacent','평가·프레임 선택','TempCore: 가장 관련된 프레임과 무관한 프레임을 바꿔 QA의 시간 민감도를 측정.','프레임 선택과 시간 grounding 연구의 shortcut을 점검.','TempCore'),
'2026.emnlp-main.253':('adjacent','grounded VideoQA·RL','LOVER: 긴 근거부터 짧은 근거로 학습하고 IoP 기반 보상과 timestamp 렌더링을 사용.','근거 spotting의 보상이 엄격한 구간 IoU와 달라야 하는지 비교.','NExT-GQA; ReXTime'),
'2026.emnlp-main.1511':('adjacent','PRVR·약지도','ITA: CLIP 내부 시간 어댑터와 affinity 기반 gradient 전파로 관련 프레임을 학습.','영상 전체 검색에서 약한 구간 근거를 학습하는 방법.',''),
'2026.emnlp-main.2626':('adjacent','시간 근거 검색·평가','TRACE: 답변에 필요한 모든 이벤트가 실제 디코딩 프레임에 포함됐는지 평가.','다중 구간 MR의 evidence coverage와 stopping 기준.','VES-Bench'),
'2026.findings-emnlp.18':('adjacent','STVG·구성적 질의','CompSTVG: 속성·관계·시간 난이도를 제어한 benchmark와 curriculum RL.','여러 조건을 동시에 만족하는 질의의 모호성 분석.','STVG-CompBench'),
'2026.findings-emnlp.938':('adjacent','상태 조건·RVOS','PSG: 객체 정체성 대신 시간별 ACTIVE/VACANT predicate 상태를 예측한 뒤 mask 출력.','빈 구간과 대상 전환을 다루는 MR·HD의 거절 평가에 참고.','PS-Bench'),
'2026.findings-emnlp.2423':('adjacent','STVG·negative-aware evaluation','무관한 질의나 텍스트 없이도 그럴듯한 구간을 출력하는 STVG의 편향을 분석.','정답이 없는 질의와 query-insensitive 실패를 평가.','HCSTVG-v2; VidSTG'),
'2026.findings-emnlp.1650':('adjacent','수술 grounded VideoQA','수술 영상의 답변·구조화 추론·시간 근거를 함께 평가.','언어적으로 올바른 설명과 실제 영상 근거의 불일치를 분석.','UniSurgBench'),
'2026.findings-emnlp.1973':('adjacent','이상 이벤트 grounding·benchmark','비디오 이상 이벤트의 위치와 의미를 함께 평가하는 benchmark.','이상 장면의 시간 구간 검색과 설명의 공동 평가.','Anom3W'),
'2026.findings-emnlp.1893':('adjacent','프레임 선택·긴 영상','MLLM attention 기반 selector로 추론 시 필요한 프레임을 선택.','제한된 프레임 예산 아래 MR의 관찰 누락을 줄이는 전처리.',''),
}
volcounts={}
for p in SRC.glob('*.html'):
 if not p.stem.startswith(('acl_','emnlp_','eacl_')):continue
 s=BeautifulSoup(p.read_text(),'html.parser');volcounts[p.stem]=len(s.select('strong a.align-middle'))-1
 for a in s.select('strong a.align-middle'):
  key=a.get('href','').strip('/')
  if key not in notes:continue
  rel,task,summary,why,datasets=notes[key]; title=norm(a.get_text()); row=a.parent.parent.parent;ab=row.find_next_sibling('div',class_='abstract-collapse');abstract=norm(ab.get_text(' ',strip=True)) if ab else ''
  authors=[norm(x.get_text()) for x in a.parent.parent.select('a[href^="/people/"]')]
  venue='ACL' if '.acl-' in key else 'EACL' if '.eacl-' in key else 'EMNLP'
  if 'findings-' in key:venue={'acl':'ACL','eacl':'EACL','emnlp':'EMNLP'}[key.split('findings-')[1].split('.')[0]]+' Findings'
  r=rec(title,venue,rel,task,summary,why,'https://aclanthology.org/'+key+'/',authors=authors,paper_url='https://aclanthology.org/'+key+'.pdf',datasets=datasets,track='Findings' if 'findings-' in key else 'Main / Long Papers',abstract_en=abstract,verification='공식 2026 Anthology volume 전체 제목·초록에서 확인; 개별 논문 식별자 '+key)
  for u in re.findall(r'https?://[^\s<>]+',abstract):
   if 'github.com' in u:r['code_url']=u.rstrip('.。');break
# Existing candidates reverified by official journal/proceedings entries.
old=json.load(open('research_2026/papers.json'))
for x in old:
 if x['id'] in [11,12,13,14,49,50]:
  r=rec(x['title'],'AAAI','direct' if x['relation']=='직접' else 'adjacent',x['task'],x['summary'],x['why'],x['official'],code_url=x.get('code',''),verification='AAAI 공식 Vol.40 (2026) 논문별 제목·초록·발행일 2026-03-14 확인')
# New AAAI adjacent selections.
aaai=[
(37551,'TubeRMC: Tube-conditioned Reconstruction with Mutual Constraints for Weakly-supervised Spatio-Temporal Video Grounding','STVG·약지도','질의 조건 tube를 생성한 뒤 시간·공간 reconstruction과 상호 제약으로 정련.','시간 경계와 객체 추적의 상호 제약을 약지도 MR에 이전.','VidSTG; HCSTVG'),
(38209,'CueBench: Advancing Unified Understanding of Context-Aware Video Anomalies in Real-World','이상 이벤트·문맥','조건부·절대 이상 유형을 나누고 인식·시간 grounding·예측을 통합 평가.','주변 문맥이 사건 중요도와 구간 정답을 바꾸는 문제.','CueBench'),
(37450,'Explicit Temporal-Semantic Modeling for Dense Video Captioning via Context-Aware Cross-Modal Interaction','dense captioning','CACMI: cross-modal frame aggregation과 문맥 기반 feature enhancement.','의미 있는 이벤트 단위 표현과 경계 일관성을 학습.','ActivityNet Captions; YouCook2'),
(37251,'EAGLE: Episodic Appearance- and Geometry-aware Memory for Unified 2D-3D Visual Query Localization in Egocentric Vision','visual query localization','외형·기하 memory bank를 결합해 과거 객체 출현을 검색·추적.','언어 질의에서 이미지 질의 기반 시간 검색으로 확장.','Ego4D-VQ'),
(37305,'StreamKV: Streaming Video Question-Answering with Segment-based KV Cache Retrieval and Compression','streaming·segment retrieval','영상 구간 단위 KV cache 검색·압축으로 긴 스트림의 질문 답변을 지원.','긴 영상의 근거 구간 선택과 메모리 관리에 참고.',''),
]
for num,title,task,su,why,ds in aaai:rec(title,'AAAI','adjacent',task,su,why,f'https://ojs.aaai.org/index.php/AAAI/article/view/{num}',datasets=ds)
# WACV title/bib metadata from complete official list.
wacvnotes={
'TimeRefine':('direct','VTG·경계 정련','시간 오차를 학습 신호로 이용해 예측 경계를 단계적으로 정련.','초기 coarse localization 이후 세밀한 경계 수정.',''),
'MomentMix':('direct','MR·짧은 구간','짧은 moment 증강과 길이별 DETR matching·decoder.','짧은 정답 구간의 특징 다양성과 위치 편향.','QVHighlights; Charades-STA; TACoS'),
'Saliency-Guided DETR':('direct','MR·HD','foundation feature 정렬과 saliency 기반 cross attention, hybrid DETR.','MR과 HD의 공동 baseline 비교.','QVHighlights; Charades-STA; TVSum'),
'Test-Time Adaptation for Video Highlight':('direct','HD·test-time adaptation','Highlight-TTA: 영상별 적응을 위한 meta-auxiliary 학습과 cross-modal hallucination.','개별 테스트 영상의 스타일·오디오 차이에 대응.',''),
'Harnessing Object Grounding':('adjacent','시간 이해·grounded objects','GO-Tokenizer로 detector의 객체·위치·시각 정보를 간결하게 인코딩.','질의가 세밀한 객체 상태를 요구할 때 시간 검색을 보강.','ActivityNet-RTL; YouCook2'),
'Beyond the Highlights':('adjacent','영상 검색·주변 문맥','salient/주변 장면 캡션과 scene transition 기반 SS Datasets.','중요 장면 외 배경·주변 맥락을 요구하는 실제 검색 질의.','SS Datasets'),
'MaxInfo:':('adjacent','keyframe selection','최대 volume 기준으로 정보가 다양한 keyframe을 학습 없이 선택.','균일 sampling이 놓치는 의미·시간 단서를 적은 프레임에 보존.',''),
'TA-Prompting:':('adjacent','dense captioning·temporal anchors','시간 anchor로 Video-LLM의 이벤트 구간과 caption 생성을 유도.','시간 경계를 프롬프트와 연결하는 방법.',''),
}
s=BeautifulSoup((SRC/'wacv.html').read_text(),'html.parser')
for dt in s.select('dt.ptitle'):
 a=dt.find('a');title=norm(a.get_text());key=next((k for k in wacvnotes if k in title),None)
 if not key:continue
 rel,task,su,why,ds=wacvnotes[key];dd=dt.find_next_sibling('dd');authors=[norm(x.get_text()) for x in dd.select('form a')];r=rec(title,'WACV',rel,task,su,why,'https://openaccess.thecvf.com'+a['href'],authors=authors,datasets=ds,verification='공식 WACV2026 전체 1,126편 제목 목록 및 논문별 BibTeX 확인')
 nxt=dd.find_next_sibling('dd');pdf=nxt.find('a',href=re.compile(r'_paper\.pdf')) if nxt else None
 if pdf:r['paper_url']='https://openaccess.thecvf.com'+pdf['href']
# ACM MM public programme JSON includes exact per-paper track.
d=json.load(open(SRC/'acmmm_program.json')); mm={}
def walk(x):
 if isinstance(x,dict):
  if x.get('paper_id'):mm[x['paper_id']]=x
  for y in x.values():walk(y)
 elif isinstance(x,list):
  for y in x:walk(y)
walk(d)
mmnotes={
'mfp2187':('direct','VTG·alignment','MLLM이 만든 event·clip 텍스트 prior로 학습 때 의미·관계 정렬.','추론 시 MLLM 비용 없이 semantic prior를 주입.'),
'mfp3477':('direct','MR·다중/빈 정답','Soccer-GMR: 여러 구간 또는 빈 집합을 반환하는 generalized MR.','거절·다중 구간 recall·전체 성능을 공동 평가.'),
'mfp7500':('direct','VTG·긴 영상','ELASTIC-V: saliency 압축과 실제 시간을 보존하는 elastic positional encoding.','압축 과정이 시간 경계·물리적 간격을 왜곡하는 문제.'),
'mds257':('direct','MR·긴 수술 영상','SurgScope: 전문가 구간·사전지식과 redundancy 기반 동적 sampling.','수술 단계·기구 localization에서 도메인 지식의 효과.'),
'mfp2525':('direct','VCMR·자동 데이터','ACE: 자동 VCMR 데이터 구축과 검색·localization 통합 모델.','대규모 corpus annotation 비용과 검색 효율.'),
'mfp9211':('direct','VTG·추론·hallucination','Subspace Entropic Contrastive Decoding으로 timestamp 생성의 근거성을 보강.','학습 없이 언어 prior에 끌리는 구간 예측을 교정.'),
'mfp9221':('direct','VTG·이미지+텍스트 질의','ID-VTG: 참조 이미지가 비슷한 객체·이벤트를 구별하도록 조건화.','문장만으로 구분하기 어려운 외형 속성을 포함하는 검색.'),
'mfp7021':('direct','VTG·MoE·RL','DSMoE: 동적 masked expert와 sparse-constrained RL로 temporal grounding.','질의·문맥별 전문가 분배와 안정적인 masking.'),
'mfp5083':('direct','MR·temporal coordinate','LTCP: event 의미로 proposal map을 초기화하고 축별 경계 관계를 모델링.','동일 시작/끝 경계를 공유하는 proposal의 시간 구조.'),
'mfp4522':('direct','MR·composed query','STREAM: 참조 이미지와 수정 문장으로 목표 구간을 찾는 C-VMR.','정적인 캡션형 질의를 실제 구성적 검색으로 확장.'),
'mfp4546':('direct','VTG·egocentric NLQ','HuRe-NLQ: 사람 중심의 손·신체 관련 표현으로 1인칭 구간 검색.','일상 활동의 행위 주체·상호작용 표현을 비교.'),
'mde09':('direct','online MR·Mamba','QHCM-Mamba: query-conditioned causal memory로 streaming 구간 검색.','미래 프레임이 없는 온라인 설정의 검색. Demo 트랙.'),
'MMSports-9':('direct','HD·스포츠·오디오','오디오 단독·영상·융합 baseline과 분리된 음원별 기여 비교.','스포츠 highlight에서 해설·관중 소리의 역할. Workshop.'),
'mfp0707':('adjacent','STVG','Bridge-STG: 시간 MLLM과 공간 decoder의 정렬을 분리하고 semantic bridge로 연결.','시간 검색과 공간 grounding을 결합할 때 중복 연산을 감소.'),
'mfp1869':('adjacent','STVG·효율','DEViL: MLLM의 참조 의미를 detector에 전달해 공간 위치를 병렬 계산.','시간 구간 예측과 dense spatial grounding의 비용을 분리.'),
'mfp2022':('adjacent','긴 영상·temporal zoom','ZoomV: 질의에 따라 전역 탐색 후 필요한 시간 구간을 확대 관찰.','제한된 입력 예산의 coarse-to-fine MR 시스템.'),
'mfp6212':('adjacent','이상 이벤트·게임','게임 glitch를 설명하고 발생 시간 구간을 찾는 agentic framework.','정상 동작과 실제 이상을 구별하는 semantic localization.'),
'mfp5987':('adjacent','1인칭·객체 시간 memory','R4DSG: 객체 정체성과 시간별 상태·공간 관계를 scene graph memory에 기록.','물체의 이동·마지막 상태 변화 시점을 검색.'),
}
for key,(rel,task,su,why) in mmnotes.items():
 x=mm.get(key)
 if not x:continue
 tr=x.get('track','');status='공식 프로그램 채택 확인'; venue='ACM MM' if tr in ['Main Track','Datasets'] else 'ACM MM MMSports Workshop' if tr=='MMSports' else 'ACM MM Demo'
 r=rec(x['title'],venue,rel,task,su,why,'https://2026.acmmm.org/site/technical-programme.html',authors=x.get('authors',[]),track=tr,status=status,verification=f"공식 program-data.json paper_id {key}, track={tr}; 2026-11-10~14 예정 프로그램에 수록",abstract_en=x.get('abstract',''),source_urls=['https://2026.acmmm.org/site/technical-programme.html','https://2026.acmmm.org/site/program-data.json'])
 for u in re.findall(r'https?://[^\s<>}]+',x.get('abstract','')):
  if 'github.com' in u:r['code_url']=u.rstrip('.');break
 if key=='MMSports-9':r['paper_url']='https://arxiv.org/abs/2609.17923';r['source_urls'].append(r['paper_url'])
 if key=='mfp2187':r['paper_url']='https://arxiv.org/abs/2605.03398'
 if key=='mfp3477':r['paper_url']='https://arxiv.org/abs/2605.02623'
 if key=='mds257':r['datasets']='SurgScope'
 if key=='mfp3477':r['datasets']='Soccer-GMR'
 if key=='mfp7500':r['datasets']='CE-Bench'
 if key=='mfp4522':r['datasets']='C-ActivityNet; Charades-C-VMR'
# SIGIR current full schedule distinguishes Full / Short / TOIS.
s=BeautifulSoup((SRC/'sigir.html').read_text(),'html.parser')
signotes={
'From Interference to Stability':('direct','MR·거절','ARROW: semantic adversary와 reliability predictor로 무관한 질의를 거절.','positive-only MR을 실제 검색의 빈 정답으로 확장.'),
'Generation-Augmented Video Corpus':('direct','VCMR','Video-GAR: Bi-Mamba와 학습 전용 질의 생성, boundary-aware localization.','많은 영상에서 관련 구간을 찾는 효율적 corpus 검색.'),
'Think with Grounding':('adjacent','grounded VideoQA·RL','Video-TwG: 필요할 때 시간 구간을 확대 관찰하도록 curriculum RL.','MR을 추론 과정의 도구로 학습하는 reward 설계.'),
'Agentic Spatio-Temporal':('adjacent','STVG·agent','ASTG: 공간·시간 에이전트가 tube 제안과 검증·경계 예측을 분담.','훈련 없이 시간 검색과 객체 localization을 결합.'),
'A Multi-Granularity Game-Theoretic':('direct','temporal article grounding·약지도','HCN: 문서의 단어·문장·문단과 영상 구간의 계층적 협력을 모델링.','질의 한 문장에서 여러 문장의 약지도 구간 정렬로 확장.'),
'Cross-modal Representation Shift':('direct','point-supervised MR','DRONE: 질의를 pseudo-frame으로 배치하고 쉬운 샘플부터 의미를 정련.','단일 시각 annotation에서 시간·의미 representation shift를 보정.'),
}
for a in s.select('a.ptitle'):
 title=norm(a.get_text());key=next((k for k in signotes if k in title),None)
 if not key:continue
 rel,task,su,why=signotes[key];p=a.find_parent('div',class_='paper');badge=p.select_one('.badge');track=badge.get_text(' ',strip=True) if badge else ''
 venue='ACM TOIS' if track=='TOIS' else 'SIGIR';r=rec(title,venue,rel,task,su,why,a['href'],authors=[norm(z.get_text()) for z in p.select('.au')],track=track,abstract_en=p.select_one('.abstxt').get_text(' ',strip=True),source_urls=['https://sigir2026.org/program.html',a['href']],doi=a['href'].split('doi.org/')[-1],verification='SIGIR 2026 전체 공식 프로그램의 per-paper badge '+track+' 및 초록 확인')
 if venue=='ACM TOIS':r['verification']+='; TOIS 44(3), Article54, 출판 2026-02-16; Online AM 2025-12-24. SIGIR 신규 논문으로 중복 집계 금지.'
 if key=='Think with Grounding':r['paper_url']='https://arxiv.org/abs/2602.18702';r['code_url']='https://github.com/hlchen23/Video-TwG'
 if key=='Agentic Spatio-Temporal':r['paper_url']='https://arxiv.org/abs/2602.13313'
# IJCAI closely related frame-selection contribution.
s=BeautifulSoup((SRC/'ijcai.html').read_text(),'html.parser');a=s.find('a',href='/proceedings/2026/107')
r=rec('LFS: Learnable Frame Selector for Event-Aware and Temporally Diverse Video Captioning','IJCAI','adjacent','프레임 선택·captioning','이벤트를 인지하고 시간적으로 다양한 프레임을 선택하는 학습 모델.','균일 sampling 대신 시간 coverage와 이벤트 대표성을 확보.','https://ijcai.org/proceedings/2026/107',doi='10.24963/ijcai.2026/107',verification='공식 IJCAI2026 전체 972편 제목 목록에서 확인; Main Track.')
# MICCAI: conference-year and Springer citation-year explicitly differ.
r=rec('Surgical Video Temporal Grounding','MICCAI','direct','VTG·계층·다중 구간','수술 단계·기구·action-triplet의 계층적 multi-segment grounding과 read-write procedural memory.','한 시간 이상의 수술 영상에서 chunk 사이 문맥을 유지.','https://papers.miccai.org/miccai-2026/1013-Paper4572.html',authors=['Qixuan Liu','Shi Qiu','Xiwen Wu','Binzhu Xie','Chi-Wing Fu','Pheng-Ann Heng'],paper_url='https://papers.miccai.org/miccai-2026/paper/4572_paper.pdf',code_url='https://github.com/Mr-Kill/SurgicalVideoTemporalGrounding',doi='10.1007/978-3-032-38233-7_51',datasets='HMS-SurgVTG',verification='MICCAI Society accepted version 및 BibTeX 2026 확인. Springer First Online 2026-09-25이나 인용연도·copyright는 2027. 행사연도 기준 2026 포함, 출판연도 엄격집계 시 별도.',publication_year=2027,online_year=2026,source_urls=['https://papers.miccai.org/miccai-2026/1013-Paper4572.html','https://doi.org/10.1007/978-3-032-38233-7_51'])
# Enrich public metadata for individual pages with separate fetch step.
(ROOT/'other_conferences.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
(ROOT/'other_sources'/'volume_counts.json').write_text(json.dumps(volcounts,indent=2))
print('Records',len(out));from collections import Counter
print(Counter((x['venue'],x['relation']) for x in out))
