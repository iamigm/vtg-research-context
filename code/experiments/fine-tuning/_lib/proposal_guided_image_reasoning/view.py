"""Incremental, read-only index for the proposal and three-turn reasoning browser."""
from __future__ import annotations
from functools import lru_cache
from pathlib import Path
import fcntl
import math
import os
import subprocess
import sys
from urllib.parse import urljoin
import cohort
import publish as shared
from provenance import ART, COM, ROOT, SHARED, read, save, write, sha, stamp, encode
from .core import RUN, META, OUT, VALID, ARMS, KM, branch_path, group_path

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'image_reasoning_frozen'
WEB=RUN/'web'
FAMILY='proposal-guided-image-reasoning'
TITLE='Proposal-Guided Image Reasoning'
BASE=ART/'runs/charades-timelens/zero-shot-gt-sft/pilot/256'
BOARD=ROOT/'results'/BASE.relative_to(ART/'runs')
COMPARE=ROOT/'results/charades-timelens/method-comparison/pilot/256'
IDS={'A':'free-image-reasoning','B':'proposal-guided-image-reasoning'}
LABEL={'A':'Free Image Reasoning','B':'Proposal-Guided Image Reasoning'}
COUNTS={'train':256,'val':96,'test':256}

def check(ok,what):
    if not ok: raise ValueError(f'{TITLE} · {what}')

@lru_cache(None)
def split_info(scope):
    manifest=cohort.get_split()
    check(sha(cohort.MANIFEST)==read(COM/'protocol.json')['split'],'manifest')
    if scope=='test':check((META/'selection.json').is_file(),'unlocked Test')
    samples=cohort.annotated(manifest,scope)
    check(len(samples)==COUNTS[scope],scope)
    media=shared._media(samples,OUT)
    return {s['sample_key']:(s,media[s['video_id']]) for s in samples}

def iou(interval,gt):
    if not interval or interval[1]<=interval[0]:return 0.
    return max(0.,min(interval[1],gt[1])-max(interval[0],gt[0]))/(max(interval[1],gt[1])-min(interval[0],gt[0]))

def check_answer(answer,gt):
    v=0. if answer.get('failure') else iou(answer.get('interval'),gt)
    check(math.isclose(v,answer.get('iou',v),abs_tol=2e-7),'score mismatch')
    return v

@lru_cache(640)
def plan(scope,key):
    return cohort.load_plan(split_info(scope)[key][0])

@lru_cache(300000)
def verify_png(key,i,rel):
    check(rel==f'media/{key}/{i:06d}.png' and (RUN/rel).stat().st_size>0,rel)

def check_frames(scope,key,meta):
    p=plan(scope,key)
    ids=meta['frame_ids']
    check(ids==sorted(set(ids)) and len(ids)%2==0 and p['hw']==meta['hw'],key)
    check([p['pts'][i] for i in ids]==meta['source_pts'] and len(ids)==len(meta['images']),key)
    for i,rel in zip(ids,meta['images']):verify_png(key,i,rel)
    return ids

@lru_cache(6000)
def summary(scope,tag,path,mtime,size):
    """No prompt, token or image arrays in the listing. Load raw groups only on click."""
    key=path.stem
    sample,media=split_info(scope)[key]
    gt=sample['span'][0]
    row=read(path)
    check(row['sample_key']==key and sample['query']==row['query'] and sample['video_id']==row['video_id'],key)
    check(abs(sample['D']-row['duration'])<1e-6 and row.get('gt',gt)==gt,key)
    first=check_frames(scope,key,row['initial_input'])
    check(first==plan(scope,key)['conditions']['B']['frame_ids'],key)
    base=check_answer(row['initial'],gt)
    ref=path.relative_to(RUN).as_posix()
    if tag=='proposal':
        scores={}
        for k,c in row['conditions'].items():
            for m in (1,2):
                intervals=c['proposals'][:m]
                scores[f'{k}-{m}']=max([base]+[iou(x,gt) for x in intervals])
                check(abs(scores[f'{k}-{m}']-row['analysis'][k]['oracle_'+str(m)])<1e-7,key)
        return dict(key=key,id=sample['video_id'],query=sample['query'],gt=gt,src=sample['source_fps'],
            duration=sample['D'],media=media,base=base,branch=ref,oracle=scores,all={k:v['oracle_all'] for k,v in row['analysis'].items()},
            invalid=bool(row['initial']['failure']),over=max(row['initial']['interval'] or [0])>sample['D'])
    check(row['split']==scope and row['arm']==tag[0] and len(row['rollouts'])==(4 if scope=='train' else 1),key)
    if scope!='test':check(int(tag[1])==row['epoch'],tag)
    values=[]
    for n,r in enumerate(row['rollouts']):
        seen=set(first)
        check(len(r['rounds'])==3,key)
        for turn in r['rounds']:
            obs=turn['observation']
            ids=check_frames(scope,key,obs)
            check(not seen.intersection(ids) and turn['requested']==obs['seconds'],key)
            seen.update(ids)
        check(sorted(seen)==check_frames(scope,key,r['merged_input']) and len(seen)==plan(scope,key)['Ntotal'],key)
        value=check_answer(r['final'],gt)
        if scope=='train':
            check(abs(value-row['rewards'][n])<2e-7 and len(r['actions'])==6,key)
            check(r['qa']['turn']==row['qa_turn'] and abs(r['qa']['before']-r['qa']['after']-r['qa']['reward'])<1e-6,key)
        values.append(value)
    return dict(path=ref,scores=values,base=base,epoch=row['epoch'],k=row.get('k'),m=row.get('m'),
                intervals=[None if r['final']['failure'] else r['final']['interval'] for r in row['rollouts']],
                over=[max(r['final']['interval'] or [0])>row['duration'] for r in row['rollouts']],
                failures=[bool(r['final']['failure']) for r in row['rollouts']])

