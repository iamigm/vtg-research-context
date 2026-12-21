import json,html,re
from pathlib import Path
from collections import Counter
p=Path('research_2026_update');rows=json.load(open(p/'journals.json'));existing={x['doi'].lower() for x in rows};allmeta={};stats=[]
for f in p.glob('journal_census_*.json'):
 d=json.load(open(f))
 if not isinstance(d,dict) or 'items' not in d:continue
 unique={x['DOI'].lower():x for x in d['items']};allmeta.update(unique)
 stats.append({k:d.get(k) for k in ['venue','issn','total_results','downloaded','pages','errors','sort'] }|{'unique_dois':len(unique),'complete':len(unique)==d['total_results']})
new={
'10.1109/tmm.2026.3694564':('direct','TSG·반지도','제목상 pseudo label 생성을 다루는 semi-supervised temporal language grounding 연구.','기존 검색어 temporal sentence grounding의 동의어 temporal language grounding에서 새로 확인한 직접 관련 논문.'),
'10.1109/tip.2026.3666732':('adjacent','인접·egocentric grounded QA','제목상 error demonstration을 활용해 egocentric grounded QA를 개선하는 연구.','답변 오류·hallucination을 grounding 학습에 사용하는 관점의 비교 후보.'),
'10.1145/3808220':('adjacent','인접·영상 대화·반복 검색','제목상 반복 검색·추론을 통해 영상에 근거한 dialog를 수행하는 연구.','멀티턴 문맥에서 필요한 영상 근거를 찾는 설계 비교.'),
'10.1109/tpami.2026.3696843':('adjacent','인접·영상 reasoning segmentation·grounding','제목상 segmentation token의 분리를 이용하는 reasoning video segmentation·grounding 연구.','시간적 이벤트 이해를 객체·픽셀 수준 근거로 확장하는 관련 접근.'),
'10.1109/tcsvt.2026.3710560':('adjacent','인접·open-vocabulary temporal action localization','제목상 여러 세분화 수준의 category 정보를 이용하는 open-vocabulary temporal action localization.','자유로운 언어 질의 기반 grounding과 open-vocabulary action localization의 전이 비교.'),
'10.1109/tcsvt.2026.3664694':('adjacent','인접·generalized zero-shot temporal action localization','제목상 시간에 민감한 양방향 adaptation을 이용하는 generalized zero-shot temporal action localization.','새로운 action 개념과 시간 구간의 일반화 비교.'),
}
short={'IEEE Transactions on Multimedia':'TMM','IEEE Transactions on Image Processing':'TIP','IEEE Transactions on Pattern Analysis and Machine Intelligence':'TPAMI','IEEE Transactions on Circuits and Systems for Video Technology':'TCSVT','ACM Transactions on Information Systems':'TOIS'}
def dt(x):return '-'.join(f'{v:04d}' if i==0 else f'{v:02d}' for i,v in enumerate(x.get('date-parts',[[]])[0]))
added=[]
for doi,(relation,task,summary,why) in new.items():
 if doi in existing:continue
 x=allmeta[doi];v=x['container-title'][0];title=html.unescape(re.sub('<[^>]+>',' ',' '.join(x['title'])));official='https://doi.org/'+doi;issue=dt(x.get('published-print',{}));pub=dt(x.get('published',{}));online=dt(x.get('published-online',{}));pending=(issue>'2026-10' and not online and len(issue)>4)
 r={'title':title,'venue':short.get(v,v),'venue_full':v,'year':2026,'status':'저널 출판 확인·2026 권호/온라인','relation':relation,'task':task,'summary_ko':summary+' 초록·본문의 세부 검토는 미실시.','why_ko':why,'official_url':official,'paper_url':official,'code_url':'','doi':doi,'verification':'해당 저널 ISSN의 2026년 전체 제목 census에서 출판사가 등록한 Crossref 제목·저널·DOI·발행 메타데이터 확인. summary는 제목 범위만 기재; 상세 방법·실험 결과 미검토.','source_urls':[official,'https://api.crossref.org/works/'+doi],'content_review':'title_metadata','publication_year':2026,'first_online_date':online or None,'published_date':pub,'issue_date':issue or None,'crossref_created_date':dt(x.get('created',{})),'date_note':'2026 권호/발행연도 확인. Crossref created는 온라인 출판일로 쓰지 않음.','count_as_2026_confirmed':not pending,'count_as_2026_issue':True,'in_2026_online_supplement':False,'eligible_2026_confirmed':not pending,'title_explicit_keywords':any(w in title.lower() for w in ['video temporal grounding','moment retrieval','highlight detection']),'source_checked':'2026-10-29','authors':[' '.join([a.get('given',''),a.get('family','')]).strip() for a in x.get('author',[])],'volume':x.get('volume'),'issue':x.get('issue'),'pages':x.get('page'),'census_added':True}
 rows.append(r);added.append(r)
