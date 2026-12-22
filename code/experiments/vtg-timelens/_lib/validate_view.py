"""CPU-only checks for the shared 8780 server and the published TimeLens comparison."""
from __future__ import annotations

import concurrent.futures
import csv
import hashlib
import json
from urllib.parse import unquote, urljoin, urlsplit

import publish as pub
# Reuse the installed local Chromium, fonts, media range test and UTF-8 checks.
from baseline_validate import fetch, check_media, fits, sync_playwright


def comparison(registry,left,right):
    return next(x for x in registry["pairs"] if x["left"]==left and x["right"]==right)


def check(browser,entry,registry,assets,label,directory,route=None):
    width,height = (1440,1050) if label=="desktop" else (390,844)
    context = browser.new_context(viewport={"width":width,"height":height})
    if route:
        context.route("**/*",route)
    context.set_default_timeout(30000)
    errors = []
    context.on("page",lambda p:p.on("pageerror",lambda e:errors.append(str(e))))
    context.on("response",lambda r:errors.append((r.status,r.url))
               if r.status>=400 and r.url.startswith(pub.BASE) and "favicon" not in r.url else None)
    page = context.new_page()
    page.goto(pub.BASE)
    href = entry["href"]
    link = page.locator('h3 a[href="'+href+'"]')
    assert link.count()==1 and link.get_attribute("target")=="_blank"
    page.locator("#search").fill(entry["title"])
    assert link.locator("xpath=ancestor::article").evaluate("e=>!e.hidden")
    page.locator("#search").fill("")
    if label=="desktop":
        for sel in ('[value="'+href+'"]',':not([value="'+href+'"])'):
            page.locator('input[name="compare"]'+sel).first.evaluate("e=>e.click()")
        tray = page.locator("#open-comparison")
        assert tray.get_attribute("target")=="_blank" and pub.ROOT.name in tray.get_attribute("href")
        page.locator("#clear-selection").evaluate("e=>e.click()")
    with page.expect_popup() as popup:
        link.evaluate("e=>e.click()")
    panel = popup.value
    panel.wait_for_selector("#family-app[data-ready=true]")
    n = registry["queries"]
    assert str(n) in panel.locator("#view-location").inner_text()
    frame = panel.frame_locator("#detail-frame")
    ready = frame.locator("body[data-ready=true]")
    ready.wait_for()
    left,right = assets["default"]
    methods = [m["id"] for m in registry["methods"]]
    samples = {s["sample_key"]:s for s in pub.read(pub.PILOT)["test"][:n]}
    def selected(expected=None):
        frame.locator("#observation[data-ready]").wait_for()
        key = frame.locator("#detail").get_attribute("data-sample")
        frame.locator('#observation[data-ready="'+key+'"]').wait_for()
        if expected:
            assert key==expected
        assert frame.locator("#query").inner_text().strip()==samples[key]["query"].strip()
        assert frame.locator("#lanes .track").count()==3
        assert frame.locator(".sampling").count()==2
        assert frame.locator(".sampling button").count()>=2
        assert all("seconds>" in line and "PTS" in line
                   for line in frame.locator(".pair-detail").all_inner_texts())
        return key
    def verify_table(a,b):
        stats = comparison(registry,a,b)
        assert frame.locator("#reference").input_value()==a and frame.locator("#candidate").input_value()==b
        assert frame.locator(".sample").count()==stats["n"]
        for i,numbers in enumerate([*stats["values"],stats["delta"]]):
            assert frame.locator("#scores tbody tr").nth(i).locator("td").all_inner_texts()==numbers
        return stats["n"]
    total = verify_table(left,right)
    assert frame.locator("#candidate option").count()==len(methods)
    assert frame.locator("#asset-list a").count()==len(assets["figures"])+len(assets["tables"])
    assert frame.locator("#asset-list a:not([target='_blank'])").count()==0
    keys = frame.locator("#picker option").all_text_contents()
    assert len(keys)==total
    first=selected()
    fits(panel)
    fits(frame)
    video = frame.locator("#video")
    played = video.evaluate("""async v=>{
      v.muted=true;
      const wait=name=>new Promise((ok,fail)=>{
        const timer=setTimeout(()=>fail("No video event: "+name),14000);
        v.addEventListener(name,()=>{clearTimeout(timer);ok()},{once:true});
      });
      if(v.readyState<1)await wait("loadedmetadata");
      const seek=wait("seeked");v.currentTime=v.duration/2;await seek;
      const t=v.currentTime;await v.play();await wait("timeupdate");v.pause();
      return [v.videoWidth,v.duration,v.currentTime-t];
    }""")
    assert min(played)>0,played
    panel.screenshot(path=str(directory/("preview_"+label+".png")))
    nframes = frame.locator(".sampling").first.locator("button").count()
    frame.locator(".times summary").first.click()
    frame.locator(".times tbody tr").first.wait_for()
    assert frame.locator(".times tbody tr").count()==nframes
    fits(frame)
    frame.locator(".times summary").first.click()
    frame.locator(".sampling button").first.evaluate("e=>e.click()")
    assert video.evaluate("v=>v.paused")
    with panel.expect_download() as download:
        frame.locator("#export").click()
    with download.value.path().open(encoding="utf-8-sig",newline="") as stream:
        exported=list(csv.DictReader(stream))
    order = [r["sample_key"] for r in exported]
    assert len(order)==len(set(order))==total and order[0]==first
    chosen = set(order)
    assert order==[k for k in registry["order"] if k in chosen]
    for row in exported:
        s=samples[row["sample_key"]]
        assert (row["reference"],row["candidate"],row["video_id"])==(left,right,s["video_id"])
        assert row["ref_observation"] and row["vs_observation"] and row["ref_output"] and row["vs_output"]
        assert abs(float(row["delta_IoU"])-float(row["vs_IoU"])+float(row["ref_IoU"]))<1e-8
    assert len(order)>=3
    frame.locator("#next").click()
    selected(order[1])
    frame.locator("#swap").click()
    verify_table(right,left)
    selected(order[1])
    panel.wait_for_function("([l,r])=>location.hash.includes('ref='+l)&&location.hash.includes('vs='+r)",arg=[right,left])
    panel.reload()
    ready.wait_for()
    verify_table(right,left)
    selected(order[1])
    frame.locator("#swap").click()
    frame.locator("#search").fill(samples[order[2]]["video_id"])
    selected(order[2])
    frame.locator("#search").fill(order[2])
    assert frame.locator(".sample").count()==1
    frame.locator("#reset").click()
    counts={}
    for key in ("gain","loss","tie","correct","damage","invalid","over"):
        frame.locator("#filter").select_option(key)
        counts[key]=frame.locator(".sample").count()
    assert sum(counts[k] for k in ("gain","loss","tie"))==total
    frame.locator("#reset").click()
    if label=="desktop":
        # The earliest family must be able to display every newly published method.
        for method in methods:
            if method==left:
                continue
            frame.locator("#candidate").select_option(method)
            verify_table(left,method)
            selected()
            if method in ("Pa","P"):
                assert frame.locator(".sampling").last.locator(".repeat").count()>0
            if method in ("U","L1","L2","L3","L4","S","E","V"):
                assert frame.locator(".sampling").last.locator(".add").count()>0
            fits(frame)
        frame.locator("#candidate").select_option(right)
        selected()
    docs = ["REPORT.md","SPECIFICATION.md"]
    if (directory/"APPENDIX.md").is_file():
        docs.append("APPENDIX.md")
    panel.locator("#tab-report").click()
    figures = 0
    for name in docs:
        if name!="REPORT.md":
            panel.locator("#reference-menu>summary").click()
            panel.locator(f'#reference-list a[data-view="pilot/{n}/{name}"]').click()
        panel.wait_for_selector('#source-md[href$="'+name+'"]')
        panel.wait_for_selector("#report h1")
        assert len(panel.locator("#report").inner_text())>15
        if name=="REPORT.md":
            panel.wait_for_selector("#report table")
        # Trigger lazy graphs below the fold and reject broken links or corrupt images.
        visits = panel.locator("#report img").evaluate_all("""async images=>{
            await Promise.all(images.map(async img=>{img.loading='eager';await img.decode();}));
            return images.map(img=>img.naturalWidth);
        }""")
        assert all(visits)
        figures+=len(visits)
        fits(panel)
        if name!="REPORT.md":
            panel.locator("#tab-report").click()
            panel.wait_for_selector('#source-md[href$="REPORT.md"]')
            panel.wait_for_selector("#report table")
    panel.locator("#tab-result").click()
    ready.wait_for()
    assert panel.locator("#reference-menu").is_hidden()
    context.close()
    assert not errors,errors
    return dict(width=width,height=height,video_width=played[0],video_duration=played[1],
                play_delta=played[2],filter_counts=counts,restored=order[1],csv_queries=len(order),
                checked_figures=figures,documents=docs,default=[left,right],new_tab=True)


