"""Check the served pilot through the shared Playwright installation, without a GPU."""
import hashlib, json, os, sys, concurrent.futures
from urllib.request import urlopen, Request
from urllib.parse import urljoin
from publish import SHARED, PROJECT, ENTRY, RUN, RESULT, CATALOG, write

shared=SHARED/'_shared/timelens'
sys.path.insert(0,str(shared/'browser_deps'))
os.environ['PLAYWRIGHT_BROWSERS_PATH']=str(shared/'browser_cache')
os.environ['LD_LIBRARY_PATH']=str(shared/'browser_libs/usr/lib/x86_64-linux-gnu')+':'+os.environ.get('LD_LIBRARY_PATH','')
os.environ['FONTCONFIG_FILE']=str(shared/'browser_libs/fonts.conf')
from playwright.sync_api import sync_playwright

base='http://127.0.0.1:8780/'
entry=json.loads(ENTRY.read_text())
viewer=base+entry['href']
detail=urljoin(viewer,'pilot/96/detail.html')
errors=[]

def fetch(url):
    with urlopen(url,timeout=20) as h:
        assert h.status==200
        return h.read()

def media_check(relative):
    url=urljoin(detail,relative)
    assert url.startswith(base)
    with urlopen(Request(url,headers={'Range':'bytes=0-31'}),timeout=15) as h:
        assert h.status==206 and h.headers['Content-Range'].startswith('bytes 0-31/')
        content=h.read()
        assert len(content)==32 and b'ftyp' in content,relative

def fits(scope):
    width,client=scope.locator('html').evaluate('(e)=>[e.scrollWidth,e.clientWidth]')
    assert width<=client+2,(width,client)

def check(browser, width,height, label, samples, cases):
    page=browser.new_page(viewport={'width':width,'height':height})
    page.set_default_timeout(15000)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('response',lambda r:errors.append([r.status,r.url]) if r.status>=400 and r.url.startswith(base) and 'favicon' not in r.url else None)
    page.goto(base)
    link=page.locator('h3 a[href="'+entry['href']+'"]')
    assert link.count()==1 and link.get_attribute('target')=='_blank'
    with page.expect_popup() as event:
        link.evaluate('a=>a.click()')
    panel=event.value
    panel.on('pageerror',lambda e:errors.append(str(e)))
    panel.on('response',lambda r:errors.append([r.status,r.url]) if r.status>=400 and r.url.startswith(base) and 'favicon' not in r.url else None)
    panel.wait_for_selector('#family-app[data-ready=true]')
    assert '96' in panel.locator('#view-location').inner_text()
    frame=panel.frame_locator('#detail-frame')
    frame.locator('body[data-ready=true]').wait_for()
    assert frame.locator('.sample').count()==96
    assert frame.locator('.lane .track').count()==5
    assert frame.locator('#query').inner_text().strip()==samples[0]['query']
    fits(panel)
    fits(frame)
    v=frame.locator('#video')
    played=v.evaluate("""async v=>{
       v.muted=true;
       const wait=(name)=>new Promise((ok,fail)=>{
          const t=setTimeout(()=>fail('no video event '+name),8000);
          v.addEventListener(name,()=>{clearTimeout(t);ok()},{once:true})
       });
       if(v.readyState<1)await wait('loadedmetadata');
       let seek=wait('seeked');v.currentTime=v.duration/2;await seek;
       let t=v.currentTime;await v.play();await wait('timeupdate');v.pause();
       return [v.videoWidth,v.duration,v.currentTime-t];
    }""")
    assert min(played)>0,played
    panel.screenshot(path=str(RESULT/'pilot/96'/('preview_'+label+'.png')))
    for name,n in [('branch',91),('forced',92),('mechanism',len(cases))]:
        frame.locator('#filter').select_option(name)
        assert frame.locator('.sample').count()==n
        frame.locator('button[data-tab="'+name+'"]').click()
        assert frame.locator('#panel').inner_text().strip()
        if name=='mechanism':
            assert frame.locator('#panel .matrix').count()>=1
        fits(frame)
    frame.locator('#filter').select_option('all')
    before=int(frame.locator('#picker').input_value())
    assert frame.locator('#detail').get_attribute('data-sample')==samples[before]['sample_key']
    frame.locator('#next').click()
    assert frame.locator('#detail').get_attribute('data-sample')==samples[before+1]['sample_key']
    if label=='desktop':
        f=panel.locator('#detail-frame').element_handle().content_frame()
        for s in samples:
            key=s['sample_key']
            f.evaluate('(k)=>location.hash="sample="+k',key)
            f.locator('#detail[data-sample="'+key+'"]').wait_for()
            assert f.locator('#query').inner_text().strip()==s['query']
    panel.locator('#tab-report').click()
    panel.wait_for_selector('#report table')
    text=panel.locator('#report').inner_text()
    assert 'Branch-RFT' in text and 'mIoU' in text and '96' in text
    assert panel.locator('#source-md').get_attribute('href').endswith('REPORT.md')
    fits(panel)
    if (RESULT/'pilot/96/SPECIFICATION.md').exists():
        panel.locator('#reference-menu>summary').click()
        panel.locator('#reference-list a[data-view="pilot/96/SPECIFICATION.md"]').click()
        panel.wait_for_selector('#source-md[href$="SPECIFICATION.md"]')
        panel.locator('#report h1').filter(has_text='실험 명세서').wait_for()
        spec=panel.locator('#report').inner_text()
        assert all(k in spec for k in ('H200','0.533 epoch','Effective batch size','Elapsed time'.lower()))
        fits(panel)
        panel.locator('#tab-report').click()
        panel.wait_for_selector('#source-md[href$="REPORT.md"]')
        panel.wait_for_selector('#report table')
    panel.locator('#reference-menu>summary').click()
    panel.locator('#reference-list a[data-view="pilot/96/APPENDIX.md"]').click()
    panel.wait_for_selector('#source-md[href$="APPENDIX.md"]')
    panel.wait_for_selector('#report table')
    panel.locator('#tab-result').click()
    frame.locator('body[data-ready=true]').wait_for()
    assert panel.locator('#reference-menu').is_hidden()
    panel.close()
    page.close()
    return dict(width=width,height=height,video_width=played[0],video_duration=played[1],play_delta=played[2])

