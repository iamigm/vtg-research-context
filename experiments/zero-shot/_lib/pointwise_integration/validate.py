"""Exercise the published family, including the exact grouping example and both input modes."""
import os
import sys
from urllib.request import Request, urlopen

from study import A, D, E, METHODS, VALID, read, readqueries, stamp, user_text, write
from report_downloads import check_downloads
from .guide import EXAMPLE, METHODS as PRIMARY

BASE = 'http://127.0.0.1:8780/'
VIEWER = BASE+(D.parents[1]/'viewer.html').relative_to(E).as_posix()


def check_printed_plots():
    """Catch missing or resampled plots in the PDF exported from the shared viewer."""
    from hashlib import sha256
    from PIL import Image
    sys.path.append(str(E/'_shared/timelens/python_deps'))
    from pypdf import PdfReader

    def pixels(im):
        return sha256(im.convert('RGB').tobytes()).hexdigest()

    pdf=PdfReader(str(A/'web/REPORT.pdf'))
    pages={pixels(im.image):n for n,page in enumerate(pdf.pages,1) for im in page.images}
    result={}
    for name in read(VALID/'figures.json'):
        with Image.open(A/'figures'/(name+'.png')) as im:
            result[name]=pages[pixels(im)]
    assert len(result)==6
    return result


