"""Assemble the same sample and video controls as Single, with three belief updates."""
import publish as shared
from .core import NAME,RUN,OUT,MOD,VALID,META,stamp,save,read,write
from .metrics import FAMILY,WEB,SINGLE,SIZES,optional
from urllib.parse import urljoin

def assets():
    from image_reasoning_frozen.view import HTML
    old=MOD.parent/'image_reasoning_frozen'
    single=MOD.parent/'free_single_grid'
    nav=HTML[HTML.index('<div id="sample-layout"'):HTML.index('<div id="record"')].replace('ΔtIoU · 비교 − 기준','첫 예측 대비 ΔtIoU')
    for tag in ('initialCorrect','initialDamage'):
        i=nav.index(f'<option value="{tag}">')
        nav=nav[:i]+nav[nav.index('</option>',i)+9:]
    top=HTML[:HTML.index('<header>')].replace('Image Reasoning · Frozen · Charades-TimeLens',NAME)
    layout=(single/'layout.html').read_text().replace('Free Single Grid',NAME).replace('Charades-TimeLens pilot','Cha-TimeLens · pilot')
    layout=layout.replace('@navigation@',nav).replace('두 방법 모두 처음에 영상과 질문을 한 번 입력하고 같은 대화에서 세 차례 이미지를 봅니다. Single은 한 장면을, Grid는 요청 시각의 앞뒤 0.5초까지 아홉 칸에 담은 이미지 한 장을 봅니다.',
      '세 번의 관측마다 모델이 질문과 시각을 직접 고릅니다. 이미지에서 얻은 답과 판단을 아래에서 확인하세요.').replace('GT와 학습 시점별 예측','관측 전후 예측 구간')
    layout=layout.replace('<b>검은 선은 재생 위치</b>','<b class="r">보라색 점은 요청 시각</b><b class="a">주황색 선은 실제 PTS</b><b>검은 선은 재생 위치</b>')
    layout=layout.replace('<div id="updates"', '<div id="progress" class="small"></div><div id="updates"').replace('<div id="rounds">','<div id="branch" hidden></div><div id="rounds">')
    html=top+layout+HTML[HTML.index('</div></div></main>'):]
    script=(old/'view.js').read_text()
    common=(script[:script.index('const scope=')]+script[script.index('const rawURL='):script.index('function methodName(')]
            +script[script.index('function lane('):script.index('function currentView()')])
    common=common.replace('db.run+"/"+path','(useSingle?db.singleRun:db.run)+"/"+path').replace('if(turn.requested>=0','if(Number.isFinite(turn.requested)&&turn.requested>=0')
    write(WEB/'view.js','\n'.join([common,(single/'dialogue.js').read_text(),(MOD/'dialogue.js').read_text(),(MOD/'view.js').read_text()]))
    css='\n'.join(p.read_text() for p in [old/'view.css',old/'interim.css',MOD.parent/'proposal_guided_image_reasoning/view.css',single/'dialogue.css',single/'view.css',MOD/'view.css'])
    write(WEB/'view.css',css)
    for name,file in [('style','view.css'),('script','view.js'),('data','sources.json')]:
        html=html.replace('@'+name+'@',shared.href(WEB/file,OUT))
    write(OUT/'detail.html',html)
    save(shared.marker(FAMILY),dict(open_in_new_tab=True,report_only_appendix=True,live_report=not (META/'scored.json').is_file()))

def refresh(data,version,status):
    csv=[dict(name=p.stem,url=shared.href(p,OUT)) for p in sorted((RUN/'metrics').glob('*.csv'))]
    save(WEB/'sources.json',dict(splits=data['rows'],counts=SIZES,run=shared.href(RUN,OUT),
         singleRun=shared.href(SINGLE,OUT),csv=csv,version=version,final=data['final'],status=status,
         selection=data['selection'],summary=data['summary'],prompt=optional(META/'run.json').get('prompt','{}')))
    save(WEB/'latest.json',dict(version=version,status=status,final=data['final']))

