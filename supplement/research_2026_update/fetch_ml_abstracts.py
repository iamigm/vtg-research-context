import json,re,urllib.request,time
from pathlib import Path
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor,as_completed
ps=json.load(open('research_2026_update/ml_abstract_fetch_plan.json'))
root=Path('research_2026_update/ml_pages');root.mkdir(exist_ok=True)
def run(x):
 u='https://'+x['venue']+'.cc'+x['url'];f=root/(x['venue']+'_'+x['url'].split('/')[-1]+'.html')
 try:
  if f.exists():b=f.read_text()
  else:
   b=urllib.request.urlopen(u,timeout=25).read().decode();f.write_text(b)
  s=BeautifulSoup(b,'html.parser');h=s.find('h1');a=s.find(id='abstractContainer')
  if not a:
   for el in s.find_all(['h3','h2']):
    if el.get_text(strip=True)=='Abstract': a=el.parent;break
  text=(a.get_text(' ',strip=True) if a else s.get_text(' ',strip=True))
  return {**x,'official_url':u,'text':text,'links':[{'text':a.get_text(' ',strip=True),'url':a['href']} for a in s.select('a[href]') if any(k in a['href'] for k in ['openreview','arxiv','github','proceedings','project','.pdf'])],'length':len(b)}
 except Exception as e:return {**x,'official_url':u,'error':str(e)}
rs=[]
with ThreadPoolExecutor(max_workers=14) as ex:
 for i,r in enumerate(ex.map(run,ps)):
  rs.append(r)
  if i%50==0:print('fetched',i,flush=True)
Path('research_2026_update/ml_abstracts.json').write_text(json.dumps(rs,ensure_ascii=False,indent=2))
print('DONE',len(rs),'errors',sum('error' in x for x in rs),flush=True)
