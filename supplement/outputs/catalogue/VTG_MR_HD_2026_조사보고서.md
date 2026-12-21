# 2026 Video Temporal Grounding Moment Retrieval Highlight Detection 논문 조사

기준일 2026년 10월 29일 한국시간.

공식 채택 또는 출판이 확인된 핵심 목록은 직접 관련 **126편**, 선별 인접 참고 **120편**이다. Findings·워크숍·데모 **19편**과 연도·채택 보류 **13편**을 별도 기록했다. 총 278개 고유 논문이며 여러 프로그램에 등장하는 동일 논문은 한 번만 집계했다.

## 포함 기준과 읽는 방법

학회는 행사 연도 2026을 기준으로 한다. 저널은 2026 권호 논문과 2026년에 온라인으로 먼저 출판된 논문을 포함하되 권호 연도와 온라인 공개일을 분리한다. 2026 채택이 확인된 NeurIPS·ACM MM 발표 예정 논문도 포함한다. DOI 생성일만으로 온라인 출판일을 대체하지 않는다.

직접 관련은 자연어·질문·다중모달 질의에 대응하는 시간 구간 검색, 또는 영상 중요 구간·하이라이트 검출이 핵심 과제인 논문과 관련 조사 논문이다. Temporal sentence grounding, natural language video localization, VCMR, NLQ, temporal answer grounding 등 동의어와 확장 설정을 포함한다.

인접 참고는 근거를 제시하는 VideoQA, 시공간 grounding, 프레임·토큰 선택, 중요도·요약, 약지도 captioning, zero-shot temporal action localization 등에서 시간 구간 검색으로 옮길 수 있는 기여가 구체적인 논문을 선별했다. 제목의 키워드 유무와 직접·인접 관련도는 별개다.

각 논문의 확인 수준은 제목·출판 메타데이터, 초록·출판 메타데이터 등으로 표시한다. 모든 PDF를 정독하거나 성능 수치를 재현한 조사로 해석하지 않는다. 표의 설명은 원문·초록에서 확인한 범위이며 읽기 추천은 성능 순위가 아니다.

## 학회와 저널별 집계

| Venue | 직접 | 인접 참고 | 별도 트랙 | 보류 |
|---|---:|---:|---:|---:|
| CVPR | 10 | 20 | 5 | 0 |
| ECCV | 13 | 17 | 0 | 0 |
| NeurIPS | 5 | 14 | 0 | 0 |
| ICML | 6 | 8 | 0 | 0 |
| AAAI | 4 | 9 | 0 | 0 |
| ICLR | 5 | 8 | 0 | 0 |
| ACM MM | 11 | 6 | 2 | 0 |
| ACL | 2 | 2 | 4 | 0 |
| EMNLP | 3 | 4 | 7 | 0 |
| SIGIR | 3 | 2 | 0 | 0 |
| WACV | 4 | 4 | 0 | 0 |
| ICASSP | 6 | 4 | 0 | 0 |
| MICCAI | 1 | 0 | 0 | 0 |
| TPAMI | 4 | 2 | 0 | 1 |
| IJCV | 1 | 1 | 0 | 0 |
| TIP | 3 | 1 | 0 | 0 |
| TMM | 15 | 3 | 0 | 0 |
| TCSVT | 8 | 6 | 0 | 0 |
| TOIS | 1 | 1 | 0 | 0 |
| TOMM | 3 | 2 | 0 | 0 |
| Big Data Research | 1 | 0 | 0 | 0 |
| Expert Systems with Applications | 2 | 0 | 0 | 0 |
| Image and Vision Computing | 1 | 0 | 0 | 0 |
| Information Fusion | 2 | 0 | 0 | 0 |
| International Journal of Machine Learning and Cybernetics | 1 | 0 | 0 | 0 |
| Knowledge-Based Systems | 2 | 1 | 0 | 0 |
| Multimedia Systems | 2 | 0 | 0 | 0 |
| Neural Networks | 1 | 0 | 0 | 0 |
| Neurocomputing | 2 | 0 | 0 | 0 |
| Pattern Recognition | 2 | 1 | 0 | 3 |
| TIST | 1 | 0 | 0 | 0 |
| The Visual Computer | 1 | 0 | 0 | 0 |
| IJCAI | 0 | 1 | 0 | 0 |
| IEEE/CAA JAS | 0 | 1 | 0 | 0 |
| TCSS | 0 | 1 | 0 | 0 |
| TMI | 0 | 1 | 0 | 0 |
| EACL | 0 | 0 | 1 | 0 |
| Computer Vision and Image Understanding | 0 | 0 | 0 | 2 |
| arXiv/저자 공개 | 0 | 0 | 0 | 7 |

## 먼저 읽을 논문

