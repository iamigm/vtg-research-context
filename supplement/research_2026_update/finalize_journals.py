import json
from pathlib import Path
p=Path('research_2026_update');rows=json.load(open(p/'journals.json'))
translations={
'10.1016/j.patcog.2025.112059':'제목상 generalized transformer를 이용한 도메인 적응 영상 요약 연구.',
'10.1109/tcsvt.2025.3596006':'영상 요약의 도전 과제와 최근 발전을 정리하는 종합 서베이.',
'10.1109/tcsvt.2026.3672052':'제목상 여러 agent의 evidence grounding을 이용하는 설명 가능한 혐오 영상 탐지 연구.',
'10.1109/tcsvt.2025.3623074':'제목상 reward generator를 학습하는 reinforcement learning 기반 비지도 영상 요약.',
'10.1109/tmi.2025.3603170':'제목상 정보량과 다양성의 균형을 다루는 수술 영상 요약 연구.',
'10.1109/tmm.2025.3639956':'제목상 영상 내 장면 텍스트를 grounding하여 text-based QA를 수행하는 연구.',
'10.1016/j.bdr.2026.100621':'제목상 state-space modeling을 활용하는 joint MR·HD 연구.',
'10.1016/j.imavis.2026.105895':'제목상 LLM 기반 VTG에서 공간 특징과 동적으로 학습한 시간 특징을 대조학습으로 결합.',
'10.1007/s13042-026-03008-5':'제목상 구간 길이를 고려하는 Transformer 기반 temporal sentence grounding.',
'10.1007/s00530-025-02147-z':'제목상 LLM이 만든 질의로 의미상 유사한 질의들을 구분하는 temporal video grounding.',
'10.1007/s00530-025-02120-w':'제목상 multimodal-guided mixture-of-experts를 이용한 NLVL 편향 제거 연구.',
'10.1016/j.patcog.2026.114545':'제목상 여러 negative proposal과 self-paced contrastive learning을 이용한 약지도 TSG.',
'10.1109/tcsvt.2025.3572567':'제목상 VTG를 위한 사전학습 의미 표현의 효율적 정련 연구.',
'10.1109/tcsvt.2026.3728702':'제목상 이질적인 데이터에서 개인화 연합학습을 수행하는 temporal video grounding.',
'10.1109/tcsvt.2026.3730727':'제목상 계층적 개념 매칭을 이용하는 video temporal grounding.',
'10.1109/tcsvt.2026.3708456':'제목상 정보 밀도를 고려한 위치 인코딩으로 시간 지각을 강화하는 video grounding.',
'10.1109/tcsvt.2026.3705906':'제목상 다중 양식 모델링의 분리와 통합 localization을 이용한 corpus moment retrieval.',
'10.1109/tip.2026.3723243':'제목상 협업·적응적 보정을 활용하는 training-free corpus moment retrieval.',
'10.1109/tmm.2026.3660172':'제목상 두 분기의 implicit·explicit 상호학습을 활용한 약지도 영상문장 검색 및 grounding.',
'10.1109/tmm.2026.3654403':'제목상 특징 간 interaction을 강화하는 temporal sentence grounding network.',
'10.1109/tmm.2026.3684717':'제목상 glance supervision에서 불확실성을 고려한 distillation으로 시간 경계를 학습.',
'10.1109/tmm.2026.3684315':'제목상 moment query를 동적으로 보정하는 분포 밖 video temporal localization.',
'10.1109/tmm.2026.3734753':'제목상 timestamp와 event 사이의 양방향 일관성을 다루는 VTG.',
'10.1109/tmm.2026.3655467':'제목상 adaptive regularization을 결합한 hybrid debiasing Transformer 기반 moment localization.',
'10.1109/tmm.2026.3676163':'제목상 단일 점 supervision을 사용하는 conditional diffusion 기반 MR.',
'10.1109/tpami.2026.3694223':'제목상 계층적 문맥과 지식 확산 기반의 적응적 정렬을 이용하는 VTG.',
'10.1007/s00371-026-04645-1':'제목상 여러 차례의 추론을 사용하는 VTG 프레임워크.',
}
pending=[];final=[]
for r in rows:
 if r['doi']=='10.1109/tpami.2025.3644900':pending.append(r);continue
 if r['doi'] in translations:
  r['summary_ko']=translations[r['doi']]+' 초록·본문의 세부 검토는 미실시.'
  r['verification']='출판사가 Crossref에 등록한 제목·저널·DOI·발행 메타데이터 확인. summary는 제목으로 확인할 수 있는 범위만 기재; 상세 기법·실험 결과 미검토.'
 if r['doi']=='10.1109/tcsvt.2026.3653742':
  r['paper_url']='https://arxiv.org/abs/2504.07519';r['source_urls'].append(r['paper_url']);r['content_review']='abstract';r['verification']='출판사 등록 Crossref 메타데이터로 2026 TCSVT 출판 확인. 저자 arXiv 초록에서 Temporal Expert와 Spatial Expert 구성을 확인. 저널판 전체 정독은 미실시.'
 if r['doi']=='10.1109/tmm.2026.3685800':
  r['source_urls'].append('https://github.com/EdenGabriel/VABooster');r['content_review']='abstract';r['verification']='출판사 등록 Crossref 메타데이터로 2026 TMM 출판 확인. 저자 코드 README의 introduction에서 audio-visual dissonance 기반 MR·HD 설명 확인. 저널판 전체 정독은 미실시.'
 if r['doi']=='10.1109/tmm.2026.3722447':
  r['paper_url']='https://arxiv.org/abs/2608.02056';r['source_urls'].append(r['paper_url']);r['content_review']='abstract';r['summary_ko']='TBSG-Net은 동적 scene graph의 객체·관계에 시간 구간을 명시해 proposal-free MR의 event-centric 표현을 학습.';r['why_ko']='시간에 따라 바뀌는 객체 관계와 관계의 지속 시간을 grounding 특징에 반영.';r['verification']='출판사 등록 Crossref 메타데이터로 2026 TMM 출판 확인. 저자 arXiv 초록에서 DSG/TBSG 구성과 과제 확인; 저널판 전체 정독은 미실시.'
 if r['doi']=='10.1016/j.patcog.2026.114930':
  r['status']='2026년 현재 공개 출판사 레코드·2027 권호(정확한 온라인 출판일 미확인)';r['date_note']='Crossref created 2026-09-19는 등록일이며 온라인 출판일로 쓰지 않음. 출판사 공개 페이지에서 March2027 권호 확인.'
 r['count_as_2026_issue']=r['publication_year']==2026
 r['in_2026_online_supplement']=r['publication_year']==2027
 final.append(r)
