import json,re
from pathlib import Path
from bs4 import BeautifulSoup
old=json.load(open('research_2026/papers.json'))
base=[x for x in old if x['venue'] in ['NeurIPS','ICML','ICLR']]
abstracts=json.load(open('research_2026_update/ml_abstracts.json'))
idx={(x['venue'],x['url'].rsplit('/',1)[-1]):x for x in abstracts}
# Core task is the proposed method's purpose; generic QA/reasoning with a grounding transfer benchmark is adjacent.
new={
('iclr','10011501'):('direct','VTG·Grounded VideoQA','planner·grounder·verifier·answerer를 Chain-of-LoRA로 전환하는 시간 근거 기반 영상 에이전트.','구간 검색·검증·질문 응답을 역할별로 분리한 직접 VTG 기준선.'),
('iclr','10008438'):('direct','Temporal Video Localization·VTG','MeCo: 숫자 timestamp 생성 대신 구조 token·질의 중심 caption·대조학습으로 타깃 구간을 복원.','시간값 생성의 한계를 의미 기반 구간 분할로 우회하는 설계.'),
('icml','65882'):('direct','Temporal Answer Grounding·TAGV','CACR: VLP 기반 후보 구간 선택 후 rejection reward와 GRPO로 질문에 답하는 구간을 추론.','VTG라는 이름을 쓰지 않는 자연어 질문 기반 직접 시간 구간 검색.'),
('neurips','154086'):('adjacent','Temporally Grounded VideoQA·평가','TGVMME: 답변 정답 여부와 시간 근거 구간을 함께 평가하고 언어·정적 프레임 shortcut을 분석.','MR·VTG 모듈이 실제 영상 근거를 찾는지 검증할 평가 설계.'),
('neurips','139258'):('adjacent','Frame Selection·통합 평가','FrameSelect: selector·encoder·answering VLM을 분리하고 공유 조건에서 프레임 선택기를 비교.','프레임 budget·candidate pool 차이로 인한 비교 왜곡을 줄이는 도구.'),
('neurips','150270'):('adjacent','Partially Relevant Video Retrieval','TF-PRVR: 동결 VLM의 다중 스케일 시간 경계와 그래프 관련도 전파로 학습 없이 부분 관련 영상을 검색.','MR의 구간 정렬을 전체 영상 검색과 도메인 일반화로 확장.'),
('neurips','151222'):('adjacent','Partially Relevant Video Retrieval·일반화','GAL: multi-source-to-unseen-target 평가와 CLIP 보존·적응의 두 branch로 PRVR 전이를 분석.','기존 학습이 사전학습 정렬 능력을 훼손하는지 점검하는 설정.'),
('neurips','153545'):('adjacent','Event Structure·RL','EventLens: 사건 경계·진행·관계 복원 과제와 검증 가능한 보상, 다중 교사 on-policy 증류.','VTG 단일 IoU 보상 밖에서 시간 구조를 학습하는 방법.'),
('neurips','151423'):('adjacent','Evidence-centered Self-Evolution','Video-Zero: 시간 근거 구간을 먼저 발견하는 Questioner–Solver 공동 자기 개선.','시간 주석 없이 evidence-centered 합성 데이터를 만드는 참고.'),
('neurips','149329'):('adjacent','Evidence-Faithful Audio-VideoQA','OmniSE: 시간 구간·모달리티·추론 인용을 묶은 evidence trace와 분해 보상.','오디오와 비디오가 함께 필요한 MR에서 근거 정합성을 평가하는 관점.'),
('neurips','139338'):('adjacent','Audio-Visual Long-Video Retrieval·benchmark','FLARE: 긴 영상의 시각·오디오·통합 검색과 caption형/사용자형 질의를 비교하는 benchmark.','실제 질의·부분 구간·모달리티 단독 실패를 고려한 retrieval 평가.'),
('neurips','139209'):('adjacent','Dense Causal Video Captioning','Causal-VLM: 사건별 설명에 인과 관계를 결합하는 dense causal captioning.','MR의 사건 후보·시간 경계와 인과적 질의 해석에 활용할 수 있는 보조 과제.'),
('neurips','153390'):('adjacent','Temporal Action Detection·Proposal Calibration','HyrCap: 교차 표현 합의·구간 품질 추정·중복 억제로 action proposal 순위를 보정.','MR·HD 후보 구간의 confidence calibration과 중복 억제에 전이 가능한 기법.'),
('neurips','139508'):('adjacent','Video Ad Clipping·Shot Selection','AdShot: 전문가의 광고 shot 선택을 길이 제약과 내용 보존 관점에서 평가.','HD라는 이름 없이 실제 편집 결과와 선택 중요도를 검증하는 데이터.'),
('icml','62140'):('adjacent','Spatio-Temporal Grounded Video Reasoning','Open-o3-Video: timestamp·객체·box가 명시된 근거 사슬과 STGR 데이터·강화학습.','구간 검색 뒤 공간 근거까지 검증하는 reasoning 평가 참고.'),
('icml','61966'):('adjacent','Partially Relevant Video Retrieval·불확실성','Holmes: 영상 간 Dirichlet evidence와 영상 내 optimal transport로 질의–클립 불확실성을 모델링.','모호한 질의·희소 시간 주석에서 confidence와 관련 구간 정렬 설계 참고.'),
('icml','64975'):('adjacent','Grounded VideoQA·Memory','LINGUA: typed memory와 belief–action–verification loop로 답변과 근거 구간의 불일치를 줄임.','MR을 event memory와 결합하고 근거 구간까지 요구하는 QA 관점.'),
('icml','64850'):('adjacent','Object-Grounded Video Reasoning','Chain-of-Glimpse: 관련 객체 영역을 단계적으로 탐색하는 강화학습 controller.','질의가 지정한 객체와 시간 근거를 함께 좁히는 방식.'),
('icml','65229'):('adjacent','Joint Spatial-Temporal Video Understanding','VideoLoom: 공간·시간 caption의 LoomData-8.7k와 compositional LoomBench.','단일 시간 구간을 넘어 인물·공간 조건을 결합한 구간 해석 참고.'),
('icml','64001'):('adjacent','Evidence Alignment·Agentic VideoQA','VideoSEAL: planner와 inspector의 답변 권한을 분리하고 픽셀 검증 뒤 최종 응답.','검색한 구간과 실제 답변 근거가 어긋나는 실패를 진단하는 기법.'),
('icml','63829'):('adjacent','Timestamped Audio-Visual Dense Captioning','TimeChat-Captioner: 시간·장면 구조를 가진 시청각 caption을 생성하고 VTG로 전이를 평가.','MR용 dense event description과 다중 모달 시간 주석 생성 참고.'),
('iclr','10008113'):('adjacent','Temporal Search·Long VideoQA','TimeSearch-R: clip 탐색을 추론에 삽입하고 completeness self-verification으로 RL 학습.','놓친 구간을 재탐색하며 증거의 충분성을 확인하는 search policy.'),
('iclr','10011039'):('adjacent','Temporal Focusing·Agentic Video Reasoning','VideoZoomer: 저해상도 전역 관찰 뒤 필요한 시점에 높은 frame-rate clip을 보는 temporal zoom 도구.','짧은 사건을 놓치는 균일 샘플링을 동적 탐색으로 보완.'),
('iclr','10011835'):('adjacent','Keyframe Selection·Long VideoQA','FOCUS: 시간 clip을 bandit arm으로 다루며 탐색–활용으로 질의 관련 프레임을 선택.','구간 검색 앞단의 제한된 프레임 budget 배분과 불확실성 처리.'),
('iclr','10009400'):('adjacent','Query-aware Frame Selection','A.I.R.: VLM의 의미 추론을 소수 고가능성 프레임에 반복 적용하는 학습 없는 선택.','복합 질의에서 CLIP 점수만으로 프레임을 선택하는 한계의 대안.'),
('iclr','10008652'):('adjacent','Spatio-Temporal Omni-Object Grounding','OmniSTVG: 질의에 포함된 여러 객체와 상호작용 상대를 시간·공간에서 모두 localize.','VTG를 다중 객체와 상호작용 조건으로 확장할 benchmark·모델.'),
('iclr','10006408'):('adjacent','Spatio-Temporal Video Grounding·RL','STVG-R1: 일관된 instance ID를 영상에 표시하고 시간 정확도·공간 일관성을 보상.','객체 식별과 시간 구간 정렬을 결합하는 시각 prompting 참고.'),
('iclr','10008725'):('adjacent','Video Saliency·Streaming Importance','HiVid: LLM으로 streaming chunk 중요도를 만들고 전역 재순위·미래 중요도를 예측.','HD와 유사한 중요도 추정을 온라인·미래 정보 없는 조건에서 비교.'),
}
records=[]
name={'neurips':'NeurIPS','icml':'ICML','iclr':'ICLR'}
for p in base:
 v=p['venue'].lower();i=p['official'].rsplit('/',1)[-1] if '/poster/' in p['official'] else '139113'
 x=idx.get((v,i));
 if not x: raise Exception(('missing base',p['title'],v,i))
 records.append({'legacy_id':p['id'],'title':x['title'],'venue':p['venue'],'year':2026,'relation':'direct' if p['relation']=='직접' else 'adjacent','task':p['task'],'summary_ko':p['summary'],'why_ko':p['why'],'official_url':x['official_url'],'paper_url':p['paper'],'code_url':p.get('code',''),'_key':(v,i)})
