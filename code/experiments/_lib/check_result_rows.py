"""Read-only browser checks for all published detail views and the embedded Pointwise viewer."""
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = 'http://127.0.0.1:8780/'
SHARED = ROOT/'_shared/timelens'
sys.path.insert(0, str(SHARED/'browser_deps'))
os.environ['PLAYWRIGHT_BROWSERS_PATH'] = str(SHARED/'browser_cache')
os.environ['LD_LIBRARY_PATH'] = str(SHARED/'browser_libs/usr/lib/x86_64-linux-gnu') + ':' + os.getenv('LD_LIBRARY_PATH','')
os.environ['FONTCONFIG_FILE'] = str(SHARED/'browser_libs/fonts.conf')
from playwright.sync_api import sync_playwright


def details():
    catalog = json.loads((ROOT/'artifacts/maintenance/family_catalog.json').read_text())
    for family in catalog['families']:
        manifest = json.loads((ROOT/family['manifest']).read_text())
        for item in manifest['entries']:
            if item['kind'] == 'html':
                yield str(Path(family['href']).parent/item['href'])


def check_inventory():
    from build_index import PROJECTS
    catalog=json.loads((ROOT/'artifacts/maintenance/family_catalog.json').read_text())
    families={f['href'] for f in catalog['families']}
    files={str(p.relative_to(ROOT)) for project in PROJECTS
           for p in (ROOT/project/'results').rglob('*.html')}
    for topic, names in {
        'rollout': ('deterministic', 'stochastic'),
        'search': ('probability_budget', 'temporal_mode_search', 'event_tree_search'),
        'attribution': ('greedy_attribution',),
        'intervention': ('oracle_switch', 'oracle_switch_controls'),
    }.items():
        for name in names:
            target = f'zero-shot/results/{topic}/{name}/viewer.html'
            assert target in families and (ROOT/target).is_file(), target
    registered=families | set(details())
    assert files==registered, ('unlisted',files-registered,'missing',registered-files)
    print('PASS inventory', len(families), 'families +',len(files-families),'details',flush=True)


def check_hierarchy(browser):
    page=browser.new_page()
    page.goto(BASE,wait_until='domcontentloaded')
    page.evaluate("""()=>{
      const root=document.createElement('section');
      root.dataset.resultOrder='test';
      for (const [id,name,group,parent] of [
        ['last','Alpha','Z'], ['z','Zulu','A'], ['10','Child 10',null,'z'],
        ['x','Grandchild',null,'2'], ['first','Beta','A'], ['2','Child 2',null,'z'],
        ['orphan','Orphan','Z','missing'], ['c1','Cycle A','Z','c2'], ['c2','Cycle B','Z','c1']
      ]) {
        const row=document.createElement('div');
        row.dataset.resultRow=id;
        row.dataset.resultName=name;
        if(group) row.dataset.resultGroup=group;
        if(parent) row.dataset.resultParent=parent;
        row.textContent=name;
        root.append(row);
      }
      document.body.replaceChildren(root);
    }""")
    page.add_script_tag(url=BASE+'_lib/result_rows.js')
    page.locator('.ro-open').wait_for()
    def ids():
        return page.locator('[data-result-row]').evaluate_all('rows=>rows.map(r=>r.dataset.resultRow)')
    expected=['first','z','2','x','10','last','orphan','c1','c2']
    assert ids()==expected,ids()
    page.locator('.ro-grip').first.press('End')
    assert ids()==expected[1:]+expected[:1]
    page.locator('.ro-reset').click()
    assert ids()==expected
    page.close()
    print('PASS nested groups, natural order, missing parent, cycles and reset',flush=True)


