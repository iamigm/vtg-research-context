import urllib.request,urllib.parse,json,time,concurrent.futures
from pathlib import Path
out=Path('research_2026_update');venues={'TPAMI':'0162-8828','IJCV':'0920-5691','TIP':'1057-7149','TMM':'1520-9210','TCSVT':'1051-8215','TOIS':'1046-8188','TOMM':'1551-6857','TASLP':'2329-9290'}
select='DOI,title,container-title,published,published-online,published-print,volume,issue,page,author,created'
def fetch(item):
 name,issn=item;items=[];pages=[];cursor='*';errors=[]
 for page in range(4):
  q={'filter':'from-pub-date:2026-01-01,until-pub-date:2026-12-31,type:journal-article','rows':1000,'select':select,'cursor':cursor}
  url='https://api.crossref.org/journals/'+issn+'/works?'+urllib.parse.urlencode(q)
  d=None
  for attempt in range(2):
   try:
    req=urllib.request.Request(url,headers={'User-Agent':'VTG2026LiteratureSurvey/1.0'})
    d=json.load(urllib.request.urlopen(req,timeout=35));break
   except Exception as e:
    errors.append(str(e));time.sleep(2)
  if not d:break
  m=d['message'];new=m.get('items',[]);items+=new;pages.append(len(new));total=m.get('total-results',len(items));nc=m.get('next-cursor')
  if len(items)>=total or not new or not nc or nc==cursor:break
  cursor=nc;time.sleep(.8)
 result={'venue':name,'issn':issn,'total_results':total if pages else None,'downloaded':len(items),'pages':pages,'errors':errors,'items':items,'query_filter':q['filter'],'checked_at':'2026-10-29'}
 (out/('journal_census_'+name.lower()+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2))
 return {k:v for k,v in result.items() if k!='items'}
for r in concurrent.futures.ThreadPoolExecutor(max_workers=2).map(fetch,venues.items()):print(json.dumps(r,ensure_ascii=False),flush=True)
