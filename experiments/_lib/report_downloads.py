"""Print the shared viewer's rendered Markdown, including lazy figures, to PDF."""
import hashlib
import json
import os
from pathlib import Path
import sys
from urllib.parse import quote, urlencode

ROOT = Path(__file__).resolve().parents[1]
BASE = 'http://127.0.0.1:8780/'
PRINT = """
@page { size:A4; margin:16mm 14mm 18mm }
html, body, #family-app, #view-panel, #report {
 display:block!important; width:auto!important; height:auto!important; min-height:0!important;
 max-height:none!important; overflow:visible!important; margin:0!important; padding:0!important;
 scrollbar-gutter:auto!important; background:white!important
}
.family-header, #family-sidebar, #view-panel>:not(#report), .report-downloads {display:none!important}
#report {font-size:10pt;line-height:1.63;overflow-wrap:anywhere;color:#203046}
#report h1 {font-size:19pt; margin-bottom:14pt}
#report h2 {font-size:14pt; margin:14pt 0 7pt}
#report h3 {font-size:12pt}
#report :is(h1,h2,h3,summary) {break-after:avoid}
#report :is(p,li) {orphans:3;widows:3}
#report img {display:block;max-width:100%;max-height:156mm;object-fit:contain;margin:8pt auto;break-inside:avoid}
#report table {display:table;width:100%;max-width:100%;overflow:visible;font-size:8.2pt;line-height:1.38;margin:9pt 0}
#report :is(td,th) {padding:4pt;white-space:normal;overflow-wrap:anywhere;word-break:normal}
#report table.wide {font-size:7.6pt}
#report table.wide :is(td,th) {padding:3pt}
#report thead {display:table-header-group}
#report tr {break-inside:avoid}
#report pre, #report code {white-space:pre-wrap;overflow-wrap:anywhere;overflow:visible}
#report pre {padding:8pt;font-size:8pt}
"""

def export(entry, directory):
    import build_index
    from family_catalog import write
    tools = ROOT/'_shared/timelens'
    sys.path.insert(0,str(tools/'browser_deps'))
    from playwright.sync_api import sync_playwright
    env = dict(os.environ,PLAYWRIGHT_BROWSERS_PATH=str(tools/'browser_cache'),
               FONTCONFIG_FILE=str(tools/'browser_libs/fonts.conf'))
    env['LD_LIBRARY_PATH'] = str(tools/'browser_libs/usr/lib/x86_64-linux-gnu')+':'+env.get('LD_LIBRARY_PATH','')
    family = (ROOT/entry['href']).parent
    directory = Path(directory).resolve()
    project = ROOT/entry['project']
    web = project/'artifacts/runs'/directory.relative_to(project/'results')/'web'
    web.mkdir(parents=True,exist_ok=True)
    public = os.environ.get('VSCODE_PROXY_URI','').replace('{{port}}','8780').rstrip('/')
    docs = sorted(directory.glob('*.md'))
    records = {}
    os.environ['PLAYWRIGHT_BROWSERS_PATH'] = env['PLAYWRIGHT_BROWSERS_PATH']
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True,env=env,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
        page = browser.new_page()
        page.route('**/*',lambda route: route.continue_() if route.request.url.startswith(BASE) else route.abort())
        for src in docs:
            key = src.relative_to(family).as_posix()
            url = BASE+quote(entry['href'])+'?'+urlencode({'view':key})
            page.goto(url)
            page.wait_for_selector('#family-app[data-ready=true] #report h1')
            assert page.locator('#source-md').get_attribute('href') == BASE+quote(src.relative_to(ROOT).as_posix())
            page.add_style_tag(content=PRINT)
            page.evaluate("""async ([base,publicUrl])=>{
                const report=document.getElementById('report');
                report.querySelectorAll('details').forEach(d=>d.open=true);
                report.querySelectorAll('table').forEach(t=>t.classList.toggle('wide',t.rows[0]?.cells.length>=7));
                report.querySelectorAll('a').forEach(a=>{
                  if(a.href.startsWith(base)){
                    if(publicUrl)a.href=publicUrl+'/'+a.href.slice(base.length);
                    else a.removeAttribute('href');
                  }
                });
                document.title=report.querySelector('h1').textContent;
                await Promise.all([...report.querySelectorAll('img')].map(img=>{img.loading='eager';return img.decode()}));
                await document.fonts.ready;
            }""",[BASE,public])
            if page.evaluate("Array.from(document.querySelectorAll('#report table')).some(t=>t.scrollWidth>t.parentElement.clientWidth+1)"):
                raise ValueError('Report table overflow: '+key)
            pdf=page.pdf(print_background=True,prefer_css_page_size=True,display_header_footer=True,
                         header_template='<div></div>',footer_template='<div style="width:100%;text-align:center;color:#60758c;font-size:9px"><span class="pageNumber"></span> / <span class="totalPages"></span></div>')
            assert pdf.startswith(b'%PDF-') and pdf.rstrip().endswith(b'%%EOF')
            path=web/src.with_suffix('.pdf').name
            tmp=path.with_suffix('.pdf.tmp')
            tmp.write_bytes(pdf)
            tmp.replace(path)
            records[src.name]={'md':hashlib.sha256(src.read_bytes()).hexdigest(),'pdf':hashlib.sha256(pdf).hexdigest()}
        browser.close()
    write(web/'downloads.json',json.dumps(records,sort_keys=True,indent=2)+'\n')
    build_index.build(project=entry['project'])


def check_downloads(page, directory, name):
    """Verify browser downloads for the currently displayed report or appendix."""
    src = Path(directory).resolve()/name
    project = ROOT/src.relative_to(ROOT).parts[0]
    web = project/'artifacts/runs'/src.parent.relative_to(project/'results')/'web'
    report = page.locator('#report')
    actions = page.locator('.viewer-controls .report-downloads')
    actions.wait_for(state='visible')
    assert report.locator('.report-downloads').count() == 0
    original_top = report.evaluate('r=>r.scrollTop')
    before = actions.bounding_box()
    report.evaluate('r=>r.scrollTop=r.scrollHeight')
    try:
        assert abs(actions.bounding_box()['y']-before['y']) < 1
        for fmt, path in [('pdf',web/src.with_suffix('.pdf').name),('md',src)]:
            control = page.locator('#download-'+fmt)
            assert control.evaluate("a=>{const r=a.getBoundingClientRect();return r.top>=0 && r.bottom<=innerHeight && r.left>=0 && r.right<=innerWidth}")
            with page.expect_download() as event:
                control.click()
            item = event.value
            assert item.suggested_filename.endswith('-'+path.name)
            assert item.path().read_bytes()==path.read_bytes(), path
            item.delete()
    finally:
        report.evaluate('(r, top)=>r.scrollTop=top', original_top)
