import json,re,csv,collections,html
from pathlib import Path

root=Path(__file__).parent
output=root.parent/'outputs/catalogue'
output.mkdir(parents=True,exist_ok=True)
read=lambda f:json.loads((root/f).read_text())
normalize=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
strval=lambda s:'; '.join(str(x) for x in s) if isinstance(s,list) else (str(s) if s is not None else '')

source_sets=['vision_venues.json','ml_venues.json','other_conferences.json','journals.json','supplement.json']
raw=[]
for name in source_sets:
    for p in read(name):raw.append(dict(p,origin_file=name))
if (root/'journals_pending.json').exists():
    pending_data=read('journals_pending.json')
    if isinstance(pending_data,dict):pending_data=pending_data.get('papers',pending_data.get('records',[]))
    for p in pending_data:
        if isinstance(p,dict) and p.get('title'):raw.append(dict(p,listing='pending',origin_file='journals_pending.json'))

names={};duplicates=[]
for p in raw:
    key=normalize(p['title'])
    if key in names:
        old=names[key];duplicates.append({'title':p['title'],'files':[old['origin_file'],p['origin_file']]})
        if p['origin_file']=='journals.json':
            p['source_urls']=list(dict.fromkeys(old.get('source_urls',[])+p.get('source_urls',[])));names[key]=p
        continue
    names[key]=p

venue_alias={'ACM TOIS':'TOIS','ACM TOMM':'TOMM','ACM TIST':'TIST','ACM MM Demo':'ACM MM','ACM MM MMSports Workshop':'ACM MM','ICASSP Workshop':'ICASSP'}
requested={'CVPR','ECCV','NeurIPS','ICML','AAAI'}
major_conf=requested|{'ICLR','ACL','EMNLP','EACL','NAACL','SIGIR','IJCAI','ACM MM'}
major_journals={'TPAMI','IJCV','TIP','TMM','TCSVT','TOIS','TOMM','TIST','TASLP'}
records=[]
future_without_online=[]
for p in names.values():
    p=dict(p)
    original_venue=p['venue']
    p['venue']=venue_alias.get(p['venue'],p['venue'])
    p['track']=strval(p.get('track',p.get('category','미확인')))
    if 'Findings' in p['venue']:
        p['venue']=p['venue'].replace(' Findings','');p['track']='Findings'
    p['relation_ko']='직접' if p.get('relation')=='direct' else '인접'
    p.setdefault('listing','direct' if p.get('relation')=='direct' else 'adjacent')
    if re.search('workshop|demo|findings',p['track']+' '+original_venue,re.I) or re.search('워크숍|데모|Findings',p.get('status',''),re.I):p['listing']='supplement'
    if 'MMSports' in original_venue:p['track']='Workshop / MMSports'
    is_journal=p['origin_file'].startswith('journal') or p['venue']=='TOIS'
    p['venue_group']='지정 학회' if p['venue'] in requested else ('확장 주요 학회' if p['venue'] in major_conf else ('주요 저널' if p['venue'] in major_journals else ('확장 저널' if is_journal else '확장 학회')))
    if p['listing']=='pending':p['venue_group']='확인 대기'
    p['year']=p.get('year',2026)
    p['publication_year']=p.get('publication_year',p['year'])
    p['first_online_date']=strval(p.get('first_online_date',p.get('online_date',p.get('publication_date',''))))
    if p['title']=='Surgical Video Temporal Grounding':p['first_online_date']='2026-09-25'
    if is_journal:
        online=p['first_online_date']
        issue=p.get('issue_date') or p.get('published_date') or ''
        if p.get('publication_year')==2027:
            if online.startswith('2026') and online<='2026-10-29':
                p['status']='2026 온라인 선공개·2027 권호';p['date_note']='온라인 공개 연도 기준 포함, 권호 연도는 2027'
            else:p['listing']='pending'
        if issue>'2026-10-29' and issue.startswith('2026') and not (online and online<='2026-10-29'):
            p['listing']='pending';p['status']='2026 미래 권호·기준일 이전 온라인 출판일 미확인';future_without_online.append(p['title'])
        if '보류' in p.get('status','') or (p.get('count_as_2026_confirmed') is False and not online.startswith('2026')):p['listing']='pending'
    p['summary_ko']=p.get('summary_ko',p.get('summary',''))
    p['why_ko']=p.get('why_ko',p.get('why',''))
    p['authors']=strval(p.get('authors',''))
    p['datasets']=strval(p.get('datasets',''))
    p['verification']=strval(p.get('verification',''))
    p['review_level']='제목·출판 메타데이터' if p.get('content_review')=='title_metadata' else ('초록·출판 메타데이터' if p.get('abstract') or p.get('abstract_en') or p.get('content_review') or '초록' in p['verification'] else '공식 목록·출판 메타데이터')
    if '제목 수준' in p['verification'] and not re.search(r'IEEE 공식 초록·DOI 확인|저자 arXiv 초록',p['verification']):p['review_level']='제목·공식 채택 목록'
    p['title_keywords']='정확 키워드' if re.search(r'video temporal grounding|moment retrieval|highlight detection',p['title'],re.I) else ('동의어·관련 표현' if re.search(r'temporal.{0,8}ground|temporal.{0,8}localiz|sentence.{0,8}ground',p['title'],re.I) else '명시 없음')
    for f in ['official_url','paper_url','code_url','doi']:p[f]=strval(p.get(f,''))
    p['checked_at']='2026-10-29'
    p['source_urls']=list(dict.fromkeys(p.get('source_urls',[])))
    if not p['source_urls'] and p['official_url']:p['source_urls']=[p['official_url']]
    # The stored abstract may mention a benchmark without giving every evaluated dataset.
    if not p['datasets']:
        abstract=p.get('abstract',p.get('abstract_en',''))
        dataset_names=['QVHighlights','Charades-STA','TACoS','Ego4D-NLQ','Ego4D','MAD','ActivityNet','TVSum','SumMe','YouCook2','TVR','DiDeMo','MSRVTT','VideoMME','Video-MME','MLVU','LongVideoBench']
        p['datasets']='; '.join(x for x in dataset_names if re.search(re.escape(x),abstract,re.I))
    records.append(p)

