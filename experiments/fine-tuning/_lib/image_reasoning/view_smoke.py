"""Exercise the standalone UI offline on two smoke videos. No publishing or shared records changed."""
from .view import HTML, ARMS, VALID, HERE, RUN, OUT, LABEL, IDS, shared, read, cohort, inspect, projection, check_detail, encode
from baseline_validate import sync_playwright
from urllib.parse import urljoin
from copy import deepcopy

def run():
    data=dict(run=shared.href(RUN,OUT),labels=LABEL,ids=IDS,best={a:1 for a in ARMS},splits={},csv=[])
    bykey={s['sample_key']:s for s in cohort.annotated(cohort.get_split(),'train')}
    groups={}
    images=set()
    for i in (0,1):
        group={}
        for a in ARMS:
            path=VALID/f'smoke_{a}_{i}.json'
            g=read(path)['group']
            s=bykey[g['sample_key']]
            inspect(g,s,cohort.load_plan(s),images)
            p=projection(g,a)
            assert all(p[k]==g['rollouts'][0]['merged_input'][k] for k in ('frame_ids','source_pts','added','time_strings','hw','centers'))
            group[a]=g
        groups[s['sample_key']]=group
    media=shared._media([bykey[k] for k in groups],OUT)
    page_url=urljoin(shared.BASE,(OUT/'detail.html').relative_to(shared.SHARED).as_posix())
    urls={}
    for split,epochs in [('test',['best']),('val',['0','3']),('train',['1','3'])]:
        data['splits'][split]={}
        for epoch in epochs:
            items=[]
            for k,arms in groups.items():
                paths={}
                for a,z in arms.items():
                    g=deepcopy(z)
                    g.update(split=split,epoch=1 if split=='test' else int(epoch))
                    if split!='train':g['rollouts']=g['rollouts'][:1]
                    if split!='test':
                        for r in g['rollouts']:r.pop('images_only',None)
                    path=f'fixture/{split}/{epoch}/{a}/{k}.json'
                    paths[a]=path
                    urls[urljoin(page_url,data['run']+'/'+path)]=('application/json',encode(g))
                n=4 if split=='train' else 1
                items.append(dict(key=k,id=g['video_id'],query=g['query'],media=media[g['video_id']],groups=paths,
                                  scores=[[arms[a]['rollouts'][i]['final']['iou'] for a in ARMS] for i in range(n)],
                                  invalid=[False]*n,base=g['initial']['iou']))
            data['splits'][split][epoch]=items
    html=HTML.replace('@style@','view.css').replace('@script@','view.js').replace('@data@','sample.json')
    urls[page_url]=('text/html',shared.build_index.add_navigation(shared.build_index.ROOT/(OUT/'detail.html').relative_to(shared.SHARED),html))
    for name,t in [('view.css','text/css'),('view.js','text/javascript')]:
        urls[urljoin(page_url,name)]=(t,(HERE/name).read_text())
    urls[urljoin(page_url,'sample.json')]=('application/json',encode(data))
    def route(r):
        if r.request.url in urls:
            t,body=urls[r.request.url];r.fulfill(status=200,content_type=t+'; charset=utf-8',body=body)
        else:r.continue_()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
        try:
            layouts=[]
            for w,h in [(1440,1050),(390,844)]:
                page=browser.new_page(viewport={'width':w,'height':h})
                page.set_default_timeout(10000)
                errors=[]
                page.on('pageerror',lambda x:errors.append(str(x)))
                page.on('response',lambda r:errors.append((r.status,r.url)) if r.status>=400 and 'favicon' not in r.url else None)
                page.route('**/*',route)
                page.goto(page_url)
                try:
                    count=check_detail(page,page,data,outer=False)
                    assert not errors,errors
                    layouts.append(dict(width=w,height=h,loaded_images=count,smoke_queries=2,train_rollouts=4))
                except BaseException:
                    print('UI checks:',errors,page.locator('#status').inner_text())
                    raise
                finally:page.close()
        finally:browser.close()
    return dict(layouts=layouts,smoke_images=len(images),source='Train smoke using in-memory split navigation fixtures')

if __name__=='__main__':
    print(encode(run()))