def validate(entry,full=False):
    from baseline_validate import fits,sync_playwright
    from report_downloads import check_downloads
    data=read(WEB/'sources.json')
    checks=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
        try:
            for w,h,label in [(1440,1050,'desktop'),(390,844,'mobile')]:
                page=browser.new_page(viewport=dict(width=w,height=h))
                page.set_default_timeout(14000)
                errors=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.on('response',lambda r:errors.append((r.status,r.url)) if r.status>=400 and 'favicon' not in r.url else None)
                page.goto(urljoin(shared.BASE,entry['href']))
                frame=page.frame_locator('#detail-frame')
                find=frame.locator
                find('body[data-sample]').wait_for()
                find('#video').evaluate("""async v=>{if(v.readyState<2)await new Promise((ok,bad)=>{v.onloadeddata=ok;v.load();setTimeout(()=>bad('video unavailable'),9000)})}""")
                page.screenshot(path=str(OUT/f'preview_{label}.png'))
                fits(page);fits(frame)
                for scope,items in data['splits'].items():
                    find('#split').select_option(scope)
                    find(f'body[data-split="{scope}"][data-sample]').wait_for(state='attached')
                    if scope=='train':
                        find('#rollout').select_option('4')
                        find('body[data-rollout="4"]').wait_for(state='attached')
                        assert find('#branch tbody tr').count()==4
                    if any(x['groups'] for x in items):
                        find('#rounds .bu-card').first.wait_for()
                        assert find('#rounds .bu-card').count()==3
                    if full:assert find('#picker option').count()==SIZES[scope]
                    assert find('#rounds img').evaluate_all("""async imgs=>{await Promise.all(imgs.map(i=>{i.loading='eager';return i.decode()}));return imgs.length===3&&imgs.every(i=>i.naturalWidth>0)}""")
                    fits(frame)
                page.locator('#tab-report').click()
                page.locator('#report h1').wait_for()
                page.locator('#report img').evaluate_all("async imgs=>Promise.all(imgs.map(i=>{i.loading='eager';return i.decode()}))")
                fits(page)
                check_downloads(page,OUT,'REPORT.md')
                assert not errors,errors
                page.close()
                checks.append(dict(width=w,height=h,scopes=list(data['splits']),full=full,passed=True))
        finally:browser.close()
    save(VALID/'viewer.json',dict(layouts=checks,at=stamp(),final=full))

def validate_smoke(groups):
    """Route private Train examples in memory only. No network requests carry their labels or rewards."""
    from baseline_validate import fits,sync_playwright
    from .metrics import reference,checked_group
    from .core import SHARED,encode
    payload=read(WEB/'sources.json')
    items=[];files={};images={}
    assert groups
    for src in groups:
        g=dict(src,split='train',epoch=1)
        key=g['sample_key']
        out,ns,_=checked_group(g,RUN/'validation'/(key+'.json'))
        assert len(out)==4 and len(ns)==6
        uri='http://127.0.0.1:8780/__memory_only__/'+key+'.json'
        files[uri]=encode(g)
        for r in g['rollouts']:
            for h in r['rounds']:
                p=RUN/h['observation']['image']
                images[shared.BASE+p.relative_to(SHARED).as_posix()]=p
        rec=dict(path=uri,scores=[o['iou'] for o in out],failures=[o['failure'] for o in out],
                 over=[max(o['interval'] or [0])>g['duration'] for o in out])
        items.append(dict(reference('train')[key],groups={'1':rec}))
    payload.update(splits={'train':items},final=True,csv=[])
    url=shared.BASE+(OUT/'detail.html').relative_to(SHARED).as_posix()
    source=shared.BASE+(WEB/'sources.json').relative_to(SHARED).as_posix()
    files[source]=encode(payload)
    def serve(route):
        link=route.request.url
        if link in files:return route.fulfill(status=200,body=files[link],content_type='application/json; charset=utf-8')
        if link in images:return route.fulfill(status=200,body=images[link].read_bytes(),content_type='image/png')
        if not link.startswith(shared.BASE) or '__memory_only__' in link or '/validation/probe-' in link:return route.abort()
        return route.continue_()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
        try:
            page=browser.new_page(viewport=dict(width=1400,height=960))
            page.set_default_timeout(12000)
            page.route('**/*',serve)
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url+'#split=train&epoch=1')
            for j,item in enumerate(items):
                if j:page.locator('#next').click()
                page.locator('body[data-sample="'+item['key']+'"]').wait_for(state='attached')
                assert page.locator('#branch tbody tr').count()==4
                for n in (1,4):
                    page.locator('#rollout').select_option(str(n))
                    page.locator(f'body[data-rollout="{n}"]').wait_for(state='attached')
                    assert page.locator('#rounds .bu-card').count()==3
                    assert page.locator('#rounds .bu-card img').evaluate_all("""async imgs=>{await Promise.all(imgs.map(i=>{i.loading='eager';return i.decode()}));return imgs.length===3&&imgs.every(i=>i.naturalWidth>0)}""")
                    assert page.locator('#branch tr.focus button').inner_text()==str(n)
                fits(page)
            page.set_viewport_size(dict(width=390,height=844))
            fits(page)
            assert not errors,errors
        finally:browser.close()
    return dict(groups=len(items),desktop=True,mobile=True,images=True,branches=True,private=True)