venue_order=['CVPR','ECCV','NeurIPS','ICML','AAAI','ICLR','ACM MM','ACL','EMNLP','EACL','NAACL','SIGIR','IJCAI','WACV','ICASSP','MICCAI','TPAMI','IJCV','TIP','TMM','TCSVT','TOIS','TOMM']
list_order=['direct','adjacent','supplement','pending']
records.sort(key=lambda p:(list_order.index(p['listing']),venue_order.index(p['venue']) if p['venue'] in venue_order else 100,p['venue'],p['title'].lower()))
seen=collections.Counter();prefix={'direct':'D','adjacent':'R','supplement':'S','pending':'P'}
for p in records:
    seen[p['listing']]+=1;p['id']=prefix[p['listing']]+f'{seen[p["listing"]]:03}'
stats={'total':len(records),'listings':dict(seen),'by_venue':{},'duplicates_removed':duplicates,'pending_future_issue':future_without_online}
for v in dict.fromkeys(p['venue'] for p in records):
    stats['by_venue'][v]={k:sum(p['venue']==v and p['listing']==k for p in records) for k in list_order}

coverage=[
dict(venue='CVPR',scope='본회의 4,042편 제목 및 공식 공개 초록 전체',method='CVF 본회의 목록 전체 제목 대조. Downloads 포스터 5,022건 중 공개 초록 4,068건 전체 문자열 검색. 관련 후보 143편 개별 원문 페이지 확인.',source='https://openaccess.thecvf.com/CVPR2026?day=all\nhttps://cvpr.thecvf.com/Downloads/2026',limitations='포스터 인덱스에는 Findings가 포함되어 본회의 논문 수와 다름. 빈 초록은 과제 동의어가 제목에도 없으면 누락 가능. 워크숍은 선별 추가.'),
dict(venue='ECCV',scope='공식 목록의 중복을 제거한 2,834편 제목·초록 전체',method='AcceptedPapers 및 Downloads 전체 공개 초록 대조. 별도 후보 118편의 개별 페이지로 링크와 기여 보완.',source='https://eccv.ecva.net/Conferences/2026/AcceptedPapers\nhttps://eccv.ecva.net/Downloads/2026',limitations='공식 AcceptedPapers에 publisher checks가 남은 preliminary 목록이라고 명시. 채택 확인과 최종 출판을 구분.'),
]
ml=read('ml_coverage.json')
for x in ml['official_indexes']:
    coverage.append(dict(venue=x['venue'],scope=f"공식 포스터 인덱스 {x['unique_poster_links_parsed']:,}개 제목",method='3개 학회 전체 제목 검색 후 확장 후보 767편의 공식 초록 대조(3개 학회 합계).',source=x['url'],limitations='모든 논문의 초록을 읽은 것이 아님. NeurIPS 세부 트랙 미확정. 포스터 링크 수는 메인트랙 논문 수가 아님.'))