rows.sort(key=lambda x:(x['relation'],x['venue'],x['title']));(p/'journals.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2));(p/'journal_census_additions.json').write_text(json.dumps(added,ensure_ascii=False,indent=2))
# Broad candidate ledger records why irrelevant matches were not silently treated as topical papers.
matched=[]
for doi,x in allmeta.items():
 t=' '.join(x.get('title',[]));lo=t.lower()
 if any(w in lo for w in ['ground','moment','highlight','summariz']):matched.append({'doi':doi,'title':t,'venue':x.get('container-title'),'included':doi in {r['doi'] for r in rows},'screen_note':'포함 여부는 영상 시간 구간 과제와의 관련성으로 판단. background/momentum/3D/image/GUI/specular 등 동음 키워드는 제외; TAL/QA/요약은 관련성이 높은 일부만 인접 목록으로 선별.'})
(p/'journal_census_screened_candidates.json').write_text(json.dumps(matched,ensure_ascii=False,indent=2))
c=json.load(open(p/'journals_coverage.json'));c['records']=len(rows);c['relation_counts']=dict(Counter(r['relation'] for r in rows));c['venue_counts']=dict(Counter(r['venue'] for r in rows));c['content_review_counts']=dict(Counter(r['content_review'] for r in rows));c['confirmed_2026_with_2027_online_supplement']=sum(r['eligible_2026_confirmed'] for r in rows);c['title_census']={'method':'Crossref journals/{ISSN}/works: 2026-01-01~2026-12-31 journal-article 전체 제목·DOI·발행 metadata 내려받기. 페이지당1000건, 필요한 마지막 페이지 포함. TCSVT는 offset중복 발생 후 created asc로 재다운로드해 고유DOI=total 일치 확인.','snapshot_date':'2026-10-29','journals':stats,'total_unique_records':len(allmeta),'screen_terms':['temporal grounding','temporal sentence grounding','temporal language grounding','natural language video localization','video temporal localization','moment retrieval','moment localization','highlight detection','highlight localization','video summarization'],'new_direct_titles':[r['title'] for r in added if r['relation']=='direct'],'new_adjacent_titles':[r['title'] for r in added if r['relation']=='adjacent'],'additional_broad_candidates':len(matched),'taslp_rename':'옛 IEEE/ACM TASLP ISSN2329-9290은2026결과0. 현 IEEE TASLP ISSN2998-4173으로 재조회해373/373확인.','max_metadata_created_date':max(dt(x.get('created',{})) for x in allmeta.values())}
c['method']='6개 동의어 query.title 검색×상위200건 screening을 시행한 후, 8개 핵심저널 TPAMI/IJCV/TIP/TMM/TCSVT/TOIS/TOMM/TASLP의 2026 전체 등록 제목6450건 census로 보완. 나머지 확장 저널은 query 기반·개별 DOI 검증.'
c['limitations'][0]='8개 핵심저널은 2026년 Crossref 등록 전체 제목(고유 DOI=total)을 screening했지만, 모든 확장저널의 전체 TOC census까지 수행한 것은 아님.'
c['limitations'][1]='제목에 알려진 동의어가 없는 논문, 아직 Crossref에 등록되지 않은 Early Access, 발행 metadata가2027만표시하는2026온라인논문은 추가 누락 가능. 전체 본문 검색 census는 아님.'
(p/'journals_coverage.json').write_text(json.dumps(c,ensure_ascii=False,indent=2));print('CENSUS',len(allmeta),'ADDED',len(added),'FINAL',len(rows),'RELATION',c['relation_counts'],'ELIGIBLE',c['confirmed_2026_with_2027_online_supplement']);print([(x['venue'],x['title']) for x in added])
