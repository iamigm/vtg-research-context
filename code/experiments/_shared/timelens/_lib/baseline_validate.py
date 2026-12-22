import os,sys
from pathlib import Path
from urllib.request import Request,urlopen
SHARED=Path(__file__).resolve().parents[3]
BASE="http://127.0.0.1:8780/"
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


