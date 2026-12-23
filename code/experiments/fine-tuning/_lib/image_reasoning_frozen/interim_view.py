"""Read-only trajectory comparison for verified epochs, separate from final scoring."""
from pathlib import Path
from .core import RUN, META, read, save, write, group_path
from .view import HTML, LABEL, BASE, BOARD, cohort, shared, check, inspect, check_navigation

HERE = Path(__file__).resolve().parent
CONTROLS = """<header>
<div class="title"><b class="flag">중간 결과</b><h1>Image Reasoning · Frozen</h1><span>Charades-TimeLens · pilot</span></div>
<nav><label>표본 <select id="split"><option value="val">Val 96 query</option><option value="train">Train 256 query</option></select></label></nav>
</header>
<section class="pairing" aria-label="같은 영상의 두 경로 비교">
<div class="choice-row"><div id="left-box" class="choice"><label>기준 <select id="left"></select></label><label hidden>경로 <select id="left-rollout" aria-label="기준 생성 경로"></select></label></div>
<button id="swap" aria-label="기준과 비교 바꾸기" title="기준과 비교 바꾸기">⇄</button>
<div id="right-box" class="choice"><label>비교 <select id="right"></select></label><label hidden>경로 <select id="right-rollout" aria-label="비교 생성 경로"></select></label></div></div>
<div class="extras"><div id="quick"></div><p id="note" class="small"></p></div>
</section>
"""

def template():
    # The final and interim views share the original player, timeline, image viewer and gallery.
    top, tail = HTML.split('<header>', 1)
    html = top.replace('pilot 256 query','중간 결과 · pilot Val 96 query') + CONTROLS + tail[tail.index('<div id="sample-layout"'):]
    html = html.replace('점수 변화는 마지막 답과 첫 답의 tIoU 차이입니다.', '아래 카드의 변화는 최종 tIoU에서 첫 예측의 tIoU를 뺀 값입니다.')
    return html

def script():
    source=(HERE/'view.js').read_text()
    reusable=source[:source.index('const scope=')]+source[source.index('const rawURL='):source.index('function currentView()')]
    reusable=reusable.replace('function roundCard(g,arm,j){','function roundCard(g,arm,j,index){').replace('g.rollouts[pick()]','g.rollouts[index]')
    reusable=reusable.replace('질문과 답변 전체 보기','정책에 준 지시와 생성 원문')
    reusable=reusable.replace('이미지에 던진 질문','새 화면에서 확인할 질문')
    check('pick()' not in reusable and 'g.rollouts[index]' in reusable,'trajectory rendering interface')
    return reusable+'\n'+(HERE/'interim.js').read_text()

def render(split, available, out, run, csv_names):
    public=shared._media([s for scope in ('val','train') for s in split[scope]],out)
    data=dict(run=shared.href(RUN,out),labels=LABEL,splits={},methods={},csv=[],
              board=shared.href(BOARD.parent.parent/'viewer.html',out),
              registry=shared.href(BASE/'web/registry.json',out),
              question=read(META/'run.json')['prompt'])
    images=set()
    for scope,n in [('val',96),('train',256)]:
        methods={}
        for a,epochs in available[scope].items():
            for e in epochs:
                tag=a+str(e)
                methods[tag]=dict(arm=a,epoch=e,name='Post-observation' if a=='A' else 'Pre-observation',
                       board='frozen-'+('post' if a=='A' else 'pre')+'-val-epoch-'+str(e))
                if scope=='val':
                    header=read(RUN/f'evaluation/val/{a}/epoch_{e}/complete.json')
                    check(header['queries']==n,tag)
                    methods[tag]['miou']=header['miou']
        data['methods'][scope]=methods
        items=[]
        for sample in split[scope]:
            key=sample['sample_key']
            row=dict(key=key,id=sample['video_id'],query=sample['query'],media=public[sample['video_id']],groups={})
            plan=cohort.load_plan(sample)
            for tag,m in methods.items():
                path=group_path(scope,m['arm'],m['epoch'],key)
                group=read(path)
                check((group['sample_key'],group['split'],group['epoch'],group['arm'])==(key,scope,m['epoch'],m['arm']),tag)
                inspect(group,sample,plan,images)
                check(row.setdefault('base',group['initial']['iou'])==group['initial']['iou'],key)
                row['groups'][tag]=dict(path=path.relative_to(RUN).as_posix(),scores=[r['final']['iou'] for r in group['rollouts']],
                                       over=[max(r['final']['interval'] or [0])>group['duration'] for r in group['rollouts']],
                                       failures=[bool(r['final']['failure']) for r in group['rollouts']])
            items.append(row)
        check(len(items)==n and len(methods)>0,scope)
        data['splits'][scope]=items
    for path in sorted((run/'metrics').glob('*.csv')):
        data['csv'].append(dict(url=shared.href(path,out),name=csv_names.get(path.stem,path.stem)))
    web=run/'web'
    save(web/'sources.json',data)
    write(web/'view.js',script())
    write(web/'view.css',(HERE/'view.css').read_text()+'\n'+(HERE/'interim.css').read_text())
    html=template()
    for token,name in [('style','view.css'),('script','view.js'),('data','sources.json')]:
        html=html.replace('@'+token+'@',shared.href(web/name,out))
    write(out/'detail.html',html)
    return dict(media=public,images=len(images),comparisons=len(data['methods']['val']))

