import json,re,html
from pathlib import Path
p=Path('research_2026_update');raw=json.load(open(p/'journal_crossref_shortlist.json'))
allowed=['IEEE Transactions','ACM Transactions','Pattern Recognition','Information Fusion','Knowledge-Based Systems','International Journal of Computer Vision','Neural Networks','Neurocomputing','Expert Systems with Applications','Image and Vision Computing','Computer Vision and Image Understanding','Multimedia Systems','The Visual Computer','International Journal of Machine Learning and Cybernetics','Big Data Research']
# Adjacent subjects are deliberately selected, not a census of all video summarization.
adj_selected={'10.1109/tpami.2025.3633657','10.1007/s11263-026-02831-1','10.1109/tmm.2026.3668656','10.1109/tmm.2026.3679059','10.1109/tcsvt.2026.3716450','10.1016/j.knosys.2026.116687','10.1145/3769088','10.1145/3786783','10.1016/j.patcog.2025.112059','10.1109/tcsvt.2025.3596006','10.1109/tcsvt.2025.3623074','10.1109/jas.2025.125864','10.1109/tmm.2025.3639956','10.1109/tcsvt.2026.3672052','10.1109/tmi.2025.3603170','10.1109/tcss.2026.3680308'}
short={'IEEE Transactions on Pattern Analysis and Machine Intelligence':'TPAMI','IEEE Transactions on Image Processing':'TIP','IEEE Transactions on Multimedia':'TMM','IEEE Transactions on Circuits and Systems for Video Technology':'TCSVT','International Journal of Computer Vision':'IJCV','ACM Transactions on Information Systems':'TOIS','ACM Transactions on Multimedia Computing, Communications, and Applications':'ACM TOMM','ACM Transactions on Intelligent Systems and Technology':'ACM TIST','Pattern Recognition':'Pattern Recognition','IEEE Transactions on Medical Imaging':'TMI','IEEE/CAA Journal of Automatica Sinica':'IEEE/CAA JAS','IEEE Transactions on Computational Social Systems':'TCSS'}
info={
'10.1109/tpami.2025.3615586':('MLLM의 역할·학습 방식·영상 특징 처리라는 축으로 VTG를 분류하는 서베이.','MLLM 기반 VTG의 연구 구도·데이터·평가 프로토콜 파악.','VTG·서베이','https://arxiv.org/abs/2508.10922','https://github.com/ki-lw/Awesome-MLLMs-for-Video-Temporal-Grounding'),
'10.1109/tpami.2026.3656169':('Momentor를 장영상으로 확장하고, 파라미터 없는 시공간 토큰 통합(STTC)으로 세밀한 영상 정보를 보존하며 처리량을 줄임.','제목에 세 키워드가 없지만 세그먼트 수준 이해·localization을 직접 다루는 저널 확장판.','VTG·장영상·토큰 압축','',''),
'10.1109/tpami.2026.3742682':('점 주석의 위치 불확실성과 구간 길이 불확실성을 각각 다루는 DAAN.','저비용 점 주석에서 위치·길이 정보를 복원하는 방식 비교.','MR·점 지도','','https://github.com/iLearn-Lab/TPAMI26-DAAN'),
'10.1109/tip.2026.3671609':('동작 단서를 VLM의 이미지 인코더에 주입하고 시간 문맥을 활용해 다운스트림 VTG에 맞는 특징을 적응시킴.','사전 추출 특징의 도메인 차이와 정적 객체 편향을 줄이는 설계.','VTG·MR·HD·특징 적응','',''),
'10.1109/tip.2026.3705206':('긴 영상에서 활동을 요약한 episode memory를 만든 뒤 질의와 프레임 세부 정보로 시간 경계를 회귀하는 2단계 프레임워크.','시간 단위의 긴 영상에서 내용에 맞는 메모리 앵커를 생성.','VTG·장영상','',''),
'10.1109/tmm.2026.3651062':('소량의 완전한 구간 주석과 다수의 점 주석을 함께 사용하고 point-to-moment 회귀·대조학습으로 학습.','완전 지도와 약지도 사이의 주석 비용·정확도 절충.','TSG·점 지도·반지도','',''),
'10.1109/tcsvt.2025.3603110':('약하게 주석된 자료의 pseudo label 학습·대조학습·active learning을 결합한 AHL.','주석 예산에 따른 모델 개선 및 샘플 선택 비교.','TSG·주석 효율','','https://github.com/DJX1995/AHL'),
'10.1007/s11263-026-02777-4':('COTEL은 프레임 saliency와 세그먼트 localization의 consistency 학습을 결합하고 계층 대조 정렬을 적용.','점 supervision에서 프레임·구간 신호의 상호 보완.','NLVL·점 지도','',''),
'10.1145/3786606':('DRONE은 텍스트를 pseudo-frame으로 넣어 시간 정렬을 개선하고 curriculum 대조학습으로 의미를 정련.','점 supervision에서 생기는 cross-modal representation shift 완화.','MR·점 지도','',''),
'10.1145/3849706':('DiffuStream은 관찰된 문맥에서 미래 의미를 생성하고, 과거 정보를 두 가지 해상도로 압축해 streaming MR에 사용.','미래 프레임을 볼 수 없는 온라인 구간 검색.','MR·스트리밍','',''),
'10.1145/3796721':('RSPT는 시각 특징의 perturbation으로 pseudo-text embedding을 만들고 품질 기반 대조학습으로 정렬.','구간·영상텍스트 주석이 없는 zero-shot MR.','MR·제로샷','','https://github.com/dmcsy/RSPT'),
'10.1145/3815168':('동의어 문장과 영상의 상호작용을 이용하는 NLVL adversarial attack 및 중요 프레임 기반 교란 축소를 연구.','검색·구간 localization의 시각·언어 입력 강건성 평가.','NLVL·강건성','',''),
'10.1145/3820781':('시간 localization이 QA를 돕고 답변이 VTG를 다시 개선하는 두 분기 RIF. 답변 신뢰도를 filtering에 이용.','VTG와 QA를 하나의 egocentric 영상 검색 파이프라인에서 연결.','VTG·QA·일인칭','',''),
'10.1109/tmm.2026.3722446':('FDAP은 CLIP과 영상 인코더 특징을 텍스트·시간 관점으로 분리한 뒤 질의에 맞게 결합.','단순 concat-then-project 특징 융합의 한계 비교.','VTG·특징 융합','',''),
'10.1109/tmm.2026.3723610':('SMART는 음성·시각 정보를 합치고 shot 단위 토큰 압축을 사용해 세밀한 구간 정보를 유지.','MLLM 기반 검색에서 오디오와 shot 경계를 활용.','MR·오디오·MLLM','https://arxiv.org/abs/2511.14143',''),
'10.1109/tmm.2026.3675439':('Gaussian proposal의 coverage와 길이 간 최적화로 경계를 계산하는 GBO. 추가 학습 없이 적용.','약지도 Gaussian proposal에서 경계 산출 규칙 개선.','VTG·약지도·학습 없음','https://arxiv.org/abs/2602.03071','https://github.com/sunoh-kim/gbo'),
'10.1109/tmm.2026.3695790':('질의와 관련된 이벤트 특징을 골라내고 dynamic graph의 정보 전파를 정련해 매우 짧은 구간을 찾음.','짧은 micro-moment의 낮은 신호 대 잡음비 대응.','TSG·짧은 구간','',''),
'10.1109/tcsvt.2026.3680533':('의미상 비슷한 영상·질의를 잘못된 negative로 취급하는 문제를 동적으로 수정하는 MPDC.','false negative와 학습 정렬 오류에 대한 대응.','MR·정렬·false negative','',''),
'10.1109/tcsvt.2026.3653742':('VideoExpert는 시간·공간 expert를 병렬 결합해 timestamp 생성과 시간에 민감한 영상 과제를 다룸.','VTG·HD·dense captioning·grounded QA를 함께 보는 MLLM.','VTG·HD·MLLM','',''),
'10.1109/tmm.2026.3685800':('VABooster는 시각·오디오·텍스트 간 시간 의미의 차이와 task-specific 융합으로 MR·HD를 함께 다룸.','오디오가 시각 정보의 빈틈을 보완하는 joint MR/HD 설계.','MR·HD·오디오','','https://github.com/EdenGabriel/VABooster'),
'10.1016/j.patcog.2025.112984':('CG-DETR은 영상·단어의 세밀한 상관관계로 cross-attention 강도와 clip saliency를 조정.','질의 의존성의 강도를 모든 clip에서 같게 다루는 가정 검토.','VTG·MR·HD','',''),
'10.1016/j.patcog.2025.112484':('서로 다른 영상·텍스트·오디오 양식의 통합 패턴을 학습하는 UPM.','다중 감각의 공통 표현 및 효율적인 modality interaction 비교.','VTG·MR·HD·오디오','',''),
'10.1016/j.inffus.2025.104075':('STA는 구간 길이에 민감한 특징과 질의에 따른 시간 수용영역 조정으로 MR를 수행.','짧은 구간 검색과 다양한 길이에 대한 시간 불변성.','MR·다중 길이','',''),
'10.1016/j.neunet.2026.109063':('TDP-DETR은 동작 지속성과 프레임 간 진행 상태라는 두 관점으로 시간 경계 단서를 모델링.','프레임별 의미 변동에 따른 boundary perception bias.','MR·HD·시간 경계','',''),
'10.1016/j.knosys.2026.116374':('FSDO는 fine-grained 시각 단서를 사용하고 MR·HD의 차이를 고려해 두 과제의 결합을 정련.','세밀한 특징과 joint-task 간섭을 함께 검토.','MR·HD','',''),
'10.1016/j.knosys.2026.115856':('GASE는 LLM 질의 분해와 adaptive CLIP prompt를 사용해 frame·sentence 정렬과 일반화를 개선.','복잡한 질의와 도메인 일반화.','TSG·일반화','',''),
'10.1016/j.eswa.2026.132346':('여러 질의와 coarse-to-fine cross-modal 특징으로 복합 질의의 영상 구간을 찾는 프레임워크.','단일 문장 표현으로 놓치기 쉬운 복합 질의 해석.','TSG·복합 질의','',''),
'10.1016/j.neucom.2026.133272':('AFM은 약지도 MR에서 오디오를 영상·텍스트와 결합해 proposal 생성 및 질의 재구성을 돕는다.','구간 주석 없이 audio-visual-text temporal consistency 학습.','MR·약지도·오디오','',''),
'10.1016/j.neucom.2025.132346':('단일 프레임 주석으로 temporal anomaly grounding을 학습하는 GCPG.','일반 영상 grounding을 이상 이벤트 구간 탐색에 적용.','VTG·이상 이벤트·점 지도','',''),
'10.1016/j.inffus.2026.104837':('LOGA는 질의 없이 긴 모바일 게임에서 여러 시간 경계가 있는 하이라이트를 찾는 benchmark와 audio-visual baseline을 제공.','query-free·다중 구간·긴 영상이 결합된 HD 설정.','HD·데이터·게임','',''),
'10.1016/j.eswa.2026.134063':('영상 encode-once 재사용과 teacher pseudo-boundary를 사용하는 scalable late-fusion 약지도 VTG.','여러 질의를 같은 긴 영상에 적용할 때의 계산량.','VTG·약지도·효율','',''),
'10.1016/j.patcog.2026.114307':('길이별 성능 격차가 aggregate metric에 가려지는 문제를 다루며 semantic diffusion encoding과 structure-aware decoding을 제시.','짧은 구간 실패와 scale-balanced 평가.','VTG·길이별 평가','',''),
'10.1016/j.patcog.2026.114930':('E.M.Ground는 event token과 다중 해상도 특징을 이용해 query event의 영상 내 timestamp 정렬을 다룸.','MLLM visual compression 이후 이벤트 경계 보존.','VTG·MLLM','',''),
'10.1016/j.cviu.2026.104967':('ELVTG는 evidential learning으로 시간 구간 localization과 존재하지 않는 질의의 rejection을 함께 다룸.','항상 정답 구간이 존재한다는 폐쇄형 가정 완화.','VTG·거절·불확실성','',''),
'10.1016/j.cviu.2026.104959':('MATR은 query video와 target video 사이의 alignment를 학습하고 구간 경계를 예측.','자연어 외에 영상 자체를 질의로 사용하는 moment retrieval.','MR·영상 질의','','https://github.com/vl2g/MATR'),
'10.1007/s11263-026-02831-1':('Dr.V는 지각·시간·인지 수준의 hallucination을 시공간 근거와 함께 진단하는 benchmark와 agent.','검색한 구간이 답변을 실제 뒷받침하는지 평가하는 관점.','인접·환각·시공간 근거','','https://github.com/Eurekaleo/Dr.V'),
'10.1109/tpami.2025.3633657':('언어 질의로 사용자가 원하는 요약을 생성하는 graph representation learning.','HD의 중요도·사용자 선호와 비연속 요약 선택을 연결.','인접·언어 기반 영상 요약','',''),
'10.1109/tmm.2026.3668656':('DTGVD는 dialog turn에 해당하는 시간 구간과 대화의 시간 관계를 함께 사용해 응답을 생성.','멀티턴 질의의 문맥이 구간 선택에 미치는 영향.','인접·대화·시간 근거','',''),
'10.1109/tmm.2026.3679059':('VideoRAG는 긴 영상의 희소 관찰 이후 질의에 맞는 구간을 다시 찾아 generation에 사용.','검색과 재관찰을 결합한 긴 영상 이해.','인접·RAG·재관찰','',''),
'10.1109/tcsvt.2026.3716450':('영상의 span-question-answer 주석을 자동 합성·정제하고 약지도 grounding으로 QA를 보조.','질의와 답변에서 시간 경계 supervision을 만드는 방법.','인접·grounded QA·합성 데이터','','https://github.com/XizeWu/EcA'),
'10.1016/j.knosys.2026.116687':('TECL은 영상의 시간 이동에 grounding 분포가 함께 이동하도록 학습하고 의미 표현은 일관되게 유지.','시간 주석이 없는 grounded QA에서 지름길 학습 방지.','인접·grounded QA·시간 등변성','',''),
'10.1145/3769088':('PDTNet은 예측한 시간 경계를 spatial localization의 prior로 사용해 언어 질의에 맞는 tube를 구성.','시간과 공간 localization 간 상호 의존성.','인접·STVG','','https://github.com/tongzhang111/PDTNet'),
'10.1145/3786783':('흥미도·대표성·서사의 일관성 같은 비시각 요소를 조건부 확률 모델로 반영하는 영상 요약.','clip의 중요도 정의 및 사용자 하이라이트 선호와 관련.','인접·영상 요약','',''),
'10.1109/jas.2025.125864':('최근 10년의 deep learning 영상 요약을 정리하는 systematic review.','HD와 영상 요약의 목적·평가 지표 차이를 파악.','인접·영상 요약·서베이','',''),
'10.1109/tcss.2026.3680308':('언어 의미와 frame-level attention을 결합하는 SG-HAT의 비지도 영상 요약.','다중 양식에서 주제 일관성과 중요 프레임 선택.','인접·영상 요약','',''),
}
extra={
'10.1109/tpami.2025.3615586':['https://jlwu1992.github.io/','https://pubmed.ncbi.nlm.nih.gov/41021939/'],
'10.1109/tpami.2026.3656169':['https://pubmed.ncbi.nlm.nih.gov/41557576/'],
'10.1109/tpami.2026.3742682':['https://pubmed.ncbi.nlm.nih.gov/42867982/','https://huggingface.co/iLearn-Lab/TPAMI26-DAAN'],
'10.1109/tip.2026.3671609':['https://www.microsoft.com/en-us/research/publication/actprompt-in-domain-feature-adaptation-via-action-cues-for-video-temporal-grounding/','https://pubmed.ncbi.nlm.nih.gov/41818004/'],
'10.1109/tip.2026.3705206':['https://pubmed.ncbi.nlm.nih.gov/42340901/'],
'10.1109/tmm.2026.3651062':['https://researchconnect.suny.edu/en/publications/weakly-semi-supervised-temporal-sentence-grounding-in-videos-with/'],
'10.1109/tcsvt.2025.3603110':['https://researchconnect.suny.edu/en/publications/annotation-efficient-hybrid-learning-for-temporal-sentence-ground/'],
'10.1109/tmm.2026.3695790':['https://is.nju.edu.cn/is_en/bf/f7/c57783a835575/page.htm','https://42xingxing.github.io/publications/'],
'10.1109/tmm.2026.3668656':['https://ink.library.smu.edu.sg/sis_research/11248/'],
'10.1109/tcsvt.2026.3716450':['https://ieeexplore.ieee.org/abstract/document/11622541'],
'10.1016/j.inffus.2026.104837':['https://www.sciencedirect.com/science/article/pii/S156625352600713X'],
'10.1016/j.eswa.2026.134063':['https://www.sciencedirect.com/science/article/abs/pii/S0957417426029696'],
'10.1016/j.patcog.2026.114307':['https://www.sciencedirect.com/science/article/pii/S0031320326012720'],
'10.1016/j.patcog.2026.114930':['https://www.sciencedirect.com/science/article/pii/S0031320326018947'],
'10.1016/j.cviu.2026.104967':['https://www.sciencedirect.com/science/article/pii/S1077314226003346'],
'10.1016/j.knosys.2026.116687':['https://www.sciencedirect.com/science/article/pii/S0950705126014139'],
'10.1016/j.knosys.2026.116374':['https://www.sciencedirect.com/science/article/pii/S0950705126011007'],
'10.1016/j.knosys.2026.115856':['https://www.sciencedirect.com/science/article/pii/S0950705126005824'],
'10.1016/j.patcog.2025.112984':['https://www.sciencedirect.com/science/article/pii/S0031320325016474'],
'10.1016/j.patcog.2025.112484':['https://www.sciencedirect.com/science/article/pii/S0031320325011471'],
'10.1016/j.inffus.2025.104075':['https://www.sciencedirect.com/science/article/pii/S1566253525011376'],
'10.1016/j.neucom.2026.133272':['https://www.sciencedirect.com/science/article/pii/S0925231226006697'],
'10.1016/j.neunet.2026.109063':['https://www.sciencedirect.com/science/article/abs/pii/S089360802600523X'],
'10.1016/j.eswa.2026.132346':['https://www.sciencedirect.com/science/article/pii/S0957417426012595'],
'10.1109/tmm.2026.3722446':['https://sy-xuan.github.io/','https://openreview.net/forum?id=1LPTTlvRZ3'],
'10.1109/tmm.2026.3676163':['https://github.com/ZhenhaiYu/PointDiff'],
'10.1109/tcss.2026.3680308':['https://eprints.gla.ac.uk/394804/'],
'10.1109/jas.2025.125864':['https://www.ieee-jas.net/en/article/doi/10.1109/JAS.2025.125864'],
'10.1016/j.cviu.2026.104959':['https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6413151'],
}
# Explicitly verified dates. Crossref's created date is never treated as online publication.
online_known={'10.1016/j.inffus.2026.104837':'2026-10-06','10.1016/j.eswa.2026.134063':'2026-08-15','10.1109/tpami.2026.3742682':'2026-10-13','10.1109/tcsvt.2026.3716450':'2026-07-23','10.1109/tcss.2026.3680308':'2026-04-24'}
def date(x):
 z=x.get('date-parts',[[]])[0];return '-'.join(f'{n:04d}' if i==0 else f'{n:02d}' for i,n in enumerate(z))
