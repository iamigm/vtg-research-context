"""Render completed Phase 2 Train probes in memory only. No Test labels, no publication."""
from __future__ import annotations
from copy import deepcopy
from urllib.parse import urljoin
from . import view
from .core import RUN, OUT, VALID, ARMS, read, encode
from baseline_validate import sync_playwright, fits

def run():
    # Use the exact model records, including the question-only CE adjustment. No numbers
    # from the probe are added to the experiment index, evaluation, or report.
    data=read(RUN/'web/sources.json')
    by_key={s['key']:s for s in data['splits']['train']}
    data.update(splits={'train':[]},methods={'train':{}},selected={},final=False)
    detail=urljoin(view.shared.BASE,(OUT/'detail.html').relative_to(view.SHARED).as_posix())
    urls={}
    for i in range(2):
        row=None
        for arm in ARMS:
            source=VALID/f'smoke_train_{arm}_{i}.json'
            g=read(source)
            key=g['sample_key']
            if row is None:row=dict(deepcopy(by_key[key]),groups={})
            assert key==row['key'] and g['arm']==arm and len(g['rollouts'])==4
            # The Training driver assigns K and M immediately after collecting the group.
            if arm=='B':
                g['k']=8
                g['m']=read(RUN/'metadata/schedule.json')[key][g['epoch']-1]['m']
            else:g['k']=g['m']=0
            tag=arm+str(g['epoch'])
            path=f'probe/{tag}/{key}.json'
            data['methods']['train'][tag]=dict(arm=arm,epoch=g['epoch'],count=1,k=None,m=None)
            row['groups'][tag]=dict(scores=[r['final']['iou'] for r in g['rollouts']],path=path,
                failures=[bool(r['final']['failure']) for r in g['rollouts']],
                over=[max(r['final']['interval'] or [0])>g['duration'] for r in g['rollouts']])
            urls[urljoin(detail,data['run']+'/'+path)]=encode(g)
        data['splits']['train'].append(row)
    urls[urljoin(detail,data['run']+'/web/sources.json')]=encode(data)
    def route(r):
        if r.request.url in urls:r.fulfill(status=200,content_type='application/json; charset=utf-8',body=urls[r.request.url])
        else:r.continue_()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
        layouts=[]
        try:
            for width,height in [(1440,1050),(390,844)]:
                page=browser.new_page(viewport=dict(width=width,height=height))
                page.set_default_timeout(9000)
                errors=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.on('response',lambda r:errors.append((r.status,r.url)) if r.status>=400 and 'favicon' not in r.url else None)
                page.route('**/*',route)
                try:
                    page.goto(detail)
                    wait=lambda extra='':page.locator('body[data-sample]'+extra).wait_for()
                    wait('[data-split=train]')
                    for i,sample in enumerate(data['splits']['train']):
                        left,right=sample['groups']
                        page.locator('#left').select_option(left)
                        page.locator('#right').select_option(right)
                        wait(f'[data-sample="{sample["key"]}"]')
                        for value in (2,3,4,1):
                            page.locator('#right-rollout').select_option(str(value))
                            wait(f'[data-other="{value}"]')
                            assert page.locator('#turn1 .card').count()==page.locator('#rounds .ce').count()==2
                        ce=page.locator('#rounds .ce').first
                        ce.locator('summary').click()
                        assert ce.locator('table tbody tr').count()>0
                        sizes=page.locator('#rounds img').evaluate_all("""async imgs=>{
                             await Promise.all(imgs.map(im=>{im.loading='eager';return im.decode()}));
                             return imgs.map(im=>im.naturalWidth)
                        }""")
                        assert sizes and all(sizes)
                        fits(page)
                    assert not errors,errors
                    layouts.append(dict(width=width,height=height,queries=2,rollouts=4,conditions=2,ce=True))
                finally:
                    page.close()
        finally:
            browser.close()
    return layouts

if __name__=='__main__':
    print(encode(run()))