for k,(rel,task,summary,why) in new.items():
 x=idx[k];records.append({'legacy_id':None,'title':' '.join(x['title'].split()),'venue':name[k[0]],'year':2026,'relation':rel,'task':task,'summary_ko':summary,'why_ko':why,'official_url':x['official_url'],'paper_url':'','code_url':'','_key':k})
for r in records:
 k=r.pop('_key');x=idx[k];s=BeautifulSoup(Path('research_2026_update/ml_pages/'+k[0]+'_'+k[1]+'.html').read_text(),'html.parser');a=s.select_one('.event-organizers')
 r['authors']=[a.strip() for a in re.split(r'⋅| · ',a.get_text(' ',strip=True))] if a else []
 r['status']='채택 확인·2026 공식 포스터 등록'+('·발표 예정(12월)' if k[0]=='neurips' else '')
 r['track']='세부 트랙 미확인' if k[0]=='neurips' else 'Main Conference'
 r['category']='Accepted conference paper'
 r['verification']='2026-10-29: 공식 2026 전체 Downloads 목록과 개별 포스터의 제목·저자·초록을 현재 대조. 세부 트랙은 명시되지 않은 경우 추정하지 않음.'
 links=x.get('links',[]);orlinks=[a['url'] for a in links if 'openreview.net/forum?' in a['url']]
 if not r['paper_url'] or r['paper_url']==r['official_url']:r['paper_url']=orlinks[0] if orlinks else r['official_url']
 project=[a['url'] for a in links if a['text']=='Project Page'];r['project_url']=project[0] if project else ''
 c=re.findall(r'https://github\.com/[^\s<>]+',x['text'])
 if not r['code_url'] and c:r['code_url']=c[0].rstrip('.,')
 if r['title'].startswith('VideoMind:'):r['paper_url']='https://openreview.net/forum?id=57EwidOnSf';r['arxiv_url']='https://arxiv.org/abs/2503.13444';r['first_preprint_year']=2025
 if r['title'].startswith('CACR:'):r['arxiv_url']='https://arxiv.org/abs/2606.08436'
 ds=['Charades-STA','ActivityNet-Captions','ActivityNet','TACoS','QVHighlights','NExT-GQA','NExT-QA','NExTQA','V-STAR','LoomData-8.7k','LoomBench','STGR','MoSu','LQVS','CoMET-Bench','OMTG','TempGCap','QB-Highlights','HAPACT','BOSTVG','HCSTVG-v2','MeViS','Haystack-LVBench','Haystack-Ego4D','TGVMME','FLARE','YouCook2','TVSum','SumMe','VideoMME','Video-MME','LVBench','MLVU','LongVideoBench','Video-Holmes','VideoHolmes','DailyOmni','WorldSense','AdShot']
 r['datasets']=[d for d in ds if d.lower() in x['text'].lower()]
 r['datasets_note']='공식 초록에 명시된 benchmark·dataset만 기록; 빈 값은 미기재이며 전체 평가 데이터가 없다는 뜻은 아님.'
 r['source_urls']=list(dict.fromkeys([r['official_url'],r['paper_url'],'https://'+k[0]+'.cc/Downloads/2026']+orlinks+([r['project_url']] if r['project_url'] else [])))
 r['evidence_file']='ml_pages/'+k[0]+'_'+k[1]+'.html'
 r['relevance_rationale']='핵심 기여가 자연어/질문 기반 시간 구간 검색 또는 highlight 선택.' if r['relation']=='direct' else '주 과제는 인접 과제이며, 시간 근거·데이터·평가·후보 선택의 직접적인 전이 지점을 갖는 선별 참고 논문.'
records.sort(key=lambda r:({'NeurIPS':0,'ICML':1,'ICLR':2}[r['venue']],0 if r['relation']=='direct' else 1,r['title']))
Path('research_2026_update/ml_venues.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))
from collections import Counter
print('TOTAL',len(records),Counter((x['venue'],x['relation']) for x in records))
