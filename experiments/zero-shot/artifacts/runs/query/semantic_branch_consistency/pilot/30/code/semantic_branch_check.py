"""Validate the pilot report in the common viewer without extra preview files."""
import os
import sys
from urllib.parse import urlparse
from semantic_branch_core import OUT, ROOT, write, stamp


def check():
    shared = ROOT.parent / '_shared/timelens'
    sys.path.insert(0, str(shared / 'browser_deps'))
    os.environ['PLAYWRIGHT_BROWSERS_PATH'] = str(shared / 'browser_cache')
    os.environ['LD_LIBRARY_PATH'] = str(shared / 'browser_libs/usr/lib/x86_64-linux-gnu') + ':' + os.environ.get('LD_LIBRARY_PATH', '')
    os.environ['FONTCONFIG_FILE'] = str(shared / 'browser_libs/fonts.conf')
    from playwright.sync_api import sync_playwright
    base = 'http://127.0.0.1:8780'
    relative = 'zero-shot/results/query/semantic_branch_consistency/viewer.html'
    errors, bad_requests, links = [], [], set()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'])
        page = browser.new_page(viewport={'width': 1440, 'height': 1000})
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('response', lambda r: bad_requests.append([r.status, r.url]) if r.status >= 400 and r.url.startswith(base) else None)
        response = page.goto(base + '/', wait_until='networkidle')
        assert response.status == 200
        entries = page.locator('article h3 a').evaluate_all('(nodes)=>nodes.map(n=>({href:n.getAttribute("href"),target:n.target}))')
        matched = [e for e in entries if e['href'] == relative]
        assert len(matched) == 1 and matched[0]['target'] == '_blank', matched
        response = page.goto(base + '/' + relative + '?view=pilot%2F30%2FREPORT.md', wait_until='networkidle')
        assert response.status == 200
        page.wait_for_selector('#family-app[data-ready="true"]', timeout=45000)
        page.wait_for_function('document.querySelector("#report").textContent.length>100 && !document.querySelector("#report").hidden')
        assert page.locator('#report h1').count() == 1
        content = page.locator('#report').inner_text()
        assert '30' in content and 'pilot' in content
        assert page.locator('#source-md').is_visible()
        for url in page.locator('#report a[href],#source-md,link[href]').evaluate_all('nodes=>nodes.map(n=>n.href).filter(Boolean)'):
            if urlparse(url).netloc == '127.0.0.1:8780':
                assert page.request.head(url).status == 200, url
                links.add(url)
        appendix_links = page.locator('#reference-list a[href]').evaluate_all('nodes=>nodes.map(n=>n.href)')
        for url in appendix_links:
            page.goto(url, wait_until='networkidle')
            page.wait_for_selector('#family-app[data-ready="true"]', timeout=45000)
            page.wait_for_function('document.querySelector("#report").textContent.length>100')
            for target in page.locator('#report a[href]').evaluate_all('nodes=>nodes.map(n=>n.href)'):
                if urlparse(target).netloc == '127.0.0.1:8780':
                    assert page.request.head(target).status == 200, target
                    links.add(target)
        page.set_viewport_size({'width': 390, 'height': 844})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        assert not errors and not bad_requests, (errors, bad_requests)
        browser.close()
    result = dict(passed=True, timestamp=stamp(), index_entries=1, report_rendered=True,
                  mobile_layout=True, checked_links=sorted(links), errors=errors, failed_requests=bad_requests)
    write(OUT / 'validation/viewer.json', result)
    return result


if __name__ == '__main__':
    import json
    print(json.dumps(check(), ensure_ascii=False))