def tag_for(scope,arm,epoch,km=None):
    if scope=='test':return arm
    return arm+str(epoch)+(f'-k{km[0]}-m{km[1]}' if km and tuple(km)!=(8,2) else '')

def folders(scope):
    yield 'proposal',branch_path(scope,'x').parent
    for arm in ARMS:
        for epoch in ([None] if scope=='test' else range(int(scope=='train'),4)):
            variants=[None]
            if scope=='val' and arm=='B':variants.extend(km for km in KM if km!=(8,2))
            for km in variants:
                yield tag_for(scope,arm,epoch,km),group_path(scope,arm,epoch,'x',km).parent

def collect(scope,final):
    rows,methods={},{}
    for tag,folder in folders(scope):
        if not folder.is_dir():continue
        for file in os.scandir(folder):
            if not file.name.endswith('.json') or file.name.startswith('.'):continue
            path=Path(file.path)
            s=file.stat()
            small=summary(scope,tag,path,s.st_mtime_ns,s.st_size)
            key=path.stem
            if tag=='proposal':
                rows[key]=dict(small,groups={})
                continue
            if key not in rows:
                check(not final,('missing branch',key))
                continue
            check(abs(small['base']-rows[key]['base'])<2e-7,('initial mismatch',key))
            rows[key]['groups'][tag]=small
            m=methods.setdefault(tag,dict(arm=tag[0],epoch=small['epoch'],count=0,
                               k=small['k'] if scope!='train' else None,m=small['m'] if scope!='train' else None))
            m['count']+=1
    if final:
        expected={'train':6,'val':12,'test':2}[scope]
        check(len(rows)==COUNTS[scope] and len(methods)==expected and
              all(m['count']==COUNTS[scope] for m in methods.values()),(scope,'coverage',methods))
    return ([rows[k] for k in split_info(scope) if k in rows] if rows else []),methods

def refresh(final=False):
    """Refresh only the small query index, with atomic replacement and browser polling."""
    selection=read(META/'selection.json') if (META/'selection.json').is_file() else {}
    data=dict(run=shared.href(RUN,OUT),board=shared.href(COMPARE.parent.parent/'viewer.html',OUT),
              methods={},splits={},counts=COUNTS,final=final,selected={},ids=IDS,
              prompt=read(COM/'protocol.json')['prompt'],csv=[])
    if selection:data['locked']=[selection['B']['k'],selection['B']['m']]
    for scope in ('train','val','test'):
        if scope=='test' and not selection:
            check(not final,'Test is locked')
            continue
        rows,methods=collect(scope,final)
        if not rows:continue
        data['splits'][scope]=rows
        data['methods'][scope]=methods
        if selection and scope!='train':
            data['selected'][scope]={a:tag_for(scope,a,selection[a]['epoch'],
                (selection[a]['k'],selection[a]['m']) if a=='B' else None) for a in ARMS}
    for path in sorted((RUN/'metrics').rglob('*.csv')):
        data['csv'].append(dict(name=path.relative_to(RUN/'metrics').with_suffix('').as_posix().replace('_',' '),
                                url=shared.href(path,OUT)))
    save(WEB/'sources.json',data)
    totals={s:len(v) for s,v in data['splits'].items()}
    save(WEB/'latest.json',dict(at=stamp(),counts=totals,final=final))
    return dict(queries=totals,groups=sum(m['count'] for ms in data['methods'].values() for m in ms.values()))