def main():
    s=json.loads((RUN/'metadata/split_manifest.json').read_bytes())['eval']
    cases=json.loads((RUN/'metadata/plan.json').read_bytes())['cases']
    catalog=json.loads(fetch(urljoin(base,'artifacts/maintenance/family_catalog.json')))
    previous=json.loads(CATALOG.read_text())
    assert [f for f in catalog['families'] if f['href']!=entry['href']]==[f for f in previous['families'] if f['href']!=entry['href']]
    assert catalog['families'].count(entry)==1
    sources=json.loads((RUN/'web/sources.json').read_text())
    assert len(sources['media'])==96
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(media_check,sources['media'].values()))
    names=['REPORT.md','APPENDIX.md','detail.html']
    if (RESULT/'pilot/96/SPECIFICATION.md').exists():
        names.append('SPECIFICATION.md')
    files={name:hashlib.sha256(fetch(urljoin(detail,name))).hexdigest() for name in names}
    for name,h in files.items():
        assert h==hashlib.sha256((RESULT/'pilot/96'/name).read_bytes()).hexdigest()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
        checks=[check(browser,w,h,label,s,cases) for w,h,label in [(1440,1050,'desktop'),(390,844,'mobile')]]
        browser.close()
    assert not errors,errors
    sources_digest={str(p.relative_to(PROJECT)):hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in (PROJECT/'run.sh', *sorted((PROJECT/'_lib').glob('*.py')))}
    verified=dict(viewer=viewer,md_and_page_sha256=files,layouts=checks,queries=len(s),media_206=len(sources['media']),
                  published_code_sha256=sources_digest,
                  old_families_preserved=len(previous['families']),errors=errors)
    write(RUN/'validation/viewer.json',(json.dumps(verified,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps(verified,ensure_ascii=False))

if __name__=='__main__':
    main()
