"""CPU-only checks for the shared 8780 server and the published TimeLens comparison."""
from __future__ import annotations

import concurrent.futures
from itertools import permutations
import csv
import hashlib
import json
from urllib.parse import unquote, urljoin, urlsplit, parse_qs, urlencode

import publish as pub
# Reuse the installed local Chromium, fonts, media range test and UTF-8 checks.
from baseline_validate import fetch, check_media, fits, sync_playwright


def comparison(registry,left,right):
    return next(x for x in registry["pairs"] if x["left"]==left and x["right"]==right)


def check(browser,entry,bundle,assets,label,directory,split,route=None):
    registry=bundle["test"]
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
    link = page.locator('.family-name a[href="'+href+'"]')
    assert link.count()==1 and link.get_attribute("target")=="_blank"
    assert page.locator('details[data-project="fine-tuning"]').count()==1
    assert page.locator('details[data-project="fine-tuning"] .family-name a[href="'+href+'"]').count()==1
    assert entry["family"]==pub.COMPARISON
    names=page.locator('[data-tuning] article[data-method] .family-name a')
    assert all('/method-comparison/' not in url for url in names.evaluate_all("links=>links.map(a=>a.href)"))
    assert page.locator('article .family-name a:not([target="_blank"][rel~="noopener"])').count()==0
    page.locator("#project").select_option("fine-tuning")
    assert link.is_visible()
    page.locator("#project").select_option("")
    page.locator("#search").fill(entry["title"])
    assert link.locator("xpath=ancestor::article").evaluate("e=>!e.hidden")
    page.locator("#search").fill("")
    if label=="desktop":
        for key in ("B","GT-SFT-B"):
            page.locator('input[data-method="'+key+'"]').evaluate("e=>e.click()")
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
    left,right = registry["default"]
    methods = [m["id"] for m in registry["methods"]]
    samples = {s["sample_key"]:s for s in split["test"]}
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
    frame.locator(".rgb-grid canvas").nth(3).wait_for(timeout=15000)
    assert [left,right]==["B","GT-SFT-B"]
    expected_methods=[m for m in registry["methods"] if m["primary"]]
    assert frame.locator("#methods-table tbody tr").count()==len(expected_methods)
    assert frame.locator("#aggregate").evaluate("b=>!b.open&&b.nextElementSibling.id==='layout'")
    frame.locator("#aggregate>summary").click()
    assert frame.locator("#board-ref option").evaluate_all("o=>o.map(x=>x.value)")==methods
    assert frame.locator("#methods-table tbody tr").evaluate_all("o=>o.map(x=>x.dataset.method)")==[m["id"] for m in expected_methods]
    frame.locator("#show-controls").check()
    assert frame.locator("#methods-table tbody tr").evaluate_all("o=>o.map(x=>x.dataset.method)")==methods
    frame.locator("#show-controls").uncheck()
    for method in expected_methods:
        ident=method["id"]
        tr=frame.locator('#methods-table tr[data-method="'+ident+'"]')
        assert tr.locator("button").inner_text()==method["label"]
        if ident!=left:
            item=comparison(registry,left,ident)
            assert tr.locator("td").nth(1).inner_text()==item["values"][1][0]
            assert tr.locator("td").nth(2).inner_text()==item["delta"][0]
    with panel.expect_download() as download_board:
        frame.locator("#board-export").click()
    with download_board.value.path().open(encoding="utf-8-sig",newline="") as stream:
        board_rows=list(csv.DictReader(stream))
    assert [z["방법"] for z in board_rows]==[m["label"] for m in expected_methods]
    assert all(z["split"]=="test" and z["기준"]==pub.LABELS[left] for z in board_rows)
    for scope in bundle.values():
        assert not {"S","V","E","Pa","E_shuffle"}.intersection(m["id"] for m in scope["methods"])
        assert "decisions" not in scope["files"]
    for mid in ("U","untrained","GT-SFT-U"):
        frame.locator('#methods-table tr[data-method="'+mid+'"] button').click()
        selected(first)
        verify_table(left,mid)
    frame.locator("#board-ref").select_option("GT-SFT-B")
    verify_table("GT-SFT-B",mid)
    selected(first)
    frame.locator("#board-ref").select_option("B")
    frame.locator('#methods-table tr[data-method="GT-SFT-B"] button').click()
    verify_table(left,right)
    selected(first)
    frame.locator("#aggregate>summary").click()
    panel.evaluate('document.querySelector("#detail-frame").contentWindow.scrollTo(0,0)')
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
        assert (row["split"],row["reference"],row["candidate"],row["video_id"])==("test",left,right,s["video_id"])
        assert row["reference_name"]==pub.LABELS[left] and row["candidate_name"]==pub.LABELS[right]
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
            if method=="P":
                assert frame.locator(".sampling").last.locator(".repeat").count()>0
            if method in ("U","L1","L2","L3","L4"):
                assert frame.locator(".sampling").last.locator(".add").count()>0
            fits(frame)
        frame.locator("#candidate").select_option(right)
        selected()
    # Val and Test use disjoint raw files, controls, and URLs. Neither is pooled.
    val=bundle["val"]
    frame.locator("#split").select_option("val")
    frame.locator('body[data-ready=true][data-split="val"]').wait_for()
    panel.wait_for_function("()=>location.hash.includes('split=val')")
    assert frame.locator("#candidate option").count()==len(val["methods"])
    assert frame.locator("#scope-count").inner_text()=="pilot 96 query"
    val_count=comparison(val,*val["default"])["n"]
    assert frame.locator(".sample").count()==val_count
    frame.locator("#observation[data-ready]").wait_for()
    val_key=frame.locator("#observation").get_attribute("data-ready")
    assert val_key in set(val["order"]) and val_key not in samples
    if label=="desktop":
        for method in val["methods"]:
            if method["id"]==val["default"][0]:
                continue
            frame.locator("#candidate").select_option(method["id"])
            frame.locator("#observation[data-ready]").wait_for()
            assert frame.locator(".sample").count()==comparison(val,val["default"][0],method["id"])["n"]
        frame.locator("#candidate").select_option(right)
        fits(frame)
    frame.locator("#split").select_option("test")
    frame.locator('body[data-ready=true][data-split="test"]').wait_for()
    selected(first)
    verify_table(left,right)
    docs = [name for name in ("REPORT.md","SPECIFICATION.md","APPENDIX.md") if (directory/name).is_file()]
    panel.locator("#tab-report").click()
    figures = 0
    for name in docs:
        if name!="REPORT.md":
            panel.locator("#reference-menu>summary").click()
            panel.locator(f'#reference-list a[data-view="pilot/{n}/{name}"]').click()
        panel.wait_for_selector('#source-md[href$="'+name+'"]')
        panel.wait_for_selector("#report h1")
        from report_downloads import check_downloads
        check_downloads(panel,directory,name)
        body=panel.locator("#report").inner_text()
        assert not any(x in body for x in ("관찰 위치 선택","S+V","S+E","선택기","검증기","영상 근거 검증","두 예측 비교"))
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
    return dict(board_export=len(board_rows),named_methods=True,baseline_switch=True,width=width,height=height,video_width=played[0],video_duration=played[1],
                play_delta=played[2],filter_counts=counts,restored=order[1],csv_queries=len(order),
                checked_figures=figures,documents=docs,default=[left,right],new_tab=True,
                val_selected=val_key,val_common=val_count)