def assets():
    from image_reasoning_frozen import view as previous
    template=previous.HTML
    html=template[:template.index('<header>')].replace('Image Reasoning · Frozen',TITLE)
    html+=(HERE/'overview.html').read_text().replace('@navigation@',template[template.index('<div id="sample-layout"'):template.index('<div id="record"')])
    html=html.replace('ΔtIoU · 비교 − 기준','첫 예측 대비 ΔtIoU')
    for suffix in ('<option value="initialCorrect">첫 예측 대비 교정</option>','<option value="initialDamage">첫 예측 대비 훼손</option>'):
        html=html.replace(suffix,'')
    html+=(HERE/'panels.html').read_text()+template[template.index('<div id="rounds">'):]
    script=(OLD/'view.js').read_text()
    common=script[:script.index('const scope=')]+script[script.index('const rawURL='):script.index('function methodName(')]+script[script.index('function lane('):script.index('function currentView()')]
    css='\n'.join(p.read_text() for p in (OLD/'view.css',OLD/'interim.css',HERE/'view.css',HERE/'branch_ui.css',HERE/'dialogue.css'))
    write(WEB/'view.js',common+'\n'+'\n'.join((HERE/file).read_text() for file in ('dialogue.js','branch_ui.js','view.js')))
    write(WEB/'view.css',css)
    for key,file in [('style','view.css'),('script','view.js'),('data','sources.json')]:
        html=html.replace('@'+key+'@',shared.href(WEB/file,OUT))
    write(OUT/'detail.html',html)


