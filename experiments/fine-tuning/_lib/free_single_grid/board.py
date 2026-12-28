"""Publish the two independently selected Free policies only after both Test passes."""
from __future__ import annotations
import csv
from functools import lru_cache
import math
import os
from urllib.parse import urlencode, urljoin
import publish as shared
from provenance import ROOT, ART, COM, SHARED, read, save, write, digest, encode, sha
from .core import RUN, OUT, META, ARMS, group_path, checkpoint
from .metrics import BASE, DRAWS, require, samples, summarize_row

FAMILY='free-single-grid'
FORMAT='free_single_grid'
REGISTRY=COM/'fine_tuning_methods.json'
BOARD=ROOT/'results'/BASE.relative_to(ART/'runs')
COMPARE=BOARD.parents[2]/'method-comparison'/'pilot'/BOARD.name
WEB=RUN/'web'
IDS={a:'free-'+a.lower() for a in ARMS}
LABEL={a:'Free '+a for a in ARMS}


def snapshot():
    paths=[REGISTRY]
    for folder in (BOARD,COMPARE):
        web=ART/'runs'/folder.relative_to(ROOT/'results')/'web'
        paths.append(folder/'detail.html')
        paths.extend(web/f for f in ('compare.css','compare.js','sources.json','registry.json'))
        if folder==COMPARE:
            paths.extend((folder/'REPORT.md',web/'REPORT.pdf',web/'downloads.json',web/'test-miou.svg'))
    return {p:p.read_bytes() if p.is_file() else None for p in paths}


def restore(state):
    for path,body in state.items():
        if body is None:
            path.unlink(missing_ok=True)
        else:
            tmp=path.with_name('.'+path.name+'.restore-'+str(os.getpid()))
            tmp.write_bytes(body)
            tmp.replace(path)


def selected():
    gate=read(META/'scored.json')
    cfg=read(META/'run.json')
    seal=read(META/'selection.json')
    require(gate['complete'] and gate['config_sha256']==digest(cfg)
            and gate['selection_sha256']==sha(META/'selection.json'),'Test or selection seal')
    for a in ARMS:
        trained=RUN/'training'/a/'complete.json'
        t=read(trained)
        require(sha(trained)==gate['train'][a] and t['steps']==192 and t['epochs']==3
                and t['config_sha256']==gate['config_sha256'],'training seal '+a)
        require(sorted(x['epoch'] for x in t['val'])==[0,1,2,3]
                and max(t['val'],key=lambda x:(x['miou'],-x['epoch']))==seal[a], 'wrong Val checkpoint '+a)
        require(seal[a]['weights_sha256']==gate['tests'][a]['weights_sha256']==sha(checkpoint(a,seal[a]['epoch'])),
                'checkpoint hash '+a)
    return seal


@lru_cache(maxsize=4096)
def _png_hash(path,mtime,size):
    return sha(path)


def project(g, file):
    """The common timeline is the original video only. Still images stay separate."""
    r=g['rollouts'][0]
    ans=r['final']
    inp=g['initial_input']
    turns=r['rounds']
    obs=[h['observation'] for h in turns]
    for o in obs:
        image=RUN/o['image']
        require(image.resolve().is_relative_to((RUN/'media').resolve()),'image path')
        stat=image.stat()
        require(_png_hash(image,stat.st_mtime_ns,stat.st_size)==o['image_sha256'],'saved observation changed')
    arm,scope,epoch,key=g['arm'],g['split'],g['epoch'],g['sample_key']
    params=urlencode(dict(split=scope,method=arm,epoch=epoch,sample=key))
    return dict(sample_key=key,scope=scope,method=arm,epoch=epoch,
        query=g['query'],duration=g['duration'],video_id=g['video_id'],gt=g['gt'],
        **{k:ans[k] for k in ('answer','interval','failure','iou')},
        **{k:inp[k] for k in ('frame_ids','source_pts','centers','time_strings','hw','visual_tokens')},
        added=[False]*len(inp['centers']),
        conversation=dict(root=RUN.relative_to(ART).as_posix()+'/',path=file.relative_to(RUN).as_posix(),
            requested=[h['requested'] for h in turns],pts=[o['source_pts'] for o in obs],
            centers=[o['center_pts'] for o in obs],tokens=sum(o['visual_tokens'] for o in obs)),
        trajectory=shared.href(OUT.parent.parent/'viewer.html',BOARD)+'#'+params)


def _projected(scope,arm,cohort):
    lock=selected()
    ep=lock[arm]['epoch']
    path=lambda k:group_path(scope,arm,ep,k)
    header=read(path('x').parent.parent/'complete.json')
    reference=lock[arm] if scope=='val' else read(META/'scored.json')['tests'][arm]
    require({k:v for k,v in header.items() if k!='groups'}==reference,scope+' evaluation seal '+arm)
    require(header['queries']==len(cohort)==len(header['groups']) and
            header['epoch']==ep and header['arm']==arm and header['split']==scope
            and header['config_sha256']==digest(read(META/'run.json')),'condition scope or config')
    answers=[]
    for s in cohort:
        key=s['sample_key']
        file=path(key)
        require(sha(file)==header['groups'][key],key+' group SHA')
        g=read(file)
        shared._match(g,s)
        require(g['sample_key']==key and len(g['rollouts'])==1 and
            all(g[k]==header[k] for k in ('config_sha256','weights_sha256','epoch','split','arm')),key+' group fields')
        summary=summarize_row(g,file)
        answers.append(summary['iou'])
        yield project(g,file)
    require(math.isclose(header['miou'],math.fsum(answers)/len(answers),abs_tol=1e-8) and
            all(header['recall'][str(t)]==sum(v>=t for v in answers)/len(answers) for t in (.3,.5,.7)),
            'verified scores '+arm+' '+scope)