(p/'journals.json').write_text(json.dumps(final,ensure_ascii=False,indent=2));(p/'journals_pending.json').write_text(json.dumps(pending,ensure_ascii=False,indent=2))
from collections import Counter
coverage={'checked_at':'2026-10-29','records':len(final),'relation_counts':dict(Counter(r['relation'] for r in final)),'venue_counts':dict(Counter(r['venue'] for r in final)),'content_review_counts':dict(Counter(r['content_review'] for r in final)),'method':'6개 동의어 query.title 검색의 상위 200건씩(각 raw JSON 보존)에서 제목 screening. 발견된 DOI 13건 추가 개별 조회. 공식 publisher 페이지·저자 원문·기관 기록으로 선택적 교차 검증. IEEE 직접 접근 차단은 publisher-deposited Crossref 등록 메타데이터로 보완.','crossref_queries':['video temporal grounding','video moment retrieval','temporal sentence grounding','video highlight detection','natural language video localization','video summarization'],'crossref_filter':'from-pub-date:2026-01-01,until-pub-date:2026-10-29,type:journal-article; rows=200','primary_sources':['https://api.crossref.org/works','https://link.springer.com/article/10.1007/s11263-026-02777-4','https://link.springer.com/article/10.1007/s11263-026-02831-1','https://doi.org/10.1145/3786606','https://www.sciencedirect.com/','https://arxiv.org/'],'limitations':['전체 저널의 2026 TOC를 하나씩 전부 내보낸 census는 아님. 검색어별 상위 200건의 유한한 결과를 screening한 범위로만 완전성을 주장할 수 있음.','제목·초록에 알려진 동의어가 없는 논문, 아직 등록/색인되지 않은 Early Access, 메타데이터가 2027만 표시하는 2026 온라인 논문은 추가 누락 가능.','IEEE 본문은 bot-check 및 접근 제한으로 대체로 미확인. content_review=title_metadata는 초록/본문 미검토이며 방법 세부·성능을 요약하지 않음.','adjacent 영상 요약/QA/STVG는 참고 가치에 따라 선별하였고 그 과제 전체의 전수 목록이 아님.','TASLP 및 TIP/TPAMI 등의 간접 audio-only 시간 grounding까지 포함한 전수는 수행하지 않음. 이 조사 범위는 영상 과제 중심.','Crossref created는 DOI 등록일이며 first-online 날짜로 취급하지 않음.','2025-12-16 Early Access로 보이는 TPAMI CPL은 Crossref2026/issue미정이 충돌하여 journals_pending.json에 보류.'],'year_boundary':{'online_2026_issue_2027':['LOGA: A multimodal benchmark and audio-visual fusion baseline for long-form mobile game highlight localization','A scalable late-fusion framework for weakly supervised video temporal grounding'],'issue_2027_online_date_unverified':['Temporal grounding of Video Large Language Model via holistic event perception and matching'],'pending':['Weakly and Single-Frame Supervised Temporal Sentence Grounding With Gaussian-Based Contrastive Proposal Learning']}}
(p/'journals_coverage.json').write_text(json.dumps(coverage,ensure_ascii=False,indent=2));print(json.dumps({k:v for k,v in coverage.items() if k in ['records','relation_counts','venue_counts','content_review_counts']},ensure_ascii=False))
