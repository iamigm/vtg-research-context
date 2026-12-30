"""Publish the reviewed Korean editions of previously generated reports.

Only rewrite the exact archived source. A newer run or a manual revision must
never inherit numbers from another document, even if it reuses a filename.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from urllib.parse import unquote,urlsplit
import json,os,re

ROOT=Path(__file__).resolve().parents[1]
REVIEW=ROOT/'artifacts/maintenance/report_editions.json'
LINK=re.compile(r'(!?\[[^\]\n]*\]\()([^\s)]+)(\))')
def digest(text):
    return sha256(text.encode()).hexdigest()

def canonical_link(rel,url):
    # Some early links escaped the web root via an absolute workspace path.
    match=re.fullmatch(r'(?:\.\./)*/?home1?/irteam/experiments/(.*)',url)
    if match:
        return os.path.relpath(ROOT/match[1],(ROOT/rel).parent)
    return url

def revised(rel,old):
    if rel.startswith('zero-shot/results/uncertainty/'):
        from reader_uncertainty import revise
    elif rel.startswith(('zero-shot/results/rollout/', 'zero-shot/results/search/event_tree_search/')):
        from reader_rollouts import revise
    elif rel.startswith(('zero-shot/results/search/', 'zero-shot/results/attribution/',
                         'zero-shot/results/intervention/')):
        from reader_search import revise
    else:
        from reader_studies import revise
    new=revise(rel,old)
    new=LINK.sub(lambda m:m[1]+canonical_link(rel,m[2])+m[3],new)
    if old==new or not re.search(r'^# ',new,re.M):
        raise ValueError(f'No reviewed text or title: {rel}')
    def markers(s):
        return re.findall(r'<!--.*?-->',s,re.S)
    if markers(old)!=markers(new):
        raise ValueError(f'Lost source markers: {rel}')
    def numbers(s):
        return Counter(LINK.sub(lambda m:m[1]+canonical_link(rel,m[2])+m[3],l) for l in s.splitlines() if l.startswith('|') and re.search(r'\|\s*[-+]?\d+(?:[,.]\d+)?(?:\s|%|/|\|)',l))
    if numbers(old)-numbers(new):
        raise ValueError(f'Changed numeric table rows: {rel}: {str(numbers(old)-numbers(new))[:150]}')
    def links(s):
        return Counter((m[1].startswith('!'),canonical_link(rel,m[2])) for m in LINK.finditer(s))
    if links(old)-links(new):
        raise ValueError(f'Missing links: {rel}')
    for _,url in links(new):
        u=urlsplit(url)
        if not u.path or u.scheme or u.netloc:continue
        path=((ROOT/rel).parent/unquote(u.path)).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            raise ValueError(f'Broken local link {rel}: {url}')
    return new

def editions():
    return json.loads(REVIEW.read_text()) if REVIEW.exists() else {}

def refresh(projects):
    from family_catalog import write_group
    changes={}
    for rel,item in editions().items():
        if rel.split('/results/')[0] not in projects:continue
        path=ROOT/rel
        if not path.exists():continue
        text=path.read_text()
        if digest(text)==item['original']:
            changes[path]=revised(rel,text)
    write_group(changes)
    return len(changes)

def checked_partition(path,header):
    """Preserve reviewed grouping, including context placed between numbered parts."""
    from report_appendices import read_source,PART
    rel=path.resolve().relative_to(ROOT).as_posix()
    companion=path.with_name(header[1])
    index=editions()
    if not companion.exists():return
    for p in (path,companion):
        entry=index.get(p.resolve().relative_to(ROOT).as_posix())
        if not entry or digest(p.read_text())!=entry['published']:return
    source=read_source(path)
    return dict(path=rel,source_sha256=digest(source),source_lines=len(source.splitlines()),
                main_lines=len(PART.sub(lambda m:m[2],path.read_text()).splitlines()),
                appendix=str(Path(rel).with_name(header[1])),parts=int(header[2]))
