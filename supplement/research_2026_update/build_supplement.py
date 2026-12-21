import json,re
from pathlib import Path
from bs4 import BeautifulSoup
root=Path(__file__).parent
candidates=json.loads((root/'supplement_candidates.json').read_text())
out=[]
summaries={
62:('MR·HD','신뢰도에 따라 시간 표현에 노이즈를 주고 diffusion으로 경계 모호성을 정제한다.','경계 불확실성을 MR와 HD의 공동 표현에 반영한다.'),
63:('VTG·출력 설계','동일한 소형 VLM과 학습 조건에서 숫자 생성·시간 토큰·연속 디코딩의 정확도와 효율을 비교한다.','모델 규모와 출력 형식의 영향을 분리해 비교한다.'),
71:('Zero-shot VTG·평가','의미 검색과 시각적 경계 보정을 분리하고 테스트셋 튜닝을 허용하지 않는 프로토콜을 제시한다.','zero-shot 성능의 공정한 비교와 경계 보정 기준.'),
72:('TSGV·end-to-end','고정된 시각 특징 대신 영상 backbone과 localization head를 함께 학습하고 문장 조건부 SCADA를 제안한다.','동결 특징의 한계와 문장 조건부 backbone 적응 비교.'),
73:('VCMR·생성 질의 증강','생성한 짧은 영상을 시간 prior로 활용하고 질의 관련 토큰 선택 및 양방향 상태 공간 모델로 영상과 구간을 함께 찾는다.','다중 행동 질의에서 텍스트·정적 이미지의 동작 정보 부족을 보완한다.'),
}
for p in candidates:
    idx=p['id'];soup=BeautifulSoup((root/'sources'/f'supp_{idx}.html').read_text(),'html.parser')
    authors=[m.get('content') for m in soup.select('meta[name="citation_author"]')]
    pdf=soup.select_one('meta[name="citation_pdf_url"]')
    task,summary,why=summaries.get(idx,(p.get('task','VTG'),p.get('summary',''),p.get('why','')))
    if idx==62:venue='CVPR';track='Findings';status='Findings 공식 논문집 확인';listing='supplement'
    elif idx in [63,71,72]:venue='CVPR';track='Workshop';status='워크숍 공식 논문집 확인';listing='supplement'
    elif idx==73:venue='CVPR';track='Findings';status='공식 Findings Poster 채택 확인';listing='supplement'
    else:venue='arXiv/저자 공개';track='Preprint / Under review';status='2026 학회·저널 채택 미확인';listing='pending'
    if idx in [65,67,68,69,70]:status='2027 학회 제출·심사 중, 2026 채택 집계 제외'
    urls=[p['official']]
    if idx==73:urls+=['https://cvpr.thecvf.com/virtual/2026/poster/41311']
    rec=dict(title=p['title'],venue=venue,year=2026,publication_year=2026,track=track,status=status,relation='adjacent' if idx==69 else 'direct',task=task,summary_ko=summary,why_ko=why,official_url=urls[-1] if idx==73 else urls[0],paper_url=pdf.get('content') if pdf else p['official'],code_url=p.get('code',''),authors=authors,source_urls=urls,verification='공식 논문집 초록 확인' if listing=='supplement' and idx!=73 else ('공식 Findings Poster 표시와 arXiv 초록 확인' if idx==73 else 'arXiv 초록·Comments 또는 현재 저자 페이지 상태 확인; 채택 근거 없음'),abstract=p.get('current_abstract',''),listing=listing,checked_at='2026-10-29')
    if idx in [68,69,70]:
        rec['publication_year']=None
        rec['verification']='현재 저자 페이지의 제목·2027 학회 심사 상태 확인. 공개 초록·논문 원문 미확보.'
        rec['content_review']='title_metadata'
        rec['summary_ko']={68:'반사실 증거를 이용한 VTG의 잘못된 확신 검출·보정 연구 제목. 공개 원문 미확보.',69:'토론을 통한 시공간 grounding 기법의 상호 보완 연구 제목. 공개 원문 미확보.',70:'문화적 맥락의 검색을 영상 코퍼스 모먼트 검색으로 확장하는 진행 중 연구. 저자 페이지에 preprint 미공개 명시.'}[idx]
        rec['why_ko']='진행 중 연구 추적용. 2026 채택 논문 집계에서 제외.'
    out.append(rec)
(root/'supplement.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))

records=json.loads((root/'vision_venues.json').read_text())
data=json.loads((root/'sources/cvpr_data.json').read_text())
extra={
 'LongVT:':('도구 기반 영상 추론','시간 grounding을 영상 crop 도구로 사용해 관련 구간을 반복 탐색·재샘플링하고 VideoSIAH를 제시한다.','탐색한 구간의 증거로 답을 검증하는 coarse-to-fine 설계.'),
 'VideoSSR:':('자기지도·시간 사전과제','이상 구간 찾기·객체 세기·시간 jigsaw의 자기지도 사전과제로 주석 비용을 줄이는 VideoSSR을 제시한다.','경계 주석을 추가하지 않고 시간 지각을 학습할 아이디어.'),
}
for prefix,(task,summary,why) in extra.items():
    p=next(p for p in data if p['name'].startswith(prefix))
    if any(q['title']==p['name'] for q in records):continue
    records.append(dict(title=p['name'],venue='CVPR',year=2026,publication_year=2026,track='Main',status='본회의 공식 논문집 및 공개 초록 확인',relation='adjacent',task=task,summary_ko=summary,why_ko=why,official_url=p['virtualsite_url'],paper_url=p['virtualsite_url'],code_url='',authors=p['speakers/authors'],source_urls=[p['virtualsite_url'],'https://cvpr.thecvf.com/Downloads/2026'],verification='공식 Downloads 전체 공개 초록 확인',abstract=p['abstract'],checked_at='2026-10-29'))
(root/'vision_venues.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))
print('supplement',len(out),'vision',len(records))