if (root/'other_coverage.json').exists():
    for x in read('other_coverage.json')['sources']:
        coverage.append(dict(venue=x['venue'],scope=x['coverage'],method=x['method'],source='\n'.join(x.get('urls',([x['url']] if 'url' in x else []))+([x['data_url']] if 'data_url' in x else [])+([x['additional_url']] if 'additional_url' in x else [])),limitations=x['limitations']))
if (root/'journals_coverage.json').exists():
    obj=read('journals_coverage.json')
    census=obj.get('title_census',{})
    if census:
        counts='; '.join(f"{x['venue']} {x['unique_dois']:,}건" for x in census['journals'] if x.get('unique_dois'))
        coverage.append(dict(venue='핵심 저널 8곳',scope=f"2026 발행 메타데이터 {census['total_unique_records']:,}개 전체 제목 대조",method=counts+'. DOI 고유 건수와 API total 일치 확인. 제목·동의어로 screening 후 추가 논문 검증.',source='https://api.crossref.org/works',limitations='기준일 현재 출판사가 등록한 메타데이터 기준이며 모든 논문의 초록·본문을 읽은 것은 아님. 미래 권호는 공개일을 별도 확인. 제목에 동의어가 없는 논문은 누락 가능.'))
    coverage.append(dict(venue='확장 저널 검색',scope='6개 동의어의 Crossref 제목 검색 결과 각 상위 200건 및 추가 DOI 검증',method=obj['method'],source='https://api.crossref.org/works',limitations=f"핵심 8저널 외 모든 저널의 전체 권호 census는 아님. 저널 후보 중 {obj['content_review_counts'].get('title_metadata',0)}편은 초록·본문 미검토이며 제목과 출판 메타데이터로만 설명. 공개일 보류 5편은 본표 집계 제외."))
if len(coverage)==5:coverage.append(dict(venue='확장 학회 및 저널',scope='Anthology·공식 프로그램 전체 대조 및 출판사 메타데이터 검색',method='구체적 검색 범위는 조사 기록 JSON에 보존.',source='https://aclanthology.org/\nhttps://api.crossref.org/',limitations='저널은 전체 권호의 모든 초록을 조사한 것이 아니라 동의어 기반 검색. 인접 논문은 전이 가치가 있는 항목만 선별.'))

first_read=[]
priorities=[('TimeLens:', '평가 주석과 학습 데이터의 품질을 먼저 점검'),('Beyond Caption-Based','캡션형 질의와 실제 검색 질의의 차이'),('See, Rank, and Filter:','MR·HD 공동 모델의 질의·클립 선택'),('Decoupling Moment','정답 moment와 전체 event의 분리'),('HieraMamba:','긴 영상의 세밀한 시간 구조 보존'),('Learning to Refuse:','정답이 없는 질의와 잘못된 구간 예측 거절'),('Towards One-to-Many','한 질의의 여러 정답 구간'),('Conditional Multi-Event','조건부 다중 이벤트와 복잡한 구간 검색'),('TVHighlights:','영화·드라마의 서사형 하이라이트'),('TRINITY:','개인 영상과 다관점 하이라이트 평가'),('ChronusOmni:','오디오와 시각 사건을 함께 정렬'),('A Survey on','연구 계보와 과제·평가 체계')]
for pref,reason in priorities:
    opts=[p for p in records if p['listing']=='direct' and p['title'].startswith(pref)]
    if pref=='A Survey on':opts=[p for p in records if p['listing']=='direct' and p['venue']=='TPAMI' and 'Survey' in p['title']]
    if opts:
        p=opts[0];first_read.append({'id':p['id'],'title':p['title'],'venue':p['venue'],'reason':reason,'official_url':p['official_url']})