def verify_method_pairs(browser,bundle):
    """Exercise every registered method in both directions, including the index deep links."""
    context=browser.new_context(viewport={"width":1280,"height":920})
    page=context.new_page()
    page.goto(pub.BASE)
    page.locator("#project").select_option("fine-tuning")
    links=page.locator("[data-tuning] article[data-method]")
    ids=links.evaluate_all("rows=>rows.map(r=>r.dataset.method)")
    methods=[m for m in bundle["test"]["methods"] if m["primary"]]
    selected=[m["id"] for m in methods]
    interim=[m["id"] for m in bundle["val"]["methods"] if m["primary"] and m["id"] not in selected and not m["baseline"]]
    assert ids==selected+interim
    assert [i for i in ids if i in pub.BASELINES][:5]==["B","U","untrained","GT-SFT-B","GT-SFT-U"]
    target=context.new_page()
    checks={}
    for scope,registry in bundle.items():
        valid=[k for k in ids if any(m["id"]==k for m in registry["methods"])]
        checks[scope]=0
        for a,b in permutations(valid,2):
            for key in (a,b):
                page.locator(f'[data-tuning] input[data-method="{key}"]').check()
            tray=page.locator("#open-comparison")
            url=tray.get_attribute("href")
            parts=urlsplit(url)
            h=parse_qs(parts.fragment)
            assert tray.get_attribute("target")=="_blank" and "/method-comparison/" in parts.path
            assert h.get("ref")==[a] and h.get("vs")==[b]
            if a in interim or b in interim:
                assert h.get("split")==["val"]
            page.locator("#clear-selection").click()
            target.goto(parts._replace(fragment=urlencode(dict(ref=a,vs=b,split=scope))).geturl())
            frame=target.frame_locator("#detail-frame")
            frame.locator(f'body[data-split="{scope}"] #board[data-pair="{a}/{b}"]').wait_for(state="attached",timeout=18000)
            frame.locator("#observation[data-ready]").wait_for()
            assert frame.locator(".sample").count()==registry["queries"]
            assert frame.locator("#scores tbody tr").last.locator("td").all_inner_texts()==comparison(registry,a,b)["delta"]
            checks[scope]+=1
    context.close()
    return checks