def validate():
    shared = E/'_shared/timelens'
    sys.path.insert(0,str(shared/'browser_deps'))
    os.environ['PLAYWRIGHT_BROWSERS_PATH'] = str(shared/'browser_cache')
    from playwright.sync_api import sync_playwright
    env = dict(os.environ,LD_LIBRARY_PATH=str(shared/'browser_libs/usr/lib/x86_64-linux-gnu')+':'+os.environ.get('LD_LIBRARY_PATH',''),
               FONTCONFIG_FILE=str(shared/'browser_libs/fonts.conf'))
    rows=readqueries()
    with urlopen(BASE, timeout=10) as index:
        assert index.status == 200 and 'query/pointwise_integration/viewer.html' in index.read().decode()
    media = BASE+(D/rows[0]['media']).resolve().relative_to(E).as_posix()
    with urlopen(Request(media,headers={'Range':'bytes=0-63'}), timeout=10) as video:
        assert video.status == 206 and len(video.read()) == 64
    figures=check_printed_plots()
    results=[]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True,env=env,args=['--no-sandbox','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required'])
        for kind,w,h in [('desktop',1440,970), ('mobile',390,844)]:
            page=browser.new_page(viewport={'width':w,'height':h})
            page.set_default_timeout(12000)
            errors=[]
            page.on('pageerror',lambda exc:errors.append(str(exc)))
            page.on('response',lambda r:errors.append(f'{r.url} {r.status}') if r.status>=400 else None)
            page.goto(BASE)
            page.locator('#search').fill('pointwise integration')
            link=page.locator('h3 a[href*="pointwise_integration/viewer.html"]')
            assert link.count()==1 and link.get_attribute('target')=='_blank' and link.evaluate('a=>a.href')==VIEWER
            page.goto(VIEWER)
            frame=page.frame_locator('#detail-frame')
            loc=frame.locator
            loc('#record').wait_for(state='visible')
            assert loc('#sample option').count()==900 and loc('#scores tr').count()==19
            assert loc('#method').input_value()=='V+own-single'
            assert loc('#sample').input_value()==rows[0]['sample_key']
            assert loc('body').evaluate('el=>el.scrollWidth<=innerWidth+2')
            assert page.evaluate('document.body.scrollWidth<=innerWidth+2')
            trial=loc('#video').evaluate("""async v=>{
                await v.play();await new Promise(r=>setTimeout(r,350));v.pause();
                return {time:v.currentTime,width:v.videoWidth,ready:v.readyState}}""")
            assert trial['time']>0 and trial['width']>0
            page.evaluate('document.fonts.ready')
            page.screenshot(path=str(D/('preview_'+kind+'.png')))
            loc('.pipeline > summary').click()
            content=loc('.pipeline').inner_text()
            assert all(name in content for _,name,*_ in PRIMARY)
            assert 'temporal grouping' in content and 'decision threshold' in content
            loc('.pipeline details').last.locator('summary').click()
            assert '0.6629' in loc('.pipeline').inner_text()
            assert loc('body').evaluate('el=>el.scrollWidth<=innerWidth+2')
            loc('.pipeline > summary').click()
            for method in METHODS:
                loc('#method').select_option(method)
                loc('#selected').filter(has_text=method+' ·').wait_for()
                assert loc('#promptText').text_content()==user_text(rows[0],method),method
                if method=='V+none':
                    assert loc('#notePanel').is_hidden() and loc('#lanes .lane').count()==3
                    continue
                assert len(loc('#notes').text_content().splitlines())==65
                assert loc('#lanes .lane').count()==(7 if method.endswith('decoy') else 6)
                assert ('decision threshold' in loc('#grouping').text_content()) == method.endswith('prob')
            loc('#method').select_option('T+decoy')
            loc('#selected').filter(has_text='T+decoy').wait_for()
            loc('#sort').select_option('loss')
            loc('#filter').select_option('down')
            assert 0<loc('#sample option').count()<900
            loc('#filter').select_option('')
            loc('#search').fill(EXAMPLE)
            loc('#sample option').nth(1).wait_for(state='detached')
            loc('#identity').filter(has_text=EXAMPLE).wait_for()
            loc('#record').wait_for(state='visible')
            page.goto(loc('#permalink').evaluate('el=>el.href'))
            loc('#selected').filter(has_text='T+decoy').wait_for()
            assert loc('#sample').input_value()==EXAMPLE
            page.locator('#tab-report').click()
            page.locator('#report h1').first.wait_for()
            assert page.locator('#report img').count()==6
            for im in page.locator('#report img').all():
                im.scroll_into_view_if_needed()
                assert im.evaluate('async el=>{await el.decode();return el.naturalWidth>400 && el.width<=el.parentElement.clientWidth+2}')
            assert page.locator('#report').evaluate('el=>el.scrollWidth<=el.clientWidth+2')
            count=page.locator('#report table').count()
            assert count>=15
            check_downloads(page,D,'REPORT.md')
            example=page.locator('#report a[href*="timestamp=49"]')
            example.click()
            loc('#fs-results tbody tr').last.wait_for()
            assert loc('#sample').input_value()==EXAMPLE
            assert loc('#fs-time').input_value()=='48' and loc('#fs-time option').count()==64
            assert loc('#fs-results tbody tr').count()==4
            text=loc('#fs-results tbody tr').last.inner_text()
            assert all(x in text for x in ['133.2–149.8','0.663','49–54','합 +4']),text
            loc('#fs-inputs > summary').click()
            for field in ['a','b','single','grid']:
                loc('#fs-prompt-'+field).filter(has_text='chocolate pie').wait_for()
            assert '134.6 seconds' in loc('#fs-prompt-b').text_content()
            sources = []
            for image in ['#fs-single-image','#fs-grid-image']:
                assert loc(image).evaluate('async el=>{await el.decode();return [el.naturalWidth,el.naturalHeight]}')==[832,448]
                sources.append(loc(image).get_attribute('src'))
            assert sources[0]!=sources[1]
            loc('#fs-next').click()
            loc('#fs-prompt-b').filter(has_text='137.3 seconds').wait_for()
            for image, previous in zip(['#fs-single-image','#fs-grid-image'],sources):
                assert loc(image).evaluate('async el=>{await el.decode();return el.src}')!=previous
            assert loc('#fs-time').input_value()=='49' and 'timestamp=50' in loc('#permalink').get_attribute('href')
            page.goto(loc('#permalink').evaluate('a=>a.href'))
            loc('#fs-time').wait_for()
            assert loc('#fs-time').input_value()=='49'
            assert loc('body').evaluate('el=>el.scrollWidth<=innerWidth+2')
            for name in ['APPENDIX.md','SPEC.md','DEVIATIONS.md']:
                page.goto(VIEWER+'?view=pilot%2F900%2F'+name)
                page.locator('#report h1').first.wait_for()
                assert page.locator('#report').evaluate('el=>el.scrollWidth<=el.clientWidth+2'),name
                assert page.locator('#source-md').get_attribute('href').endswith('/'+name)
                assert page.locator('#download-pdf').count()==1
            assert not errors,errors[:5]
            results.append(dict(viewport=kind,video=trial,report_tables=count,methods=19,
                                sample_count=900,figures=6,source_images=4,checked_example=EXAMPLE,prompt_text=True,passed=True))
            print(results[-1],flush=True)
            page.close()
        browser.close()
    write(VALID/'publication.json',dict(timestamp=stamp(),final=True,catalog=BASE,index_status=200,
          global_index_listed=True,viewer=VIEWER,report=VIEWER+'?view=pilot%2F900%2FREPORT.md',
          figure_pages=figures,local_links=read(VALID/'report.json')['local_links'],browser=results))
