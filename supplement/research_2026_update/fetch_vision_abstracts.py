import concurrent.futures, hashlib, json, re, urllib.request
from pathlib import Path
from bs4 import BeautifulSoup

root=Path(__file__).parent
out=root/'vision_pages';out.mkdir(exist_ok=True)
plan=[]
negative=r'generat|diffusion|reconstruction|super.resolution|interpolation|deblurr|relight|insertion|removal|mesh recovery|neural rendering|gaussian|driving scene|world model|depth estimation|watermark|forgery|human motion|action recognition|object tracking'
positive=r'ground|understand|reason|retriev|summari|caption|highlight detection|frame selection|keyframe|question|temporal action|temporal sentiment'
for venue,base in [('CVPR','https://openaccess.thecvf.com'),('ECCV','https://eccv.ecva.net')]:
    for p in json.loads((root/'sources'/f'{venue.lower()}_list_titles.json').read_text()):
        t=p['title']
        if not re.search(r'video|moment|highlight|temporal|keyframe|frame selection',t,re.I):continue
        if re.search(negative,t,re.I) and not re.search(positive,t,re.I):continue
        if not re.search(positive,t,re.I):continue
        p=dict(p,venue=venue,url=base+p['url']);plan.append(p)
(root/'vision_fetch_plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2))

def fetch(p):
    dest=out/(p['venue'].lower()+'_'+hashlib.sha1(p['url'].encode()).hexdigest()[:12]+'.html')
    try:
        if dest.exists():s=dest.read_text()
        else:
            s=urllib.request.urlopen(urllib.request.Request(p['url'],headers={'User-Agent':'Mozilla/5.0'}),timeout=35).read().decode();dest.write_text(s)
        soup=BeautifulSoup(s,'html.parser')
        if p['venue']=='CVPR':a=soup.select_one('#abstract')
        else:a=soup.select_one('.abstract, #abstract, .paper-abstract')
        if a:abstract=a.get_text(' ',strip=True)
        else:
            text=soup.get_text(' ',strip=True)
            m=re.search(r'Abstract\s*:?\s*(.*?)(?:Lay Summary|Paper PDF|Show more|Related Material|You must be logged|Chat is not|No social)',text,re.S)
            abstract=m.group(1).strip() if m else text[-13000:]
        metadata={m.get('name'):m.get('content') for m in soup.select('meta[name^="citation_"]')}
        links=[a.get('href') for a in soup.find_all('a') if a.get('href') and re.search(r'arxiv.org|github.com|\.pdf',a.get('href'))]
        return dict(p,abstract=abstract,metadata=metadata,links=list(dict.fromkeys(links)),error='')
    except Exception as e:return dict(p,abstract='',error=str(e))

results=[]
print('planned',len(plan),flush=True)
with concurrent.futures.ThreadPoolExecutor(8) as pool:
    for i,r in enumerate(pool.map(fetch,plan),1):
        results.append(r)
        if i%50==0:print('fetched',i,flush=True)
(root/'vision_abstracts.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
hits=[p for p in results if re.search(r'temporal (?:video )?grounding|moment retrieval|highlight detection|temporal sentence grounding|sentence localization|natural language video localization',p['abstract'],re.I)]
(root/'vision_direct_candidates.json').write_text(json.dumps(hits,ensure_ascii=False,indent=2))
print('done',len(results),'errors',sum(bool(p['error']) for p in results),'task_mentions',len(hits),flush=True)
for p in hits:print(p['venue'],p['title'],flush=True)
