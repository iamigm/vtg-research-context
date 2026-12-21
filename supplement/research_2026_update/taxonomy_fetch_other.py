import concurrent.futures, io, json, urllib.request
from pathlib import Path
from pypdf import PdfReader

root=Path(__file__).parent
out=root/'taxonomy'/'other_fulltext'
out.mkdir(parents=True,exist_ok=True)
records=[r for r in json.loads((root/'catalogue.json').read_text())['records'] if r['origin_file']=='other_conferences.json']
targets=[]
extra={'D035':'https://arxiv.org/pdf/2512.00953','D036':'https://arxiv.org/pdf/2601.00584','D037':'https://arxiv.org/pdf/2512.18448','D038':'https://arxiv.org/pdf/2511.22906','R065':'https://ojs.aaai.org/index.php/AAAI/article/download/37956/41918','R097':'https://arxiv.org/pdf/2506.11558'}
extra.update({'R060':'https://arxiv.org/pdf/2511.00613','R061':'https://arxiv.org/pdf/2511.08007','R062':'https://arxiv.org/pdf/2511.10134','R063':'https://arxiv.org/pdf/2509.18041','R065':'https://arxiv.org/pdf/2503.13983','R066':'https://arxiv.org/pdf/2511.07278','R067':'https://arxiv.org/pdf/2511.10241','R068':'https://arxiv.org/pdf/2507.21507','R064':'https://ojs.aaai.org/index.php/AAAI/article/download/38031/41993'})
for r in records:
    u=r['paper_url']
    if u.endswith('.pdf') or 'arxiv.org/abs/' in u:
        targets.append((r['id'],u.replace('arxiv.org/abs/','arxiv.org/pdf/')))
targets.extend(extra.items())
def fetch(item):
    i,u=item
    dest=out/(i+'.txt')
    if dest.exists() and dest.stat().st_size>10:return {'id':i,'url':u,'status':'cached'}
    try:
        req=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 academic literature review'})
        data=urllib.request.urlopen(req,timeout=35).read()
        if not data.startswith(b'%PDF'):raise ValueError('not PDF')
        pdf=PdfReader(io.BytesIO(data))
        text='\n\n'.join(f'PAGE {n+1}\n'+p.extract_text() for n,p in enumerate(pdf.pages))
        dest.write_text(text,errors='replace')
        return {'id':i,'url':u,'status':'ok','pages':len(pdf.pages),'chars':len(text)}
    except Exception as e:return {'id':i,'url':u,'status':'error','error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=7) as ex:
    result=list(ex.map(fetch,targets))
(out/'fetch_log.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(json.dumps(result,ensure_ascii=False))
