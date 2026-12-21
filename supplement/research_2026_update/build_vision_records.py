import json,re,hashlib,html
from pathlib import Path
from bs4 import BeautifulSoup

root=Path(__file__).parent
old=json.loads((root.parent/'research_2026/papers.json').read_text())
pages=json.loads((root/'vision_abstracts.json').read_text())
bytitle={p['title']:p for p in pages}
eccv={p['name']:p for p in json.loads((root/'sources/eccv_data.json').read_text())}

new={
 'EgoExo-Con:':('direct','VTG·평가·다중시점','동일 이벤트의 동기화된 1인칭·3인칭 영상에서 시간 검증과 구간 grounding의 정답성 및 일관성을 평가하고 View-GRPO를 제안한다.','단일 시점 성능만으로 드러나지 않는 시간 추론의 불일치를 점검한다.'),
 'ChronusOmni:':('direct','시청각 VTG','시각·오디오·텍스트 타임스탬프를 함께 정렬하고 명시적·암묵적 시청각 temporal grounding을 학습한다. ChronusAV 데이터셋을 제시한다.','영상만 보는 VTG를 발화와 시각 사건의 시간 대응으로 확장한다.'),
 'ForeSea:':('direct','VCMR·다중모달 질의','이미지와 텍스트 질의로 장시간 다중 카메라 감시 영상의 사건을 검색하고 시간을 찾는다. ForeSeaQA와 추적·검색·추론 파이프라인을 제시한다.','텍스트 단독 질의를 넘는 실제 검색과 시간 구간 평가를 비교한다.'),
 'VideoSearch-R1:':('direct','VCMR','검색 질의를 연속 잠재 공간에서 수정하는 Soft Query Refinement와 다회 검색·추론을 GRPO로 학습한다.','주어진 단일 영상 가정을 넘어 영상 검색 실패와 구간 grounding을 함께 다룬다.'),
 'Understanding Temporal Logic Consistency':('adjacent','시간 논리 일관성','시점별 영상 토큰을 구분하지 못하는 교차모달 attention을 분석하고 TCAS로 시간 판별력을 강화한다.','질문 재표현에 대한 grounding 일관성과 시간 해상도를 개선할 아이디어.'),
 'Learning Transferable Temporal Primitives':('adjacent','합성데이터·시간 추론','합성 영상으로 방향·속도·상태 추적 등 시간 원리를 학습하는 SynRL을 제시하고 실제 영상 과제로 전이를 평가한다.','비싼 VTG 주석을 보완할 시간 지각 학습 데이터 설계.'),
 'Chain-of-Frames:':('adjacent','프레임 근거 추론','관련 프레임을 명시적으로 참조하는 단일 단계 추론과 CoF-Data로 시간적 불일치를 줄인다.','설명에서 주장한 프레임과 실제 시간 근거를 연결하는 방법.'),
 'OmniGround:':('adjacent','STVG·벤치마크','복잡한 실제 질의와 다양한 객체를 포함하는 STVG 벤치마크 및 시간 검색 후 전파하는 PG-TAF를 제시한다.','시간 구간과 객체 위치를 함께 다룰 때의 일반화 및 복잡한 질의 평가.'),
 'SARL-STG:':('adjacent','STVG·강화학습','시간 추론 모듈과 개방어휘 객체 검출기를 결합하고 공간 신호로 시간 예측을 반복 보정한다.','공간 grounding의 품질을 시간 경계 보정 보상으로 활용한다.'),
 'Wavelet-based Frame Selection':('adjacent','프레임 선택·의미 경계','질의와 프레임의 유사도 신호를 wavelet으로 정제해 의미 경계를 찾고 구간별 프레임 예산과 다양성을 배분한다.','정답 구간의 경계를 보존하는 다중 해상도 샘플링 아이디어.'),
 'TF-CADE:':('adjacent','Zero-shot TAL','행동 관련 foreground를 중심으로 텍스트와 영상 특징을 정렬하고 불확실한 클래스 점수를 재가중한다.','open-vocabulary grounding의 배경 억제와 클래스 일반화 비교.'),
 'Memory Matters:':('adjacent','Zero-shot TAL·테스트시 적응','고신뢰 행동 특징을 lookup table에 축적하고 현재 영상 문맥에 맞춰 적응한다.','영상 간 축적한 기억으로 시간 구간 탐색을 보완할 가능성.'),
 'SAIL:':('adjacent','약지도 DVC','시간 경계 주석 없이 캡션과 영상의 의미 유사도로 마스크를 학습하고 LLM 캡션 증강으로 정렬 신호를 보완한다.','약지도 시간 localization과 다중 이벤트 대응.'),
 'Stay in your Lane:':('adjacent','DVC·다중 구간','localization과 captioning query를 분리하고 상호 겹침을 억제해 중복 이벤트 예측을 줄인다.','MR의 query collapse와 구간 중복 억제 설계 비교.'),
 'StreamRAG:':('adjacent','스트리밍 검색','실시간 이벤트 경계 분할, 토큰 재사용, 질의의 시간 민감도에 따른 검색 게이트를 결합한다.','오프라인 MR을 스트리밍 이벤트 인덱싱으로 확장할 때 참고.'),
 'CaST-Bench:':('adjacent','근거기반 VideoQA','답변과 함께 여러 시공간 근거를 잇는 인과 사슬을 평가하는 벤치마크를 제시한다.','시간 구간을 찾은 뒤 정답 근거의 충실도까지 평가한다.'),
 'ScanFocus:':('adjacent','STVG·경계 보정','전체 영상을 성기게 탐색한 뒤 경계 주변을 조밀하게 샘플링하여 시간 경계를 보정한다.','낮은 FPS 입력에서 손실되는 짧은 사건·경계 복원 설계.'),
 'QSVideo:':('adjacent','질의조건부 프레임 검색','질의를 객체·행동·위치에 맞게 바꾸고 관련성과 다양성 및 시간 정렬을 함께 고려한다.','한정된 프레임 예산으로 질의 관련 증거를 유지한다.'),
 'LENS:':('adjacent','키프레임·시공간 확대','질의에 맞춰 공간적 확대와 시간 범위 확장 사이에 제한된 프레임 예산을 배분한다.','짧은 구간의 세부와 긴 영상의 문맥을 함께 살핀다.'),
 'QCA:':('adjacent','질의조건부 키프레임','영상 구간별 질의 관련성과 내용 차이를 추정해 프레임 예산을 배분하고 관련성과 다양성을 함께 유지한다.','HD·MR 앞단의 budgeted sampling 비교.'),
 'ReQuest:':('adjacent','질문조건부 프레임 선택','질문별 프레임 선택, 불확실할 때 추가 추론, 난도에 맞춘 시간 NMS를 결합한다.','고정 프레임 간격을 질의와 난도에 따라 바꾸는 전략.'),
 'Training-free Uncertainty Guidance':('adjacent','불확실성 기반 탐색','입력 증거를 추가했을 때 응답 불확실성이 줄어드는 정도로 시각 후보를 선택하며 temporal grounding에도 적용한다.','학습 없이 추가로 볼 구간을 정하는 탐색 기준.'),
 'LongEgoRefer:':('adjacent','장시간 1인칭 STVG','대상 객체가 드물게 등장하는 긴 Ego4D 영상의 시공간 referring 표현 벤치마크를 제시한다.','희소한 정답 구간과 장시간 문맥을 함께 평가한다.'),
 'MomentSeg:':('adjacent','Referring VOS·모먼트 샘플링','질의 관련 모먼트를 먼저 선택하여 referring video object segmentation의 표적 일관성을 개선한다.','시간 검색을 공간 분할의 앞단으로 연결하는 설계.'),
 'Video-HolmesV2:':('adjacent','시청각 근거 VideoQA','장시간 영상에서 정답과 정확한 시공간 시청각 근거를 함께 평가하고 오디오·텍스트 기반 토큰 압축을 제시한다.','답변 정확도와 구간 근거의 충실도를 분리해 평가한다.'),
 'Keep It Simple:':('adjacent','장시간 메모리 검색','다중키 에피소드 기억을 검색하고 검색된 구간 주변으로 시간 범위를 확장하는 MERIT를 제시한다.','초장시간 영상에서 높은 recall의 후보 검색과 국소 확장.'),
 'EatVid-Bench:':('adjacent','도메인 시간 평가','자연스러운 식사 행동 영상에서 세밀한 시간 지각·횟수 세기·근거 추론을 평가한다.','서브초 단위 사건과 프레임 간 행동 변화의 평가 사례.'),
}