records=[];excluded=[]
for x in raw:
 doi=x['DOI'].lower(); title=html.unescape(' '.join(x.get('title',[])));v=' '.join(x.get('container-title',[]));lo=title.lower()
 is_adj=doi in adj_selected
 is_direct=((doi in info and not is_adj) or ('natural language video localization' in lo) or ('video' in lo and any(w in lo for w in ['ground','moment retrieval','moment localization','temporal localization','highlight'])) or 'temporal sentence grounding' in lo or 'moment retrieval' in lo or 'highlight detection' in lo or doi=='10.1109/tpami.2026.3656169') and not ('spatio-temporal video grounding' in lo or 'scene-text' in lo or 'hate video' in lo or 'video dialog' in lo or 'video question answering' in lo or 'grounded video question answering' in lo)
 if not((any(z in v for z in allowed) or doi in adj_selected) and (is_direct or is_adj)):
  excluded.append({'title':title,'venue':v,'doi':doi,'reason':'선택된 핵심/확장 저널 또는 직접 과제 범위 밖. 인접 영상 요약은 선별 목록만 수록.'});continue
 relation='adjacent' if is_adj else 'direct'
 official=x.get('resource',{}).get('primary',{}).get('URL','https://doi.org/'+doi)
 i=info.get(doi)
 if i:summary,why,task,paper,code=i
 else:
  summary='제목과 출판사 등록 메타데이터 확인. 세부 방법·실험 결과는 미검토.'
  why='영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반).'
  task='영상 요약' if relation=='adjacent' else ('MR·HD' if 'highlight' in lo and 'retrieval' in lo else 'MR' if 'moment' in lo else 'TSG' if 'sentence grounding' in lo else 'VTG')
  paper='';code=''
 abstract=re.sub('<[^>]+>',' ',x.get('abstract',''));content_review='abstract' if abstract or doi in info else 'title_metadata'
 # An info entry derived only from a title is not treated as primary abstract verification.
 metadata_only={'10.1109/tmm.2026.3722446','10.1109/tcsvt.2026.3653742','10.1109/tmm.2026.3685800'}
 if doi in metadata_only:content_review='abstract_author_or_secondary_crosscheck'
 issue_date=date(x.get('published-print',{}));publish_date=date(x.get('published',{}));online=online_known.get(doi,date(x.get('published-online',{})))
 issue_year=int(issue_date[:4]) if issue_date else None
 record_year=2026
 if doi=='10.1109/tpami.2025.3644900':
  status='연도 보류: Crossref 2026, PubMed 2025-12-16 Early Access. 2026 권호 미확인';count=False;boundary='2025 온라인·2026 등록연도 충돌'
 elif issue_year==2027:
  status='2026 온라인 선공개·2027 권호' if online.startswith('2026') else '2027 권호·2026 DOI 등록. 정확한 온라인 출판일 추가 확인 필요';count=False;boundary='2027 권호'
 elif x.get('volume'):
  status='저널 출판 확인·2026 권호';count=True;boundary='2026 권호'
 else:
  status='저널 출판 확인·2026 Early Access/온라인';count=True;boundary='2026 온라인·권호 미정'
 sources=list(dict.fromkeys([official,'https://api.crossref.org/works/'+doi]+extra.get(doi,[])+([paper] if paper else [])))
 verification='출판사가 Crossref에 등록한 제목·저널·DOI·발행 메타데이터 확인. '
 if content_review=='title_metadata':verification+='초록/본문은 미검토. 상세 기법이나 성능을 확정하지 않음.'
 elif content_review=='abstract_author_or_secondary_crosscheck':verification+='저자 자료 또는 교차 자료로 주제 확인; 공식 원문 전체는 미검토.'
 else:verification+='출판사/저자 초록 또는 출판사가 등록한 초록으로 과제·주제 확인. 수치 재현 및 본문 전체 정독은 미실시.'
 records.append({'title':title,'venue':short.get(v,v),'venue_full':v,'year':record_year,'status':status,'relation':relation,'task':task,'summary_ko':summary,'why_ko':why,'official_url':official,'paper_url':paper or official,'code_url':code,'doi':doi,'verification':verification,'source_urls':sources,'content_review':content_review,'publication_year':issue_year or 2026,'first_online_date':online or None,'published_date':publish_date,'issue_date':issue_date or None,'crossref_created_date':date(x.get('created',{})),'date_note':boundary,'count_as_2026_confirmed':count,'title_explicit_keywords':any(w in lo for w in ['video temporal grounding','moment retrieval','highlight detection']),'source_checked':'2026-10-29','authors':[' '.join([a.get('given',''),a.get('family','')]).strip() for a in x.get('author',[])],'volume':x.get('volume'),'issue':x.get('issue'),'pages':x.get('page')})
records.sort(key=lambda x:(x['relation'],x['venue'],x['title']))
(p/'journals.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))
(p/'journals_excluded.json').write_text(json.dumps(excluded,ensure_ascii=False,indent=2))
from collections import Counter
print('Records',len(records),'relation',Counter(x['relation'] for x in records),'confirmed2026',sum(x['count_as_2026_confirmed'] for x in records),'reviews',Counter(x['content_review'] for x in records))
print('Venues',Counter(x['venue'] for x in records))
