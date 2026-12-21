import json,re
from pathlib import Path
from bs4 import BeautifulSoup
p=Path('research_2026_update/other_conferences.json');d=json.loads(p.read_text())
notes={
17415:('direct','Audio-Visual Feature Fusion for Calibrating Relevance Scores of Video Moment Retrieval','MR·audio-visual·재순위','LARS: MR이 제안한 구간의 점수를 오디오·영상으로 다시 보정.','구간 정확도와 relevance score가 어긋나는 문제.','QVHighlights; HiREST; Charades-Audiomatter',['Takehiro Imamura','Tatsuya Komatsu','Hokuto Munakata','Tomoki Toda']),
16795:('direct','Balancing Accuracy and Diversity: Evolving Anchor Matching for Video Temporal Grounding','VTG·DETR matching','진화하는 anchor와 서로 다른 anchor 선택으로 정확도·예측 다양성을 조절.','DETR의 prediction clustering과 anchor sparsity의 균형.','',['Xiaolong Sun','Bo Xu','Ziyi Liu','Cheng Lu']),
5970:('direct','Bidirectional Semantic Enhancement Network for Video Moment Retrieval','MR·cross-modal alignment','영상·텍스트의 양방향 의미 보강을 제안. 세부 모듈·평가는 원문 추가 확인 필요.','모달 정렬을 보강하는 비교 후보.','',['Ruyi Liu','Wenyi Lu','Qiguang Miao','Xiaojing Li','Xuhang Gao','Ronghan Li']),
12753:('direct','D2-DETR: Dual-Sourced Augmentation with Duration-Aware Differential Decoder for Video Temporal Grounding','VTG·증강·길이','두 출처의 증강과 duration-aware decoder를 제안. 설명은 공식 제목 기준.','길이별 구간 예측과 데이터 증강의 비교 후보.','',['Peng Wang','Rui Meng']),
11925:('direct','HLF: A Hierarchical Localization Framework for Joint Moment Retrieval and Highlight Detection','MR·HD·계층','MR과 HD를 함께 다루는 계층적 localization framework. 상세 방법·정량 결과 원문 확인 필요.','공동 MR·HD의 계층 구조 비교 후보.','',['Tianyu Wang','Weize Quan','Yunzhen Zhao','Jian Shi','Dong-Ming Yan']),
1979:('direct','Sounding Highlights: Dual-Pathway Audio Encoders for Audio-Visual Video Highlight Detection','HD·오디오','DAViHD: 소리의 의미와 spectro-temporal 변화를 두 경로로 학습.','의미 있는 소리와 짧은 강한 소리의 상보성.','Mr.HiSum',['Seohyun Joo','Yoori Oh']),
4634:('adjacent','Caption and Audio-Guided Video Representation Learning with Gated Attention for Partially Relevant Video Retrieval','PRVR·audio-visual','캡션·오디오와 gated attention을 이용한 영상 표현. 공식 제목 확인, 상세 원문 미확인.','관련 구간이 영상 일부에만 있는 약한 검색 조건.','',['Dan Jiang','Bin Jiang','Chao Yang','Jianbo Zheng']),
15513:('adjacent','Text Semantics-Guided Dual-Teacher Knowledge Distillation for Partially Relevant Video Retrieval','PRVR·distillation','텍스트 의미와 두 teacher의 지식 증류를 활용. 공식 제목 확인, 상세 원문 미확인.','효율적인 구간 근거 표현의 지식 증류 비교.','',['Runhao Zeng','Yirui Wang','Yishen Zhuo','Feng Liang','Haihan Duan','Hui Li']),
3672:('adjacent','Why Temporal Modeling Modules Fall Short in Temporally Sensitive Video-Text Retrieval Tasks','시간 민감 검색·평가','시간 모델링 모듈의 검색 한계를 분석. 공식 제목 확인, 상세 원문 미확인.','시간 순서·동작 변화에 둔감한 검색 표현의 평가.','',['Chen He','Bowen Yang','Yuqi Pang','Yun Cao']),
14873:('adjacent','DaMO: A Data-Efficient Multimodal Orchestrator for Temporal Reasoning with Video LLMs','시간 추론·자원 효율','데이터 효율적인 multimodal video temporal reasoning. 공식 프로그램 확인, 세부 방법 원문 미확인.','자원 제약 아래 시간 이해를 향상하는 학습 비교.','',['Bo-Cheng Chiu','Jen-Jee Chen','Yu-Chee Tseng','Feng-Chi Chen','An-Zi Yen']),
}
for num,(rel,title,task,su,why,ds,authors) in notes.items():
 url=f'https://cmsworkshops.com/ICASSP2026/view_paper.php?PaperNum={num}';s=BeautifulSoup(Path(f'research_2026_update/other_sources/icassp_{num}.html').read_text(),'html.parser');officialtitle=s.find('h3').get_text(' ',strip=True)
 assert re.sub(r'\W','',officialtitle).lower()==re.sub(r'\W','',title).lower()
 r=dict(title=title,venue='ICASSP',year=2026,status='공식 채택 목록·프로그램 확인',relation=rel,task=task,summary_ko=su,why_ko=why,official_url=url,paper_url=url,code_url='',verification=f'공식 accepted_papers.php 및 개별 프로그램 PaperNum={num} 제목·저자 확인. 초록/원문 미확인인 경우 설명은 제목 수준으로 제한.',source_urls=[url,'https://cmsworkshops.com/ICASSP2026/papers/accepted_papers.php'],authors=authors,doi='',datasets=ds,track='Main Conference',title_has_requested_keywords=bool(re.search(r'(?i)(video temporal grounding|moment retrieval|highlight detection)',title)))
 if num==17415:r['doi']='10.1109/ICASSP55912.2026.11464564';r['paper_url']='https://doi.org/'+r['doi'];r['source_urls'].append('https://ieeexplore-custom.ieee.org/document/11464564');r['verification']+=' IEEE 공식 초록·DOI 확인.'
 if num==16795:r['doi']='10.1109/ICASSP55912.2026.11461820';r['paper_url']='https://doi.org/'+r['doi'];r['source_urls'].append(r['paper_url']);r['verification']+=' IEEE 공식 초록·DOI 확인.'
 if num==1979:r['paper_url']='https://arxiv.org/abs/2602.03891';r['source_urls'].append(r['paper_url']);r['verification']+=' 저자 arXiv 초록·동일 저자명 대조 확인.'
 d.append(r)
p.write_text(json.dumps(d,ensure_ascii=False,indent=2));print('Total',len(d))
