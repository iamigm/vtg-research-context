"""Expose only the selected, verified Val/Test pair to the common comparison registry."""
import csv
import math
from urllib.parse import urlencode,urljoin
import publish as shared
from free_single_grid.board import snapshot,restore,BOARD,COMPARE
from free_single_grid.metrics import BASE, samples
from .core import ARM,ART,NAME,FAMILY,ROOT,RUN,RUN_ID,SHARED,META,OUT,read,write,save,digest,encode,sha,group_path,checkpoint
from .metrics import WEB,REGISTRY,checked_group,SIZES

ID='belief-update'

def selection():
    seal=read(META/'scored.json')
    assert seal['complete'] and seal['selection_sha256']==sha(META/'selection.json')
    cfg=digest(read(META/'run.json'))
    assert seal['config_sha256']==cfg
    chosen=read(META/'selection.json')[ARM]
    finished=RUN/'training/complete.json'
    train=read(finished)
    assert train['steps']==192 and train['epochs']==3 and train['config_sha256']==cfg
    assert sorted(v['epoch'] for v in train['val'])==[0,1,2,3]
    assert max(train['val'],key=lambda r:(r['miou'],-r['epoch']))==chosen
    assert chosen['weights_sha256']==sha(checkpoint(chosen['epoch']))
    assert seal['train'][ARM]==sha(finished)
    test=seal['tests'][ARM]
    assert test['weights_sha256']==chosen['weights_sha256'] and test['epoch']==chosen['epoch']
    return dict(val=chosen,test=test)

def project(g,p):
    """Convert one checked file to the common video timeline, keeping stills in the dialogue."""
    key,scope,ep=g['sample_key'],g['split'],g['epoch']
    r=g['rollouts'][0];ans=r['final'];inp=g['initial_input']
    obs=[t['observation'] for t in r['rounds']]
    params=urlencode(dict(split=scope,epoch=ep,sample=key))
    return dict(sample_key=key,scope=scope,epoch=ep,method=ARM,query=g['query'],duration=g['duration'],
              video_id=g['video_id'],gt=g['gt'],**{k:ans[k] for k in ('answer','interval','failure','iou')},
              **{k:inp[k] for k in ('frame_ids','source_pts','centers','time_strings','hw','visual_tokens')},
              added=[False]*len(inp['centers']),
              conversation=dict(root=RUN.relative_to(ART).as_posix()+'/',path=p.relative_to(RUN).as_posix(),
                                requested=[h['requested'] for h in r['rounds']],pts=[o['source_pts'] for o in obs],
                                centers=[o['center_pts'] for o in obs],tokens=sum(o['visual_tokens'] for o in obs)),
              trajectory=shared.href(OUT.parent.parent/'viewer.html',BOARD)+'#'+params)

def rows(scope,cohort):
    ref=selection()[scope];ep=ref['epoch']
    assert ref['split']==scope and len(cohort)==ref['queries']==SIZES[scope]
    path=lambda k:group_path(scope,ep,k)
    header=read(path(cohort[0]['sample_key']).parent.parent/'complete.json')
    assert {k:v for k,v in header.items() if k!='groups'}==ref
    assert len(header['groups'])==len(cohort)==len({s['sample_key'] for s in cohort})
    values=[]
    for sample in cohort:
        key=sample['sample_key'];p=path(key)
        assert sha(p)==header['groups'][key]
        g=read(p);shared._match(g,sample)
        assert g['sample_key']==key and g['arm']==ARM and len(g['rollouts'])==1
        assert all(g[k]==ref[k] for k in ('split','epoch','config_sha256','weights_sha256'))
        out,_,_=checked_group(g,p)
        values.append(out[0]['iou'])
        yield project(g,p)
    assert math.isclose(ref['miou'],math.fsum(values)/len(values),abs_tol=1e-8)
    assert all(ref['recall'][str(t)]==sum(x>=t for x in values)/len(values) for t in (.3,.5,.7))