def verify(family,n,entry,registry,assets,unrelated):
    assert fetch(pub.BASE)==pub.INDEX.read_bytes()==fetch(pub.BASE+"index.html")
    catalog = fetch(pub.BASE+"artifacts/maintenance/family_catalog.json")
    assert catalog==pub.CATALOG.read_bytes()
    families=json.loads(catalog)["families"]
    assert families.count(entry)==1
    assert unrelated==[f for f in families if f["project"]!=pub.ROOT.name]
    assert all((pub.SHARED/f["href"]).is_file() for f in families)
    viewer=pub.BASE+entry["href"]
    directory=pub.out(family,n)
    assert fetch(viewer)==(directory.parent.parent/"viewer.html").read_bytes()
    manifest=json.loads(fetch(pub.BASE+entry["manifest"]))
    assert manifest==pub.read(pub.SHARED/entry["manifest"])
    detail=urljoin(viewer,f"pilot/{n}/detail.html")
    files={}
    for item in manifest["entries"]:
        url=urljoin(viewer,item["href"])
        body=fetch(url)
        assert body==(directory.parent.parent/item["href"]).read_bytes()
        files[item["id"]]=hashlib.sha256(body).hexdigest()
    assert json.loads(fetch(urljoin(detail,assets["registry"])))==registry
    def asset_check(asset):
        url=urljoin(detail,asset["path"])
        body=fetch(url)
        path=pub.SHARED/unquote(urlsplit(url).path).lstrip("/")
        assert body and hashlib.sha256(body).hexdigest()==asset.get("sha256",pub.sha(path))
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(check_media,[urljoin(detail,x) for x in registry["media"].values()]))
        list(pool.map(asset_check,[*assets["figures"],*assets["tables"],*registry["files"].values()]))
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=["--no-sandbox","--disable-gpu","--disable-dev-shm-usage"])
        try:
            layouts=[check(browser,entry,registry,assets,label,directory) for label in ("desktop","mobile")]
        finally:
            browser.close()
    return dict(complete=True,viewer=viewer,queries=n,media_206=len(registry["media"]),
                layouts=layouts,md_and_page_sha256=files,previous_families=len(unrelated),
                catalog_mode="persistent shared index",methods=[m["id"] for m in registry["methods"]],
                compared_pairs=len(registry["pairs"]),checked_inputs=registry["checked_inputs"],
                csv_files=len(assets["tables"]),figures=len(assets["figures"]),errors=[])