records=[]
for p in old:
    if p['venue'] not in ['CVPR','ECCV'] or p['id']>=62:continue
    q=bytitle.get(p['title']);e=eccv.get(p['title'])
    if not q and not e:raise ValueError(p['title'])
    rec=dict(title=p['title'],venue=p['venue'],year=2026,status='본회의 공식 논문집' if p['venue']=='CVPR' else '본회의 공식 채택 목록',relation='direct' if p['relation']=='직접' else 'adjacent',task=p['task'],summary_ko=p['summary'],why_ko=p['why'],official_url=p['official'],paper_url=p['paper'],code_url=p.get('code',''),verification='공식 개별 페이지 초록 확인',source_urls=[p['official']],legacy_id=p['id'])
    records.append(rec)
for prefix,(relation,task,summary,why) in new.items():
    matches=[p for p in pages if p['title'].startswith(prefix)]
    if not matches:matches=[dict(title=p['name'],venue='ECCV',url=p['virtualsite_url'],abstract=p['abstract'],links=[]) for p in eccv.values() if p['name'].startswith(prefix)]
    if len(matches)!=1:raise ValueError((prefix,len(matches)))
    p=matches[0]
    records.append(dict(title=p['title'],venue=p['venue'],year=2026,status='본회의 공식 논문집' if p['venue']=='CVPR' else '본회의 공식 채택 목록',relation=relation,task=task,summary_ko=summary,why_ko=why,official_url=p['url'],paper_url=p['url'],code_url='',verification='공식 공개 초록 확인',source_urls=[p['url']]))