def verify(directory,split,entry,bundle,assets,unrelated):
    n=len(split["test"])
    assert fetch(pub.BASE)==pub.INDEX.read_bytes()==fetch(pub.BASE+"index.html")
    catalog = fetch(pub.BASE+"artifacts/maintenance/family_catalog.json")
    assert catalog==pub.CATALOG.read_bytes()
    families=json.loads(catalog)["families"]
    assert families.count(entry)==1
    assert unrelated==[f for f in families if f["project"]!=pub.ROOT.name]
    assert all((pub.SHARED/f["href"]).is_file() for f in families)
    viewer=pub.BASE+entry["href"]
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
    assert json.loads(fetch(urljoin(detail,assets["registry"])))==bundle
    def asset_check(asset):
        url=urljoin(detail,asset["path"])
        body=fetch(url)
        path=pub.SHARED/unquote(urlsplit(url).path).lstrip("/")
        assert body and hashlib.sha256(body).hexdigest()==asset.get("sha256",pub.sha(path))
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(check_media,[urljoin(detail,x) for reg in bundle.values() for x in reg["media"].values()]))
        source_files=[f for reg in bundle.values() for f in reg["files"].values()]
        list(pool.map(asset_check,[*assets["figures"],*assets["tables"],*source_files]))
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=["--no-sandbox","--disable-gpu","--disable-dev-shm-usage"])
        try:
            pair_checks=verify_method_pairs(browser,bundle)
            layouts=[check(browser,entry,bundle,assets,label,directory,split) for label in ("desktop","mobile")]
        finally:
            browser.close()
    return dict(complete=True,viewer=viewer,queries=n,val_queries=len(split["val"]),media_206=sum(len(x["media"]) for x in bundle.values()),
                layouts=layouts,md_and_page_sha256=files,previous_families=len(unrelated),
                catalog_mode="persistent shared index",directed_comparisons=pair_checks,methods={s:[m["id"] for m in x["methods"]] for s,x in bundle.items()},
                compared_pairs={s:len(x["pairs"]) for s,x in bundle.items()},
                checked_inputs={s:x["checked_inputs"] for s,x in bundle.items()},
                csv_files=len(assets["tables"]),figures=len(assets["figures"]),errors=[])
