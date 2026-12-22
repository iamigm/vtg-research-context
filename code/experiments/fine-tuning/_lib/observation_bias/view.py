"""Publish the separate Val diagnostic without adding it to the Test leaderboard."""
from .analysis import *
import publish as shared
from provenance import SHARED
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin
import subprocess

def render(rows,out=OUT,web=RUN/'web'):
    names={'uniform':LABEL['uniform']}
    for name in LOC:
        for j,sub in enumerate(variants(name)):
            names[sub]=LABEL[name]+(' · '+str(j+1)+'회' if len(variants(name))>1 else '')
    selected={r['sample_key'] for r in rows}
    media=shared._media([s for s in val() if s['sample_key'] in selected],out)
    data=dict(run=shared.href(RUN,out),names=names,rows=[])
    for r in rows:
        cs=r['conditions']
        sc=dict(initial=r['initial']['iou'],**{k:x['iou'] for k,x in r['finals'].items()})
        score=sc['early_K']-sc['real_K']
        def early(key):return share([x/r['D'] for x in cs[key]['mapping']['seconds']],.2)
        data['rows'].append(dict(key=r['sample_key'],id=r['video_id'],query=r['query'],video=media[r['video_id']],
            gt=r['gt'],scores=sc,changed=cs['early_K']['text']!=cs['real_K']['text'],
            invalid=bool(cs['free_K']['error'] or cs['free_1']['error']),gain=score>0,loss=score<0,
            diff=early('early_K')-early('real_K'),score=score))
    path=web/'sources.json'
    write(path,json.dumps(data,ensure_ascii=False,allow_nan=False))
    write(out/'detail.html',(HERE/'detail.html').read_text().replace('@source@',shared.href(path,out)))
    return data

def detail_check(frame,data):
    from baseline_validate import fits
    frame.locator('body[data-sample]').wait_for()
    assert frame.locator('#picker option').count()==len(data['rows'])
    assert frame.locator('#ref option').count()==21
    assert frame.locator('#left pre').first.is_visible()
    assert frame.locator('#vs').input_value()=='early_K'
    frame.locator('#video').evaluate("""async v=>{v.muted=true;await v.play(); v.pause()}""")
    for key in ('free_1','random3_1','sample_4','blank_K','early_K'):
        frame.locator('#vs').select_option(key)
        assert frame.locator('#right pre').first.is_visible()
    frame.locator('#next').click()
    frame.locator('body[data-sample="'+data['rows'][1]['key']+'"]').wait_for()
    fits(frame)

def publish(rows):
    from baseline_validate import check_media,fetch,sync_playwright,fits
    import report_downloads
    data=render(rows)
    try:assert fetch(shared.BASE)==shared.INDEX.read_bytes()
    except (OSError,AssertionError):
        subprocess.run([sys.executable,str(SHARED/'_lib/refresh_result_servers.py')],check=True)
    detail=urljoin(shared.BASE,(OUT/'detail.html').relative_to(SHARED).as_posix())
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(check_media,[urljoin(detail,x['video']) for x in data['rows']]))
    save(shared.marker(FAMILY),dict(open_in_new_tab=True,report_only_appendix=True))
    families=shared.build_index.build(project=ROOT.name)
    [entry]=[f for f in families if f['project']==ROOT.name and f['family']==FAMILY]
    report_downloads.export(entry,OUT)
    assert fetch(shared.BASE)==shared.INDEX.read_bytes()
    assert fetch(urljoin(shared.BASE,entry['href']))==(OUT.parent.parent/'viewer.html').read_bytes()
    layouts=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
        for w,h,kind in [(1440,1050,'desktop'),(390,844,'mobile')]:
            p=browser.new_page(viewport={'width':w,'height':h})
            errors=[]
            p.on('pageerror',lambda err:errors.append(str(err)))
            p.goto(shared.BASE)
            link=p.locator('a[href="'+entry['href']+'"]').first
            assert link.get_attribute('target')=='_blank'
            p.goto(urljoin(shared.BASE,entry['href']))
            frame=p.frame_locator('#detail-frame')
            frame.locator('body[data-sample]').wait_for()
            p.screenshot(path=str(OUT/('preview_'+kind+'.png')))
            detail_check(frame,data)
            fits(p)
            p.locator('#tab-report').click()
            for name,count in [('REPORT.md',3),('APPENDIX.md',2)]:
                if name=='APPENDIX.md':
                    p.locator('#reference-menu>summary').click()
                    p.locator('#reference-list a[data-view="pilot/96/APPENDIX.md"]').click()
                p.locator('#source-md[href$="'+name+'"]').wait_for()
                p.locator('#report h1').wait_for()
                p.locator('#report table').first.wait_for()
                report_downloads.check_downloads(p,OUT,name)
                sizes=p.locator('#report img').evaluate_all('''async imgs=>{
                  await Promise.all(imgs.map(i=>{i.loading='eager';return i.decode()}));return imgs.map(i=>i.naturalWidth)
                }''')
                assert len(sizes)==count and all(sizes)
                fits(p)
            assert not errors,errors
            layouts.append(dict(width=w,height=h,queries=len(rows),playback=True,downloads=True,navigation=True))
            p.close()
        browser.close()
    return dict(viewer=entry['href'],media_206=len(rows),layouts=layouts,errors=[])