payload=dict(checked_at='2026-10-29',records=records,coverage=coverage,stats=stats,first_read=first_read)
(root/'catalogue.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2))
(output/'VTG_MR_HD_2026_catalogue.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2))
columns=['id','listing','venue_group','venue','track','status','relation_ko','task','title','title_keywords','year','publication_year','first_online_date','summary_ko','why_ko','authors','datasets','doi','official_url','paper_url','code_url','review_level','verification','checked_at']
with (output/'VTG_MR_HD_2026.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=columns,extrasaction='ignore');w.writeheader();w.writerows(records)

def esc(s):return strval(s).replace('|','／').replace('\n',' ')
def link(p):return f"[{esc(p['title'])}]({p['official_url']})" if p['official_url'] else esc(p['title'])
lines=['# 2026 Video Temporal Grounding Moment Retrieval Highlight Detection 논문 조사', '', '기준일 2026년 10월 29일 한국시간.', '',
f"공식 채택 또는 출판이 확인된 핵심 목록은 직접 관련 **{seen['direct']}편**, 선별 인접 참고 **{seen['adjacent']}편**이다. Findings·워크숍·데모 **{seen['supplement']}편**과 연도·채택 보류 **{seen['pending']}편**을 별도 기록했다. 총 {len(records)}개 고유 논문이며 여러 프로그램에 등장하는 동일 논문은 한 번만 집계했다.", '',
'## 포함 기준과 읽는 방법', '',
'학회는 행사 연도 2026을 기준으로 한다. 저널은 2026 권호 논문과 2026년에 온라인으로 먼저 출판된 논문을 포함하되 권호 연도와 온라인 공개일을 분리한다. 2026 채택이 확인된 NeurIPS·ACM MM 발표 예정 논문도 포함한다. DOI 생성일만으로 온라인 출판일을 대체하지 않는다.', '',
'직접 관련은 자연어·질문·다중모달 질의에 대응하는 시간 구간 검색, 또는 영상 중요 구간·하이라이트 검출이 핵심 과제인 논문과 관련 조사 논문이다. Temporal sentence grounding, natural language video localization, VCMR, NLQ, temporal answer grounding 등 동의어와 확장 설정을 포함한다.', '',
'인접 참고는 근거를 제시하는 VideoQA, 시공간 grounding, 프레임·토큰 선택, 중요도·요약, 약지도 captioning, zero-shot temporal action localization 등에서 시간 구간 검색으로 옮길 수 있는 기여가 구체적인 논문을 선별했다. 제목의 키워드 유무와 직접·인접 관련도는 별개다.', '',
'각 논문의 확인 수준은 제목·출판 메타데이터, 초록·출판 메타데이터 등으로 표시한다. 모든 PDF를 정독하거나 성능 수치를 재현한 조사로 해석하지 않는다. 표의 설명은 원문·초록에서 확인한 범위이며 읽기 추천은 성능 순위가 아니다.', '',
'## 학회와 저널별 집계', '', '| Venue | 직접 | 인접 참고 | 별도 트랙 | 보류 |','|---|---:|---:|---:|---:|']
for v,c in stats['by_venue'].items():lines.append(f"| {v} | {c['direct']} | {c['adjacent']} | {c['supplement']} | {c['pending']} |")
lines+=['', '## 먼저 읽을 논문', '', '| 논문 | Venue | 읽는 이유 |','|---|---|---|']
for p in first_read:lines.append(f"| [{esc(p['title'])}]({p['official_url']}) | {p['venue']} | {p['reason']} |")
lines+=['','## 2026년의 주요 연구 방향','','질의와 배경의 정렬 및 시간 경계 설계를 세밀하게 개선하는 흐름과, MLLM의 시간 표현·강화학습·자기수정·증거 선택을 설계하는 흐름이 함께 나타난다. TimeLens는 주석과 평가의 신뢰성, Beyond Caption-Based Queries는 검색 질의의 현실성, Learning to Refuse는 정답이 없는 질의를 다뤄 기존 성능 수치가 설명하지 못하는 조건을 확장한다.','','One-to-many, 다중 이벤트, composed query, corpus-level retrieval은 단일 영상·단일 구간 가정을 완화한다. TVHighlights·TRINITY·시청각 HD는 중요도를 정의하는 문맥과 사용자 관점이 달라지는 사례다. ChronusOmni와 근거 VideoQA는 시간 위치를 시각 정보만으로 판단하는 설정을 넘어선다.','','## 제목에 정확한 세 키워드가 없는 직접 관련 논문','','VTG·MR·HD라는 정확한 제목 표현이 없어도 핵심 과제에 직접 해당하는 항목이다. 아래 행은 직접 관련 목록의 재배열이며 추가 논문 수로 합산하지 않는다.','','| ID | 논문 | Venue | 과제 |','|---|---|---|---|']
for p in records:
    if p['listing']=='direct' and p['title_keywords']!='정확 키워드':lines.append(f"| {p['id']} | {link(p)} | {p['venue']} | {esc(p['task'])} |")
labels={'direct':'직접 관련 전체 목록','adjacent':'인접 참고 전체 목록','supplement':'Findings 워크숍 데모 별도 목록','pending':'채택 또는 출판 연도 확인 대기'}
for listing in list_order:
    lines+=['',f'## {labels[listing]}','']
    if listing=='supplement':lines+=['Findings는 정식 심사를 거친 별도 트랙이다. 워크숍·데모와 동일한 심사 체계로 해석하지 않으며 본회의 소계와 분리했다.','']
    prev=None
    for p in [p for p in records if p['listing']==listing]:
        if p['venue']!=prev:
            lines+=['',f"### {p['venue']}",'','| ID | 논문과 트랙 | 핵심 기여 | 참고 이유와 확인 수준 |','|---|---|---|---|'];prev=p['venue']
        detail=esc(p['why_ko'])+' '+p['review_level']
        if p['publication_year'] and p['publication_year']!=2026:detail+=f". 출판연도 {p['publication_year']}"
        if p.get('first_online_date'):detail+=f". 온라인 {p['first_online_date']}"
        if listing=='pending':detail=esc(p['status'])+'. '+detail
        lines.append(f"| {p['id']} | {link(p)}. {esc(p['track'])} · {esc(p['task'])} | {esc(p['summary_ko'])} | {detail} |")
lines+=['','## 조사 범위와 남은 한계','','CVPR는 본회의 4,042편 제목 및 공식 Downloads에서 초록이 공개된 4,068개 포스터 항목을 검색했다. ECCV는 중복을 제거한 2,834편의 전체 공개 제목·초록을 검색했다. NeurIPS·ICML·ICLR는 전체 포스터 인덱스 제목을 검색하고 확장 후보 767편의 공식 초록을 대조했다. 이 숫자는 조사한 인덱스·초록 수이며 최종 관련 논문 수 또는 메인트랙 논문 수와 다르다.','','TPAMI·IJCV·TIP·TMM·TCSVT·TOIS·TOMM·TASLP는 출판사가 Crossref에 등록한 2026 발행 메타데이터의 전체 제목 6,450건을 내려받아 대조했다. DOI 고유 건수와 API 전체 건수가 일치하는지 확인했다. 여기에 6개 동의어별 상위 200건의 확장 저널 검색과 개별 DOI 검증을 더했다. 발행 메타데이터에 미래 권호가 포함될 수 있으므로 기준일 이전 공개일을 확인하지 못한 논문은 보류했다.','','공식 전체 목록 조사와 동의어 검색을 함께 수행했지만 검색 가능한 공개 자료에 한정된다. 전체 논문의 모든 초록·본문을 읽은 것은 아니며, 핵심 8저널 외 모든 저널의 전체 목차를 대조한 조사도 아니다. 인접 논문과 워크숍은 참고 가치에 따라 선별했다. 아직 공개되지 않은 자료, 제목·초록의 표현이 다른 항목, 기준일 이후 채택·출판은 추가될 수 있다.','','ECCV 공식 AcceptedPapers는 publisher checks 이전의 preliminary 목록임을 명시한다. NeurIPS의 세부 트랙이 확인되지 않은 항목은 Main 또는 Datasets로 추정하지 않았다. ACM MM Datasets는 Main Track와 구분했다. Surgical Video Temporal Grounding은 MICCAI 2026 행사 논문이지만 Springer 인용연도는 2027이다. TOIS DRONE 논문은 SIGIR 프로그램에도 등장하나 저널 한 편으로만 집계했다.','','| 범위 | 조사 방법 | 공식 출처 |','|---|---|---|']
for c in coverage:
    urls=re.findall(r'https?://[^\s]+',c['source'])
    source_links=', '.join(f'[공식 자료 {i+1}]({u})' for i,u in enumerate(urls)) if urls else esc(c['source'])
    lines.append(f"| {esc(c['venue'])} | {esc(c['scope'])}. {esc(c['method'])} | {source_links} |")
lines+=['','검색 동의어: video temporal grounding, temporal video grounding, video moment retrieval, natural language video localization, temporal sentence grounding/localization, video corpus moment retrieval, NLQ, multi-segment grounding, temporal answer grounding, highlight detection/localization, video saliency, query-focused summarization, frame selection, grounded VideoQA.','','워크북에서 제목 키워드, Venue, 트랙, 상태, 확인 수준을 필터링할 수 있다. 데이터셋·코드가 비어 있으면 초록·현재 자료에서 확인하지 못했다는 뜻이다. 코드 링크가 있어도 실행 가능성과 라이선스를 검증한 것은 아니다.']
(output/'VTG_MR_HD_2026_조사보고서.md').write_text('\n'.join(lines)+'\n')

evidence={}
for filename in ['ml_coverage.json','other_coverage.json','journal_coverage.json','journals_coverage.json']:
    if (root/filename).exists():evidence[filename]=read(filename)
evidence['vision_coverage']=coverage[:2];evidence['deduplication']=duplicates
(output/'VTG_MR_HD_2026_조사기록.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2))
print(json.dumps(stats,ensure_ascii=False,indent=2))