def check_views(browser):
    failed, counts = [], {}
    for path in sorted(set(details())):
        page = browser.new_page(viewport={'width':1366,'height':900})
        page.set_default_timeout(5000)
        errors = []
        page.on('pageerror', lambda exc: errors.append(str(exc)[:160]))
        try:
            page.goto(BASE+path, wait_until='domcontentloaded',timeout=50000)
            page.wait_for_function("!!document.querySelector('link[href*=\"result_rows.css\"]')?.sheet")
            if '/deterministic/' in path and '/reconsideration/' not in path:
                page.wait_for_selector('#timeline .timeline-row',state='attached')
            if '/deterministic/' in path:
                page.evaluate("document.querySelectorAll('#videoDetails,details:has(#candidates)').forEach(n=>n.open=true)")
            if '/method-comparison/' in path or '/entropy-rl-tiou-rl/' in path:
                page.wait_for_selector('body[data-ready=true]', state='attached', timeout=15000)
                page.evaluate("document.querySelectorAll('details:has(#methods-table, #all-scores)').forEach(n=>n.open=true)")
                page.locator('.ro-tools[data-ro-group=board]').wait_for()
                assert page.locator('#scores tbody tr').last.inner_text().startswith('Δ')
                table=page.locator('#methods-table, #all-scores')
                captions=table.locator('.group-caption').all_text_contents()
                assert 'Zero-shot' in captions[0] and 'GT-SFT' in captions[1],captions
            if '/free-single-grid/' in path:
                page.wait_for_selector('.ro-grip')
                codes=page.locator('#lanes [data-code]').evaluate_all('nodes=>nodes.map(n=>n.dataset.code)')
                assert codes==[k+str(i) for k in ['Grid','Single'] for i in range(4)], codes
                assert page.locator('#run option').evaluate_all('nodes=>nodes.map(n=>n.value)')==codes
            if '/pointwise_probe/' in path:
                page.wait_for_selector('.ro-grip')
                assert page.locator('#run option').evaluate_all('nodes=>nodes.map(n=>n.value)')==['B','C-grid','C-single']
                assert page.locator('#lanes .lane[data-code]+.strip').count()==3
            required=any(k in path for k in ['/results/query/','/input_order/overview/','/uncertainty/token_analysis/',
                   '/rollout/','/mtla/pilot/300/dynamics/']) or path.startswith((
                       'fine-tuning/', 'zero-shot/results/search/',
                       'zero-shot/results/attribution/', 'zero-shot/results/intervention/'))
            if required:
                page.wait_for_selector('.ro-tools .ro-open',state='visible',timeout=12000)
            page.wait_for_timeout(300)
            # Select an editor, move just the first row one step, check saved
            # order in the reopened dialog, and restore. Browser storage is isolated.
            groups=page.locator('.ro-tools:visible')
            n=groups.count()
            for i in range(n):
                bar=groups.nth(i)
                if not bar.is_visible():continue
                open_editor=bar.locator('.ro-open')
                open_editor.click()
                editor=page.locator('dialog.ro-editor[open]')
                names=editor.locator('.ro-name')
                before=names.all_text_contents()
                assert len(before)>=2, before
                editor.locator('.ro-item').first.locator('.ro-step').last.click()
                expected=[before[1],before[0],*before[2:]]
                assert names.all_text_contents()==expected
                editor.locator('.ro-done').click()
                open_editor.click()
                assert names.all_text_contents()==expected
                editor.locator('.ro-cancel').click()
                bar.locator('.ro-reset').click()
                open_editor.click()
                assert names.all_text_contents()==before
                editor.locator('.ro-cancel').click()
            counts[path]=n
            assert not errors,errors
            print('PASS',n,path,flush=True)
        except Exception as exc:
            failed.append(path)
            print('FAILED',path,str(exc)[:430],errors,flush=True)
        finally:
            page.close()
    print(len(counts),'documents,',sum(n>0 for n in counts.values()),'with reorderable comparisons,',
          sum(counts.values()),'visible groups',flush=True)
    assert not failed,failed


