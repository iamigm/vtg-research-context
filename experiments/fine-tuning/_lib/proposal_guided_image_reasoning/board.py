"""Publish only the two selected and fully evaluated policies on the shared comparison board."""
from __future__ import annotations
import csv
import math
from urllib.parse import urlencode, urljoin
from provenance import ROOT, ART, COM, SHARED, read, save, write, sha, digest, encode
from image_reasoning_frozen.view import projection as frozen_projection
from .core import RUN, OUT, META, ARMS, group_path, checkpoint
from .view import BASE, BOARD, COMPARE, LABEL, IDS, WEB, FAMILY, shared, split_info, check, check_answer, tag_for

REGISTRY=COM/'fine_tuning_methods.json'
FORMAT='proposal_guided_image_reasoning'

def snapshot():
    paths=[REGISTRY,BOARD/'detail.html',*(BASE/'web'/f for f in ['compare.css','compare.js','registry.json','sources.json'])]
    web=BASE.parents[2]/'method-comparison'/'pilot'/BASE.name/'web'
    paths.extend([COMPARE/'detail.html', COMPARE/'REPORT.md',web/'compare.js',web/'compare.css'])
    return {p:p.read_bytes() if p.is_file() else None for p in paths}

def restore(state):
    for path,body in state.items():
        if body is None:path.unlink(missing_ok=True)
        else:write(path,body.decode())

def selected():
    gate=read(META/'scored.json')
    check(gate['complete'] and gate['selection_sha256']==sha(META/'selection.json') and
          gate['config_sha256']==digest(read(META/'run.json')),'unverified final selection')
    return read(META/'selection.json')

def projected(scope,arm,samples):
    lock=selected()
    ep=lock[arm]['epoch']
    km=(lock['B']['k'],lock['B']['m'])
    path=lambda key:group_path(scope,arm,ep,key,km if arm=='B' and scope=='val' else None)
    header=read(path('x').parent.parent/'complete.json')
    check(header['queries']==len(samples)==len(header['groups']) and header['epoch']==ep and
          header['arm']==arm and header['split']==scope and
          header['weights_sha256']==lock[arm]['weights_sha256']==sha(checkpoint(arm,ep)) and
          header['config_sha256']==digest(read(META/'run.json')),'wrong checkpoint or cohort')
    params={'split':scope,'left':tag_for(scope,'A',lock['A']['epoch']),
            'right':tag_for(scope,'B',lock['B']['epoch'],km),'k':km[0],'m':km[1]}
    scores=[]
    for s in samples:
        key=s['sample_key']
        check(sha(path(key))==header['groups'][key],key)
        g=read(path(key))
        shared._match(g,s)
        check(g['sample_key']==key and len(g['rollouts'])==1 and
              all(g[k]==header[k] for k in ('config_sha256','weights_sha256','epoch','split','arm','k','m')),key)
        check((g['k'],g['m'])==(km if arm=='B' else (0,0)),'policy input mismatch')
        row=frozen_projection(g,arm)
        row['image_root']=(RUN/'media').relative_to(ART).as_posix()+'/'
        row['trajectory']=shared.href(OUT.parent.parent/'viewer.html',BOARD)+'#'+urlencode(dict(**params,sample=key))
        scores.append(check_answer(row,row['gt']))
        yield row
    check(math.isclose(header['miou'],math.fsum(scores)/len(scores),abs_tol=2e-7) and
          all(header['recall'][str(t)]==sum(v>=t for v in scores)/len(scores) for t in (.3,.5,.7)),scope)

def checked_projection(item,scope,samples,folder):
    arm=item['method']
    check(scope in ('val','test') and folder.resolve()==RUN.resolve() and item['id']==IDS[arm],'unexpected source')
    path=WEB/'comparison'/scope/(arm+'.jsonl')
    check(sha(path)==item['splits'][scope],path)
    scores={}
    for row,original in zip(shared.lines(path),projected(scope,arm,samples),strict=True):
        check(row==original and row['sample_key'] not in scores,'comparison row')
        scores[row['sample_key']]=row['iou']
    return path,scores

def register():
    split={s:[v[0] for v in split_info(s).values()] for s in ('val','test')}
    registry=read(REGISTRY)
    entries=[]
    for arm in ARMS:
        checksums={}
        for scope,samples in split.items():
            path=WEB/'comparison'/scope/(arm+'.jsonl')
            write(path,''.join(encode(row)+'\n' for row in projected(scope,arm,samples)))
            checksums[scope]=sha(path)
        item=dict(id=IDS[arm],label=LABEL[arm],run=RUN.relative_to(ROOT).as_posix(),
                  run_id=read(META/'run.json')['run_id'],format=FORMAT,method=arm,control=False,splits=checksums,bootstrap_draws=5000)
        previous=next((r for r in registry['methods'] if r['id']==item['id']),None)
        if previous is None:registry['methods'].append(item)
        else:check(previous==item,('attempted to replace existing method',item['id']))
        entries.append(item)
    save(REGISTRY,registry)
    bundle,_=shared.render(BASE,BOARD,split)
    return bundle,entries

def validate(browser,bundle,entries):
    """Check directed pairs, labels, rendered deltas, sample links and CSV row order."""
    from baseline_validate import fits,check_media
    from concurrent.futures import ThreadPoolExecutor
    detail=urljoin(shared.BASE,(OUT/'detail.html').relative_to(SHARED).as_posix())
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(check_media,[urljoin(detail,url) for s in ('train','val','test') for _,url in split_info(s).values()]))
    counts={}
    for scope,b in bundle.items():
        page=browser.new_page(viewport=dict(width=1320,height=1024))
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        try:
            url=urljoin(shared.BASE,(COMPARE.parent.parent/'viewer.html').relative_to(SHARED).as_posix())
            page.goto(url+'#ref=B&vs='+IDS['A']+'&split='+scope)
            frame=page.frame_locator('#detail-frame')
            frame.locator('#aggregate > summary').click()
            frame.locator(f'body[data-split="{scope}"] #board[data-pair="B/{IDS["A"]}"]').wait_for()
            frame.locator('#observation[data-ready] .rgb-grid canvas').nth(3).wait_for()
            check(frame.locator(f'#observation a[href*="{FAMILY}/viewer.html"]').count()==1,'trajectory link')
            fits(frame)
            ids=[m['id'] for m in b['methods'] if m['primary']]
            new={m['id'] for m in entries}
            check(new<=set(ids),'both selected policies')
            pairs=[p for p in b['pairs'] if p['left'] in ids and p['right'] in ids and
                   (p['left'] in new or p['right'] in new)]
            check(all(p.get('bootstrap_draws')==5000 for p in pairs),'bootstrap draws')
            counts[scope]=frame.locator('body').evaluate("""(b,pairs)=>{
             for(const {left,right,delta,n} of pairs){
               changePair(byId(left),byId(right));
               const values=[...document.querySelectorAll('#scores tbody tr:last-child td')].map(e=>e.textContent);
               if(JSON.stringify(values)!==JSON.stringify(delta)||document.querySelectorAll('.sample').length!==n)
                 throw Error('mismatch '+left+' / '+right);
             }return pairs.length
            }""",pairs)
            n=len(ids)
            check(counts[scope]==n*(n-1)-(n-2)*(n-3),'directed comparisons')
            with page.expect_download() as item:frame.locator('#export').click()
            with item.value.path().open(encoding='utf-8-sig',newline='') as stream:
                rows=list(csv.DictReader(stream))
            check([r['sample_key'] for r in rows]==b['order'] and all(r['split']==scope for r in rows),'CSV')
            check(not errors,errors)
        finally:
            page.close()
    return counts
