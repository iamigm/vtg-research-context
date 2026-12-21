"""CPU-only end-to-end checks for the single integrated results server."""
from __future__ import annotations

import concurrent.futures
import hashlib
import json
import os
import sys
from urllib.parse import urljoin
from urllib.request import Request, urlopen

from baseline_publish import (BASE, ENTRY, SHARED, OUT, RUN, FILES, CATALOG,
                              previous_families, landing)
from baseline_view import load_rows

browser_lib = SHARED / "_shared/timelens"
sys.path.insert(0,str(browser_lib / "browser_deps"))
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(browser_lib / "browser_cache")
os.environ["LD_LIBRARY_PATH"] = str(browser_lib / "browser_libs/usr/lib/x86_64-linux-gnu") + ":" + os.environ.get("LD_LIBRARY_PATH","")
os.environ["FONTCONFIG_FILE"] = str(browser_lib / "browser_libs/fonts.conf")
from playwright.sync_api import sync_playwright


def fetch(url):
    assert url.startswith(BASE)
    with urlopen(url,timeout=15) as response:
        assert response.status == 200
        if url.endswith(".md"):
            assert response.headers.get_content_charset() == "utf-8"
        return response.read()


def check_media(url):
    assert url.startswith(BASE)
    with urlopen(Request(url, headers={"Range":"bytes=0-31"}),timeout=15) as h:
        assert h.status == 206 and h.headers["Content-Range"].startswith("bytes 0-31/")
        sample = h.read()
        assert len(sample) == 32 and b"ftyp" in sample, url


def fits(scope):
    w,client = scope.locator("html").evaluate("(e)=>[e.scrollWidth,e.clientWidth]")
    assert w <= client+2, (w,client)