| 논문 | Venue | 읽는 이유 |
|---|---|---|
| [TimeLens: Rethinking Video Temporal Grounding with Multimodal LLMs](https://openaccess.thecvf.com/content/CVPR2026/html/Zhang_TimeLens_Rethinking_Video_Temporal_Grounding_with_Multimodal_LLMs_CVPR_2026_paper.html) | CVPR | 평가 주석과 학습 데이터의 품질을 먼저 점검 |
| [Beyond Caption-Based Queries in Video Moment Retrieval](https://openaccess.thecvf.com/content/CVPR2026/html/Pujol-Perich_Beyond_Caption-Based_Queries_in_Video_Moment_Retrieval_CVPR_2026_paper.html) | CVPR | 캡션형 질의와 실제 검색 질의의 차이 |
| [See, Rank, and Filter: Important Word-Aware Clip Filtering via Scene Understanding for Moment Retrieval and Highlight Detection](https://ojs.aaai.org/index.php/AAAI/article/view/37516) | AAAI | MR·HD 공동 모델의 질의·클립 선택 |
| [Decoupling Moment from Event for Video Temporal Grounding](https://eccv.ecva.net/virtual/2026/poster/4663) | ECCV | 정답 moment와 전체 event의 분리 |
| [HieraMamba: Video Temporal Grounding via Hierarchical Anchor-Mamba Pooling](https://openaccess.thecvf.com/content/CVPR2026/html/An_HieraMamba_Video_Temporal_Grounding_via_Hierarchical_Anchor-Mamba_Pooling_CVPR_2026_paper.html) | CVPR | 긴 영상의 세밀한 시간 구조 보존 |
| [Learning to Refuse: Refusal-Aware Reinforcement Fine-Tuning for Hard-Irrelevant Queries in Video Temporal Grounding](https://openaccess.thecvf.com/content/CVPR2026/html/Lee_Learning_to_Refuse_Refusal-Aware_Reinforcement_Fine-Tuning_for_Hard-Irrelevant_Queries_in_CVPR_2026_paper.html) | CVPR | 정답이 없는 질의와 잘못된 구간 예측 거절 |
| [Towards One-to-Many Temporal Grounding](https://icml.cc/virtual/2026/poster/62300) | ICML | 한 질의의 여러 정답 구간 |
| [Conditional Multi-Event Temporal Grounding in Long-Form Video](https://neurips.cc/virtual/2026/poster/139151) | NeurIPS | 조건부 다중 이벤트와 복잡한 구간 검색 |
| [TVHighlights: LLM-Guided Human-Free Collaborative Training for Video Highlight Detection in Movies and TV Dramas](https://openaccess.thecvf.com/content/CVPR2026/html/Qiu_TVHighlights_LLM-Guided_Human-Free_Collaborative_Training_for_Video_Highlight_Detection_in_CVPR_2026_paper.html) | CVPR | 영화·드라마의 서사형 하이라이트 |
| [TRINITY: A Multi-Perspective Benchmark for Personal-Style Video Highlight Detection](https://eccv.ecva.net/virtual/2026/poster/5563) | ECCV | 개인 영상과 다관점 하이라이트 평가 |
| [ChronusOmni: Improving Time Awareness of Omni-Modal Large Language Models](https://eccv.ecva.net/virtual/2026/poster/4007) | ECCV | 오디오와 시각 사건을 함께 정렬 |
| [A Survey on Video Temporal Grounding With Multimodal Large Language Model](https://ieeexplore.ieee.org/document/11184436/) | TPAMI | 연구 계보와 과제·평가 체계 |

## 2026년의 주요 연구 방향

질의와 배경의 정렬 및 시간 경계 설계를 세밀하게 개선하는 흐름과, MLLM의 시간 표현·강화학습·자기수정·증거 선택을 설계하는 흐름이 함께 나타난다. TimeLens는 주석과 평가의 신뢰성, Beyond Caption-Based Queries는 검색 질의의 현실성, Learning to Refuse는 정답이 없는 질의를 다뤄 기존 성능 수치가 설명하지 못하는 조건을 확장한다.

One-to-many, 다중 이벤트, composed query, corpus-level retrieval은 단일 영상·단일 구간 가정을 완화한다. TVHighlights·TRINITY·시청각 HD는 중요도를 정의하는 문맥과 사용자 관점이 달라지는 사례다. ChronusOmni와 근거 VideoQA는 시간 위치를 시각 정보만으로 판단하는 설정을 넘어선다.

## 제목에 정확한 세 키워드가 없는 직접 관련 논문

VTG·MR·HD라는 정확한 제목 표현이 없어도 핵심 과제에 직접 해당하는 항목이다. 아래 행은 직접 관련 목록의 재배열이며 추가 논문 수로 합산하지 않는다.

| ID | 논문 | Venue | 과제 |
|---|---|---|---|
| D004 | [HERO: Hierarchical Embedding-Refinement for Open-Vocabulary Temporal Sentence Grounding in Videos](https://openaccess.thecvf.com/content/CVPR2026/html/Han_HERO_Hierarchical_Embedding-Refinement_for_Open-Vocabulary_Temporal_Sentence_Grounding_in_Videos_CVPR_2026_paper.html) | CVPR | TSGV·오픈 어휘 |
| D011 | [ChronusOmni: Improving Time Awareness of Omni-Modal Large Language Models](https://eccv.ecva.net/virtual/2026/poster/4007) | ECCV | 시청각 VTG |
| D015 | [EgoExo-Con: Exploring View-Invariant Video Temporal Understanding](https://eccv.ecva.net/virtual/2026/poster/3203) | ECCV | VTG·평가·다중시점 |
| D016 | [ForeSea: AI Forensic Search with Multi-modal Queries for Video Surveillance](https://eccv.ecva.net/virtual/2026/poster/3832) | ECCV | VCMR·다중모달 질의 |
| D021 | [Test-time Counterfactual Calibration for Hallucination-Resistant Temporal Grounding](https://eccv.ecva.net/virtual/2026/poster/3576) | ECCV | VTG·거절 |
| D023 | [VideoSearch-R1: Iterative Video Retrieval and Reasoning via Soft Query Refinement](https://eccv.ecva.net/virtual/2026/poster/5813) | ECCV | VCMR |
| D025 | [Conditional Multi-Event Temporal Grounding in Long-Form Video](https://neurips.cc/virtual/2026/poster/139151) | NeurIPS | VTG·다중 이벤트 |
| D029 | [CACR: Reinforcing Temporal Answer Grounding in Instructional Video via Candidate-Aware Causal Reasoning](https://icml.cc/virtual/2026/poster/65882) | ICML | Temporal Answer Grounding·TAGV |
| D032 | [Towards One-to-Many Temporal Grounding](https://icml.cc/virtual/2026/poster/62300) | ICML | VTG·다중 구간 |
| D033 | [Video-OPD: Efficient Post-Training of Multimodal Large Language Models for Temporal Video Grounding via On-Policy Distillation](https://icml.cc/virtual/2026/poster/63325) | ICML | TVG·증류 |
| D034 | [VideoTemp-o3: Harmonizing Temporal Grounding and Video Understanding in Agentic Thinking-with-Videos](https://icml.cc/virtual/2026/poster/65425) | ICML | VTG·VideoQA |
| D039 | [Divid: Disentangled Spatial-Temporal Modeling within LLMs for Temporally Grounded Video Understanding](https://iclr.cc/virtual/2026/poster/10007536) | ICLR | VTG·Grounded VideoQA |
| D041 | [Invert4TVG: A Temporal Video Grounding Framework with Inversion Tasks Preserving Action Understanding Ability](https://iclr.cc/virtual/2026/poster/10009591) | ICLR | TVG·강화학습 |
| D042 | [Measure Twice, Cut Once: A Semantic-Oriented Approach to Video Temporal Localization with Video LLMs](https://iclr.cc/virtual/2026/poster/10008438) | ICLR | Temporal Video Localization·VTG |
| D043 | [VideoMind: A Chain-of-LoRA Agent for Temporal-Grounded Video Reasoning](https://iclr.cc/virtual/2026/poster/10011501) | ICLR | VTG·Grounded VideoQA |
| D047 | [ELASTIC-V: Reconstructing Spatiotemporal Fidelity via Saliency Compression and Elastic Encoding](https://2026.acmmm.org/site/technical-programme.html) | ACM MM | VTG·긴 영상 |
| D048 | [HuRe-NLQ: Exploring Human-centric Representation for Natural Language Query](https://2026.acmmm.org/site/technical-programme.html) | ACM MM | VTG·egocentric NLQ |
| D055 | [MUSEG: Reinforcing Video Temporal Understanding via Timestamp-Aware Multi-Segment Grounding](https://aclanthology.org/2026.acl-long.1644/) | ACL | VTG·다중 구간·RL |
| D056 | [ViLL-E: Video LLM Embeddings for Retrieval](https://aclanthology.org/2026.acl-long.2003/) | ACL | MR·temporal localization·embedding |
| D057 | [Cultural Moment Benchmark: Evaluating Video Cultural Reasoning and Grounding in Southeast Asia](https://aclanthology.org/2026.emnlp-main.1913/) | EMNLP | 문화 맥락·VTG benchmark |
| D058 | [Natural-Language Temporal Grounding in Hour-Long Videos is a Search Problem: A Benchmark and Empirical Decomposition](https://aclanthology.org/2026.emnlp-main.2112/) | EMNLP | VTG·hour-long benchmark |
| D059 | [Task-Oriented Moment Localization for Long Video Understanding with Near-Second Coverage](https://aclanthology.org/2026.emnlp-main.2144/) | EMNLP | VTG·task-oriented localization |
| D060 | [A Multi-Granularity Game-Theoretic Approach to Weakly Supervised Temporal Article Grounding](https://doi.org/10.1145/3805712.3809835) | SIGIR | temporal article grounding·약지도 |
| D066 | [TimeRefine: Temporal Grounding with Time Refining Video LLM](https://openaccess.thecvf.com/content/WACV2026/html/Wang_TimeRefine_Temporal_Grounding_with_Time_Refining_Video_LLM_WACV_2026_paper.html) | WACV | VTG·경계 정련 |
| D077 | [Momentor++: Advancing Video Large Language Models With Fine-Grained Long Video Reasoning](https://ieeexplore.ieee.org/document/11359544/) | TPAMI | VTG·장영상·토큰 압축 |
| D078 | [Collaborative Temporal Consistency Learning for Point-supervised Natural Language Video Localization](https://link.springer.com/10.1007/s11263-026-02777-4) | IJCV | NLVL·점 지도 |
| D082 | [DiffLabel: Robust Pseudo Label Generation for Semi-Supervised Temporal Language Grounding](https://doi.org/10.1109/tmm.2026.3694564) | TMM | TSG·반지도 |
| D083 | [Dual-Branch Collaborative Implicit-Explicit Mutual Learning for Weakly Supervised Video-Sentence Retrieval and Grounding](https://ieeexplore.ieee.org/document/11370235/) | TMM | VTG |
| D084 | [Dynamic Graph-Enhanced Event Refinement for Temporal Sentence Grounding of Micro-Moments](https://ieeexplore.ieee.org/document/11533475/) | TMM | TSG·짧은 구간 |
| D085 | [EFIN: A Novel Enhanced Feature Interaction Network for Temporal Sentence Grounding in Videos](https://ieeexplore.ieee.org/document/11353447/) | TMM | TSG |
| D086 | [Finding Optimal Video Moment Without Training: Gaussian Boundary Optimization for Weakly Supervised Video Grounding](https://ieeexplore.ieee.org/document/11442702/) | TMM | VTG·약지도·학습 없음 |
| D087 | [From a Glance to a Boundary: Uncertainty-Aware Distillation for Glance-Supervised Video Moment Localization](https://ieeexplore.ieee.org/document/11482501/) | TMM | MR |
| D088 | [Generalizing Beyond Patterns: Dynamic Moment Query Recalibrating for Out-of-Distribution Video Temporal Localization](https://ieeexplore.ieee.org/document/11481791/) | TMM | MR |
| D090 | [Hybrid Debiasing Transformer With Adaptive Regularization for Video Moment Localization](https://ieeexplore.ieee.org/document/11359087/) | TMM | MR |
| D096 | [Weakly Semi-Supervised Temporal Sentence Grounding in Videos With Point Annotations](https://ieeexplore.ieee.org/document/11329479/) | TMM | TSG·점 지도·반지도 |
| D097 | [Annotation-Efficient Hybrid Learning for Temporal Sentence Grounding](https://ieeexplore.ieee.org/document/11142369/) | TCSVT | TSG·주석 효율 |
| D099 | [FedTVG: Personalized Federated Temporal Video Grounding over Heterogeneous Data](https://ieeexplore.ieee.org/document/11670517/) | TCSVT | VTG |
| D102 | [Time-Perception-Enhanced Video Grounding Framework With Density-Aware Position Encoding](https://ieeexplore.ieee.org/document/11589393/) | TCSVT | VTG |
| D104 | [VideoExpert: Augmented LLM for Temporal-Sensitive Video Understanding](https://ieeexplore.ieee.org/document/11348931/) | TCSVT | VTG·HD·MLLM |
| D106 | [A Reciprocal Interaction Framework for Collaborative Temporal Grounding and Question Answering in Egocentric Videos](https://dl.acm.org/doi/10.1145/3820781) | TOMM | VTG·QA·일인칭 |
| D111 | [Understanding complex queries: Multi-query comprehension network for temporal sentence grounding](https://linkinghub.elsevier.com/retrieve/pii/S0957417426012595) | Expert Systems with Applications | TSG·복합 질의 |
| D113 | [LOGA: A multimodal benchmark and audio-visual fusion baseline for long-form mobile game highlight localization](https://linkinghub.elsevier.com/retrieve/pii/S156625352600713X) | Information Fusion | HD·데이터·게임 |
| D115 | [Length matters: Length-Aware Transformer for temporal sentence grounding](https://link.springer.com/10.1007/s13042-026-03008-5) | International Journal of Machine Learning and Cybernetics | TSG |
| D117 | [GASE: Generalized adaptive static enhancement for temporal sentence grounding](https://linkinghub.elsevier.com/retrieve/pii/S0950705126005824) | Knowledge-Based Systems | TSG·일반화 |
| D118 | [Distinguishing semantically similar queries in temporal video grounding via LLM-generated query](https://link.springer.com/10.1007/s00530-025-02147-z) | Multimedia Systems | VTG |
| D119 | [Multimodal-guided mixture-of-experts bias removal strategy for natural language video localization](https://link.springer.com/10.1007/s00530-025-02120-w) | Multimedia Systems | VTG |
| D122 | [Single-frame supervision for temporal video anomaly grounding](https://linkinghub.elsevier.com/retrieve/pii/S0925231225030188) | Neurocomputing | VTG·이상 이벤트·점 지도 |
| D125 | [SNEAK: Synonymous Sentences-Aware Adversarial Attack on Natural Language Video Localization](https://dl.acm.org/doi/10.1145/3815168) | TIST | NLVL·강건성 |

## 직접 관련 전체 목록


### CVPR

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D001 | [Beyond Caption-Based Queries in Video Moment Retrieval](https://openaccess.thecvf.com/content/CVPR2026/html/Pujol-Perich_Beyond_Caption-Based_Queries_in_Video_Moment_Retrieval_CVPR_2026_paper.html). Main · MR·다중 구간 | 캡션형 질의와 실제 검색 질의의 차이 및 decoder query collapse를 분석. | 실제 사용자의 짧고 덜 구체적인 질의와 다중 정답 평가. 초록·출판 메타데이터 |
| D002 | [CVA: Context-aware Video-text Alignment for Video Temporal Grounding](https://openaccess.thecvf.com/content/CVPR2026/html/Moon_CVA_Context-aware_Video-text_Alignment_for_Video_Temporal_Grounding_CVPR_2026_paper.html). Main · VTG·MR | 질의와 무관한 배경을 바꾸는 증강, 경계 대조학습, 다중 스케일 정렬. | 배경 편향과 false negative를 줄이는 정렬 설계. 초록·출판 메타데이터 |
| D003 | [GroundVTS: Visual Token Sampling in Multimodal Large Language Models for Video Temporal Grounding](https://openaccess.thecvf.com/content/CVPR2026/html/Fan_GroundVTS_Visual_Token_Sampling_in_Multimodal_Large_Language_Models_for_CVPR_2026_paper.html). Main · VTG·MR·HD | 질의로 시각 토큰을 고르고 비균일 입력에 점진적으로 적응. | MR과 HD를 함께 평가한 토큰 샘플링. 초록·출판 메타데이터 |
| D004 | [HERO: Hierarchical Embedding-Refinement for Open-Vocabulary Temporal Sentence Grounding in Videos](https://openaccess.thecvf.com/content/CVPR2026/html/Han_HERO_Hierarchical_Embedding-Refinement_for_Open-Vocabulary_Temporal_Sentence_Grounding_in_Videos_CVPR_2026_paper.html). Main · TSGV·오픈 어휘 | Charades-OV·ActivityNet-OV와 계층적 언어 임베딩 정렬. | VTG라는 약어 대신 TSGV로 다룬 직접 관련 과제. 초록·출판 메타데이터 |
| D005 | [HieraMamba: Video Temporal Grounding via Hierarchical Anchor-Mamba Pooling](https://openaccess.thecvf.com/content/CVPR2026/html/An_HieraMamba_Video_Temporal_Grounding_via_Hierarchical_Anchor-Mamba_Pooling_CVPR_2026_paper.html). Main · VTG·긴 영상 | Anchor-MambaPooling과 계층 구조로 시간 해상도를 보존. | Ego4D-NLQ·MAD·TACoS 등 긴 영상의 정밀 구간 찾기. 초록·출판 메타데이터 |
| D006 | [Learning to Refuse: Refusal-Aware Reinforcement Fine-Tuning for Hard-Irrelevant Queries in Video Temporal Grounding](https://openaccess.thecvf.com/content/CVPR2026/html/Lee_Learning_to_Refuse_Refusal-Aware_Reinforcement_Fine-Tuning_for_Hard-Irrelevant_Queries_in_CVPR_2026_paper.html). Main · VTG·없는 이벤트 | 어렵지만 실제로 무관한 질의를 거절하는 RA-RFT와 HI-VTG. | 관련 구간이 없을 때도 시간을 만들어 내는 문제. 초록·출판 메타데이터 |
| D007 | [OmniVTG: A Large-Scale Dataset and Training Paradigm for Open-World Video Temporal Grounding](https://openaccess.thecvf.com/content/CVPR2026/html/Zheng_OmniVTG_A_Large-Scale_Dataset_and_Training_Paradigm_for_Open-World_Video_CVPR_2026_paper.html). Main · VTG·오픈월드 | 어휘 범위를 확장한 데이터와 예측–성찰–수정 학습. | 희귀 개념·새로운 질의에 대한 일반화. 초록·출판 메타데이터 |
| D008 | [T2SGrid: Temporal-to-Spatial Gridification for Video Temporal Grounding](https://openaccess.thecvf.com/content/CVPR2026/html/Guo_T2SGrid_Temporal-to-Spatial_Gridification_for_Video_Temporal_Grounding_CVPR_2026_paper.html). Main · VTG | 시간 순서의 프레임을 2D grid 이미지로 배치해 시간 정보를 공간적으로 표현. | MLLM의 시간 표현과 입력 구조 설계. 초록·출판 메타데이터 |
| D009 | [TimeLens: Rethinking Video Temporal Grounding with Multimodal LLMs](https://openaccess.thecvf.com/content/CVPR2026/html/Zhang_TimeLens_Rethinking_Video_Temporal_Grounding_with_Multimodal_LLMs_CVPR_2026_paper.html). Main · VTG·벤치마크 | 재주석 평가셋·학습셋과 시간 표현 및 RLVR 학습법을 체계적으로 비교. | 평가 신뢰성과 학습 데이터 품질을 먼저 점검. 초록·출판 메타데이터 |
| D010 | [TVHighlights: LLM-Guided Human-Free Collaborative Training for Video Highlight Detection in Movies and TV Dramas](https://openaccess.thecvf.com/content/CVPR2026/html/Qiu_TVHighlights_LLM-Guided_Human-Free_Collaborative_Training_for_Video_Highlight_Detection_in_CVPR_2026_paper.html). Main · HD | 영화·드라마용 TVHighlights 데이터와 LLM–경량 모델의 반복 협력 학습. | 스포츠·짧은 클립을 넘어 서사형 콘텐츠의 하이라이트. 초록·출판 메타데이터 |

### ECCV

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D011 | [ChronusOmni: Improving Time Awareness of Omni-Modal Large Language Models](https://eccv.ecva.net/virtual/2026/poster/4007). Main · 시청각 VTG | 시각·오디오·텍스트 타임스탬프를 함께 정렬하고 명시적·암묵적 시청각 temporal grounding을 학습한다. ChronusAV 데이터셋을 제시한다. | 영상만 보는 VTG를 발화와 시각 사건의 시간 대응으로 확장한다. 초록·출판 메타데이터 |
| D012 | [DART: Difficulty-Adaptive Routing for Zero-Shot Video Temporal Grounding](https://eccv.ecva.net/virtual/2026/poster/4030). Main · VTG·제로샷 | DPP로 근거 프레임과 난도를 추정하고 빠른 경로·구조적 추론 경로를 선택. | 질의 난도별 추론 비용과 정확도의 균형. 초록·출판 메타데이터 |
| D013 | [DE2TR: Dual Evidence Detection Transformer for Video Temporal Grounding](https://eccv.ecva.net/virtual/2026/poster/5412). Main · VTG | 전역 의미와 국소 경계 단서를 분리한 두 갈래 decoder 및 경계 증강. | 의미 일치와 경계 정밀도를 분리해 설계. 초록·출판 메타데이터 |
| D014 | [Decoupling Moment from Event for Video Temporal Grounding](https://eccv.ecva.net/virtual/2026/poster/4663). Main · VTG·MR | ME-DETR: 전체 event와 그 안의 의미 있는 moment에 다른 query 역할을 부여. | one-to-one matching이 부분 이벤트를 음성으로 누르는 문제. 초록·출판 메타데이터 |
| D015 | [EgoExo-Con: Exploring View-Invariant Video Temporal Understanding](https://eccv.ecva.net/virtual/2026/poster/3203). Main · VTG·평가·다중시점 | 동일 이벤트의 동기화된 1인칭·3인칭 영상에서 시간 검증과 구간 grounding의 정답성 및 일관성을 평가하고 View-GRPO를 제안한다. | 단일 시점 성능만으로 드러나지 않는 시간 추론의 불일치를 점검한다. 초록·출판 메타데이터 |
| D016 | [ForeSea: AI Forensic Search with Multi-modal Queries for Video Surveillance](https://eccv.ecva.net/virtual/2026/poster/3832). Main · VCMR·다중모달 질의 | 이미지와 텍스트 질의로 장시간 다중 카메라 감시 영상의 사건을 검색하고 시간을 찾는다. ForeSeaQA와 추적·검색·추론 파이프라인을 제시한다. | 텍스트 단독 질의를 넘는 실제 검색과 시간 구간 평가를 비교한다. 초록·출판 메타데이터 |
| D017 | [Keeping the Evidence Chain: Semantic Evidence Allocation for Training-Free Token Pruning in Video Temporal Grounding](https://eccv.ecva.net/virtual/2026/poster/4438). Main · VTG·효율화 | SemVID: 객체·동작·문맥 토큰을 나누어 경계 근거와 프레임 간 연결을 보존. | 일반 VideoQA용 pruning을 VTG에 적용할 때의 성능 저하. 초록·출판 메타데이터 |
| D018 | [Mitigating Modality and Language-Style Gaps for Zero-Shot Video Moment Retrieval](https://eccv.ecva.net/virtual/2026/poster/5215). Main · MR·제로샷 | Self-SiMS: 영상 내부 자기유사도로 후보를 만들고 MLLM으로 질의 정렬. | 질의–프레임·캡션 유사도의 모달리티·문체 차이에 대한 대안. 초록·출판 메타데이터 |
| D019 | [SE-DETR: Explicit Semantic Exploration for Generalizability and Distinguishability in Video Temporal Grounding](https://eccv.ecva.net/virtual/2026/poster/5708). Main · VTG·MR·HD | 개념 수준 의미 proxy와 temporal sparsity로 중요한 의미를 강조. | 영상 간 일반화 및 같은 영상 안의 구간 구별. 초록·출판 메타데이터 |
| D020 | [TAR: Temporal Anchor-Constrained Reasoning for Video Temporal Grounding](https://eccv.ecva.net/virtual/2026/poster/4107). Main · VTG·추론 | CoT 중간에 T-anchor를 두어 시각 근거와 시간 예측을 반복 점검. | 최종 IoU만 보상할 때 생기는 근거 없는 추론. 초록·출판 메타데이터 |
| D021 | [Test-time Counterfactual Calibration for Hallucination-Resistant Temporal Grounding](https://eccv.ecva.net/virtual/2026/poster/3576). Main · VTG·거절 | HRVTG: 반사실 probe로 추론 시점의 거절 경계를 보정. | 없는 이벤트 거절과 실제 이벤트 구간 정확도를 분리 평가. 초록·출판 메타데이터 |
| D022 | [TRINITY: A Multi-Perspective Benchmark for Personal-Style Video Highlight Detection](https://eccv.ecva.net/virtual/2026/poster/5563). Main · HD·개인 영상 | 하이라이트를 Event·Emotion·Nature 관점으로 나눈 데이터와 다중 branch. | 사람마다 다르게 느끼는 개인 영상의 중요도. 초록·출판 메타데이터 |
| D023 | [VideoSearch-R1: Iterative Video Retrieval and Reasoning via Soft Query Refinement](https://eccv.ecva.net/virtual/2026/poster/5813). Main · VCMR | 검색 질의를 연속 잠재 공간에서 수정하는 Soft Query Refinement와 다회 검색·추론을 GRPO로 학습한다. | 주어진 단일 영상 가정을 넘어 영상 검색 실패와 구간 grounding을 함께 다룬다. 초록·출판 메타데이터 |

### NeurIPS

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D024 | [A Training-Free Video Moment Retrieval Framework via Selection from Multiple Visual Prompts](https://neurips.cc/virtual/2026/poster/149512). 세부 트랙 미확인 · MR·학습 없음 | 이벤트 분할·객체 검출·keyframe 표식의 예측 중 신뢰할 결과를 선택. | 여러 시각 prompt를 단순히 합치는 대신 예측을 선택. 초록·출판 메타데이터 |
| D025 | [Conditional Multi-Event Temporal Grounding in Long-Form Video](https://neurips.cc/virtual/2026/poster/139151). 세부 트랙 미확인 · VTG·다중 이벤트 | CoMET-Bench·CoMET-Agent: 시간·공간 조건에 맞는 모든 이벤트와 빈 결과를 평가. | 단일 구간을 넘어 조건부 검색·개수 세기·거절을 통합. 초록·출판 메타데이터 |
| D026 | [EVIDENT: Routing MLLM Adaptation through Entity-Grounded Visual Evidence for Cross-Domain Video Temporal Grounding](https://neurips.cc/virtual/2026/poster/150339). 세부 트랙 미확인 · VTG·도메인 전이 | entity bottleneck·distillation·evidence gating으로 적응을 객체 근거에 연결. | 학습 데이터 shortcut보다 시각 근거에 의존하는 전이. 초록·출판 메타데이터 |
| D027 | [EvoGround: Self-Evolving Video Agents for Video Temporal Grounding](https://neurips.cc/virtual/2026/poster/153727). 세부 트랙 미확인 · VTG·무라벨 | proposer와 solver가 원시 영상의 질의–구간을 함께 생성·학습. | 수동 시간 주석의 비용을 줄이는 자기 개선. 초록·출판 메타데이터 |
| D028 | [QB-Highlights: Quality-Guided Budgeted Highlight Detection in Videos with Dense Query-Relevant Moments](https://neurips.cc/virtual/2026/poster/154472). 세부 트랙 미확인 · HD·길이 제약 | 전자상거래 라이브 영상에서 질·다양성·총 길이를 함께 평가. | 중복 장면이 많은 영상에서 제한된 길이의 하이라이트 구성. 초록·출판 메타데이터 |

### ICML

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D029 | [CACR: Reinforcing Temporal Answer Grounding in Instructional Video via Candidate-Aware Causal Reasoning](https://icml.cc/virtual/2026/poster/65882). Main Conference · Temporal Answer Grounding·TAGV | CACR: VLP 기반 후보 구간 선택 후 rejection reward와 GRPO로 질문에 답하는 구간을 추론. | VTG라는 이름을 쓰지 않는 자연어 질문 기반 직접 시간 구간 검색. 초록·출판 메타데이터 |
| D030 | [Foresee-to-Ground: From Predictive Temporal Perception to Evidence-Driven Reasoning for Video Temporal Grounding](https://icml.cc/virtual/2026/poster/64604). Main Conference · VTG·경계·근거 | F2G: 후보 event의 근거 pool을 만들고 Identify-then-Measure 수행. | 이벤트 선택과 정확한 경계 측정을 분리하는 설계. 초록·출판 메타데이터 |
| D031 | [Temporal-Aware Reasoning Optimization for Video Temporal Grounding](https://icml.cc/virtual/2026/poster/61976). Main Conference · VTG·추론·강화학습 | TaRO: 시간 정보가 있는 추론을 구성하고 temporal-sensitivity reward로 평가. | 최종 답의 정답 여부를 넘어 추론이 실제 시간 근거를 쓰는지 점검. 초록·출판 메타데이터 |
| D032 | [Towards One-to-Many Temporal Grounding](https://icml.cc/virtual/2026/poster/62300). Main Conference · VTG·다중 구간 | OMTG benchmark·56K 데이터와 개수·정밀도·완전성을 고려한 보상. | 한 질의에 여러 떨어진 정답 구간을 찾는 평가. 초록·출판 메타데이터 |
| D033 | [Video-OPD: Efficient Post-Training of Multimodal Large Language Models for Temporal Video Grounding via On-Policy Distillation](https://icml.cc/virtual/2026/poster/63325). Main Conference · TVG·증류 | on-policy 샘플에 교사의 token별 학습 신호와 disagreement curriculum 적용. | GRPO의 sparse reward와 후학습 계산 비용에 대한 대안. 초록·출판 메타데이터 |
| D034 | [VideoTemp-o3: Harmonizing Temporal Grounding and Video Understanding in Agentic Thinking-with-Videos](https://icml.cc/virtual/2026/poster/65425). Main Conference · VTG·VideoQA | localize–clip–answer를 공동 학습하고 잘못된 localization을 재수정. | 구간 검색을 긴 영상 QA의 동작으로 결합. 초록·출판 메타데이터 |

### AAAI

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D035 | [Adaptive Evidential Learning for Temporal-Semantic Robustness in Moment Retrieval](https://ojs.aaai.org/index.php/AAAI/article/view/37414). Main Conference · MR·불확실성 | DEMR: 모달리티 불균형과 불확실성 정규화의 편향을 보정. | 분포 이동과 어려운 구간에서의 불확실성 추정. 초록·출판 메타데이터. 온라인 2026-03-14 |
| D036 | [GranAlign: Granularity-Aware Alignment Framework for Zero-shot Video Moment Retrieval](https://ojs.aaai.org/index.php/AAAI/article/view/37444). Main Conference · MR·제로샷 | 질의 재작성과 질의 기반 캡션으로 의미 해상도를 맞춤. | 추가 학습 없이 coarse/fine 의미 불일치 해결. 초록·출판 메타데이터. 온라인 2026-03-14 |
| D037 | [Object-Centric Framework for Video Moment Retrieval](https://ojs.aaai.org/index.php/AAAI/article/view/37609). Main Conference · MR·객체 중심 | 장면 그래프와 relational tracklet transformer로 객체의 상태 변화를 모델링. | 객체·상호작용·상태 변화가 중요한 질의. 초록·출판 메타데이터. 온라인 2026-03-14 |
| D038 | [See, Rank, and Filter: Important Word-Aware Clip Filtering via Scene Understanding for Moment Retrieval and Highlight Detection](https://ojs.aaai.org/index.php/AAAI/article/view/37516). Main Conference · MR·HD | 질의의 중요한 단어를 찾아 장면 이해와 clip ranking에 반영. | 질의 전체를 하나의 벡터로 처리할 때 놓치는 단어별 중요도. 초록·출판 메타데이터. 온라인 2026-03-14 |

### ICLR

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D039 | [Divid: Disentangled Spatial-Temporal Modeling within LLMs for Temporally Grounded Video Understanding](https://iclr.cc/virtual/2026/poster/10007536). Main Conference · VTG·Grounded VideoQA | LLM 내부의 시간·공간 branch를 분리하고 질의에 따라 결합. | 긴 영상의 시간 정렬과 고해상도 시각 단서를 효율적으로 결합. 초록·출판 메타데이터 |
| D040 | [HiTeA: Hierarchical Temporal Alignment for Training-Free Long-Video Temporal Grounding](https://iclr.cc/virtual/2026/poster/10006820). Main Conference · VTG·긴 영상·학습 없음 | event–scene–action의 계층으로 질의와 맞는 시간 해상도를 선택. | 긴 영상에서 학습 없는 계층적 구간 검색. 초록·출판 메타데이터 |
| D041 | [Invert4TVG: A Temporal Video Grounding Framework with Inversion Tasks Preserving Action Understanding Ability](https://iclr.cc/virtual/2026/poster/10009591). Main Conference · TVG·강화학습 | 동사 완성·행동 인식·설명 생성의 역방향 보조 과제를 TVG와 함께 학습. | IoU 최적화가 행동 이해를 훼손하는 문제. 초록·출판 메타데이터 |
| D042 | [Measure Twice, Cut Once: A Semantic-Oriented Approach to Video Temporal Localization with Video LLMs](https://iclr.cc/virtual/2026/poster/10008438). Main Conference · Temporal Video Localization·VTG | MeCo: 숫자 timestamp 생성 대신 구조 token·질의 중심 caption·대조학습으로 타깃 구간을 복원. | 시간값 생성의 한계를 의미 기반 구간 분할로 우회하는 설계. 초록·출판 메타데이터 |
| D043 | [VideoMind: A Chain-of-LoRA Agent for Temporal-Grounded Video Reasoning](https://iclr.cc/virtual/2026/poster/10011501). Main Conference · VTG·Grounded VideoQA | planner·grounder·verifier·answerer를 Chain-of-LoRA로 전환하는 시간 근거 기반 영상 에이전트. | 구간 검색·검증·질문 응답을 역할별로 분리한 직접 VTG 기준선. 초록·출판 메타데이터 |

### ACM MM

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D044 | [ACE-ing Video Corpus Moment Retrieval: An Automated Dataset Construction and Unified Retrieval-Localization Framework](https://2026.acmmm.org/site/technical-programme.html). Main Track · VCMR·자동 데이터·SegRe | ACE: 자동 VCMR 데이터 구축과 검색·localization 통합 모델. | 대규모 corpus annotation 비용과 검색 효율. 초록·출판 메타데이터 |
| D045 | [Beyond Self-Contained Queries: A Benchmark and STREAM Framework for Composed Video Moment Retrieval](https://2026.acmmm.org/site/technical-programme.html). Main Track · MR·composed query | STREAM: 참조 이미지와 수정 문장으로 목표 구간을 찾는 C-VMR. | 정적인 캡션형 질의를 실제 구성적 검색으로 확장. 초록·출판 메타데이터 |
| D046 | [Dynamic Masked Mixture-of-Experts with Sparse-Constrained Reinforcement Learning for Video Temporal Grounding](https://2026.acmmm.org/site/technical-programme.html). Main Track · VTG·HD·MoE·RL | DSMoE: 동적 masked expert와 sparse-constrained RL로 temporal grounding. | 질의·문맥별 전문가 분배와 안정적인 masking. 초록·출판 메타데이터 |
| D047 | [ELASTIC-V: Reconstructing Spatiotemporal Fidelity via Saliency Compression and Elastic Encoding](https://2026.acmmm.org/site/technical-programme.html). Main Track · VTG·긴 영상 | ELASTIC-V: saliency 압축과 실제 시간을 보존하는 elastic positional encoding. | 압축 과정이 시간 경계·물리적 간격을 왜곡하는 문제. 초록·출판 메타데이터 |
| D048 | [HuRe-NLQ: Exploring Human-centric Representation for Natural Language Query](https://2026.acmmm.org/site/technical-programme.html). Main Track · VTG·egocentric NLQ | 시선·손-물체 상호작용으로 사람의 의도와 행동을 표현하고 sub-second 구간에 soft-positive anchor를 부여. | 일상 활동의 행위 주체·상호작용 표현을 비교. 초록·출판 메타데이터 |
| D049 | [ID-VTG: Image-Disambiguated Video Temporal Grounding](https://2026.acmmm.org/site/technical-programme.html). Main Track · VTG·이미지+텍스트 질의 | ID-VTG: 참조 이미지가 비슷한 객체·이벤트를 구별하도록 조건화. | 문장만으로 구분하기 어려운 외형 속성을 포함하는 검색. 초록·출판 메타데이터 |
| D050 | [Learning with Temporal Coordinate Priors for Video Moment Retrieval](https://2026.acmmm.org/site/technical-programme.html). Main Track · MR·temporal coordinate | LTCP: event 의미로 proposal map을 초기화하고 축별 경계 관계를 모델링. | 동일 시작/끝 경계를 공유하는 proposal의 시간 구조. 초록·출판 메타데이터 |
| D051 | [MASRA: MLLM-Assisted Semantic-Relational Consistent Alignment for Video Temporal Grounding](https://2026.acmmm.org/site/technical-programme.html). Main Track · VTG·alignment | MLLM이 만든 event·clip 텍스트 prior로 학습 때 의미·관계 정렬. | 추론 시 MLLM 비용 없이 semantic prior를 주입. 초록·출판 메타데이터 |
| D052 | [Retrieving Any Relevant Moments: Benchmark and Models for Generalized Moment Retrieval](https://2026.acmmm.org/site/technical-programme.html). Main Track · MR·다중/빈 정답 | Soccer-GMR: 여러 구간 또는 빈 집합을 반환하는 generalized MR. | 거절·다중 구간 recall·전체 성능을 공동 평가. 초록·출판 메타데이터 |
| D053 | [Subspace Entropic Contrastive Decoding for Faithful Video Temporal Grounding](https://2026.acmmm.org/site/technical-programme.html). Main Track · VTG·추론·hallucination | Subspace Entropic Contrastive Decoding으로 timestamp 생성의 근거성을 보강. | 학습 없이 언어 prior에 끌리는 구간 예측을 교정. 초록·출판 메타데이터 |
| D054 | [SurgScope: A Multi-Type Surgical Benchmark with Prior Knowledge for Long Video Moment Retrieval](https://2026.acmmm.org/site/technical-programme.html). Datasets · MR·긴 수술 영상 | SurgScope: 전문가 구간·사전지식과 redundancy 기반 동적 sampling. | 수술 단계·기구 localization에서 도메인 지식의 효과. 초록·출판 메타데이터 |

### ACL

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D055 | [MUSEG: Reinforcing Video Temporal Understanding via Timestamp-Aware Multi-Segment Grounding](https://aclanthology.org/2026.acl-long.1644/). Main / Long Papers · VTG·다중 구간·RL | 시각적 timestamp를 고려한 다중 구간 grounding과 단계적 보상 학습. | 단일 정답 구간 가정을 확장하는 RL 설계. 초록·출판 메타데이터. 온라인 2026/7 |
| D056 | [ViLL-E: Video LLM Embeddings for Retrieval](https://aclanthology.org/2026.acl-long.2003/). Main / Long Papers · MR·temporal localization·embedding | 생성·대조학습을 결합해 Video-LLM이 검색용 embedding을 출력. | 텍스트 생성과 embedding 검색의 공동 학습을 비교. 초록·출판 메타데이터. 온라인 2026/7 |

### EMNLP

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D057 | [Cultural Moment Benchmark: Evaluating Video Cultural Reasoning and Grounding in Southeast Asia](https://aclanthology.org/2026.emnlp-main.1913/). Main / Long Papers · 문화 맥락·VTG benchmark | 문화 개념의 명명·영상 인식·시작과 끝 localization을 단계별 평가. | 제목에 VTG/MR/HD가 없어도 실제 시간 구간 검색을 평가. 초록·출판 메타데이터. 온라인 2026/10 |
| D058 | [Natural-Language Temporal Grounding in Hour-Long Videos is a Search Problem: A Benchmark and Empirical Decomposition](https://aclanthology.org/2026.emnlp-main.2112/). Main / Long Papers · VTG·hour-long benchmark | ExtremeWhenBench로 긴 영상의 검색 실패와 경계 예측 실패를 분해. | 한 시간 이상 영상에서 retrieve-then-ground 구조를 검토. 초록·출판 메타데이터. 온라인 2026/10 |
| D059 | [Task-Oriented Moment Localization for Long Video Understanding with Near-Second Coverage](https://aclanthology.org/2026.emnlp-main.2144/). Main / Long Papers · VTG·task-oriented localization | EviScan: 구간별 근거 학습과 DualKV·점진적 localization으로 긴 영상을 정밀 탐색. | 유사한 장면과 실제 답변 근거를 구별하는 task-oriented MR. 초록·출판 메타데이터. 온라인 2026/10 |

### SIGIR

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D060 | [A Multi-Granularity Game-Theoretic Approach to Weakly Supervised Temporal Article Grounding](https://doi.org/10.1145/3805712.3809835). Short · temporal article grounding·약지도 | HCN: 문서의 단어·문장·문단과 영상 구간의 계층적 협력을 모델링. | 질의 한 문장에서 여러 문장의 약지도 구간 정렬로 확장. 초록·출판 메타데이터 |
| D061 | [From Interference to Stability: Adversarial Reliability Correction for Video Moment Retrieval with Relevance Feedback](https://doi.org/10.1145/3805712.3809564). Full · MR·거절 | ARROW: semantic adversary와 reliability predictor로 무관한 질의를 거절. | positive-only MR을 실제 검색의 빈 정답으로 확장. 초록·출판 메타데이터 |
| D062 | [Generation-Augmented Video Corpus Moment Retrieval](https://doi.org/10.1145/3805712.3809742). Full · VCMR | Video-GAR: Bi-Mamba와 학습 전용 질의 생성, boundary-aware localization. | 많은 영상에서 관련 구간을 찾는 효율적 corpus 검색. 초록·출판 메타데이터 |

### WACV

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D063 | [MomentMix Augmentation with Length-Aware DETR for Temporally Robust Moment Retrieval](https://openaccess.thecvf.com/content/WACV2026/html/Park_MomentMix_Augmentation_with_Length-Aware_DETR_for_Temporally_Robust_Moment_Retrieval_WACV_2026_paper.html). Main Conference · MR·짧은 구간 | 짧은 moment 증강과 길이별 DETR matching·decoder. | 짧은 정답 구간의 특징 다양성과 위치 편향. 초록·출판 메타데이터. 온라인 2026 |
| D064 | [Saliency-Guided DETR for Moment Retrieval and Highlight Detection](https://openaccess.thecvf.com/content/WACV2026/html/Gordeev_Saliency-Guided_DETR_for_Moment_Retrieval_and_Highlight_Detection_WACV_2026_paper.html). Main Conference · MR·HD | foundation feature 정렬과 saliency 기반 cross attention, hybrid DETR. | MR과 HD의 공동 baseline 비교. 초록·출판 메타데이터. 온라인 2026 |
| D065 | [Test-Time Adaptation for Video Highlight Detection Using Meta-Auxiliary Learning and Cross-Modality Hallucinations](https://openaccess.thecvf.com/content/WACV2026/html/Islam_Test-Time_Adaptation_for_Video_Highlight_Detection_Using_Meta-Auxiliary_Learning_and_WACV_2026_paper.html). Main Conference · HD·test-time adaptation | Highlight-TTA: 영상별 적응을 위한 meta-auxiliary 학습과 cross-modal hallucination. | 개별 테스트 영상의 스타일·오디오 차이에 대응. 초록·출판 메타데이터. 온라인 2026 |
| D066 | [TimeRefine: Temporal Grounding with Time Refining Video LLM](https://openaccess.thecvf.com/content/WACV2026/html/Wang_TimeRefine_Temporal_Grounding_with_Time_Refining_Video_LLM_WACV_2026_paper.html). Main Conference · VTG·경계 정련 | 먼저 대략적 구간을 생성한 뒤 offset 예측을 반복하며 경계를 정련하고, 거리 기반 보조 head로 시간 인식을 학습. | 초기 coarse localization 이후 세밀한 경계 수정. 초록·출판 메타데이터. 온라인 2026 |

### ICASSP

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D067 | [Audio-Visual Feature Fusion for Calibrating Relevance Scores of Video Moment Retrieval](https://cmsworkshops.com/ICASSP2026/view_paper.php?PaperNum=17415). Main Conference · MR·audio-visual·재순위 | LARS: MR이 제안한 구간의 점수를 오디오·영상으로 다시 보정. | 구간 정확도와 relevance score가 어긋나는 문제. 초록·출판 메타데이터 |
| D068 | [Balancing Accuracy and Diversity: Evolving Anchor Matching for Video Temporal Grounding](https://cmsworkshops.com/ICASSP2026/view_paper.php?PaperNum=16795). Main Conference · VTG·DETR matching | 진화하는 anchor와 서로 다른 anchor 선택으로 정확도·예측 다양성을 조절. | DETR의 prediction clustering과 anchor sparsity의 균형. 초록·출판 메타데이터 |
| D069 | [Bidirectional Semantic Enhancement Network for Video Moment Retrieval](https://cmsworkshops.com/ICASSP2026/view_paper.php?PaperNum=5970). Main Conference · MR·cross-modal alignment | 영상·텍스트의 양방향 의미 보강을 제안. 세부 모듈·평가는 원문 추가 확인 필요. | 모달 정렬을 보강하는 비교 후보. 제목·공식 채택 목록 |
| D070 | [D2-DETR: Dual-Sourced Augmentation with Duration-Aware Differential Decoder for Video Temporal Grounding](https://cmsworkshops.com/ICASSP2026/view_paper.php?PaperNum=12753). Main Conference · VTG·증강·길이 | 두 출처의 증강과 duration-aware decoder를 제안. 설명은 공식 제목 기준. | 길이별 구간 예측과 데이터 증강의 비교 후보. 제목·공식 채택 목록 |
| D071 | [HLF: A Hierarchical Localization Framework for Joint Moment Retrieval and Highlight Detection](https://cmsworkshops.com/ICASSP2026/view_paper.php?PaperNum=11925). Main Conference · MR·HD·계층 | MR과 HD를 함께 다루는 계층적 localization framework. 상세 방법·정량 결과 원문 확인 필요. | 공동 MR·HD의 계층 구조 비교 후보. 제목·공식 채택 목록 |
| D072 | [Sounding Highlights: Dual-Pathway Audio Encoders for Audio-Visual Video Highlight Detection](https://cmsworkshops.com/ICASSP2026/view_paper.php?PaperNum=1979). Main Conference · HD·오디오 | DAViHD: 소리의 의미와 spectro-temporal 변화를 두 경로로 학습. | 의미 있는 소리와 짧은 강한 소리의 상보성. 초록·출판 메타데이터 |

### MICCAI

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D073 | [Surgical Video Temporal Grounding](https://papers.miccai.org/miccai-2026/1013-Paper4572.html). Main Conference · VTG·계층·다중 구간 | 수술 단계·기구·action-triplet의 계층적 multi-segment grounding과 read-write procedural memory. | 한 시간 이상의 수술 영상에서 chunk 사이 문맥을 유지. 공식 목록·출판 메타데이터. 출판연도 2027. 온라인 2026-09-25 |

### TPAMI

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D074 | [A Survey on Video Temporal Grounding With Multimodal Large Language Model](https://ieeexplore.ieee.org/document/11184436/). 미확인 · VTG·서베이 | MLLM의 역할·학습 방식·영상 특징 처리라는 축으로 VTG를 분류하는 서베이. | MLLM 기반 VTG의 연구 구도·데이터·평가 프로토콜 파악. 초록·출판 메타데이터 |
| D075 | [DAAN: Mitigating Information Asymmetries for Point-Supervised Video Moment Retrieval](https://ieeexplore.ieee.org/document/11733975/). 미확인 · MR·점 지도 | 점 주석의 위치 불확실성과 구간 길이 불확실성을 각각 다루는 DAAN. | 저비용 점 주석에서 위치·길이 정보를 복원하는 방식 비교. 초록·출판 메타데이터. 온라인 2026-10-13 |
| D076 | [Knowledge Diffusion-Based Adaptive Alignment With Hierarchical Context for Video Temporal Grounding](https://ieeexplore.ieee.org/document/11523133/). 미확인 · VTG | 제목상 계층적 문맥과 지식 확산 기반의 적응적 정렬을 이용하는 VTG. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |
| D077 | [Momentor++: Advancing Video Large Language Models With Fine-Grained Long Video Reasoning](https://ieeexplore.ieee.org/document/11359544/). 미확인 · VTG·장영상·토큰 압축 | Momentor를 장영상으로 확장하고, 파라미터 없는 시공간 토큰 통합(STTC)으로 세밀한 영상 정보를 보존하며 처리량을 줄임. | 제목에 세 키워드가 없지만 세그먼트 수준 이해·localization을 직접 다루는 저널 확장판. 초록·출판 메타데이터 |

### IJCV

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D078 | [Collaborative Temporal Consistency Learning for Point-supervised Natural Language Video Localization](https://link.springer.com/10.1007/s11263-026-02777-4). 미확인 · NLVL·점 지도 | COTEL은 프레임 saliency와 세그먼트 localization의 consistency 학습을 결합하고 계층 대조 정렬을 적용. | 점 supervision에서 프레임·구간 신호의 상호 보완. 초록·출판 메타데이터. 온라인 2026-04-07 |

### TIP

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D079 | [ActPrompt: In-Domain Feature Adaptation via Action Cues for Video Temporal Grounding](https://ieeexplore.ieee.org/document/11433530/). 미확인 · VTG·MR·HD·특징 적응 | 동작 단서를 VLM의 이미지 인코더에 주입하고 시간 문맥을 활용해 다운스트림 VTG에 맞는 특징을 적응시킴. | 사전 추출 특징의 도메인 차이와 정적 객체 편향을 줄이는 설계. 초록·출판 메타데이터 |
| D080 | [An Episode Memory-Guided Dual-Stage Framework for Long-Form Video Temporal Grounding](https://ieeexplore.ieee.org/document/11578177/). 미확인 · VTG·장영상 | 긴 영상에서 활동을 요약한 episode memory를 만든 뒤 질의와 프레임 세부 정보로 시간 경계를 회귀하는 2단계 프레임워크. | 시간 단위의 긴 영상에서 내용에 맞는 메모리 앵커를 생성. 초록·출판 메타데이터 |
| D081 | [Training-Free Video Corpus Moment Retrieval via Synergistic Collaboration and Adaptive Calibration](https://ieeexplore.ieee.org/document/11658824/). 미확인 · MR | 제목상 협업·적응적 보정을 활용하는 training-free corpus moment retrieval. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |

### TMM

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D082 | [DiffLabel: Robust Pseudo Label Generation for Semi-Supervised Temporal Language Grounding](https://doi.org/10.1109/tmm.2026.3694564). 미확인 · TSG·반지도 | 제목상 pseudo label 생성을 다루는 semi-supervised temporal language grounding 연구. 초록·본문의 세부 검토는 미실시. | 기존 검색어 temporal sentence grounding의 동의어 temporal language grounding에서 새로 확인한 직접 관련 논문. 제목·출판 메타데이터 |
| D083 | [Dual-Branch Collaborative Implicit-Explicit Mutual Learning for Weakly Supervised Video-Sentence Retrieval and Grounding](https://ieeexplore.ieee.org/document/11370235/). 미확인 · VTG | 제목상 두 분기의 implicit·explicit 상호학습을 활용한 약지도 영상문장 검색 및 grounding. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |
| D084 | [Dynamic Graph-Enhanced Event Refinement for Temporal Sentence Grounding of Micro-Moments](https://ieeexplore.ieee.org/document/11533475/). 미확인 · TSG·짧은 구간 | 질의와 관련된 이벤트 특징을 골라내고 dynamic graph의 정보 전파를 정련해 매우 짧은 구간을 찾음. | 짧은 micro-moment의 낮은 신호 대 잡음비 대응. 초록·출판 메타데이터 |
| D085 | [EFIN: A Novel Enhanced Feature Interaction Network for Temporal Sentence Grounding in Videos](https://ieeexplore.ieee.org/document/11353447/). 미확인 · TSG | 제목상 특징 간 interaction을 강화하는 temporal sentence grounding network. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |
| D086 | [Finding Optimal Video Moment Without Training: Gaussian Boundary Optimization for Weakly Supervised Video Grounding](https://ieeexplore.ieee.org/document/11442702/). 미확인 · VTG·약지도·학습 없음 | Gaussian proposal의 coverage와 길이 간 최적화로 경계를 계산하는 GBO. 추가 학습 없이 적용. | 약지도 Gaussian proposal에서 경계 산출 규칙 개선. 초록·출판 메타데이터 |
| D087 | [From a Glance to a Boundary: Uncertainty-Aware Distillation for Glance-Supervised Video Moment Localization](https://ieeexplore.ieee.org/document/11482501/). 미확인 · MR | 제목상 glance supervision에서 불확실성을 고려한 distillation으로 시간 경계를 학습. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |
| D088 | [Generalizing Beyond Patterns: Dynamic Moment Query Recalibrating for Out-of-Distribution Video Temporal Localization](https://ieeexplore.ieee.org/document/11481791/). 미확인 · MR | 제목상 moment query를 동적으로 보정하는 분포 밖 video temporal localization. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |
| D089 | [Holistic Timestamp Alignment for Bidirectional Timestamp-Event Consistency in Video Temporal Grounding](https://ieeexplore.ieee.org/document/11692991/). 미확인 · VTG | 제목상 timestamp와 event 사이의 양방향 일관성을 다루는 VTG. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |
| D090 | [Hybrid Debiasing Transformer With Adaptive Regularization for Video Moment Localization](https://ieeexplore.ieee.org/document/11359087/). 미확인 · MR | 제목상 adaptive regularization을 결합한 hybrid debiasing Transformer 기반 moment localization. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |
| D091 | [Learning Visual-Audio Dissonance for Moment Retrieval and Highlight Detection](https://ieeexplore.ieee.org/document/11488503/). 미확인 · MR·HD·오디오 | VABooster는 시각·오디오·텍스트 간 시간 의미의 차이와 task-specific 융합으로 MR·HD를 함께 다룸. | 오디오가 시각 정보의 빈틈을 보완하는 joint MR/HD 설계. 초록·출판 메타데이터 |
| D092 | [PointDiff: Conditional Diffusion Model for Point-Supervised Video Moment Retrieval](https://ieeexplore.ieee.org/document/11449454/). 미확인 · MR | 제목상 단일 점 supervision을 사용하는 conditional diffusion 기반 MR. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |
| D093 | [SMART: Shot-Aware Multimodal Video Moment Retrieval with Audio-Enhanced MLLM](https://ieeexplore.ieee.org/document/11655331/). 미확인 · MR·오디오·MLLM | SMART는 음성·시각 정보를 합치고 shot 단위 토큰 압축을 사용해 세밀한 구간 정보를 유지. | MLLM 기반 검색에서 오디오와 shot 경계를 활용. 초록·출판 메타데이터 |
| D094 | [TBSG-Net: Temporal Bipartite Scene Graph Network for Fine-Grained Video Moment Retrieval](https://ieeexplore.ieee.org/document/11646941/). 미확인 · MR | TBSG-Net은 동적 scene graph의 객체·관계에 시간 구간을 명시해 proposal-free MR의 event-centric 표현을 학습. | 시간에 따라 바뀌는 객체 관계와 관계의 지속 시간을 grounding 특징에 반영. 초록·출판 메타데이터 |
| D095 | [Textual and Temporal-Guided Feature Decoupling for Video Temporal Grounding](https://ieeexplore.ieee.org/document/11646981/). 미확인 · VTG·특징 융합 | FDAP은 CLIP과 영상 인코더 특징을 텍스트·시간 관점으로 분리한 뒤 질의에 맞게 결합. | 단순 concat-then-project 특징 융합의 한계 비교. 초록·출판 메타데이터 |
| D096 | [Weakly Semi-Supervised Temporal Sentence Grounding in Videos With Point Annotations](https://ieeexplore.ieee.org/document/11329479/). 미확인 · TSG·점 지도·반지도 | 소량의 완전한 구간 주석과 다수의 점 주석을 함께 사용하고 point-to-moment 회귀·대조학습으로 학습. | 완전 지도와 약지도 사이의 주석 비용·정확도 절충. 초록·출판 메타데이터 |

### TCSVT

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D097 | [Annotation-Efficient Hybrid Learning for Temporal Sentence Grounding](https://ieeexplore.ieee.org/document/11142369/). 미확인 · TSG·주석 효율 | 약하게 주석된 자료의 pseudo label 학습·대조학습·active learning을 결합한 AHL. | 주석 예산에 따른 모델 개선 및 샘플 선택 비교. 초록·출판 메타데이터 |
| D098 | [Efficient Pre-Trained Semantics Refinement for Video Temporal Grounding](https://ieeexplore.ieee.org/document/11010876/). 미확인 · VTG | 제목상 VTG를 위한 사전학습 의미 표현의 효율적 정련 연구. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |
| D099 | [FedTVG: Personalized Federated Temporal Video Grounding over Heterogeneous Data](https://ieeexplore.ieee.org/document/11670517/). 미확인 · VTG | 제목상 이질적인 데이터에서 개인화 연합학습을 수행하는 temporal video grounding. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |
| D100 | [HCMNet: Hierarchical Concept Matching for Video Temporal Grounding](https://ieeexplore.ieee.org/document/11677184/). 미확인 · VTG | 제목상 계층적 개념 매칭을 이용하는 video temporal grounding. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |
| D101 | [Mismatched Pairs Dynamic Correction for Cross-Modal Alignment in Video Moment Retrieval](https://ieeexplore.ieee.org/document/11474622/). 미확인 · MR·정렬·false negative | 의미상 비슷한 영상·질의를 잘못된 negative로 취급하는 문제를 동적으로 수정하는 MPDC. | false negative와 학습 정렬 오류에 대한 대응. 초록·출판 메타데이터 |
| D102 | [Time-Perception-Enhanced Video Grounding Framework With Density-Aware Position Encoding](https://ieeexplore.ieee.org/document/11589393/). 미확인 · VTG | 제목상 정보 밀도를 고려한 위치 인코딩으로 시간 지각을 강화하는 video grounding. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |
| D103 | [Video Corpus Moment Retrieval via Decoupled Multimodal Modeling and Unified Localization](https://ieeexplore.ieee.org/document/11574042/). 미확인 · MR | 제목상 다중 양식 모델링의 분리와 통합 localization을 이용한 corpus moment retrieval. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |
| D104 | [VideoExpert: Augmented LLM for Temporal-Sensitive Video Understanding](https://ieeexplore.ieee.org/document/11348931/). 미확인 · VTG·HD·MLLM | VideoExpert는 시간·공간 expert를 병렬 결합해 timestamp 생성과 시간에 민감한 영상 과제를 다룸. | VTG·HD·dense captioning·grounded QA를 함께 보는 MLLM. 초록·출판 메타데이터 |

### TOIS

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D105 | [Cross-modal Representation Shift Refinement for Point-supervised Video Moment Retrieval](https://dl.acm.org/doi/10.1145/3786606). 미확인 · MR·점 지도 | DRONE은 텍스트를 pseudo-frame으로 넣어 시간 정렬을 개선하고 curriculum 대조학습으로 의미를 정련. | 점 supervision에서 생기는 cross-modal representation shift 완화. 초록·출판 메타데이터. 온라인 2026-02-16 |

### TOMM

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D106 | [A Reciprocal Interaction Framework for Collaborative Temporal Grounding and Question Answering in Egocentric Videos](https://dl.acm.org/doi/10.1145/3820781). 미확인 · VTG·QA·일인칭 | 시간 localization이 QA를 돕고 답변이 VTG를 다시 개선하는 두 분기 RIF. 답변 신뢰도를 filtering에 이용. | VTG와 QA를 하나의 egocentric 영상 검색 파이프라인에서 연결. 초록·출판 메타데이터. 온라인 2026-07-22 |
| D107 | [Resilient Semantic Pseudo-Text Embedding for Zero-Shot Video Moment Retrieval](https://dl.acm.org/doi/10.1145/3796721). 미확인 · MR·제로샷 | RSPT는 시각 특징의 perturbation으로 pseudo-text embedding을 만들고 품질 기반 대조학습으로 정렬. | 구간·영상텍스트 주석이 없는 zero-shot MR. 초록·출판 메타데이터. 온라인 2026-03-23 |
| D108 | [Streaming Video Moment Retrieval via Temporal Forecast Diffusion Model](https://dl.acm.org/doi/10.1145/3849706). 미확인 · MR·스트리밍 | DiffuStream은 관찰된 문맥에서 미래 의미를 생성하고, 과거 정보를 두 가지 해상도로 압축해 streaming MR에 사용. | 미래 프레임을 볼 수 없는 온라인 구간 검색. 초록·출판 메타데이터. 온라인 2026-10-03 |

### Big Data Research

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D109 | [MomentMamba: Efficient collaborative state space modeling for joint video moment retrieval and highlight detection](https://linkinghub.elsevier.com/retrieve/pii/S221457962600033X). 미확인 · MR·HD | 제목상 state-space modeling을 활용하는 joint MR·HD 연구. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |

### Expert Systems with Applications

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D110 | [A scalable late-fusion framework for weakly supervised video temporal grounding](https://linkinghub.elsevier.com/retrieve/pii/S0957417426029696). 미확인 · VTG·약지도·효율 | 영상 encode-once 재사용과 teacher pseudo-boundary를 사용하는 scalable late-fusion 약지도 VTG. | 여러 질의를 같은 긴 영상에 적용할 때의 계산량. 초록·출판 메타데이터. 출판연도 2027. 온라인 2026-08-15 |
| D111 | [Understanding complex queries: Multi-query comprehension network for temporal sentence grounding](https://linkinghub.elsevier.com/retrieve/pii/S0957417426012595). 미확인 · TSG·복합 질의 | 여러 질의와 coarse-to-fine cross-modal 특징으로 복합 질의의 영상 구간을 찾는 프레임워크. | 단일 문장 표현으로 놓치기 쉬운 복합 질의 해석. 초록·출판 메타데이터 |

### Image and Vision Computing

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D112 | [Integrating spatial features and dynamically learned temporal features via contrastive learning for video temporal grounding in LLM](https://linkinghub.elsevier.com/retrieve/pii/S0262885626000016). 미확인 · VTG | 제목상 LLM 기반 VTG에서 공간 특징과 동적으로 학습한 시간 특징을 대조학습으로 결합. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |

### Information Fusion

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D113 | [LOGA: A multimodal benchmark and audio-visual fusion baseline for long-form mobile game highlight localization](https://linkinghub.elsevier.com/retrieve/pii/S156625352600713X). 미확인 · HD·데이터·게임 | LOGA는 질의 없이 긴 모바일 게임에서 여러 시간 경계가 있는 하이라이트를 찾는 benchmark와 audio-visual baseline을 제공. | query-free·다중 구간·긴 영상이 결합된 HD 설정. 초록·출판 메타데이터. 출판연도 2027. 온라인 2026-10-06 |
| D114 | [Span-aware temporal aggregation network for video moment retrieval](https://linkinghub.elsevier.com/retrieve/pii/S1566253525011376). 미확인 · MR·다중 길이 | STA는 구간 길이에 민감한 특징과 질의에 따른 시간 수용영역 조정으로 MR를 수행. | 짧은 구간 검색과 다양한 길이에 대한 시간 불변성. 초록·출판 메타데이터 |

### International Journal of Machine Learning and Cybernetics

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D115 | [Length matters: Length-Aware Transformer for temporal sentence grounding](https://link.springer.com/10.1007/s13042-026-03008-5). 미확인 · TSG | 제목상 구간 길이를 고려하는 Transformer 기반 temporal sentence grounding. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터. 온라인 2026-02-28 |

### Knowledge-Based Systems

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D116 | [Fine-grained semantics-driven decoupling optimization for joint video moment retrieval and highlight detection](https://linkinghub.elsevier.com/retrieve/pii/S0950705126011007). 미확인 · MR·HD | FSDO는 fine-grained 시각 단서를 사용하고 MR·HD의 차이를 고려해 두 과제의 결합을 정련. | 세밀한 특징과 joint-task 간섭을 함께 검토. 초록·출판 메타데이터 |
| D117 | [GASE: Generalized adaptive static enhancement for temporal sentence grounding](https://linkinghub.elsevier.com/retrieve/pii/S0950705126005824). 미확인 · TSG·일반화 | GASE는 LLM 질의 분해와 adaptive CLIP prompt를 사용해 frame·sentence 정렬과 일반화를 개선. | 복잡한 질의와 도메인 일반화. 초록·출판 메타데이터 |

### Multimedia Systems

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D118 | [Distinguishing semantically similar queries in temporal video grounding via LLM-generated query](https://link.springer.com/10.1007/s00530-025-02147-z). 미확인 · VTG | 제목상 LLM이 만든 질의로 의미상 유사한 질의들을 구분하는 temporal video grounding. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터. 온라인 2026-02-03 |
| D119 | [Multimodal-guided mixture-of-experts bias removal strategy for natural language video localization](https://link.springer.com/10.1007/s00530-025-02120-w). 미확인 · VTG | 제목상 multimodal-guided mixture-of-experts를 이용한 NLVL 편향 제거 연구. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터. 온라인 2026-01-04 |

### Neural Networks

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D120 | [TDP-DETR: Temporal dynamics perception framework for video moment retrieval and highlight detection](https://linkinghub.elsevier.com/retrieve/pii/S089360802600523X). 미확인 · MR·HD·시간 경계 | TDP-DETR은 동작 지속성과 프레임 간 진행 상태라는 두 관점으로 시간 경계 단서를 모델링. | 프레임별 의미 변동에 따른 boundary perception bias. 초록·출판 메타데이터 |

### Neurocomputing

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D121 | [An audio-augmented fusion model for weakly supervised video moment retrieval](https://linkinghub.elsevier.com/retrieve/pii/S0925231226006697). 미확인 · MR·약지도·오디오 | AFM은 약지도 MR에서 오디오를 영상·텍스트와 결합해 proposal 생성 및 질의 재구성을 돕는다. | 구간 주석 없이 audio-visual-text temporal consistency 학습. 초록·출판 메타데이터 |
| D122 | [Single-frame supervision for temporal video anomaly grounding](https://linkinghub.elsevier.com/retrieve/pii/S0925231225030188). 미확인 · VTG·이상 이벤트·점 지도 | 단일 프레임 주석으로 temporal anomaly grounding을 학습하는 GCPG. | 일반 영상 grounding을 이상 이벤트 구간 탐색에 적용. 초록·출판 메타데이터 |

### Pattern Recognition

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D123 | [Correlation-guided calibration of query dependency for video temporal grounding](https://linkinghub.elsevier.com/retrieve/pii/S0031320325016474). 미확인 · VTG·MR·HD | CG-DETR은 영상·단어의 세밀한 상관관계로 cross-attention 강도와 clip saliency를 조정. | 질의 의존성의 강도를 모든 clip에서 같게 다루는 가정 검토. 초록·출판 메타데이터 |
| D124 | [Learning unified patterns of multimodalities for video temporal grounding](https://linkinghub.elsevier.com/retrieve/pii/S0031320325011471). 미확인 · VTG·MR·HD·오디오 | 서로 다른 영상·텍스트·오디오 양식의 통합 패턴을 학습하는 UPM. | 다중 감각의 공통 표현 및 효율적인 modality interaction 비교. 초록·출판 메타데이터 |

### TIST

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D125 | [SNEAK: Synonymous Sentences-Aware Adversarial Attack on Natural Language Video Localization](https://dl.acm.org/doi/10.1145/3815168). 미확인 · NLVL·강건성 | 동의어 문장과 영상의 상호작용을 이용하는 NLVL adversarial attack 및 중요 프레임 기반 교란 축소를 연구. | 검색·구간 localization의 시각·언어 입력 강건성 평가. 초록·출판 메타데이터. 온라인 2026-07-23 |

### The Visual Computer

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| D126 | [DiaVTG: multi-turn reasoning framework for video temporal grounding](https://link.springer.com/10.1007/s00371-026-04645-1). 미확인 · VTG | 제목상 여러 차례의 추론을 사용하는 VTG 프레임워크. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터. 온라인 2026-08-19 |

## 인접 참고 전체 목록


### CVPR

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R001 | [Agentic Video Summarization via Self-Reflecting Multimodal Understanding](https://openaccess.thecvf.com/content/CVPR2026/html/Guo_Agentic_Video_Summarization_via_Self-Reflecting_Multimodal_Understanding_CVPR_2026_paper.html). Main · Video Summarization | AgenticVS: 요약–검증–성찰의 반복으로 중요 장면을 선택. | HD의 클립별 점수 회귀를 에이전트의 집합 선택으로 확장. 초록·출판 메타데이터 |
| R002 | [CaST-Bench: Benchmarking Causal Chain-Grounded Spatio-Temporal Reasoning for Video Question Answering](https://openaccess.thecvf.com/content/CVPR2026/html/Zhang_CaST-Bench_Benchmarking_Causal_Chain-Grounded_Spatio-Temporal_Reasoning_for_Video_Question_Answering_CVPR_2026_paper.html). Main · 근거기반 VideoQA | 답변과 함께 여러 시공간 근거를 잇는 인과 사슬을 평가하는 벤치마크를 제시한다. | 시간 구간을 찾은 뒤 정답 근거의 충실도까지 평가한다. 초록·출판 메타데이터 |
| R003 | [Chain-of-Frames: Advancing Video Understanding in Multimodal LLMs via Frame-Aware Reasoning](https://openaccess.thecvf.com/content/CVPR2026/html/Ghazanfari_Chain-of-Frames_Advancing_Video_Understanding_in_Multimodal_LLMs_via_Frame-Aware_Reasoning_CVPR_2026_paper.html). Main · 프레임 근거 추론 | 관련 프레임을 명시적으로 참조하는 단일 단계 추론과 CoF-Data로 시간적 불일치를 줄인다. | 설명에서 주장한 프레임과 실제 시간 근거를 연결하는 방법. 초록·출판 메타데이터 |
| R004 | [Divide, then Ground: Adapting Frame Selection to Query Types for Long-Form Video Understanding](https://openaccess.thecvf.com/content/CVPR2026/html/Li_Divide_then_Ground_Adapting_Frame_Selection_to_Query_Types_for_CVPR_2026_paper.html). Main · 긴 영상·질의 기반 선택 | DIG: 전역 질의에는 균일 sampling, 국소 질의에는 질의 기반 selection. | 모든 질의에 비싼 구간 탐색이 필요한지 재검토. 초록·출판 메타데이터 |
| R005 | [Efficient Frame Selection for Long Video Understanding via Reinforcement Learning](https://openaccess.thecvf.com/content/CVPR2026/html/Qin_Efficient_Frame_Selection_for_Long_Video_Understanding_via_Reinforcement_Learning_CVPR_2026_paper.html). Main · 질의 기반 프레임 선택 | 프레임 질의 관련도 사전학습과 조합·프레임 수준의 RL 보상. | 개별 관련도와 최종적으로 유용한 프레임 집합이 다를 수 있음. 초록·출판 메타데이터 |
| R006 | [Follow the Saliency: Supervised Saliency for Retrieval-augmented Dense Video Captioning](https://openaccess.thecvf.com/content/CVPR2026/html/Choi_Follow_the_Saliency_Supervised_Saliency_for_Retrieval-augmented_Dense_Video_Captioning_CVPR_2026_paper.html). Main · Dense Video Captioning | STaRC: DVC 시간 주석에서 saliency를 만들고 구간 분할·retrieval·caption을 연결. | HD의 saliency 신호를 별도 추가 주석 없이 다른 시간 과제로 전이. 초록·출판 메타데이터 |
| R007 | [Learning Transferable Temporal Primitives for Video Reasoning via Synthetic Videos](https://openaccess.thecvf.com/content/CVPR2026/html/Jiang_Learning_Transferable_Temporal_Primitives_for_Video_Reasoning_via_Synthetic_Videos_CVPR_2026_paper.html). Main · 합성데이터·시간 추론 | 합성 영상으로 방향·속도·상태 추적 등 시간 원리를 학습하는 SynRL을 제시하고 실제 영상 과제로 전이를 평가한다. | 비싼 VTG 주석을 보완할 시간 지각 학습 데이터 설계. 초록·출판 메타데이터 |
| R008 | [LongVT: Incentivizing "Thinking with Long Videos" via Native Tool Calling](https://cvpr.thecvf.com/virtual/2026/poster/38902). Main · 도구 기반 영상 추론 | 시간 grounding을 영상 crop 도구로 사용해 관련 구간을 반복 탐색·재샘플링하고 VideoSIAH를 제시한다. | 탐색한 구간의 증거로 답을 검증하는 coarse-to-fine 설계. 초록·출판 메타데이터 |
| R009 | [Memory Matters: Boosting Training-Free Zero-Shot Temporal Action Localization with a Learnable Lookup Table](https://openaccess.thecvf.com/content/CVPR2026/html/Jiang_Memory_Matters_Boosting_Training-Free_Zero-Shot_Temporal_Action_Localization_with_a_CVPR_2026_paper.html). Main · Zero-shot TAL·테스트시 적응 | 고신뢰 행동 특징을 lookup table에 축적하고 현재 영상 문맥에 맞춰 적응한다. | 영상 간 축적한 기억으로 시간 구간 탐색을 보완할 가능성. 초록·출판 메타데이터 |
| R010 | [OmniGround: A Comprehensive Spatio-Temporal Grounding Benchmark for Real-World Complex Scenarios](https://openaccess.thecvf.com/content/CVPR2026/html/Gao_OmniGround_A_Comprehensive_Spatio-Temporal_Grounding_Benchmark_for_Real-World_Complex_Scenarios_CVPR_2026_paper.html). Main · STVG·벤치마크 | 복잡한 실제 질의와 다양한 객체를 포함하는 STVG 벤치마크 및 시간 검색 후 전파하는 PG-TAF를 제시한다. | 시간 구간과 객체 위치를 함께 다룰 때의 일반화 및 복잡한 질의 평가. 초록·출판 메타데이터 |
| R011 | [SAIL: Similarity-Aware Guidance and Inter-Caption Augmentation-based Learning for Weakly-Supervised Dense Video Captioning](https://openaccess.thecvf.com/content/CVPR2026/html/Kim_SAIL_Similarity-Aware_Guidance_and_Inter-Caption_Augmentation-based_Learning_for_Weakly-Supervised_Dense_CVPR_2026_paper.html). Main · 약지도 DVC | 시간 경계 주석 없이 캡션과 영상의 의미 유사도로 마스크를 학습하고 LLM 캡션 증강으로 정렬 신호를 보완한다. | 약지도 시간 localization과 다중 이벤트 대응. 초록·출판 메타데이터 |
| R012 | [SARL-STG: A Spatially Aware Reinforcement Learning Framework for Refining MLLMs in Spatio-Temporal Video Grounding](https://openaccess.thecvf.com/content/CVPR2026/html/Gao_SARL-STG_A_Spatially_Aware_Reinforcement_Learning_Framework_for_Refining_MLLMs_CVPR_2026_paper.html). Main · STVG·강화학습 | 시간 추론 모듈과 개방어휘 객체 검출기를 결합하고 공간 신호로 시간 예측을 반복 보정한다. | 공간 grounding의 품질을 시간 경계 보정 보상으로 활용한다. 초록·출판 메타데이터 |
| R013 | [Stay in your Lane: Role Specific Queries with Overlap Suppression Loss for Dense Video Captioning](https://openaccess.thecvf.com/content/CVPR2026/html/Baek_Stay_in_your_Lane_Role_Specific_Queries_with_Overlap_Suppression_CVPR_2026_paper.html). Main · DVC·다중 구간 | localization과 captioning query를 분리하고 상호 겹침을 억제해 중복 이벤트 예측을 줄인다. | MR의 query collapse와 구간 중복 억제 설계 비교. 초록·출판 메타데이터 |
| R014 | [StreamRAG: Enhancing Real-Time Video Understanding with Retrieval Augmentation](https://openaccess.thecvf.com/content/CVPR2026/html/Xie_StreamRAG_Enhancing_Real-Time_Video_Understanding_with_Retrieval_Augmentation_CVPR_2026_paper.html). Main · 스트리밍 검색 | 실시간 이벤트 경계 분할, 토큰 재사용, 질의의 시간 민감도에 따른 검색 게이트를 결합한다. | 오프라인 MR을 스트리밍 이벤트 인덱싱으로 확장할 때 참고. 초록·출판 메타데이터 |
| R015 | [TF-CADE: Foreground-Concentrated Text-Video Alignment for Zero-Shot Temporal Action Detection](https://openaccess.thecvf.com/content/CVPR2026/html/Lee_TF-CADE_Foreground-Concentrated_Text-Video_Alignment_for_Zero-Shot_Temporal_Action_Detection_CVPR_2026_paper.html). Main · Zero-shot TAL | 행동 관련 foreground를 중심으로 텍스트와 영상 특징을 정렬하고 불확실한 클래스 점수를 재가중한다. | open-vocabulary grounding의 배경 억제와 클래스 일반화 비교. 초록·출판 메타데이터 |
| R016 | [Thinking With Videos: Multimodal Tool-Augmented Reinforcement Learning for Long Video Reasoning](https://openaccess.thecvf.com/content/CVPR2026/html/Zhang_Thinking_With_Videos_Multimodal_Tool-Augmented_Reinforcement_Learning_for_Long_Video_CVPR_2026_paper.html). Main · 긴 영상 추론·VTG·QA | VITAL: 도구로 프레임을 추가 관측하고 다중 과제 데이터·DGRPO로 학습. | VTG와 QA가 서로 돕는 도구 기반 학습. 초록·출판 메타데이터 |
| R017 | [Understanding Temporal Logic Consistency in Video-Language Models through Cross-Modal Attention Discriminability](https://openaccess.thecvf.com/content/CVPR2026/html/Li_Understanding_Temporal_Logic_Consistency_in_Video-Language_Models_through_Cross-Modal_Attention_CVPR_2026_paper.html). Main · 시간 논리 일관성 | 시점별 영상 토큰을 구분하지 못하는 교차모달 attention을 분석하고 TCAS로 시간 판별력을 강화한다. | 질문 재표현에 대한 grounding 일관성과 시간 해상도를 개선할 아이디어. 초록·출판 메타데이터 |
| R018 | [VideoITG: Multimodal Video Understanding with Instructed Temporal Grounding](https://openaccess.thecvf.com/content/CVPR2026/html/Wang_VideoITG_Multimodal_Video_Understanding_with_Instructed_Temporal_Grounding_CVPR_2026_paper.html). Main · 질의 기반 프레임 선택 | VidThinker의 구간·프레임 주석과 VideoITG-40K로 instruction별 sampling을 학습. | 구간 찾기를 최종 출력 대신 정보성 프레임 선택에 활용. 초록·출판 메타데이터 |
| R019 | [VideoSSR: Video Self-Supervised Reinforcement Learning](https://cvpr.thecvf.com/virtual/2026/poster/40171). Main · 자기지도·시간 사전과제 | 이상 구간 찾기·객체 세기·시간 jigsaw의 자기지도 사전과제로 주석 비용을 줄이는 VideoSSR을 제시한다. | 경계 주석을 추가하지 않고 시간 지각을 학습할 아이디어. 초록·출판 메타데이터 |
| R020 | [Wavelet-based Frame Selection by Detecting Semantic Boundary for Long Video Understanding](https://openaccess.thecvf.com/content/CVPR2026/html/Chen_Wavelet-based_Frame_Selection_by_Detecting_Semantic_Boundary_for_Long_Video_CVPR_2026_paper.html). Main · 프레임 선택·의미 경계 | 질의와 프레임의 유사도 신호를 wavelet으로 정제해 의미 경계를 찾고 구간별 프레임 예산과 다양성을 배분한다. | 정답 구간의 경계를 보존하는 다중 해상도 샘플링 아이디어. 초록·출판 메타데이터 |

### ECCV

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R021 | [EatVid-Bench: A Multimodal Fine-Grained Eating Behavior Video Dataset](https://eccv.ecva.net/virtual/2026/poster/5037). Main · 도메인 시간 평가 | 자연스러운 식사 행동 영상에서 세밀한 시간 지각·횟수 세기·근거 추론을 평가한다. | 서브초 단위 사건과 프레임 간 행동 변화의 평가 사례. 초록·출판 메타데이터 |
| R022 | [From Script to Shot: A Benchmark for Grounding Screenplays in Movies](https://eccv.ecva.net/virtual/2026/poster/5093). Main · 대본–영상 시간 정렬 | 50편 영화의 장면·shot 정렬과 대사·시각 정보의 기여를 비교. | 짧은 문장 대신 긴 대본·서사를 질의로 쓰는 다중모달 검색. 초록·출판 메타데이터 |
| R023 | [HAS: Highlight-guided Attention Steering for Multimodal LLM Video Summarization](https://eccv.ecva.net/virtual/2026/poster/5965). Main · HD 신호·Video Summarization | 연속적인 프레임 중요도 분포를 MLLM attention에 반영. | 선택 밖 프레임을 버리기보다 중요도에 따라 연속적으로 강조. 초록·출판 메타데이터 |
| R024 | [Keep It Simple: Multi-Key Episodic Memory Retrieval for Ultra-Long Video Understanding](https://eccv.ecva.net/virtual/2026/poster/5468). Main · 장시간 메모리 검색 | 다중키 에피소드 기억을 검색하고 검색된 구간 주변으로 시간 범위를 확장하는 MERIT를 제시한다. | 초장시간 영상에서 높은 recall의 후보 검색과 국소 확장. 초록·출판 메타데이터 |
| R025 | [Learning Consistent Temporal Grounding between Related Tasks in Sports Coaching](https://eccv.ecva.net/virtual/2026/poster/5423). Main · 스포츠 코칭·근거 프레임 | 관련된 생성·검증 과제의 visual attention 일관성을 학습. | 추가 frame 주석 없이 시간 근거를 개선하는 self-consistency. 초록·출판 메타데이터 |
| R026 | [LENS: Adaptive Spatio-Temporal Zooming for Keyframe Sampling in Long-Form Videos](https://eccv.ecva.net/virtual/2026/poster/4772). Main · 키프레임·시공간 확대 | 질의에 맞춰 공간적 확대와 시간 범위 확장 사이에 제한된 프레임 예산을 배분한다. | 짧은 구간의 세부와 긴 영상의 문맥을 함께 살핀다. 초록·출판 메타데이터 |
| R027 | [LongEgoRefer: A Benchmark for Long-Form Egocentric Video Referring Expression Comprehension](https://eccv.ecva.net/virtual/2026/poster/5385). Main · 장시간 1인칭 STVG | 대상 객체가 드물게 등장하는 긴 Ego4D 영상의 시공간 referring 표현 벤치마크를 제시한다. | 희소한 정답 구간과 장시간 문맥을 함께 평가한다. 초록·출판 메타데이터 |
| R028 | [MomentSeg: Moment-Centric Sampling for Enhanced Referring Video Object Segmentation](https://eccv.ecva.net/virtual/2026/poster/3213). Main · Referring VOS·모먼트 샘플링 | 질의 관련 모먼트를 먼저 선택하여 referring video object segmentation의 표적 일관성을 개선한다. | 시간 검색을 공간 분할의 앞단으로 연결하는 설계. 초록·출판 메타데이터 |
| R029 | [QCA: Query- and Content-Aware Keyframe Selection for Long Video Understanding](https://eccv.ecva.net/virtual/2026/poster/4927). Main · 질의조건부 키프레임 | 영상 구간별 질의 관련성과 내용 차이를 추정해 프레임 예산을 배분하고 관련성과 다양성을 함께 유지한다. | HD·MR 앞단의 budgeted sampling 비교. 초록·출판 메타데이터 |
| R030 | [QSVideo: Query-Conditioned Semantic Temporal Retrieval for Video Understanding](https://eccv.ecva.net/virtual/2026/poster/5884). Main · 질의조건부 프레임 검색 | 질의를 객체·행동·위치에 맞게 바꾸고 관련성과 다양성 및 시간 정렬을 함께 고려한다. | 한정된 프레임 예산으로 질의 관련 증거를 유지한다. 초록·출판 메타데이터 |
| R031 | [ReQuest: Rethinking-based Question-Aware Frame Selection for Long-Form Video QA](https://eccv.ecva.net/virtual/2026/poster/4667). Main · 질문조건부 프레임 선택 | 질문별 프레임 선택, 불확실할 때 추가 추론, 난도에 맞춘 시간 NMS를 결합한다. | 고정 프레임 간격을 질의와 난도에 따라 바꾸는 전략. 초록·출판 메타데이터 |
| R032 | [ScanFocus: A Coarse-to-Fine Framework for Spatio-Temporal Video Grounding](https://eccv.ecva.net/virtual/2026/poster/3191). Main · STVG·경계 보정 | 전체 영상을 성기게 탐색한 뒤 경계 주변을 조밀하게 샘플링하여 시간 경계를 보정한다. | 낮은 FPS 입력에서 손실되는 짧은 사건·경계 복원 설계. 초록·출판 메타데이터 |
| R033 | [Towards Long-Form Spatio-Temporal Video Grounding](https://eccv.ecva.net/virtual/2026/poster/4321). Main · 긴 영상 STVG | ART-STVG: 순차 처리·공간/시간 memory와 memory selection. | 긴 영상 VTG에 객체 기억과 스트리밍 구조를 접목. 초록·출판 메타데이터 |
| R034 | [Training-free Uncertainty Guidance for Complex Visual Tasks with MLLMs](https://eccv.ecva.net/virtual/2026/poster/3809). Main · 불확실성 기반 탐색 | 입력 증거를 추가했을 때 응답 불확실성이 줄어드는 정도로 시각 후보를 선택하며 temporal grounding에도 적용한다. | 학습 없이 추가로 볼 구간을 정하는 탐색 기준. 초록·출판 메타데이터 |
| R035 | [Video-HolmesV2: Can MLLMs Reason with Spatio-Temporal Audio-Visual Evidence in Long Videos?](https://eccv.ecva.net/virtual/2026/poster/4938). Main · 시청각 근거 VideoQA | 장시간 영상에서 정답과 정확한 시공간 시청각 근거를 함께 평가하고 오디오·텍스트 기반 토큰 압축을 제시한다. | 답변 정확도와 구간 근거의 충실도를 분리해 평가한다. 초록·출판 메타데이터 |
| R036 | [Wavelet-based Intra-video Counterfactual Reasoning for Video Question Grounding](https://eccv.ecva.net/virtual/2026/poster/5697). Main · VideoQG·반사실 추론 | WICI: 영상 안의 유사 구간 편향을 반사실 개입·wavelet로 분리. | 겉보기는 비슷하지만 답의 근거가 다른 구간 구별. 초록·출판 메타데이터 |
| R037 | [What You Ask is What You Ground: Bridging Question Intent to Temporal Evidence for Grounded VideoQA](https://eccv.ecva.net/virtual/2026/poster/3157). Main · Grounded VideoQA | GroundFormer: 질의 의도에 맞춘 영상 표현·MIL·시간 평활화. | 질문이 달라도 같은 구간을 내는 question-invariant grounding. 초록·출판 메타데이터 |

### NeurIPS

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R038 | [AdShot: Benchmarking Multimodal Large Language Models for Video Advertisement Clipping](https://neurips.cc/virtual/2026/poster/139508). 세부 트랙 미확인 · Video Ad Clipping·Shot Selection | AdShot: 전문가의 광고 shot 선택을 길이 제약과 내용 보존 관점에서 평가. | HD라는 이름 없이 실제 편집 결과와 선택 중요도를 검증하는 데이터. 초록·출판 메타데이터 |
| R039 | [Causal-VLM: Dense Causal Captioning in Videos](https://neurips.cc/virtual/2026/poster/139209). 세부 트랙 미확인 · Dense Causal Video Captioning | Causal-VLM: 사건별 설명에 인과 관계를 결합하는 dense causal captioning. | MR의 사건 후보·시간 경계와 인과적 질의 해석에 활용할 수 있는 보조 과제. 초록·출판 메타데이터 |
| R040 | [Does Inference-Time Reasoning Really Improve Video Understanding?](https://neurips.cc/virtual/2026/poster/154086). 세부 트랙 미확인 · Temporally Grounded VideoQA·평가 | TGVMME: 답변 정답 여부와 시간 근거 구간을 함께 평가하고 언어·정적 프레임 shortcut을 분석. | MR·VTG 모듈이 실제 영상 근거를 찾는지 검증할 평가 설계. 초록·출판 메타데이터 |
| R041 | [EventLens: Event-Structure Reinforcement Learning for Video Understanding](https://neurips.cc/virtual/2026/poster/153545). 세부 트랙 미확인 · Event Structure·RL | EventLens: 사건 경계·진행·관계 복원 과제와 검증 가능한 보상, 다중 교사 on-policy 증류. | VTG 단일 IoU 보상 밖에서 시간 구조를 학습하는 방법. 초록·출판 메타데이터 |
| R042 | [FLARE: Full-Modality Long-Video Audiovisual Retrieval Benchmark with User-Simulated Queries](https://neurips.cc/virtual/2026/poster/139338). 세부 트랙 미확인 · Audio-Visual Long-Video Retrieval·benchmark | FLARE: 긴 영상의 시각·오디오·통합 검색과 caption형/사용자형 질의를 비교하는 benchmark. | 실제 질의·부분 구간·모달리티 단독 실패를 고려한 retrieval 평가. 초록·출판 메타데이터 |
| R043 | [FrameSelect: A Unified Library for Video Frame Selection and Evaluation](https://neurips.cc/virtual/2026/poster/139258). 세부 트랙 미확인 · Frame Selection·통합 평가 | FrameSelect: selector·encoder·answering VLM을 분리하고 공유 조건에서 프레임 선택기를 비교. | 프레임 budget·candidate pool 차이로 인한 비교 왜곡을 줄이는 도구. 초록·출판 메타데이터 |
| R044 | [From Matching to Reasoning: Query-Aware Long Video Summarization](https://neurips.cc/virtual/2026/poster/155180). 세부 트랙 미확인 · Query-aware Summarization | QLVSumm·LQVS: 질의별 중요 구간을 중복·길이 제약 아래 autoregressive하게 선택. | MR의 관련도 scoring을 상호 보완적인 요약 구성으로 확장. 초록·출판 메타데이터 |
| R045 | [HAPACT: A Benchmark For Human-Centric Physical Impact Localization in Movies](https://neurips.cc/virtual/2026/poster/139113). 세부 트랙 미확인 · 물리 충격·시간/신체 위치 | 텍스트로 지정한 충격을 영상 시간과 신체 영역에 함께 정렬. | VTG라는 이름 없이도 VMR 모델을 시간 baseline으로 사용하는 새 과제. 초록·출판 메타데이터 |
| R046 | [HyrCap: Hybrid Rank-Calibration of Action Proposals for Temporal Event Understanding](https://neurips.cc/virtual/2026/poster/153390). 세부 트랙 미확인 · Temporal Action Detection·Proposal Calibration | HyrCap: 교차 표현 합의·구간 품질 추정·중복 억제로 action proposal 순위를 보정. | MR·HD 후보 구간의 confidence calibration과 중복 억제에 전이 가능한 기법. 초록·출판 메타데이터 |
| R047 | [OmniSE: Support-Faithful Optimization for Evidence-Centric Audio-Video Reasoning](https://neurips.cc/virtual/2026/poster/149329). 세부 트랙 미확인 · Evidence-Faithful Audio-VideoQA | OmniSE: 시간 구간·모달리티·추론 인용을 묶은 evidence trace와 분해 보상. | 오디오와 비디오가 함께 필요한 MR에서 근거 정합성을 평가하는 관점. 초록·출판 메타데이터 |
| R048 | [Searching Videos as Trees: Self-Correcting Agents for Grounded Long Video QA](https://neurips.cc/virtual/2026/poster/149784). 세부 트랙 미확인 · Grounded Long VideoQA | VideoTreeSearch: 장면 기반 시간 tree에서 확대·후퇴·이동·답변을 학습. | 잘못된 후보 구간으로 들어갔다가 되돌아오는 검색. 초록·출판 메타데이터 |
| R049 | [TF-PRVR: Training-Free Partially Relevant Video Retrieval for Real-World Generalization](https://neurips.cc/virtual/2026/poster/150270). 세부 트랙 미확인 · Partially Relevant Video Retrieval | TF-PRVR: 동결 VLM의 다중 스케일 시간 경계와 그래프 관련도 전파로 학습 없이 부분 관련 영상을 검색. | MR의 구간 정렬을 전체 영상 검색과 도메인 일반화로 확장. 초록·출판 메타데이터 |
| R050 | [Towards Generalizable Partially Relevant Video Retrieval](https://neurips.cc/virtual/2026/poster/151222). 세부 트랙 미확인 · Partially Relevant Video Retrieval·일반화 | GAL: multi-source-to-unseen-target 평가와 CLIP 보존·적응의 두 branch로 PRVR 전이를 분석. | 기존 학습이 사전학습 정렬 능력을 훼손하는지 점검하는 설정. 초록·출판 메타데이터 |
| R051 | [Video-Zero: Self-Evolution Video Understanding](https://neurips.cc/virtual/2026/poster/151423). 세부 트랙 미확인 · Evidence-centered Self-Evolution | Video-Zero: 시간 근거 구간을 먼저 발견하는 Questioner–Solver 공동 자기 개선. | 시간 주석 없이 evidence-centered 합성 데이터를 만드는 참고. 초록·출판 메타데이터 |

### ICML

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R052 | [Bridging the Grounding Gap in VideoQA via Typed Memory for Language-based Belief-State Reasoning](https://icml.cc/virtual/2026/poster/64975). Main Conference · Grounded VideoQA·Memory | LINGUA: typed memory와 belief–action–verification loop로 답변과 근거 구간의 불일치를 줄임. | MR을 event memory와 결합하고 근거 구간까지 요구하는 QA 관점. 초록·출판 메타데이터 |
| R053 | [Chain-of-Glimpse: Search-Guided Progressive Object-Grounded Reasoning for Video Understanding](https://icml.cc/virtual/2026/poster/64850). Main Conference · Object-Grounded Video Reasoning | Chain-of-Glimpse: 관련 객체 영역을 단계적으로 탐색하는 강화학습 controller. | 질의가 지정한 객체와 시간 근거를 함께 좁히는 방식. 초록·출판 메타데이터 |
| R054 | [Open-o3-Video: Grounded Video Reasoning with Explicit Spatio-Temporal Evidence](https://icml.cc/virtual/2026/poster/62140). Main Conference · Spatio-Temporal Grounded Video Reasoning | Open-o3-Video: timestamp·객체·box가 명시된 근거 사슬과 STGR 데이터·강화학습. | 구간 검색 뒤 공간 근거까지 검증하는 reasoning 평가 참고. 초록·출판 메타데이터 |
| R055 | [Revisiting Uncertainty: On Evidential Learning for Partially Relevant Video Retrieval](https://icml.cc/virtual/2026/poster/61966). Main Conference · Partially Relevant Video Retrieval·불확실성 | Holmes: 영상 간 Dirichlet evidence와 영상 내 optimal transport로 질의–클립 불확실성을 모델링. | 모호한 질의·희소 시간 주석에서 confidence와 관련 구간 정렬 설계 참고. 초록·출판 메타데이터 |
| R056 | [TimeChat-Captioner: Scripting Multi-Scene Videos with Time-Aware and Structural Audio-Visual Captions](https://icml.cc/virtual/2026/poster/63829). Main Conference · Timestamped Audio-Visual Dense Captioning | TimeChat-Captioner: 시간·장면 구조를 가진 시청각 caption을 생성하고 VTG로 전이를 평가. | MR용 dense event description과 다중 모달 시간 주석 생성 참고. 초록·출판 메타데이터 |
| R057 | [Video-in-the-Loop: Span-Grounded Long Video QA with Interleaved Reasoning](https://icml.cc/virtual/2026/poster/66151). Main Conference · 구간 근거·긴 영상 QA | ViTL·VGrounding-QA: 저해상도 탐색 뒤 관련 span에 토큰을 재배분. | 고정 입력 비용에서 구간 찾기와 답변을 함께 최적화. 초록·출판 메타데이터 |
| R058 | [VideoLoom: A Video Large Language Model for Joint Spatial-Temporal Understanding](https://icml.cc/virtual/2026/poster/65229). Main Conference · Joint Spatial-Temporal Video Understanding | VideoLoom: 공간·시간 caption의 LoomData-8.7k와 compositional LoomBench. | 단일 시간 구간을 넘어 인물·공간 조건을 결합한 구간 해석 참고. 초록·출판 메타데이터 |
| R059 | [VideoSEAL: Mitigating Evidence Misalignment in Agentic Long Video Understanding by Decoupling Answer Authority](https://icml.cc/virtual/2026/poster/64001). Main Conference · Evidence Alignment·Agentic VideoQA | VideoSEAL: planner와 inspector의 답변 권한을 분리하고 픽셀 검증 뒤 최종 응답. | 검색한 구간과 실제 답변 근거가 어긋나는 실패를 진단하는 기법. 초록·출판 메타데이터 |

### AAAI

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R060 | [CueBench: Advancing Unified Understanding of Context-Aware Video Anomalies in Real-World](https://ojs.aaai.org/index.php/AAAI/article/view/38209). Main Conference · 이상 이벤트·문맥 | 조건부·절대 이상 유형을 나누고 인식·시간 grounding·예측을 통합 평가. | 주변 문맥이 사건 중요도와 구간 정답을 바꾸는 문제. 초록·출판 메타데이터. 온라인 2026-03-14 |
| R061 | [EAGLE: Episodic Appearance- and Geometry-aware Memory for Unified 2D-3D Visual Query Localization in Egocentric Vision](https://ojs.aaai.org/index.php/AAAI/article/view/37251). Main Conference · visual query localization | 외형·기하 memory bank를 결합해 과거 객체 출현을 검색·추적. | 언어 질의에서 이미지 질의 기반 시간 검색으로 확장. 초록·출판 메타데이터. 온라인 2026-03-14 |
| R062 | [Explicit Temporal-Semantic Modeling for Dense Video Captioning via Context-Aware Cross-Modal Interaction](https://ojs.aaai.org/index.php/AAAI/article/view/37450). Main Conference · dense captioning | CACMI: cross-modal frame aggregation과 문맥 기반 feature enhancement. | 의미 있는 이벤트 단위 표현과 경계 일관성을 학습. 초록·출판 메타데이터. 온라인 2026-03-14 |
| R063 | [NeuS-QA: Grounding Long-Form Video Understanding in Temporal Logic and Neuro-Symbolic Reasoning](https://ojs.aaai.org/index.php/AAAI/article/view/37834). Main Conference · 논리 조건·구간 검색 | 질문을 시간 논리로 바꾸고 video automaton의 model checking으로 조건을 만족하는 구간을 선택. | 시간 순서·원인·여러 이벤트 조건을 조합하는 구간 검색의 도구화. 초록·출판 메타데이터. 온라인 2026-03-14 |
| R064 | [Seeing Is Believing: Grounding Long-Video Understanding in Spatio-Temporal Visual Evidence](https://ojs.aaai.org/index.php/AAAI/article/view/38031). Main Conference · grounded VideoQA·평가·압축 | EV²-Bench는 검증 가능한 시공간 근거를 요구하고 DynamicSelect는 의미 기반 선택·계층 압축을 수행. | 최종 답변 정확도와 실제 영상 근거를 분리하는 평가 및 시간 구간의 보존. 초록·출판 메타데이터. 온라인 2026-03-14 |
| R065 | [SpaceVLLM: Endowing Multimodal Large Language Model with Spatio-Temporal Video Grounding Capability](https://ojs.aaai.org/index.php/AAAI/article/view/37956). Main Conference · STVG | interleaved query와 경량 공간 head 및 V-STG 데이터. | 시간 구간뿐 아니라 어느 객체가 어디에 있는지도 필요한 검색. 초록·출판 메타데이터. 온라인 2026-03-14 |
| R066 | [StreamKV: Streaming Video Question-Answering with Segment-based KV Cache Retrieval and Compression](https://ojs.aaai.org/index.php/AAAI/article/view/37305). Main Conference · streaming·segment retrieval | 영상 구간 단위 KV cache 검색·압축으로 긴 스트림의 질문 답변을 지원. | 긴 영상의 근거 구간 선택과 메모리 관리에 참고. 초록·출판 메타데이터. 온라인 2026-03-14 |
| R067 | [TubeRMC: Tube-conditioned Reconstruction with Mutual Constraints for Weakly-supervised Spatio-Temporal Video Grounding](https://ojs.aaai.org/index.php/AAAI/article/view/37551). Main Conference · STVG·약지도 | 질의 조건 tube를 생성한 뒤 시간·공간 reconstruction과 상호 제약으로 정련. | 시간 경계와 객체 추적의 상호 제약을 약지도 MR에 이전. 초록·출판 메타데이터. 온라인 2026-03-14 |
| R068 | [VAGU & GtS: LLM-Based Benchmark and Framework for Joint Video Anomaly Grounding and Understanding](https://ojs.aaai.org/index.php/AAAI/article/view/42412). Main Conference · 이상 이벤트 구간·VideoQA | VAGU benchmark와 Glance then Scrutinize의 학습 없는 탐색. | 이상 장면의 시점과 의미를 함께 찾아야 하는 응용. 초록·출판 메타데이터. 온라인 2026-03-14 |

### ICLR

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R069 | [A.I.R.: Enabling Adaptive, Iterative, and Reasoning-based Frame Selection For Video Question Answering](https://iclr.cc/virtual/2026/poster/10009400). Main Conference · Query-aware Frame Selection | A.I.R.: VLM의 의미 추론을 소수 고가능성 프레임에 반복 적용하는 학습 없는 선택. | 복합 질의에서 CLIP 점수만으로 프레임을 선택하는 한계의 대안. 초록·출판 메타데이터 |
| R070 | [FOCUS: Efficient Keyframe Selection for Long Video Understanding](https://iclr.cc/virtual/2026/poster/10011835). Main Conference · Keyframe Selection·Long VideoQA | FOCUS: 시간 clip을 bandit arm으로 다루며 탐색–활용으로 질의 관련 프레임을 선택. | 구간 검색 앞단의 제한된 프레임 budget 배분과 불확실성 처리. 초록·출판 메타데이터 |
| R071 | [HiVid: LLM-Guided Video Saliency For Content-Aware VOD And Live Streaming](https://iclr.cc/virtual/2026/poster/10008725). Main Conference · Video Saliency·Streaming Importance | HiVid: LLM으로 streaming chunk 중요도를 만들고 전역 재순위·미래 중요도를 예측. | HD와 유사한 중요도 추정을 온라인·미래 정보 없는 조건에서 비교. 초록·출판 메타데이터 |
| R072 | [OmniSTVG: Toward Spatio-Temporal Omni-Object Video Grounding](https://iclr.cc/virtual/2026/poster/10008652). Main Conference · Spatio-Temporal Omni-Object Grounding | OmniSTVG: 질의에 포함된 여러 객체와 상호작용 상대를 시간·공간에서 모두 localize. | VTG를 다중 객체와 상호작용 조건으로 확장할 benchmark·모델. 초록·출판 메타데이터 |
| R073 | [STVG-R1: Incentivizing Instance-Level Reasoning and Grounding in Videos via Reinforcement Learning](https://iclr.cc/virtual/2026/poster/10006408). Main Conference · Spatio-Temporal Video Grounding·RL | STVG-R1: 일관된 instance ID를 영상에 표시하고 시간 정확도·공간 일관성을 보상. | 객체 식별과 시간 구간 정렬을 결합하는 시각 prompting 참고. 초록·출판 메타데이터 |
| R074 | [TimeSearch-R: Adaptive Temporal Search for Long-Form Video Understanding via Self-Verification Reinforcement Learning](https://iclr.cc/virtual/2026/poster/10008113). Main Conference · Temporal Search·Long VideoQA | TimeSearch-R: clip 탐색을 추론에 삽입하고 completeness self-verification으로 RL 학습. | 놓친 구간을 재탐색하며 증거의 충분성을 확인하는 search policy. 초록·출판 메타데이터 |
| R075 | [TripleSumm: Adaptive Triple-Modality Fusion for Video Summarization](https://iclr.cc/virtual/2026/poster/10006671). Main Conference · Video Summarization | 프레임별 영상·텍스트·오디오 가중치와 MoSu benchmark. | HD에 오디오와 다시보기 행동 신호를 결합하는 참고. 초록·출판 메타데이터 |
| R076 | [VideoZoomer: Reinforcement-Learned Temporal Focusing for Long Video Reasoning](https://iclr.cc/virtual/2026/poster/10011039). Main Conference · Temporal Focusing·Agentic Video Reasoning | VideoZoomer: 저해상도 전역 관찰 뒤 필요한 시점에 높은 frame-rate clip을 보는 temporal zoom 도구. | 짧은 사건을 놓치는 균일 샘플링을 동적 탐색으로 보완. 초록·출판 메타데이터 |

### ACM MM

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R077 | [Bridging Time and Space: Decoupled Spatio-Temporal Alignment for Video Grounding](https://2026.acmmm.org/site/technical-programme.html). Main Track · STVG | Bridge-STG: 시간 MLLM과 공간 decoder의 정렬을 분리하고 semantic bridge로 연결. | 시간 검색과 공간 grounding을 결합할 때 중복 연산을 감소. 초록·출판 메타데이터 |
| R078 | [Detector-Empowered Video Large Language Model for Efficient Spatio-Temporal Grounding](https://2026.acmmm.org/site/technical-programme.html). Main Track · STVG·효율 | DEViL: MLLM의 참조 의미를 detector에 전달해 공간 위치를 병렬 계산. | 시간 구간 예측과 dense spatial grounding의 비용을 분리. 초록·출판 메타데이터 |
| R079 | [Open-Ended Video Game Glitch Detection with Agentic Reasoning and Temporal Grounding](https://2026.acmmm.org/site/technical-programme.html). Main Track · 이상 이벤트·게임 | 게임 glitch를 설명하고 발생 시간 구간을 찾는 agentic framework. | 정상 동작과 실제 이상을 구별하는 semantic localization. 초록·출판 메타데이터 |
| R080 | [R4DSG: Relative 4D Scene Graph Memory for Object-Centric Question Answering in Long Egocentric Video](https://2026.acmmm.org/site/technical-programme.html). Main Track · 1인칭·객체 시간 memory | R4DSG: 객체 정체성과 시간별 상태·공간 관계를 scene graph memory에 기록. | 물체의 이동·마지막 상태 변화 시점을 검색. 초록·출판 메타데이터 |
| R081 | [SPOD: Recovering Suppressed Temporal Evidence in Video-LLMs via Single-Pass Orthogonal Decomposition](https://2026.acmmm.org/site/technical-programme.html). Main Track · 시간 근거·hallucination | SPOD: hidden state의 프레임 간 차이에서 시간 subspace를 분리해 한 번의 추론으로 동적 근거를 보강. | 정적 외형과 언어 prior에 가려지는 시간 근거를 복구하는 추론 설계. 초록·출판 메타데이터 |
| R082 | [ZoomV: Temporal Zoom-in for Efficient Long Video Understanding](https://2026.acmmm.org/site/technical-programme.html). Main Track · 긴 영상·temporal zoom | ZoomV: 질의에 따라 전역 탐색 후 필요한 시간 구간을 확대 관찰. | 제한된 입력 예산의 coarse-to-fine MR 시스템. 초록·출판 메타데이터 |

### ACL

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R083 | [LongVideoAgent: Multi-Agent Reasoning with Long Videos](https://aclanthology.org/2026.acl-long.1876/). Main / Long Papers · grounded VideoQA·agent | grounding agent가 질문 관련 구간을 찾고 vision agent가 세부 관찰을 제공. | 긴 영상 MR을 QA 도구로 연결하는 효율적 탐색. 초록·출판 메타데이터. 온라인 2026/7 |
| R084 | [VALU: A Benchmark for Video Anomaly Temporal Localization and Understanding at Multiple Semantic Levels](https://aclanthology.org/2026.acl-long.56/). Main / Long Papers · 이상 이벤트 구간 benchmark | 이상 이벤트를 다섯 의미 수준으로 나누고 시간 경계·설명을 주석. | 같은 이벤트의 핵심 순간과 후속 결과를 어디까지 정답으로 볼지 검토. 초록·출판 메타데이터. 온라인 2026/7 |

### EMNLP

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R085 | [Intrinsic Temporal Adaptation of CLIP for Partially Relevant Video Retrieval](https://aclanthology.org/2026.emnlp-main.1511/). Main / Long Papers · PRVR·약지도 | ITA: CLIP 내부 시간 어댑터와 affinity 기반 gradient 전파로 관련 프레임을 학습. | 영상 전체 검색에서 약한 구간 근거를 학습하는 방법. 초록·출판 메타데이터. 온라인 2026/10 |
| R086 | [Long-to-Short Video Evidence Reasoning for Grounded Question Answering](https://aclanthology.org/2026.emnlp-main.253/). Main / Long Papers · grounded VideoQA·RL | LOVER: 긴 근거부터 짧은 근거로 학습하고 IoP 기반 보상과 timestamp 렌더링을 사용. | 근거 spotting의 보상이 엄격한 구간 IoU와 달라야 하는지 비교. 초록·출판 메타데이터. 온라인 2026/10 |
| R087 | [TempCore: Are Video QA Benchmarks Temporally Grounded?](https://aclanthology.org/2026.emnlp-main.125/). Main / Long Papers · 평가·프레임 선택 | TempCore: 가장 관련된 프레임과 무관한 프레임을 바꿔 QA의 시간 민감도를 측정. | 프레임 선택과 시간 grounding 연구의 shortcut을 점검. 초록·출판 메타데이터. 온라인 2026/10 |
| R088 | [TRACE: Temporal Retrieval with Anchored and Convergent Evidence for Long-Horizon Video Understanding](https://aclanthology.org/2026.emnlp-main.2626/). Main / Long Papers · 시간 근거 검색·평가 | TRACE: 답변에 필요한 모든 이벤트가 실제 디코딩 프레임에 포함됐는지 평가. | 다중 구간 MR의 evidence coverage와 stopping 기준. 초록·출판 메타데이터. 온라인 2026/10 |

### SIGIR

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R089 | [Agentic Spatio-Temporal Grounding via Collaborative Reasoning](https://doi.org/10.1145/3805712.3809528). Full · STVG·agent | ASTG: 공간·시간 에이전트가 tube 제안과 검증·경계 예측을 분담. | 훈련 없이 시간 검색과 객체 localization을 결합. 초록·출판 메타데이터 |
| R090 | [Think with Grounding: Curriculum Reinforced Reasoning with Video Grounding for Long Video Understanding](https://doi.org/10.1145/3805712.3809757). Full · grounded VideoQA·RL | Video-TwG: 필요할 때 시간 구간을 확대 관찰하도록 curriculum RL. | MR을 추론 과정의 도구로 학습하는 reward 설계. 초록·출판 메타데이터 |

### IJCAI

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R091 | [LFS: Learnable Frame Selector for Event-Aware and Temporally Diverse Video Captioning](https://ijcai.org/proceedings/2026/107). Main Conference · 프레임 선택·captioning | 이벤트를 인지하고 시간적으로 다양한 프레임을 선택하는 학습 모델. | 균일 sampling 대신 시간 coverage와 이벤트 대표성을 확보. 공식 목록·출판 메타데이터. 온라인 2026 |

### WACV

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R092 | [Beyond the Highlights: Video Retrieval with Salient and Surrounding Contexts](https://openaccess.thecvf.com/content/WACV2026/html/Bang_Beyond_the_Highlights_Video_Retrieval_with_Salient_and_Surrounding_Contexts_WACV_2026_paper.html). Main Conference · 영상 검색·주변 문맥 | salient/주변 장면 캡션과 scene transition 기반 SS Datasets. | 중요 장면 외 배경·주변 맥락을 요구하는 실제 검색 질의. 초록·출판 메타데이터. 온라인 2026 |
| R093 | [Harnessing Object Grounding for Time-Sensitive Video Understanding](https://openaccess.thecvf.com/content/WACV2026/html/Wu_Harnessing_Object_Grounding_for_Time-Sensitive_Video_Understanding_WACV_2026_paper.html). Main Conference · 시간 이해·grounded objects | GO-Tokenizer로 detector의 객체·위치·시각 정보를 간결하게 인코딩. | 질의가 세밀한 객체 상태를 요구할 때 시간 검색을 보강. 초록·출판 메타데이터. 온라인 2026 |
| R094 | [MaxInfo: A Training-Free Key-Frame Selection Method Using Maximum Volume for Enhanced Video Understanding](https://openaccess.thecvf.com/content/WACV2026/html/Li_MaxInfo_A_Training-Free_Key-Frame_Selection_Method_Using_Maximum_Volume_for_WACV_2026_paper.html). Main Conference · keyframe selection | 최대 volume 기준으로 정보가 다양한 keyframe을 학습 없이 선택. | 균일 sampling이 놓치는 의미·시간 단서를 적은 프레임에 보존. 초록·출판 메타데이터. 온라인 2026 |
| R095 | [TA-Prompting: Enhancing Video Large Language Models for Dense Video Captioning via Temporal Anchors](https://openaccess.thecvf.com/content/WACV2026/html/Cheng_TA-Prompting_Enhancing_Video_Large_Language_Models_for_Dense_Video_Captioning_WACV_2026_paper.html). Main Conference · dense captioning·MR 평가 | 학습된 temporal anchor로 이벤트를 localization하고, event-coherent sampling으로 caption을 선택. MR·temporalQA도 평가. | 시간 경계를 프롬프트와 연결하는 방법. 초록·출판 메타데이터. 온라인 2026 |

### ICASSP

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R096 | [Caption and Audio-Guided Video Representation Learning with Gated Attention for Partially Relevant Video Retrieval](https://cmsworkshops.com/ICASSP2026/view_paper.php?PaperNum=4634). Main Conference · PRVR·audio-visual | 캡션·오디오와 gated attention을 이용한 영상 표현. 공식 제목 확인, 상세 원문 미확인. | 관련 구간이 영상 일부에만 있는 약한 검색 조건. 제목·공식 채택 목록 |
| R097 | [DaMO: A Data-Efficient Multimodal Orchestrator for Temporal Reasoning with Video LLMs](https://cmsworkshops.com/ICASSP2026/view_paper.php?PaperNum=14873). Main Conference · 시간 추론·자원 효율 | 데이터 효율적인 multimodal video temporal reasoning. 공식 프로그램 확인, 세부 방법 원문 미확인. | 자원 제약 아래 시간 이해를 향상하는 학습 비교. 제목·공식 채택 목록 |
| R098 | [Text Semantics-Guided Dual-Teacher Knowledge Distillation for Partially Relevant Video Retrieval](https://cmsworkshops.com/ICASSP2026/view_paper.php?PaperNum=15513). Main Conference · PRVR·distillation | 텍스트 의미와 두 teacher의 지식 증류를 활용. 공식 제목 확인, 상세 원문 미확인. | 효율적인 구간 근거 표현의 지식 증류 비교. 제목·공식 채택 목록 |
| R099 | [Why Temporal Modeling Modules Fall Short in Temporally Sensitive Video-Text Retrieval Tasks](https://cmsworkshops.com/ICASSP2026/view_paper.php?PaperNum=3672). Main Conference · 시간 민감 검색·평가 | 시간 모델링 모듈의 검색 한계를 분석. 공식 제목 확인, 상세 원문 미확인. | 시간 순서·동작 변화에 둔감한 검색 표현의 평가. 제목·공식 채택 목록 |

### TPAMI

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R100 | [Decoupled Seg Tokens Make Stronger Reasoning Video Segmenter and Grounder](https://doi.org/10.1109/tpami.2026.3696843). 미확인 · 인접·영상 reasoning segmentation·grounding | 제목상 segmentation token의 분리를 이용하는 reasoning video segmentation·grounding 연구. 초록·본문의 세부 검토는 미실시. | 시간적 이벤트 이해를 객체·픽셀 수준 근거로 확장하는 관련 접근. 제목·출판 메타데이터 |
| R101 | [Language-Guided Graph Representation Learning for Video Summarization](https://ieeexplore.ieee.org/document/11250802/). 미확인 · 인접·언어 기반 영상 요약 | 언어 질의로 사용자가 원하는 요약을 생성하는 graph representation learning. | HD의 중요도·사용자 선호와 비연속 요약 선택을 연결. 초록·출판 메타데이터 |

### IJCV

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R102 | [Dr.V : A Hierarchical Perception-Temporal-Cognition Framework to Diagnose Video Hallucination by Fine-Grained Spatial-Temporal Grounding](https://link.springer.com/10.1007/s11263-026-02831-1). 미확인 · 인접·환각·시공간 근거 | Dr.V는 지각·시간·인지 수준의 hallucination을 시공간 근거와 함께 진단하는 benchmark와 agent. | 검색한 구간이 답변을 실제 뒷받침하는지 평가하는 관점. 초록·출판 메타데이터. 온라인 2026-05-20 |

### TIP

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R103 | [Collaborated With Hallucination: Enhancing Egocentric Grounded Question Answering via Error Demonstrations](https://doi.org/10.1109/tip.2026.3666732). 미확인 · 인접·egocentric grounded QA | 제목상 error demonstration을 활용해 egocentric grounded QA를 개선하는 연구. 초록·본문의 세부 검토는 미실시. | 답변 오류·hallucination을 grounding 학습에 사용하는 관점의 비교 후보. 제목·출판 메타데이터 |

### TMM

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R104 | [Grounding is All You Need? Dual Temporal Grounding for Video Dialog](https://ieeexplore.ieee.org/document/11417254/). 미확인 · 인접·대화·시간 근거 | DTGVD는 dialog turn에 해당하는 시간 구간과 대화의 시간 관계를 함께 사용해 응답을 생성. | 멀티턴 질의의 문맥이 구간 선택에 미치는 영향. 초록·출판 메타데이터 |
| R105 | [Rewind-Augmented Generation for Long Video Understanding](https://ieeexplore.ieee.org/document/11459136/). 미확인 · 인접·RAG·재관찰 | VideoRAG는 긴 영상의 희소 관찰 이후 질의에 맞는 구간을 다시 찾아 generation에 사용. | 검색과 재관찰을 결합한 긴 영상 이해. 초록·출판 메타데이터 |
| R106 | [Scene-Text Grounding for Text-Based Video Question Answering](https://ieeexplore.ieee.org/document/11285117/). 미확인 · 영상 요약 | 제목상 영상 내 장면 텍스트를 grounding하여 text-based QA를 수행하는 연구. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |

### TCSVT

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R107 | [A Comprehensive Survey on Video Summarization: Challenges and Advances](https://ieeexplore.ieee.org/document/11113316/). 미확인 · 영상 요약 | 영상 요약의 도전 과제와 최근 발전을 정리하는 종합 서베이. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |
| R108 | [Bidirectional Temporal-Sensitive Adaptation for Generalized Zero-Shot Temporal Action Localization](https://doi.org/10.1109/tcsvt.2026.3664694). 미확인 · 인접·generalized zero-shot temporal action localization | 제목상 시간에 민감한 양방향 adaptation을 이용하는 generalized zero-shot temporal action localization. 초록·본문의 세부 검토는 미실시. | 새로운 action 개념과 시간 구간의 일반화 비교. 제목·출판 메타데이터 |
| R109 | [Event-centric Augmentation for Video Question Answering](https://ieeexplore.ieee.org/document/11622541/). 미확인 · 인접·grounded QA·합성 데이터 | 영상의 span-question-answer 주석을 자동 합성·정제하고 약지도 grounding으로 QA를 보조. | 질의와 답변에서 시간 경계 supervision을 만드는 방법. 초록·출판 메타데이터. 온라인 2026-07-23 |
| R110 | [MATCH: Multi-Agentic Evidence Grounding for Explainable Hate Video Detection](https://ieeexplore.ieee.org/document/11424606/). 미확인 · 영상 요약 | 제목상 여러 agent의 evidence grounding을 이용하는 설명 가능한 혐오 영상 탐지 연구. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |
| R111 | [MGCA-Net: Multi-Grained Category-Aware Network for Open-Vocabulary Temporal Action Localization](https://doi.org/10.1109/tcsvt.2026.3710560). 미확인 · 인접·open-vocabulary temporal action localization | 제목상 여러 세분화 수준의 category 정보를 이용하는 open-vocabulary temporal action localization. 초록·본문의 세부 검토는 미실시. | 자유로운 언어 질의 기반 grounding과 open-vocabulary action localization의 전이 비교. 제목·출판 메타데이터 |
| R112 | [Reinforcement Learning for Unsupervised Video Summarization With Reward Generator Training](https://ieeexplore.ieee.org/document/11206367/). 미확인 · 영상 요약 | 제목상 reward generator를 학습하는 reinforcement learning 기반 비지도 영상 요약. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |

### TOIS

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R113 | [Uncovering Hidden Connections: Iterative Search and Reasoning for Video-grounded Dialog](https://doi.org/10.1145/3808220). 미확인 · 인접·영상 대화·반복 검색 | 제목상 반복 검색·추론을 통해 영상에 근거한 dialog를 수행하는 연구. 초록·본문의 세부 검토는 미실시. | 멀티턴 문맥에서 필요한 영상 근거를 찾는 설계 비교. 제목·출판 메타데이터. 온라인 2026-05-11 |

### TOMM

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R114 | [Conditional Modeling-Based Automatic Video Summarization](https://dl.acm.org/doi/10.1145/3786783). 미확인 · 인접·영상 요약 | 흥미도·대표성·서사의 일관성 같은 비시각 요소를 조건부 확률 모델로 반영하는 영상 요약. | clip의 중요도 정의 및 사용자 하이라이트 선호와 관련. 초록·출판 메타데이터. 온라인 2026-02-27 |
| R115 | [Learning Prediction-aware Prior in Transformer Network for Accurate Spatio-Temporal Video Grounding](https://dl.acm.org/doi/10.1145/3769088). 미확인 · 인접·STVG | PDTNet은 예측한 시간 경계를 spatial localization의 prior로 사용해 언어 질의에 맞는 tube를 구성. | 시간과 공간 localization 간 상호 의존성. 초록·출판 메타데이터. 온라인 2026-06-24 |

### IEEE/CAA JAS

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R116 | [Deep Learning for Video Summarization: Systematic Review, Challenges and Opportunities](https://ieeexplore.ieee.org/document/11369921/). 미확인 · 인접·영상 요약·서베이 | 최근 10년의 deep learning 영상 요약을 정리하는 systematic review. | HD와 영상 요약의 목적·평가 지표 차이를 파악. 초록·출판 메타데이터 |

### Knowledge-Based Systems

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R117 | [TECL: Time-Equivariant Contrastive Learning for weakly-supervised Grounded Video Question Answering](https://linkinghub.elsevier.com/retrieve/pii/S0950705126014139). 미확인 · 인접·grounded QA·시간 등변성 | TECL은 영상의 시간 이동에 grounding 분포가 함께 이동하도록 학습하고 의미 표현은 일관되게 유지. | 시간 주석이 없는 grounded QA에서 지름길 학습 방지. 초록·출판 메타데이터 |

### Pattern Recognition

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R118 | [Domain adaptive video summarization using generalized transformer](https://linkinghub.elsevier.com/retrieve/pii/S0031320325007198). 미확인 · 영상 요약 | 제목상 generalized transformer를 이용한 도메인 적응 영상 요약 연구. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |

### TCSS

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R119 | [SG-HAT: Semantic-Guided Hybrid-Attention Transformer for Unsupervised Video Summarization](https://ieeexplore.ieee.org/document/11494261/). 미확인 · 인접·영상 요약 | 언어 의미와 frame-level attention을 결합하는 SG-HAT의 비지도 영상 요약. | 다중 양식에서 주제 일관성과 중요 프레임 선택. 초록·출판 메타데이터. 온라인 2026-04-24 |

### TMI

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| R120 | [Dynamic Surgery Video Summarization With Balancing Informativeness and Diversity](https://ieeexplore.ieee.org/document/11150651/). 미확인 · 영상 요약 | 제목상 정보량과 다양성의 균형을 다루는 수술 영상 요약 연구. 초록·본문의 세부 검토는 미실시. | 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |

## Findings 워크숍 데모 별도 목록

Findings는 정식 심사를 거친 별도 트랙이다. 워크숍·데모와 동일한 심사 체계로 해석하지 않으며 본회의 소계와 분리했다.


### CVPR

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| S001 | [A Paradigm Shift: Fully End-to-End Training for Temporal Sentence Grounding in Videos](https://openaccess.thecvf.com/content/CVPR2026W/PVUW/html/He_A_Paradigm_Shift_Fully_End-to-End_Training_for_Temporal_Sentence_Grounding_CVPRW_2026_paper.html). Workshop · TSGV·end-to-end | 고정된 시각 특징 대신 영상 backbone과 localization head를 함께 학습하고 문장 조건부 SCADA를 제안한다. | 동결 특징의 한계와 문장 조건부 backbone 적응 비교. 초록·출판 메타데이터 |
| S002 | [ConfDiff: Confidence-Guided Representation Diffusion for Video Moment Retrieval](https://openaccess.thecvf.com/content/CVPR2026F/html/Zhao_ConfDiff_Confidence-Guided_Representation_Diffusion_for_Video_Moment_Retrieval_CVPRF_2026_paper.html). Findings · MR·HD | 신뢰도에 따라 시간 표현에 노이즈를 주고 diffusion으로 경계 모호성을 정제한다. | 경계 불확실성을 MR와 HD의 공동 표현에 반영한다. 초록·출판 메타데이터 |
| S003 | [How Should Video LLMs Output Time? An Analysis of Efficient Temporal Grounding Paradigms](https://openaccess.thecvf.com/content/CVPR2026W/ECV/html/Jin_How_Should_Video_LLMs_Output_Time_An_Analysis_of_Efficient_CVPRW_2026_paper.html). Workshop · VTG·출력 설계 | 동일한 소형 VLM과 학습 조건에서 숫자 생성·시간 토큰·연속 디코딩의 정확도와 효율을 비교한다. | 모델 규모와 출력 형식의 영향을 분리해 비교한다. 초록·출판 메타데이터 |
| S004 | [Mamba-VMR: Multimodal Query Augmentation via Generated Videos for Precise Temporal Grounding](https://cvpr.thecvf.com/virtual/2026/poster/41311). Findings · VCMR·생성 질의 증강 | 생성한 짧은 영상을 시간 prior로 활용하고 질의 관련 토큰 선택 및 양방향 상태 공간 모델로 영상과 구간을 함께 찾는다. | 다중 행동 질의에서 텍스트·정적 이미지의 동작 정보 부족을 보완한다. 초록·출판 메타데이터 |
| S005 | [Towards Robust Zero-Shot Video Temporal Grounding](https://openaccess.thecvf.com/content/CVPR2026W/GRAIL-V/html/Banditakkarakul_Towards_Robust_Zero-Shot_Video_Temporal_Grounding_CVPRW_2026_paper.html). Workshop · Zero-shot VTG·평가 | 의미 검색과 시각적 경계 보정을 분리하고 테스트셋 튜닝을 허용하지 않는 프로토콜을 제시한다. | zero-shot 성능의 공정한 비교와 경계 보정 기준. 초록·출판 메타데이터 |

### ACM MM

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| S006 | [Audio for Sports Highlight Detection: A Comparative Empirical Study](https://2026.acmmm.org/site/technical-programme.html). Workshop / MMSports · HD·스포츠·오디오 | 오디오 단독·영상·융합 baseline과 분리된 음원별 기여 비교. | 스포츠 highlight에서 해설·관중 소리의 역할. Workshop. 공식 목록·출판 메타데이터 |
| S007 | [QHCM-Mamba: Query-Conditioned Hierarchical Causal Memory for Online Video Moment Retrieval](https://2026.acmmm.org/site/technical-programme.html). Demo and Video · online MR·Mamba | QHCM-Mamba: query-conditioned causal memory로 streaming 구간 검색. | 미래 프레임이 없는 온라인 설정의 검색. Demo 트랙. 초록·출판 메타데이터 |

### ACL

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| S008 | [ArrowGEV: Grounding Events in Video via Learning the Arrow of Time](https://aclanthology.org/2026.findings-acl.1730/). Findings · VTG·시간 방향·RL | 순방향·역방향 영상의 의미 변화 여부에 따라 다른 grounding 보상을 적용. | 정적 외형에 의존하는 시간 이해의 편향을 줄이는 학습. 초록·출판 메타데이터. 온라인 2026/7 |
| S009 | [EchoMLLM: Incentivizing Echocardiographic Video Understanding with Keyframe Grounding and Report Generation](https://aclanthology.org/2026.findings-acl.1001/). Findings · keyframe grounding·의료 | 심장 주기의 모호성을 고려한 keyframe grounding과 보고서 생성 학습. | 반복 동작에서 한 프레임 정답과 여러 동등 정답을 구별하는 평가. 초록·출판 메타데이터. 온라인 2026/7 |
| S010 | [EMCompress: Video-LLMs with Endomorphic Multimodal Compression](https://aclanthology.org/2026.findings-acl.8/). Findings · 질의 기반 영상 압축 | EMCompress: 답변에 필요한 정보를 보존하는 영상·질의 압축 과제와 baseline. | 프레임을 줄이면서 검색 질의의 의미를 보존하는 전처리. 초록·출판 메타데이터. 온라인 2026/7 |
| S011 | [TemporalVLM: Video LLMs for Temporal Reasoning in Long Videos](https://aclanthology.org/2026.findings-acl.70/). Findings · VTG·HD·dense captioning | 겹치는 시간 창과 timestamp를 결합하고 BiLSTM으로 전체 문맥을 통합. | VTG와 HD를 함께 평가하는 장기 시간 표현. 초록·출판 메타데이터. 온라인 2026/7 |

### EMNLP

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| S012 | [Anom3W: A Unified Benchmark for Video Anomaly Grounding and Understanding](https://aclanthology.org/2026.findings-emnlp.1973/). Findings · 이상 이벤트 grounding·benchmark | 비디오 이상 이벤트의 위치와 의미를 함께 평가하는 benchmark. | 이상 장면의 시간 구간 검색과 설명의 공동 평가. 초록·출판 메타데이터. 온라인 2026/10 |
| S013 | [Efficient Frame Selection for Long Videos at Test Time with Attention-Based MLLM Selectors](https://aclanthology.org/2026.findings-emnlp.1893/). Findings · 프레임 선택·긴 영상 | MLLM attention 기반 selector로 추론 시 필요한 프레임을 선택. | 제한된 프레임 예산 아래 MR의 관찰 누락을 줄이는 전처리. 초록·출판 메타데이터. 온라인 2026/10 |
| S014 | [Investigating Query-Insensitive Behavior in Spatio-Temporal Video Grounding](https://aclanthology.org/2026.findings-emnlp.2423/). Findings · STVG·negative-aware evaluation | 무관한 질의나 텍스트 없이도 그럴듯한 구간을 출력하는 STVG의 편향을 분석. | 정답이 없는 질의와 query-insensitive 실패를 평가. 초록·출판 메타데이터. 온라인 2026/10 |
| S015 | [Learning Compositional Spatio-Temporal Video Grounding with Synthetic Curriculum](https://aclanthology.org/2026.findings-emnlp.18/). Findings · STVG·구성적 질의 | CompSTVG: 속성·관계·시간 난이도를 제어한 benchmark와 curriculum RL. | 여러 조건을 동시에 만족하는 질의의 모호성 분석. 초록·출판 메타데이터. 온라인 2026/10 |
| S016 | [SynAV: Integrated Grounding and Captioning for Fine-grained Omni Video Understanding via Balanced Audio-Visual Synergy](https://aclanthology.org/2026.findings-emnlp.581/). Findings · VTG·audio-visual·dense captioning | SynAV: 계층적 모달 정렬과 timestamp가 있는 교차 배치로 grounding·captioning을 공동 학습. | 오디오와 영상의 초기 상호작용을 활용하는 시간 정렬. 초록·출판 메타데이터. 온라인 2026/10 |
| S017 | [The Target Is a Predicate: Predicate-State Grounding for Semantic-Level Video Reasoning Segmentation](https://aclanthology.org/2026.findings-emnlp.938/). Findings · 상태 조건·RVOS | PSG: 객체 정체성 대신 시간별 ACTIVE/VACANT predicate 상태를 예측한 뒤 mask 출력. | 빈 구간과 대상 전환을 다루는 MR·HD의 거절 평가에 참고. 초록·출판 메타데이터. 온라인 2026/10 |
| S018 | [UniSurgBench: Benchmarking Surgical Video Understanding with Step-wise Reasoning and Workflow Aligned Evaluation](https://aclanthology.org/2026.findings-emnlp.1650/). Findings · 수술 grounded VideoQA | 수술 영상의 답변·구조화 추론·시간 근거를 함께 평가. | 언어적으로 올바른 설명과 실제 영상 근거의 불일치를 분석. 초록·출판 메타데이터. 온라인 2026/10 |

### EACL

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| S019 | [See More, Store Less: Memory-Efficient Resolution for Video Moment Retrieval](https://aclanthology.org/2026.findings-eacl.87/). Findings · MR·프레임 압축 | SMORE: 질의 기반 캡션과 중요도 조절, 적응적 프레임 압축. | 메모리 예산 아래에서 높은 시간 해상도를 유지. 초록·출판 메타데이터. 온라인 2026/3 |

## 채택 또는 출판 연도 확인 대기


### TPAMI

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| P001 | [Weakly and Single-Frame Supervised Temporal Sentence Grounding With Gaussian-Based Contrastive Proposal Learning](https://ieeexplore.ieee.org/document/11301624/). 미확인 · TSG | 제목과 출판사 등록 메타데이터 확인. 세부 방법·실험 결과는 미검토. | 연도 보류: Crossref 2026, PubMed 2025-12-16 Early Access. 2026 권호 미확인. 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |

### Computer Vision and Image Understanding

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| P002 | [Evidential learning for Uncertainty-Aware Video Temporal Grounding and Rejection](https://linkinghub.elsevier.com/retrieve/pii/S1077314226003346). 미확인 · VTG·거절·불확실성 | ELVTG는 evidential learning으로 시간 구간 localization과 존재하지 않는 질의의 rejection을 함께 다룸. | 2026 미래 권호·기준일 이전 온라인 출판일 미확인. 항상 정답 구간이 존재한다는 폐쇄형 가정 완화. 초록·출판 메타데이터 |
| P003 | [Moment alignment transformer for video-to-video moment retrieval](https://linkinghub.elsevier.com/retrieve/pii/S1077314226003267). 미확인 · MR·영상 질의 | MATR은 query video와 target video 사이의 alignment를 학습하고 구간 경계를 예측. | 2026 미래 권호·기준일 이전 온라인 출판일 미확인. 자연어 외에 영상 자체를 질의로 사용하는 moment retrieval. 초록·출판 메타데이터 |

### Pattern Recognition

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| P004 | [Beyond aggregate metrics: Scale-balanced temporal grounding via semantic diffusion encoding and structure-aware decoding](https://linkinghub.elsevier.com/retrieve/pii/S0031320326012720). 미확인 · VTG·길이별 평가 | 길이별 성능 격차가 aggregate metric에 가려지는 문제를 다루며 semantic diffusion encoding과 structure-aware decoding을 제시. | 2026 미래 권호·기준일 이전 온라인 출판일 미확인. 짧은 구간 실패와 scale-balanced 평가. 초록·출판 메타데이터 |
| P005 | [Self-paced contrastive learning with multiple negative proposals for weakly supervised temporal sentence grounding](https://linkinghub.elsevier.com/retrieve/pii/S0031320326015098). 미확인 · TSG | 제목상 여러 negative proposal과 self-paced contrastive learning을 이용한 약지도 TSG. 초록·본문의 세부 검토는 미실시. | 2026 미래 권호·기준일 이전 온라인 출판일 미확인. 영상의 시간 구간 탐색·학습·평가 설계를 비교하기 위한 후속 검토 후보(제목 기반). 제목·출판 메타데이터 |
| P006 | [Temporal grounding of Video Large Language Model via holistic event perception and matching](https://linkinghub.elsevier.com/retrieve/pii/S0031320326018947). 미확인 · VTG·MLLM | E.M.Ground는 event token과 다중 해상도 특징을 이용해 query event의 영상 내 timestamp 정렬을 다룸. | 2026년 현재 공개 출판사 레코드·2027 권호(정확한 온라인 출판일 미확인). MLLM visual compression 이후 이벤트 경계 보존. 초록·출판 메타데이터. 출판연도 2027 |

### arXiv/저자 공개

| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |
|---|---|---|---|
| P007 | [Conformal Coverage Guarantees for Any Video Temporal Grounder](https://arxiv.org/abs/2608.07434). Preprint / Under review · VTG·불확실성·coverage | COVER: 보정 데이터로 기존 grounder의 시간 구간을 확장해 목표 coverage를 갖는 영역을 출력. | 2027 학회 제출·심사 중, 2026 채택 집계 제외. 단일 경계 예측을 넘어 시간 구간의 신뢰성과 coverage를 평가. 초록·출판 메타데이터 |
| P008 | [CoSTL: Comprehensive Spatial-Temporal Representation Learning for Moment Retrieval and Highlight Detection](https://arxiv.org/abs/2606.01149). Preprint / Under review · MR·HD | 텍스트 기반 세밀한 공간 인코딩과 다중 스케일 시간 지각. | 2026 학회·저널 채택 미확인. 이미지 내부 단서와 시간 표현의 결합. 초록·출판 메타데이터 |
| P009 | [Cultural Video Corpus Moment Retrieval](https://buraksatar.github.io/publications/cultural-vcmr/). Preprint / Under review · VCMR·문화 맥락 | 문화적 맥락의 검색을 영상 코퍼스 모먼트 검색으로 확장하는 진행 중 연구. 저자 페이지에 preprint 미공개 명시. | 2027 학회 제출·심사 중, 2026 채택 집계 제외. 진행 중 연구 추적용. 2026 채택 논문 집계에서 제외. 제목·출판 메타데이터 |
| P010 | [EviDETR: Preserving Query-Relevant Temporal Evidence for Moment Retrieval and Highlight Detection](https://arxiv.org/abs/2609.30724). Preprint / Under review · MR·HD | SFR·sparse MoE·MR-to-HD fusion으로 질의 근거를 보존. | 2027 학회 제출·심사 중, 2026 채택 집계 제외. MR 결과를 clip별 HD로 전달하는 구조. 2027 제출 목록에 포함하며 채택 논문 수와 별도 집계. 초록·출판 메타데이터 |
| P011 | [SuperClip Pyramid for Video Temporal Grounding](https://arxiv.org/abs/2610.26925). Preprint / Under review · VTG·MR·HD | 의미적으로 연결된 clip을 묶은 가변 길이 SuperClip pyramid. | 2026 학회·저널 채택 미확인. 균일 downsampling 대신 의미 경계에 맞는 계층 표현. 초록·출판 메타데이터 |
| P012 | [VERDICT: Unleashing Cross-Method Complementarity for Spatio-Temporal Video Grounding through Debate](https://wjysite.com/). Preprint / Under review · STVG·다중 방법·debate | 토론을 통한 시공간 grounding 기법의 상호 보완 연구 제목. 공개 원문 미확보. | 2027 학회 제출·심사 중, 2026 채택 집계 제외. 진행 중 연구 추적용. 2026 채택 논문 집계에서 제외. 제목·출판 메타데이터 |
| P013 | [When Agreement Lies: Counterfactual Evidence for Detecting and Recovering False Confidence in Video Temporal Grounding](https://margaretcaim.github.io/publications/). Preprint / Under review · VTG·반사실 근거·신뢰성 | 반사실 증거를 이용한 VTG의 잘못된 확신 검출·보정 연구 제목. 공개 원문 미확보. | 2027 학회 제출·심사 중, 2026 채택 집계 제외. 진행 중 연구 추적용. 2026 채택 논문 집계에서 제외. 제목·출판 메타데이터 |

## 조사 범위와 남은 한계

CVPR는 본회의 4,042편 제목 및 공식 Downloads에서 초록이 공개된 4,068개 포스터 항목을 검색했다. ECCV는 중복을 제거한 2,834편의 전체 공개 제목·초록을 검색했다. NeurIPS·ICML·ICLR는 전체 포스터 인덱스 제목을 검색하고 확장 후보 767편의 공식 초록을 대조했다. 이 숫자는 조사한 인덱스·초록 수이며 최종 관련 논문 수 또는 메인트랙 논문 수와 다르다.

TPAMI·IJCV·TIP·TMM·TCSVT·TOIS·TOMM·TASLP는 출판사가 Crossref에 등록한 2026 발행 메타데이터의 전체 제목 6,450건을 내려받아 대조했다. DOI 고유 건수와 API 전체 건수가 일치하는지 확인했다. 여기에 6개 동의어별 상위 200건의 확장 저널 검색과 개별 DOI 검증을 더했다. 발행 메타데이터에 미래 권호가 포함될 수 있으므로 기준일 이전 공개일을 확인하지 못한 논문은 보류했다.

공식 전체 목록 조사와 동의어 검색을 함께 수행했지만 검색 가능한 공개 자료에 한정된다. 전체 논문의 모든 초록·본문을 읽은 것은 아니며, 핵심 8저널 외 모든 저널의 전체 목차를 대조한 조사도 아니다. 인접 논문과 워크숍은 참고 가치에 따라 선별했다. 아직 공개되지 않은 자료, 제목·초록의 표현이 다른 항목, 기준일 이후 채택·출판은 추가될 수 있다.

ECCV 공식 AcceptedPapers는 publisher checks 이전의 preliminary 목록임을 명시한다. NeurIPS의 세부 트랙이 확인되지 않은 항목은 Main 또는 Datasets로 추정하지 않았다. ACM MM Datasets는 Main Track와 구분했다. Surgical Video Temporal Grounding은 MICCAI 2026 행사 논문이지만 Springer 인용연도는 2027이다. TOIS DRONE 논문은 SIGIR 프로그램에도 등장하나 저널 한 편으로만 집계했다.

| 범위 | 조사 방법 | 공식 출처 |
|---|---|---|
| CVPR | 본회의 4,042편 제목 및 공식 공개 초록 전체. CVF 본회의 목록 전체 제목 대조. Downloads 포스터 5,022건 중 공개 초록 4,068건 전체 문자열 검색. 관련 후보 143편 개별 원문 페이지 확인. | [공식 자료 1](https://openaccess.thecvf.com/CVPR2026?day=all), [공식 자료 2](https://cvpr.thecvf.com/Downloads/2026) |
| ECCV | 공식 목록의 중복을 제거한 2,834편 제목·초록 전체. AcceptedPapers 및 Downloads 전체 공개 초록 대조. 별도 후보 118편의 개별 페이지로 링크와 기여 보완. | [공식 자료 1](https://eccv.ecva.net/Conferences/2026/AcceptedPapers), [공식 자료 2](https://eccv.ecva.net/Downloads/2026) |
| NeurIPS | 공식 포스터 인덱스 9,146개 제목. 3개 학회 전체 제목 검색 후 확장 후보 767편의 공식 초록 대조(3개 학회 합계). | [공식 자료 1](https://neurips.cc/Downloads/2026) |
| ICML | 공식 포스터 인덱스 6,628개 제목. 3개 학회 전체 제목 검색 후 확장 후보 767편의 공식 초록 대조(3개 학회 합계). | [공식 자료 1](https://icml.cc/Downloads/2026) |
| ICLR | 공식 포스터 인덱스 5,467개 제목. 3개 학회 전체 제목 검색 후 확장 후보 767편의 공식 초록 대조(3개 학회 합계). | [공식 자료 1](https://iclr.cc/Downloads/2026) |
| AAAI | Crossref total4920건 중 DOI중복제거4916개 등록 제목 점검; 직접 MR/VTG/HD는 기존4편 재확인. 인접9편 선별.. 공식 OJS 개별 제목·초록·날짜·DOI 검증에 더해, Crossref ISSN2374-3468의 2026 발행 등록목록 5페이지를 수집해 DOI 중복제거 4916개 제목을 scan. temporal ground/localiz, moment, highlight, NLQ, video retrieval/sampling 동의어를 검색. | [공식 자료 1](https://ojs.aaai.org/index.php/AAAI/issue/archive), [공식 자료 2](https://api.crossref.org/journals/2374-3468/works?filter=from-pub-date:2026-01-01,until-pub-date:2026-10-29&rows=1000) |
| WACV | Main 전체 제목; 선별 논문 개별 초록. 직접4, 인접4.. 공식 Main 전체 831편 제목을 파싱, temporal/ground/moment/highlight/video/frame-select/dense-caption 후보 선별 후 8편 개별 페이지 메타데이터·초록 검증. | [공식 자료 1](https://openaccess.thecvf.com/WACV2026?day=all) |
| ACM MM | 2026-10-28 갱신 전체 공개 프로그램 제목·초록. 직접 Main10+Datasets1, 인접 Main6. 별도 Demo1, MMSports workshop1.. 공식 technical-programme.js가 사용하는 공개 program-data.json을 내려받아 중복 제거한 2143개 paper_id의 제목·초록을 검색. track 필드(Main Track/Datasets/Demo and Video/MMSports)별 집계. | [공식 자료 1](https://2026.acmmm.org/site/technical-programme.html), [공식 자료 2](https://2026.acmmm.org/site/program-data.json) |
| SIGIR | 프로그램 전체 제목·초록. 직접 Full2+Short1. 인접 Full2. TOIS 발표 논문1은 TOIS로 분리.. 공식 프로그램 669개 제목 및 해당 초록 전부에서 후보 검색. Full/Short/TOIS badge로 논문 유형 구분. | [공식 자료 1](https://sigir2026.org/program.html) |
| IJCAI | 전체 제목. 직접 과제 후보0, 인접 선별1.. 공식 972편 전체 제목에서 temporal/ground/moment/highlight/video 계열 검색. 인접 LFS 개별 원문 페이지 검토. | [공식 자료 1](https://ijcai.org/proceedings/2026/) |
| ACL | Main 및 Findings 전체 제목·초록. 직접 Main2+Findings2, 인접 Main2+Findings2 선별.. 공식 Long2222, Short74, Findings2163편의 전체 제목·초록을 다운로드해 직접 과제 표현과 관련 기술을 검색. 선택 항목은 개별 페이지에서 저자·발행일·DOI 대조. | [공식 자료 1](https://aclanthology.org/volumes/2026.acl-long/), [공식 자료 2](https://aclanthology.org/volumes/2026.acl-short/), [공식 자료 3](https://aclanthology.org/volumes/2026.findings-acl/) |
| EACL | 직접 SMORE (Findings) 1편 확인.. 공식 Long394, Findings354편 전체 제목·초록 검색. | [공식 자료 1](https://aclanthology.org/volumes/2026.eacl-long/), [공식 자료 2](https://aclanthology.org/volumes/2026.findings-eacl/) |
| EMNLP | 직접 Main3+Findings1, 인접 Main4+Findings6 선별.. 공식 Main2704, Findings2478편 전체 제목·초록 검색 및 선별 논문 개별 메타데이터 확인. | [공식 자료 1](https://aclanthology.org/volumes/2026.emnlp-main/), [공식 자료 2](https://aclanthology.org/volumes/2026.findings-emnlp/) |
| MICCAI | 직접 SurgVTG 1편.. 공식 categories의 전체 제목을 temporal grounding/moment retrieval/highlight detection으로 검색. SurgVTG Society 원문과 Springer 출판 metadata 대조. | [공식 자료 1](https://papers.miccai.org/miccai-2026/categories/) |
| ICASSP | 직접6, 인접4. EAM/LARS는 IEEE 공식 초록, Sounding Highlights는 저자 arXiv 초록까지 검토.. 공식 4589개 채택 제목 전체에서 VTG/MR/HD/PRVR 및 동의어 검색. 관련 10편 개별 공식 paper 프로그램의 저자·발표 확인. | [공식 자료 1](https://cmsworkshops.com/ICASSP2026/papers/accepted_papers.php) |
| 핵심 저널 8곳 | 2026 발행 메타데이터 6,450개 전체 제목 대조. TIP 804건; IJCV 472건; TPAMI 1,188건; TOMM 370건; TASLP(new title) 373건; TOIS 169건; TCSVT 1,573건; TMM 1,501건. DOI 고유 건수와 API total 일치 확인. 제목·동의어로 screening 후 추가 논문 검증. | [공식 자료 1](https://api.crossref.org/works) |
| 확장 저널 검색 | 6개 동의어의 Crossref 제목 검색 결과 각 상위 200건 및 추가 DOI 검증. 6개 동의어 query.title 검색×상위200건 screening을 시행한 후, 8개 핵심저널 TPAMI/IJCV/TIP/TMM/TCSVT/TOIS/TOMM/TASLP의 2026 전체 등록 제목6450건 census로 보완. 나머지 확장 저널은 query 기반·개별 DOI 검증. | [공식 자료 1](https://api.crossref.org/works) |

검색 동의어: video temporal grounding, temporal video grounding, video moment retrieval, natural language video localization, temporal sentence grounding/localization, video corpus moment retrieval, NLQ, multi-segment grounding, temporal answer grounding, highlight detection/localization, video saliency, query-focused summarization, frame selection, grounded VideoQA.

워크북에서 제목 키워드, Venue, 트랙, 상태, 확인 수준을 필터링할 수 있다. 데이터셋·코드가 비어 있으면 초록·현재 자료에서 확인하지 못했다는 뜻이다. 코드 링크가 있어도 실행 가능성과 라이선스를 검증한 것은 아니다.
