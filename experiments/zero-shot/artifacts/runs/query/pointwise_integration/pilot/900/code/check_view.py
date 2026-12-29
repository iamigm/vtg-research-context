"""Validate the final presentation in browser-local routes, using real smoke outputs only."""
from preflight import sample
from study import *
import tempfile,reporting,publish,plots
from urllib.parse import urlsplit

deps=E/'_shared/timelens'
sys.path.insert(0,str(deps/'browser_deps'))
os.environ['PLAYWRIGHT_BROWSERS_PATH']=str(deps/'browser_cache')
from playwright.sync_api import sync_playwright
rows,rec,s,c,vals=sample()
env=dict(os.environ,LD_LIBRARY_PATH=str(deps/'browser_libs/usr/lib/x86_64-linux-gnu')+':'+os.environ.get('LD_LIBRARY_PATH',''),FONTCONFIG_FILE=str(COST/'cache/fonts.conf'))
url=publish.address(publish.F/'viewer.html')
report=reporting.overview(rows,rec,s,c,vals)
checks=[]
with tempfile.TemporaryDirectory(dir=VALID) as folder, sync_playwright() as pw:
    folder=Path(folder)
    plots.make(rows,rec,s,folder)
    b=pw.chromium.launch(headless=True,env=env,args=['--no-sandbox','--disable-dev-shm-usage'])
    for w,h in [(1440,970),(390,844)]:
        p=b.new_page(viewport=dict(width=w,height=h))
        p.set_default_timeout(12000)
        p.route('**/pointwise_integration/pilot/900/REPORT.md*',lambda rt:rt.fulfill(status=200,content_type='text/plain; charset=utf-8',body=report))
        p.route('**/pointwise_integration/pilot/900/figures/*.png*',lambda rt:rt.fulfill(status=200,content_type='image/png',path=str(folder/Path(urlsplit(rt.request.url).path).name)))
        p.goto(url+'?view=pilot%2F900%2FREPORT.md')
        p.locator('#report h1').first.wait_for()
        n=p.locator('#report table').count();assert n>=10,n
        assert p.locator('#report img').count()==6
        for im in p.locator('#report img').all():
            im.scroll_into_view_if_needed()
            assert im.evaluate('async el=>{await el.decode();return el.naturalWidth>400 && el.width<=el.parentElement.clientWidth+2}')
        assert p.evaluate('document.body.scrollWidth<=innerWidth+2')
        checks.append(dict(width=w,height=h,report_tables=n,checked_figures=6,overflow=False))
        p.close()
    b.close()
print(checks)
write(VALID/'report_browser_test.json',dict(source='browser routes with smoke data only',queries=len(rows),checks=checks))
