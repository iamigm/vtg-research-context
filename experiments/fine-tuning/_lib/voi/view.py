"""Expose verified test rows through the shared TimeLens sample player."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import csv
from pathlib import Path
import subprocess
import sys
from urllib.parse import urljoin
from urllib.request import urlopen

import publish as shared
from provenance import ROOT,SHARED,read,write,save,sha

HERE=Path(__file__).resolve().parent
BOARD="""<section id="board" hidden>
<div id="voi-navigation"><p id="voi-about" class="small"></p><a id="voi-compare" href="../../../method-comparison/viewer.html" target="_blank" rel="noopener">같은 샘플로 다른 방법과 비교하기 ↗</a></div>
<details id="voi-statistics"><summary>Test 전체 통계와 CSV</summary>
<nav id="csv"></nav>
<table id="all-scores" aria-label="Test 256 query 성능">
<thead><tr><th>방법</th><th>mIoU</th><th>ΔmIoU</th><th>R@0.3</th><th>R@0.5</th><th>R@0.7</th></tr></thead><tbody></tbody>
</table>
<p class="small" id="voi-legend"></p></details></section>"""


def render(d,out):
    h=shared.href
    run=d['run']
    web=run/'web'
    data=dict(queries=len(d['queries']),order=[r['sample_key'] for r in d['queries']],
              media=shared._media(d['samples'],out),csv=[dict(path=h(run/'metrics'/(k+'.csv'),out),label=t) for k,t in
              [('test','전체 지표 CSV'),('paired','방법별 차이 CSV'),('queries','query별 CSV'),('sampling_queries','영상별 프레임 통계 CSV')]])
    # The shared viewer interprets a change as candidate minus reference.
    order=tuple(d['test'])
    scores={m:d['scores'][m] for m in order}
    data['pairs']=shared._pairs({m:dict(zip(data['order'],v)) for m,v in scores.items()},data['order'])
    for row in data['pairs']:
        for field in ('left','right'):row[field]=order.index(row[field])
    data['methods']=[]
    for m in order:
        record=next(z for z in d['metrics'] if z['method']==m)
        path=d['paths'][m]
        data['methods'].append(dict(id=m,label=record['label'],group=('GT-SFT' if m.startswith('sft') else '후속 실험' if m in ('A','B') else 'Zero-shot'),file=h(path,out),sha256=sha(path),
                                    values=[f'{v:.2f}' for v in shared._measure(scores[m])]))
    write_player(out,web)
    save(web/'sources.json',data)
    return data


def write_player(out,web):
    """Build only the player assets so that UI updates leave predictions untouched."""
    h=shared.href
    html=(shared.baseline_view.HTML.replace('pilot @count@','pilot 256').replace('전체 @count@','전체 256')
          .replace('구간 비교</title>','프레임 선택 보상 비교</title>')
          .replace('<div id="layout" hidden>',BOARD+'<div id="layout" hidden>')
          .replace('<div id="answers"></div>','<div id="answers"></div><div id="observation"></div>'))
    js=(shared.SHARED_TOOLS/'baseline_view.js').read_text()
    js=js[:js.index('async function init()')]+(HERE/'view.js').read_text()+'\n'+js[js.index('function setPair('):]
    for before,after in [
        ('if(!h.has("ref")&&!h.has("vs"))setPair(0,1);','if(selectDetail(h))setPair(byId("initial"),byId(detailPolicy.id));else if(!h.has("ref")&&!h.has("vs"))setPair(byId("B"),byId("A"));'),
        ('if(pair[0]!==0||pair[1]!==1){','if(detailPolicy)h.set("method",detailPolicy.key);else {'),
        ('history.replaceState(null,"","#"+h);','updateComparisonLink();history.replaceState(null,"","#"+h);'),
        ('const label=i?methods[pair[i-1]].label:"GT",','const label=i?(detailPolicy?(i===1?"첫 예측":detailPolicy.name):methods[pair[i-1]].label):"GT",'),
        ('el("span","IoU")','el("span","tIoU")'),
        ('"ΔIoU "+sign(r.delta)','(detailPolicy?"첫 예측 대비 tIoU ":"ΔtIoU ")+sign(r.delta)'),
        ('const records=body.trim()', 'let records=body.trim()'),
        ('m.byKey=new Map(records.map', 'if(m.id.startsWith("sft"))records=records.filter(r=>r.tag==="epoch_5"&&r.condition===(m.id==="sft"?"B":"U"));m.byKey=new Map(records.map'),
        ('const table=$("scores").tBodies[0];','board();const table=$("scores").tBodies[0];'),
        ('add("Δ %p"','add("Δ 점 / %p"'),('add(m.label+" %",m.values)','add(m.label,m.values)'),
        ('+"] %p"', '+"]점"'),
        ('$("links").replaceChildren(link("영상",media),','observe(r);$("links").replaceChildren(link("영상",media),'),
        ('"ref_answer","vs_answer"', '"ref_answer","vs_answer","reference_name","candidate_name","reference_H","candidate_H","reference_times","candidate_times"'),
        ('r.delta,x.answer,y.answer','r.delta,x.answer,y.answer,a.label,b.label,x.H,y.H,(x.timestamps||[]).join(" "),(y.timestamps||[]).join(" ")')]:
        shared.require(js.count(before)==1,'unexpected upstream player '+before)
        js=js.replace(before,after)
    css=(shared.SHARED_TOOLS/'baseline_view.css').read_text()+'\n'+(HERE/'view.css').read_text()
    from presentation.player import configure
    html,js,css=configure(html,js,css)
    # The sample page already shows the first prediction above the timeline.
    js=js.replace('target.append(frameTimeline(m,methods[pair[i]],o,r,base,i));',
                  'if(!detailPolicy||i===1)target.append(frameTimeline(m,methods[pair[i]],o,r,base,i));')
    js=js.replace('target.dataset.ready=r.sample_key;', 'if(detailPolicy)showRequestedTimes(target,r.outputs[1]);target.dataset.ready=r.sample_key;')
    write(web/'compare.js',js)
    write(web/'compare.css',css)
    for original,file in [('baseline.css','compare.css'),('baseline.js','compare.js'),('sources.json','sources.json')]:
        html=html.replace('@'+original+'@',h(web/file,out))
    write(out/'detail.html',html)


def check_ui(browser,entry,out,data,small=False):
    from baseline_validate import fits
    from report_downloads import check_downloads
    w,h=(390,844) if small else (1440,1050)
    context=browser.new_context(viewport={'width':w,'height':h})
    errors=[]
    context.on('page',lambda p:p.on('pageerror',lambda err:errors.append(str(err))))
    context.on('response',lambda r:errors.append([r.status,r.url]) if r.status>=400 and 'favicon' not in r.url else None)
    p=context.new_page()
    p.goto(shared.BASE)
    routes={'entropy-rl':'A','tiou-rl':'B','untrained':'untrained'}
    for method in routes:
        link=p.locator('details[data-project="fine-tuning"] a[href="'+entry['href']+'#method='+method+'"]')
        assert link.count()==1 and link.get_attribute('target')=='_blank'
    frame=p.frame_locator('#detail-frame')
    for method,code in routes.items():
        p.goto(urljoin(shared.BASE,entry['href']+'#method='+method))
        frame.locator('#comparison[data-method="'+method+'"] #observation[data-ready]').wait_for()
        assert frame.locator('#reference').input_value()=='initial' and frame.locator('#candidate').input_value()==code
        assert not frame.locator('.overview').is_visible() and not frame.locator('#voi-statistics[open]').count()
        assert frame.locator('.observation-line').count()==1
        assert 'vs='+method in frame.locator('#voi-compare').get_attribute('href')
        fits(frame)
    p.goto(urljoin(shared.BASE,entry['href']+'#ref=B&vs=A'))
    frame.locator('#comparison[data-method=""] #observation[data-ready]').wait_for()
    frame.locator('body[data-ready=true]').wait_for()
    assert frame.locator('#candidate').input_value()=='A' and frame.locator('#reference').input_value()=='B'
    order_ids=[m['id'] for m in data['methods']]
    assert order_ids[:5]==['initial','uniform','untrained','sft','sft_uniform']
    assert frame.locator('#all-scores tbody tr').count()==len(data['methods'])
    assert frame.locator('#scores tbody tr:last-child td').all_inner_texts()==next(
        t['delta'] for t in data['pairs'] if t['left']==order_ids.index('B') and t['right']==order_ids.index('A'))
    assert frame.locator('#picker option').count()==data['queries']
    fits(frame)
    fits(p)
    p.screenshot(path=str(out/('preview_mobile.png' if small else 'preview_desktop.png')))
    video=frame.locator('#video')
    assert video.evaluate("""async v=>{
     if(v.readyState<1)await new Promise((ok,fail)=>{v.onloadedmetadata=ok;setTimeout(()=>fail('metadata'),15000)});
     v.muted=true;await v.play();await new Promise((ok,fail)=>{v.ontimeupdate=ok;setTimeout(()=>fail('play'),10000)});
     v.pause();return v.videoWidth>0&&v.currentTime>0;
    }""")
    frame.locator('.samples-track button.add').first.evaluate('e=>e.click()')
    frame.locator('.rgb-grid canvas').nth(3).wait_for(timeout=15000)
    for m in data['methods']:
        if m['id']=='B':continue
        frame.locator('#candidate').select_option(m['id'])
        assert frame.locator('#scores tbody tr').nth(1).locator('td').all_inner_texts()==m['values']
        fits(frame)
    frame.locator('#candidate').select_option('A')
    frame.locator('#next').click()
    key=data['order'][1]
    assert frame.locator('#detail').get_attribute('data-sample')==key
    frame.locator('#swap').click()
    p.wait_for_function("()=>location.hash.includes('ref=A')&&location.hash.includes('vs=B')")
    p.reload()
    frame.locator('body[data-ready=true]').wait_for()
    assert frame.locator('#detail').get_attribute('data-sample')==key
    with p.expect_download() as event:frame.locator('#export').click()
    with event.value.path().open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    assert [r['sample_key'] for r in rows]==data['order']
    assert {r['candidate_name'] for r in rows}=={next(m['label'] for m in data['methods'] if m['id']=='B')}
    p.locator('#tab-report').click()
    for name in ('REPORT.md','APPENDIX.md'):
        if name=='APPENDIX.md':
            p.locator('#reference-menu>summary').click()
            p.locator('#reference-list a[data-view="pilot/256/APPENDIX.md"]').click()
        p.locator('#source-md[href$="'+name+'"]').wait_for()
        p.locator('#report h1').wait_for()
        p.locator('#report table').first.wait_for()
        check_downloads(p,out,name)
        sizes=p.locator('#report img').evaluate_all("""async imgs=>{
          await Promise.all(imgs.map(i=>{i.loading='eager';return i.decode()}));return imgs.map(i=>i.naturalWidth)
        }""")
        expected=(out/name).read_text().count('![')
        assert len(sizes)==expected and all(sizes) and (name!='REPORT.md' or expected>=6)
        fits(p)
    p.locator('#tab-result').click()
    frame.locator('body[data-ready=true]').wait_for()
    assert not errors,errors
    context.close()
    return dict(width=w,height=h,queries=len(rows),playback=True,downloads=True,navigation=True)


def publish(d,out):
    from baseline_validate import check_media,fetch,sync_playwright
    import report_downloads
    run=d['run']
    data=render(d,out)
    try:
        assert fetch(shared.BASE)==shared.INDEX.read_bytes()
    except (OSError,AssertionError):
        subprocess.run([sys.executable,str(SHARED/'_lib/refresh_result_servers.py')],check=True)
    detail=urljoin(shared.BASE,(out/'detail.html').relative_to(SHARED).as_posix())
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(check_media,[urljoin(detail,x) for x in data['media'].values()]))
    old=read(shared.CATALOG)
    save(shared.marker('entropy-rl-tiou-rl'),dict(open_in_new_tab=True,report_only_appendix=True))
    families=shared.build_index.build(project=ROOT.name)
    [entry]=[f for f in families if f['project']==ROOT.name and f['family']=='entropy-rl-tiou-rl']
    assert all(r['href']==entry['href'] or r in families for r in old['families'])
    report_downloads.export(entry,out)
    assert fetch(shared.BASE)==shared.INDEX.read_bytes()
    assert fetch(urljoin(shared.BASE,entry['href']))==(out.parent.parent/'viewer.html').read_bytes()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
        try:
            layouts=[check_ui(browser,entry,out,data,small) for small in (False,True)]
        finally:browser.close()
    return dict(viewer=entry['href'],media_206=len(data['media']),layouts=layouts,errors=[])