def check_embedded(browser,width):
    page=browser.new_page(viewport={'width':width,'height':860},has_touch=True)
    page.set_default_timeout(10000)
    page.goto(BASE+'zero-shot/results/query/pointwise_integration/viewer.html')
    frame=page.frame_locator('#detail-frame')
    handles=frame.locator('.ro-tools[data-ro-group="intervals"] .ro-grip')
    lanes=frame.locator('#lanes .lane')
    def labels():
        return lanes.evaluate_all("rows=>rows.map(r=>r.firstElementChild.textContent)")
    handles.first.wait_for()
    base=labels()
    assert len(base)==6 and 'GT' in base[0]
    handles.first.scroll_into_view_if_needed()
    def center(node):
        box=node.bounding_box()
        return box['x']+box['width']/2,box['y']+box['height']/2
    x,y=center(handles.first)
    tx,ty=center(handles.nth(3))
    if width<500:
        client=page.context.new_cdp_session(page)
        for event,points in [('touchStart',[dict(x=x,y=y)]),('touchMove',[dict(x=tx,y=ty)]),('touchEnd',[])]:
            client.send('Input.dispatchTouchEvent',dict(type=event,touchPoints=points))
    else:
        page.mouse.move(x,y)
        page.mouse.down()
        page.mouse.move(tx,ty,steps=9)
        page.mouse.up()
    page.wait_for_timeout(120)
    expected=[*base[1:4],base[0],*base[4:]]
    assert labels()==expected,labels()
    assert frame.locator('#video').evaluate('v=>v.paused')
    frame.locator('#next').click()
    page.wait_for_timeout(550)
    assert labels()==expected
    page.reload()
    handles.first.wait_for()
    assert labels()==expected
    handles.nth(3).press('ArrowUp')
    assert labels()[2]==base[0]
    frame.locator('.ro-tools[data-ro-group="intervals"] .ro-reset').click()
    assert labels()==base
    frame.locator('#method').select_option('T+decoy')
    frame.locator('#lanes .lane').nth(6).wait_for()
    assert '가짜' in labels()[1],labels()
    frame.locator('.ro-tools[data-ro-group="methods"] .ro-open').click()
    expected_methods = [mode+'+'+condition for mode in 'TV'
        for condition in ['decoy','none','own-B','own-single','own-single-prob','truth','flip10','flip20','flip30','flip40']
        if mode=='V' or condition!='none']
    assert frame.locator('dialog .ro-name').all_text_contents()==expected_methods
    assert frame.locator('#method option').evaluate_all('rows=>rows.map(o=>o.value)')==expected_methods
    assert frame.locator('#method').input_value()=='T+decoy'
    assert frame.locator('dialog').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
    frame.locator('.ro-cancel').click()
    if frame.locator('#first-stage').count():
        frame.locator('#first-stage > summary').click()
        bar=frame.locator('.ro-tools[data-ro-group="first-stage"]')
        bar.locator('.ro-open').click()
        assert frame.locator('dialog .ro-item').count()==4
        frame.locator('dialog .ro-handle').first.press('End')
        frame.locator('.ro-done').click()
        assert frame.locator('#fs-results tbody tr').last.locator('strong').inner_text()=='A'
        frame.locator('#fs-time').select_option('2')
        assert frame.locator('#fs-results tbody tr').last.locator('td').first.inner_text()=='해당 없음'
        bar.locator('.ro-reset').click()
        frame.locator('#first-stage > summary').click()
    assert frame.locator('body').evaluate('n=>n.scrollWidth<=innerWidth+2')
    lanes.first.click()
    page.wait_for_timeout(350)
    assert frame.locator('#video').evaluate('v=>v.currentTime>0 && !v.paused')
    page.locator('#analysis-tabs [data-view="pilot/900/REPORT.md"]').click()
    page.locator('#report h1').first.wait_for()
    page.close()
    print('PASS embedded',width,flush=True)


if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required'])
        check_inventory()
        check_hierarchy(browser)
        if '--embedded' not in sys.argv:check_views(browser)
        for w in (1440,390):check_embedded(browser,w)
        browser.close()