def check(browser, entry, samples, label, out=OUT, route=None):
    width,height = (1440,1050) if label=="desktop" else (390,844)
    context = browser.new_context(viewport={"width":width,"height":height})
    if route:
        context.route("**/*",route)
    context.set_default_timeout(20000)
    errors = []
    context.on("page", lambda p:p.on("pageerror",lambda e:errors.append(str(e))))
    context.on("response",lambda r:errors.append((r.status,r.url))
               if r.status >= 400 and r.url.startswith(BASE) and "favicon" not in r.url else None)
    page = context.new_page()
    page.goto(BASE)
    link = page.locator('h3 a[href="' + entry["href"] + '"]')
    assert link.count() == 1 and link.get_attribute("target") == "_blank"
    assert not page.locator('h3 a[href^="vtg-branch/"]').count()
    with page.expect_popup() as event:
        link.evaluate("a=>a.click()")
    panel = event.value
    panel.wait_for_selector("#family-app[data-ready=true]")
    frame = panel.frame_locator("#detail-frame")
    frame.locator("body[data-ready=true]").wait_for()
    assert "96" in panel.locator("#view-location").inner_text()
    assert frame.locator(".sample").count() == 96
    assert frame.locator(".lane .track").count() == 3
    assert frame.locator("#query").inner_text().strip() == samples[0]["query"].strip()
    fits(panel)
    fits(frame)
    video = frame.locator("#video")
    played = video.evaluate("""async v=>{
      v.muted=true;
      const wait=name=>new Promise((ok,fail)=>{
        const timer=setTimeout(()=>fail("No video event: "+name),11000);
        v.addEventListener(name,()=>{clearTimeout(timer);ok()},{once:true})
      });
      if(v.readyState<1)await wait("loadedmetadata");
      const seek=wait("seeked");v.currentTime=v.duration/2;await seek;
      const t=v.currentTime;await v.play();await wait("timeupdate");v.pause();
      return [v.videoWidth,v.duration,v.currentTime-t];
    }""")
    assert min(played)>0, played
    panel.screenshot(path=str(out / ("preview_"+label+".png")))
    frame.locator(".track").first.click()
    video.evaluate("v=>v.pause()")
    frame.locator("#next").click()
    assert frame.locator("#detail").get_attribute("data-sample") == samples[1]["sample_key"]
    frame.locator("#search").fill(samples[2]["video_id"])
    assert frame.locator("#detail").get_attribute("data-sample") == samples[2]["sample_key"]
    frame.locator("#search").fill(samples[2]["sample_key"])
    assert frame.locator(".sample").count() == 1
    panel.wait_for_function("(key)=>location.hash.includes(key)",arg=samples[2]["sample_key"])
    panel.reload()
    frame.locator("body[data-ready=true]").wait_for()
    assert frame.locator("#detail").get_attribute("data-sample") == samples[2]["sample_key"]
    frame.locator("#reset").click()
    counts = {}
    for choice in ("gain","loss","tie","correct","damage","invalid"):
        frame.locator("#filter").select_option(choice)
        counts[choice] = frame.locator(".sample").count()
    assert sum(counts[k] for k in ("gain","loss","tie")) == len(samples)
    frame.locator("#filter").select_option("all")
    frame.locator("#sort").select_option("desc")
    frame.locator("#reset").click()
    if label == "desktop":
        detail = panel.locator("#detail-frame").element_handle().content_frame()
        # Query validation is synchronous and does not require fetching 96 videos.
        inspected = detail.evaluate("""()=>{
          const v=document.getElementById("video");
          const original=Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype,"src");
          Object.defineProperty(v,"src",{configurable:true,set(x){this.dataset.test=x}});
          try{return Array.from(document.querySelectorAll(".sample"),b=>{
            b.click();return [document.getElementById("detail").dataset.sample,
              document.getElementById("query").textContent,document.querySelectorAll(".answer").length];
          })}finally{delete v.src;}
        }""")
        assert inspected == [[s["sample_key"],s["query"],2] for s in samples]
    panel.locator("#tab-report").click()
    panel.wait_for_selector("#report table")
    report = panel.locator("#report").inner_text()
    assert all(word in report for word in ("96","GT-SFT","mIoU"))
    fits(panel)
    for name in ("SPECIFICATION.md","APPENDIX.md"):
        panel.locator("#reference-menu>summary").click()
        panel.locator('#reference-list a[data-view="pilot/96/'+name+'"]').click()
        panel.wait_for_selector('#source-md[href$="'+name+'"]')
        panel.wait_for_selector("#report table")
        panel.locator("#report h1").filter(has_text="실험 명세서" if name=="SPECIFICATION.md" else "부록").wait_for()
        fits(panel)
        panel.locator("#tab-report").click()
        panel.wait_for_selector('#source-md[href$="REPORT.md"]')
        panel.wait_for_selector("#report table")
    panel.locator("#tab-result").click()
    frame.locator("body[data-ready=true]").wait_for()
    assert panel.locator("#reference-menu").is_hidden()
    context.close()
    assert not errors, errors
    return dict(width=width,height=height,video_width=played[0],video_duration=played[1],
                play_delta=played[2],filter_counts=counts,restored=samples[2]["sample_key"])


def verify(index):
    entry = json.loads(ENTRY.read_text())
    document, catalog = landing()
    assert fetch(BASE) == document and fetch(BASE+"index.html") == document
    assert fetch(BASE+"artifacts/maintenance/family_catalog.json") == catalog
    families = json.loads(catalog)["families"]
    assert families == previous_families(json.loads(CATALOG.read_text())) + [entry]
    assert all((SHARED/f["href"]).is_file() for f in families)
    samples = load_rows(RUN/"evaluation/Base.jsonl")
    viewer = BASE + entry["href"]
    detail = urljoin(viewer,entry["default"])
    files = {}
    for name in FILES:
        body = fetch(urljoin(detail,name))
        assert body == (OUT/name).read_bytes()
        files[name] = hashlib.sha256(body).hexdigest()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(check_media,[urljoin(detail,x) for x in index["media"].values()]))
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True,args=["--no-sandbox","--disable-gpu","--disable-dev-shm-usage"])
        layouts = [check(browser,entry,samples,label) for label in ("desktop","mobile")]
        browser.close()
    return dict(complete=True,viewer=viewer,queries=len(samples),media_206=len(index["media"]),
                layouts=layouts,md_and_page_sha256=files,previous_families=len(families)-1,
                catalog_mode="read-only in-memory overlay",retired=["vtg-branch"],errors=[])
