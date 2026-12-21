import urllib.request,concurrent.futures,json,hashlib,re
from pathlib import Path
from bs4 import BeautifulSoup
p=Path('research_2026_update/other_conferences.json');r=json.loads(p.read_text());root=p.parent/'other_sources'/'individual';root.mkdir(exist_ok=True)
items=[x for x in r if any(y in x['official_url'] for y in ['aclanthology.org','ojs.aaai.org','openaccess.thecvf.com','ijcai.org/proceedings/2026/107'])]
def f(x):
 u=x['official_url'];path=root/(hashlib.sha256(u.encode()).hexdigest()[:16]+'.html')
 try:
  if path.exists():d=path.read_text()
  else:
   d=urllib.request.urlopen(u,timeout=30).read().decode();path.write_text(d)
  s=BeautifulSoup(d,'html.parser');md={}
  for m in s.find_all('meta'):
   k=m.get('name','');v=m.get('content','')
   if k.startswith('citation_'):md.setdefault(k,[]).append(v)
  x['authors']=md.get('citation_author',x['authors']);x['doi']=md.get('citation_doi',[x['doi']])[0];x['publication_date']=md.get('citation_publication_date',md.get('citation_date',['']))[0]
  if md.get('citation_pdf_url'):x['paper_url']=md['citation_pdf_url'][0]
  ab=s.select_one('#abstract') or s.select_one('section.item.abstract') or s.select_one('.abstract')
  if ab:x['abstract_en']=re.sub(r'\s+',' ',ab.get_text(' ',strip=True))
  x['metadata_verified']=True;return x['title'],'ok'
 except Exception as e:x['metadata_fetch_error']=str(e);return x['title'],str(e)
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
 for title,status in ex.map(f,items):print(title[:45],status,flush=True)
p.write_text(json.dumps(r,ensure_ascii=False,indent=2))