for p in records:
    q=bytitle.get(p['title'])
    if q:
        src=root/'vision_pages'/(p['venue'].lower()+'_'+hashlib.sha1(q['url'].encode()).hexdigest()[:12]+'.html')
        soup=BeautifulSoup(src.read_text(),'html.parser')
        authors=[m.get('content') for m in soup.select('meta[name="citation_author"]')]
        if authors:p['authors']='; '.join(authors)
        if q.get('metadata',{}).get('citation_pdf_url'):p['paper_url']=q['metadata']['citation_pdf_url']
        elif q.get('links'):
            pdfs=[u for u in q['links'] if u.endswith('.pdf')]
            if pdfs:p['paper_url']=pdfs[-1] if p['venue']=='ECCV' else 'https://openaccess.thecvf.com'+pdfs[0]
        links=q.get('links',[])
        codes=[u for u in links if 'github.com' in u]
        inabs=re.findall(r'https://github\.com/[^\s<>]+',q['abstract'])
        if not p['code_url'] and codes+inabs:p['code_url']=(codes+inabs)[0].rstrip('.,')
        arxiv=[u for u in links if 'arxiv.org/abs/' in u]
        if arxiv:p['arxiv_url']=arxiv[0]
        p['abstract']=q['abstract']
    e=eccv.get(p['title'])
    if e:
        p['authors']=html.unescape(e['speakers/authors']);p['abstract']=e['abstract']
        p['verification']='공식 AcceptedPapers 제목 및 Downloads 전체 초록 확인'
        p['source_urls']+=['https://eccv.ecva.net/Conferences/2026/AcceptedPapers','https://eccv.ecva.net/Downloads/2026']
    p['track']='Main';p['checked_at']='2026-10-29';p['publication_year']=2026

(root/'vision_venues.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))
print('records',len(records),'direct',sum(p['relation']=='direct' for p in records))