def checked_projection(item,scope,cohort,folder):
    assert item['id']==ID and item['method']==ARM and folder.resolve()==RUN.resolve()
    assert item['run_id']==RUN_ID and scope in ('val','test')
    file=WEB/'comparison'/scope/(ARM+'.jsonl')
    assert sha(file)==item['splits'][scope]
    scores={}
    for actual,expected in zip(shared.lines(file),rows(scope,cohort),strict=True):
        assert actual==expected and actual['sample_key'] not in scores
        scores[actual['sample_key']]=actual['iou']
    return file,scores

def register():
    selection()
    split={scope:list(samples(scope).values()) for scope in ('val','test')}
    registry=read(REGISTRY)
    checksums={}
    for scope,cohort in split.items():
        file=WEB/'comparison'/scope/(ARM+'.jsonl')
        write(file,''.join(encode(x)+'\n' for x in rows(scope,cohort)))
        checksums[scope]=sha(file)
    item=dict(id=ID,label=NAME,run=RUN.relative_to(ROOT).as_posix(),run_id=RUN_ID,format='belief_update',
              method=ARM,control=False,splits=checksums,bootstrap_draws=5000)
    old=[m for m in registry['methods'] if m['id']==ID]
    if old:assert old==[item]
    else:registry['methods'].append(item)
    save(REGISTRY,registry)
    bundle,_=shared.render(BASE,BOARD,split)
    return bundle

def validate(bundle):
    from baseline_validate import fits,sync_playwright
    counts={}
    url=urljoin(shared.BASE,(COMPARE.parent.parent/'viewer.html').relative_to(SHARED).as_posix())
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
        try:
            for scope,b in bundle.items():
                page=browser.new_page(viewport=dict(width=1440,height=1000))
                errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                page.set_default_timeout(20000)
                page.goto(url+'#'+urlencode(dict(ref='free-single',vs=ID,split=scope)))
                frame=page.frame_locator('#detail-frame')
                frame.locator(f'body[data-split="{scope}"] #board[data-pair="free-single/{ID}"]').wait_for(state='attached')
                frame.locator('#observation[data-ready] .rgb-grid canvas').nth(3).wait_for()
                frame.locator('#method-traces .trace-toggle').click()
                frame.locator('#method-traces .trace-content[data-ready]').nth(1).wait_for()
                assert frame.locator('#method-traces .bu-card').count()==3
                assert frame.locator('#method-traces img.sg-image').evaluate_all("""async imgs=>{
                  await Promise.all(imgs.map(i=>{i.loading='eager';return i.decode()}));
                  return imgs.length===6&&imgs.every(i=>i.naturalWidth>0)}""")
                assert FAMILY in frame.locator(f'.method-trace[data-method="{ID}"] > a').get_attribute('href')
                fits(frame)
                with page.expect_download() as dl:frame.locator('#export').click()
                with dl.value.path().open(encoding='utf-8-sig',newline='') as f:download=list(csv.DictReader(f))
                assert [r['sample_key'] for r in download]==b['order'] and all(r['split']==scope for r in download)
                ids=[m['id'] for m in b['methods'] if m['primary']]
                pairs=[p for p in b['pairs'] if p['left'] in ids and p['right'] in ids and ID in (p['left'],p['right'])]
                assert len(pairs)==2*(len(ids)-1) and all(p.get('bootstrap_draws')==5000 for p in pairs)
                frame.locator('#method-traces .trace-toggle').click()
                counts[scope]=frame.locator('body').evaluate("""(b,pairs)=>{
                  for(const {left,right,delta,n} of pairs){
                    changePair(byId(left),byId(right));
                    const actual=[...document.querySelectorAll('#scores tbody tr:last-child td')].map(e=>e.textContent);
                    if(JSON.stringify(actual)!==JSON.stringify(delta)||document.querySelectorAll('.sample').length!==n)
                        throw Error('directions '+left+' / '+right);
                  }return pairs.length
                }""",pairs)
                assert not errors,errors
                page.close()
        finally:browser.close()
    return counts