def _exercise(page,frame,outer):
    from baseline_validate import fits
    wait=lambda suffix='':frame.locator('body[data-sample]'+suffix).wait_for()
    wait('[data-split=val]')
    check_navigation(frame,96)
    check(frame.locator('#rounds .card').count()==8 and frame.locator('#lanes .track').count()==4,'turns and comparison')
    check(frame.locator('#left option').count()>=5,'completed checkpoints')
    fits(frame)
    check(frame.locator('#video').evaluate("""async v=>{
        if(v.readyState<1)await new Promise((ok,fail)=>{v.onloadedmetadata=ok;setTimeout(()=>fail('metadata timeout'),15000)});
        v.muted=true;await v.play();await new Promise((ok,fail)=>{v.ontimeupdate=ok;setTimeout(()=>fail('video timeout'),9000)});
        v.pause();return v.videoWidth>0;
    }"""),'video playback')
    frame.locator('#right').select_option('B0')
    wait('[data-right=B0]')
    check(frame.locator('#turn1 .verdict').count()==1,'Pre verdict')
    sizes=frame.locator('#rounds img').evaluate_all("async a=>{await Promise.all(a.map(im=>{im.loading='eager';return im.decode()}));return a.map(i=>i.naturalWidth)}")
    check(sizes and all(sizes),'empty gallery')
    frame.locator('#turn1 .pair button').first.click()
    frame.locator('#preview[open] form button').click()
    frame.locator('#next').click()
    key=frame.locator('#picker').input_value()
    wait('[data-sample="'+key+'"]')
    if outer:
        page.wait_for_function("key=>location.hash.includes('sample='+key)&&location.hash.includes('right=B0')",arg=key)
        page.reload()
        wait('[data-sample="'+key+'"][data-right=B0]')
    frame.locator('#search').fill(key)
    wait()
    check(frame.locator('#picker option').count()==1,'filter')
    frame.locator('#search').fill('')
    frame.locator('#swap').click()
    wait('[data-left=B0]')
    frame.locator('#filter').select_option('better')
    wait()
    check(0<frame.locator('#picker option').count()<96,'score filter')
    frame.locator('#sort').select_option('gap')
    wait()
    frame.locator('#split').select_option('train')
    wait('[data-split=train]')
    check_navigation(frame,256)
    frame.locator('#right').select_option('A3')
    for number in [2,3,4,1]:
        frame.locator('#right-rollout').select_option(str(number))
        wait(f'[data-right=A3][data-other="{number}"]')
    frame.locator('#left-rollout').select_option('4')
    wait('[data-rollout="4"]')
    fits(frame)
    frame.locator('#split').select_option('val')
    wait('[data-split=val]')
    return dict(decoded_images=len(sizes),val=96,train=256,rounds=3,rollouts=4,playback=True,deep_link=outer)

def check_detail(browser,url):
    """Exercise both layouts on the published family viewer."""
    from baseline_validate import fits
    from .core import OUT
    out=OUT.parent/'96'
    layouts=[]
    for mode,w,h in [('desktop',1440,1050),('mobile',390,844)]:
        page=browser.new_page(viewport=dict(width=w,height=h))
        issues=[]
        page.on('pageerror',lambda e:issues.append(str(e)))
        page.on('response',lambda r:issues.append((r.status,r.url)) if r.status>=400 and 'favicon' not in r.url else None)
        try:
            page.goto(url)
            frame=page.frame_locator('#detail-frame')
            frame.locator('body[data-sample][data-split=val]').wait_for()
            frame.locator('#video').evaluate("async v=>{if(v.readyState<2)await new Promise((ok,fail)=>{v.onloadeddata=ok;v.preload='auto';setTimeout(()=>fail('video timeout'),15000)})}")
            page.screenshot(path=str(out/f'preview_{mode}.png'))
            layouts.append(dict(width=w,height=h,**_exercise(page,frame,True)))
            fits(page)
            check(not issues,issues)
        finally:
            page.close()
    return dict(layouts=layouts,errors=[])
