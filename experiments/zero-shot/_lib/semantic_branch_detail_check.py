"""Verify canonical response values, all sample links, media, and result/report tabs."""
import os,sys,json,hashlib
from pathlib import Path
from semantic_branch_core import ROOT,OUT,RESULTS,read,write,stamp,sha

def check():
 shared=ROOT.parent/'_shared/timelens';sys.path.insert(0,str(shared/'browser_deps'))
 os.environ['PLAYWRIGHT_BROWSERS_PATH']=str(shared/'browser_cache')
 os.environ['LD_LIBRARY_PATH']=str(shared/'browser_libs/usr/lib/x86_64-linux-gnu')+':'+os.environ.get('LD_LIBRARY_PATH','')
 os.environ['FONTCONFIG_FILE']=str(shared/'browser_libs/fonts.conf')
 from playwright.sync_api import sync_playwright
 samples=read(OUT/'metadata/selection.json')['samples'];metrics={x['sample_key']:x for x in read(OUT/'metrics/per_query.json')}
 original=read(OUT/'validation/report.json')['source_sha256'];assert all(sha(p)==h for p,h in original.items())
 base='http://127.0.0.1:8780/';family=base+'zero-shot/results/query/semantic_branch_consistency/viewer.html';detail=base+'zero-shot/results/query/semantic_branch_consistency/pilot/30/detail.html'
 errors=[];failed=[];media=[]
 with sync_playwright() as pw:
  browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
  page=browser.new_page(viewport={'width':1440,'height':1050});page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('response',lambda r:failed.append([r.status,r.url]) if r.status>=400 and r.url.startswith(base) else None)
  page.goto(detail,wait_until='networkidle');page.wait_for_selector('body[data-ready=true]')
  assert page.locator('.sample').count()==30
  assert page.locator('#timeline .bar.gt').evaluate('(n)=>getComputedStyle(n).backgroundColor')=='rgb(22, 163, 74)'
  for s in samples:
   key=s['sample_key'];page.evaluate('(k)=>location.hash="sample="+k',key)
   page.wait_for_selector('#detail[data-sample="'+key+'"]:visible')
   assert page.locator('#query').inner_text()==s['query']
   assert abs(float(page.locator('#baseline-iou').inner_text())-metrics[key]['baseline_iou'])<.000051
   page.wait_for_function('document.querySelector("#video").readyState>=1',timeout=30000)
   url=page.locator('#video').get_attribute('src');r=page.request.get(newurl:=__import__('urllib.parse',fromlist=['urljoin']).urljoin(detail,url),headers={'Range':'bytes=0-63'})
   assert r.status==206 and len(r.body())==64
   if s['dataset'] not in media:
    page.locator('#video').evaluate('(v)=>{v.muted=true;v.play()}');page.wait_for_function('document.querySelector("#video").currentTime>.1');page.locator('#video').evaluate('(v)=>v.pause()');media.append(s['dataset'])
   raw=read(OUT/'responses'/f'{key}.json')
   for arm,a in raw['arms'].items():
    page.locator(f'#tabs button[data-arm="{arm}"]').click();page.wait_for_selector(f'#arm[data-arm="{arm}"]')
    assert page.locator('.branchcard').count()==len(a['groundings'])
    assert page.locator('.branchcard h3').all_inner_texts()==[g['query'] for g in a['groundings']]
    assert abs(float(page.locator('#selected-iou').inner_text())-metrics[key]['arms'][arm]['iou'])<.000051
  page.locator('#search').fill('no-such-query-xyz');page.wait_for_function('document.querySelector("#count").textContent==="0 / 30 query"')
  page.locator('#search').fill('');page.locator('#dataset').select_option(samples[0]['dataset']);page.wait_for_function('document.querySelector("#count").textContent==="10 / 30 query"')
  page.goto(detail+'#sample='+samples[10]['sample_key']+'&arm=conditioned_paraphrases');page.wait_for_selector('body[data-ready=true]');assert page.locator('#detail').get_attribute('data-sample')==samples[10]['sample_key']
  page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  page.screenshot(path=str(RESULTS/'preview_mobile.png'),full_page=True)
  page.set_viewport_size({'width':1440,'height':1050});page.screenshot(path=str(RESULTS/'preview_desktop.png'),full_page=True)
  page.goto(family+'?view=pilot%2F30%2Fdetail.html#sample='+samples[10]['sample_key'],wait_until='networkidle');page.wait_for_selector('#family-app[data-ready=true]')
  frame=page.frame_locator('#detail-frame');frame.locator('body[data-ready=true]').wait_for();assert frame.locator('#detail').get_attribute('data-sample')==samples[10]['sample_key']
  tabs=page.locator('#analysis-tabs');assert tabs.locator('#tab-result').count()==1 and tabs.locator('#tab-report').count()==1
  tabs.locator('#tab-report').click();page.wait_for_selector('#report:visible');assert 'pilot30' in page.locator('#report h1').inner_text()
  tabs.locator('#tab-result').click();frame.locator('body[data-ready=true]').wait_for()
  assert not errors and not failed,(errors,failed);browser.close()
 result=dict(passed=True,timestamp=stamp(),queries=30,arm_views=90,canonical_source_hashes_unchanged=len(original),video_range_checks=30,playback_datasets=media,filters=True,url_restore=True,result_report_tabs=True,mobile=True,errors=errors,failed_requests=failed)
 write(OUT/'validation/detail_viewer.json',result);print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':check()