def checked_projection(item,scope,cohort,folder):
    arm=item['method']
    require(scope in ('val','test') and folder.resolve()==RUN.resolve() and item['id']==IDS[arm],'registered source mismatch')
    file=WEB/'comparison'/scope/(arm+'.jsonl')
    require(sha(file)==item['splits'][scope],file)
    scores={}
    for actual,expected in zip(shared.lines(file),_projected(scope,arm,cohort),strict=True):
        require(actual==expected and actual['sample_key'] not in scores,'comparison rows')
        scores[actual['sample_key']]=actual['iou']
    return file,scores


def register():
    """Called under the caller's common publication lock. No partial sample enters this registry."""
    selected()
    split={s:list(samples(s).values()) for s in ('val','test')}
    registry=read(REGISTRY)
    entries=[]
    for arm in ARMS:
        checksums={}
        for scope,cohort in split.items():
            path=WEB/'comparison'/scope/(arm+'.jsonl')
            write(path,''.join(encode(row)+'\n' for row in _projected(scope,arm,cohort)))
            checksums[scope]=sha(path)
        item=dict(id=IDS[arm],label=LABEL[arm],run=RUN.relative_to(ROOT).as_posix(),
            run_id=read(META/'run.json')['run_id'],format=FORMAT,method=arm,control=False,
            splits=checksums,bootstrap_draws=DRAWS)
        old=next((r for r in registry['methods'] if r['id']==item['id']),None)
        if old is None:registry['methods'].append(item)
        else:require(old==item,'refusing to replace another run')
        entries.append(item)
    save(REGISTRY,registry)
    bundle,_=shared.render(BASE,BOARD,split)
    # Recompute one primary contrast independently of the board's two-decimal table.
    from .metrics import paired_scores
    byarm=[{r['sample_key']:r for r in shared.lines(WEB/'comparison/test'/(a+'.jsonl'))} for a in ARMS]
    contrast=paired_scores('test',None,tuple((s['video_id'],*(d[s['sample_key']]['iou'] for d in byarm)) for s in split['test']))[0]
    item=next(p for p in bundle['test']['pairs'] if p['left']==IDS['Single'] and p['right']==IDS['Grid'])
    require(item['ci']==[f"{contrast[k]:.2f}" for k in ('lo','hi')],'bootstrap CI mismatch')
    return bundle,entries


def validate(browser,bundle,entries):
    """Verify direction, data coverage, both untampered dialogues, deep links and CSV."""
    from baseline_validate import fits
    counts={}
    url=urljoin(shared.BASE,(COMPARE.parent.parent/'viewer.html').relative_to(SHARED).as_posix())
    for scope,b in bundle.items():
        errors=[]
        page=browser.new_page(viewport=dict(width=1400,height=960))
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_default_timeout(20000)
        try:
            pair=IDS['Single']+'/'+IDS['Grid']
            page.goto(url+'#'+urlencode(dict(ref=IDS['Single'],vs=IDS['Grid'],split=scope)))
            frame=page.frame_locator('#detail-frame')
            frame.locator(f'body[data-split="{scope}"] #board[data-pair="{pair}"]').wait_for(state='attached')
            frame.locator('#observation[data-ready] .rgb-grid canvas').nth(3).wait_for()
            frame.locator('#method-traces .trace-toggle').click()
            frame.locator('#method-traces .trace-content[data-ready]').nth(1).wait_for()
            require(frame.locator('#method-traces .sg-card').count()==10,'two five-part conversations')
            shapes=frame.locator('#method-traces img.sg-image').evaluate_all("""async imgs=>Promise.all(imgs.map(async i=>{
                i.loading='eager';await i.decode();return i.naturalWidth>0 && i.naturalHeight>0}))""")
            require(len(shapes)==6 and all(shapes),'six image inputs')
            for arm in ARMS:
                a=frame.locator(f'.method-trace[data-method="{IDS[arm]}"] > a')
                require('method='+arm in a.get_attribute('href') and FAMILY in a.get_attribute('href'),'wrong detail URL')
            fits(frame)
            with page.expect_download() as result:frame.locator('#export').click()
            with result.value.path().open(encoding='utf-8-sig',newline='') as stream:
                rows=list(csv.DictReader(stream))
            require([r['sample_key'] for r in rows]==b['order'] and all(r['split']==scope for r in rows),'CSV')
            ids=[m['id'] for m in b['methods'] if m['primary']]
            new={m['id'] for m in entries}
            require(new<=set(ids),'missing methods')
            pairs=[p for p in b['pairs'] if p['left'] in ids and p['right'] in ids and
                   (p['left'] in new or p['right'] in new)]
            require(all(p.get('bootstrap_draws')==DRAWS for p in pairs),'bootstrap draws')
            frame.locator('#method-traces .trace-toggle').click()
            counts[scope]=frame.locator('body').evaluate("""(b,pairs)=>{
                for(const {left,right,delta,n} of pairs){
                    changePair(byId(left),byId(right));
                    const actual=[...document.querySelectorAll('#scores tbody tr:last-child td')].map(e=>e.textContent);
                    if(JSON.stringify(actual)!==JSON.stringify(delta)||document.querySelectorAll('.sample').length!==n)
                        throw Error('directions '+left+' / '+right)
                }return pairs.length
            }""",pairs)
            n=len(ids)
            require(counts[scope]==n*(n-1)-(n-2)*(n-3),'pair count')
            require(not errors,errors)
        finally:page.close()
    return counts