def validate_layout(browser,entry,w,h,final):
    from baseline_validate import fits
    from image_reasoning_frozen.view import check_navigation
    from report_downloads import check_downloads
    page=browser.new_page(viewport={'width':w,'height':h})
    page.set_default_timeout(15000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('response',lambda r:errors.append((r.status,r.url)) if r.status>=400 and 'favicon' not in r.url else None)
    try:
        page.goto(urljoin(shared.BASE,entry['href']))
        frame=page.frame_locator('#detail-frame')
        find=frame.locator
        wait=lambda suffix='':find('body[data-sample]'+suffix).wait_for()
        wait()
        vid=find('#video')
        check(vid.evaluate("""async v=>{
          if(v.readyState<1)await new Promise((ok,fail)=>{v.onloadedmetadata=ok;setTimeout(()=>fail('metadata timeout'),9000)});
          v.muted=true;await v.play();await new Promise((ok,fail)=>{v.ontimeupdate=ok;setTimeout(()=>fail('video timeout'),9000)});
          v.pause();return v.videoWidth>0;
        }"""),'video playback')
        page.screenshot(path=str(OUT/('preview_mobile.png' if w<950 else 'preview_desktop.png')))
        fits(page);fits(frame)
        n=find('#picker option').count()
        check_navigation(frame,n)
        key=find('#picker').input_value()
        check(key and find('#query').text_content(),'query')
        if final:
            for code in ('A0','A1','A2','A3','B0','B1','B2','B3'):
                find(f'#lanes [data-code="{code}"] .epoch-select').click()
                wait(f'[data-epoch="{code}"]')
                check(find('#turn1 .card').count()==1,code)
                # The shared initial distribution can be identical across epochs.
                # Check actual source, conversation and selected arm, not just changed text.
                source=read(WEB/'sources.json')
                item=next(r for r in source['splits']['val'] if r['key']==key)
                run=read(RUN/item['groups'][code]['path'])
                check(find('#branch-run').text_content()==find('#focused').text_content(),code)
                check(find('#turn1 .card').get_attribute('data-arm')==run['arm'],code)
                for turn,observation in enumerate(run['rollouts'][0]['rounds'],1):
                    block=find(f'#turn{turn}')
                    check(block.locator('.od-answer').text_content()==(observation['answer'] or '출력 없음'),(code,turn))
                    check(block.locator('img').count()==len(observation['observation']['frame_ids']),(code,turn,'frames'))
                check(find('#final a[href$=".json"]').last.get_attribute('href').endswith(item['groups'][code]['path']),code)
            check(find('#lanes [data-code]').count()==8,'Val epochs')
            find('#km').select_option('32-2')
            wait('[data-k="32"]')
        find('#tokens>details:nth-child(2)>summary').click()
        fits(frame)
        find('#tokens>details:first-child>summary').click()
        if find('#tokens>details:first-child details').count():
            find('#tokens>details:first-child details summary').first.click()
            find('#tokens>details:first-child details table').first.wait_for()
        page.wait_for_function("key=>location.hash.includes('sample='+key)",arg=key)
        page.reload();wait('[data-sample="'+key+'"]')
        check(find('#picker').input_value()==key,'sample URL')
        find('#record > details.panel > summary').click()
        find('#baseline > details').first.locator('summary').click()
        first=find('#baseline .pair button').first
        first.click()
        find('#preview[open] form button').click()
        checked={}
        data=read(WEB/'sources.json')
        for scope in ('val','train','test'):
            if not data['methods'].get(scope):continue
            find('#split').select_option(scope)
            wait('[data-split='+scope+']')
            if final:check(find('#picker option').count()==COUNTS[scope],scope)
            if scope=='train':
                find('#rollout').select_option('4')
                wait('[data-rollout="4"]')
            expected=1
            check(find('#turn1 .card').count()==find('#final .card').count()==expected,scope)
            if scope=='train':check(find('#rounds .ce').count()==expected,'CE before/after')
            if final:check(find('#lanes [data-code]').count()=={'train':6,'val':8,'test':2}[scope],scope)
            sizes=find('#turn1 img').evaluate_all("""async imgs=>{
                await Promise.all(imgs.map(i=>{i.loading='eager';return i.decode()}));return imgs.map(i=>i.naturalWidth)
            }""")
            check(sizes and all(sizes),('observation gallery',scope))
            checked[scope]=dict(conditions=expected,images=len(sizes))
            fits(frame)
        page.locator('#tab-report').click()
        page.locator('#report h1').wait_for()
        check_downloads(page,OUT,'REPORT.md')
        sizes=page.locator('#report img').evaluate_all("""async imgs=>{
          await Promise.all(imgs.map(i=>{i.loading='eager';return i.decode()}));return imgs.map(i=>i.naturalWidth)
        }""")
        fits(page)
        check(all(sizes) and not errors,errors)
        return dict(width=w,height=h,visible_queries=n,playback=True,trajectories=checked,figures=len(sizes),md_pdf_downloads=True,deep_link=True)
    finally:
        page.close()

def publish(final=False):
    """One family, one published scope. Only complete held-out results enter the comparison board."""
    import report_downloads
    from baseline_validate import fetch,sync_playwright
    check((OUT/'REPORT.md').is_file(),'missing report')
    status=refresh(final=final)
    if not status['queries']:raise ValueError('no completed query yet')
    try:
        check(fetch(shared.BASE)==shared.INDEX.read_bytes(),'index')
    except (OSError,ValueError,AssertionError):
        subprocess.run([sys.executable,str(SHARED/'_lib/refresh_result_servers.py')],check=True)
    with (COM/'publication.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        assets()
        marker=shared.marker(FAMILY)
        save(marker,dict(open_in_new_tab=True,report_only_appendix=True))
        if final:
            from . import board
            import importlib
            importlib.reload(shared)
            backup=board.snapshot()
        try:
            if final:bundle,entries=board.register()
            families=shared.build_index.build(project='fine-tuning')
            [entry]=[e for e in families if e['project']=='fine-tuning' and e['family']==FAMILY]
            if final:
                [comparison]=[e for e in families if e['project']=='fine-tuning' and e['family']=='method-comparison']
                report_downloads.export(comparison,COMPARE)
            report_downloads.export(entry,OUT)
            check(fetch(shared.BASE)==shared.INDEX.read_bytes(),'index')
            check(fetch(urljoin(shared.BASE,entry['href']))==(OUT.parent.parent/'viewer.html').read_bytes(),'viewer')
            with sync_playwright() as pw:
                browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
                try:
                    layouts=[validate_layout(browser,entry,w,h,final) for w,h in [(1440,1050),(390,844)]]
                    comparisons=board.validate(browser,bundle,entries) if final else {}
                finally:browser.close()
        except BaseException:
            if final:
                board.restore(backup)
                shared.build_index.build(project='fine-tuning')
            raise
    result=dict(**status,at=stamp(),viewer=entry['href'],final=final,layouts=layouts,comparisons=comparisons,errors=[])
    save(VALID/'viewer.json',result)
    return result

