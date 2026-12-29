"""Rebuild Pointwise integration from the completed pilot. No inference or rescoring."""
import csv
import gzip
import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import unquote, urlsplit

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
RUN = PROJECT/'artifacts/runs/query/pointwise_integration/pilot/900'
sys.path[:0] = [str(PROJECT/'_lib'), str(RUN/'code')]
os.environ.setdefault('MPLCONFIGDIR', str(RUN/'compute_cost/cache/mpl'))

import numpy as np
from study import (A, D, E, P, META, COST, VALID, ANS, PROBE, METHODS, atomic, read,
                   readqueries, sha, stamp, write)
from analysis import SAVED, audit
from pointwise_integration import guide, reporting
import build_index

WEB = A/'web'
FAMILY = D.parents[1]
GROUP = A.parents[1]/'overview/web'
HREF = (FAMILY/'viewer.html').relative_to(E).as_posix()
BAD = re.compile(r'\bgreedy\b|메모(?!리)|판독|규칙으로 합치기|규칙 상한|기준선', re.I)


def inputs(rows):
    """Read the immutable answer export, in the exact query and condition order."""
    path = ANS/'answer_table.csv.gz'
    assert sha(path) == read(VALID/'answer_audit.json')['sha256']
    assert sha(PROBE) == read(META/'config.json')['probe_sha256']
    assert sha(META/'queries.json') == read(META/'manifest.json')['queries_sha256']
    records = {m: [] for m in METHODS}
    with gzip.open(path,'rt') as f:
        for i, r in enumerate(csv.DictReader(f)):
            method = r['input_mode']+'+'+r['condition']
            assert method == METHODS[i % len(METHODS)]
            assert r['sample_key'] == rows[i // len(METHODS)]['sample_key']
            records[method].append({
                **{k: int(r[k]) for k in ('valid','parse_ok')},
                **{k: float(r[k]) if r[k] else None for k in ('iou','start','end','iou_decoy')},
            })
    assert len(rows) == 900 and all(len(v)==len(rows) for v in records.values())
    return records


def detail(rows, records):
    choices = dict(final=True, smoke=read(META/'manifest.json')['smoke_keys'], first=rows[0]['sample_key'],
                   scores={row['sample_key']:[[v['iou'],v['valid'],v['parse_ok']]
                           for m in METHODS for v in [records[m][i]]] for i,row in enumerate(rows)})
    if not (WEB/'choices.json').exists() or read(WEB/'choices.json') != choices:
        write(WEB/'choices.json',choices)
    css = '\n'.join((HERE/file).read_text() for file in ('detail.css','guide.css','first_stage.css'))
    js = 'window.pointwisePrompts = '+json.dumps(guide.QUESTIONS,ensure_ascii=False)+';\n'
    js += '\n'.join((HERE/file).read_text() for file in ('first_stage.js','detail.js'))
    html = (HERE/'detail.html').read_text().replace('__RUN__',os.path.relpath(A,D))
    html = html.replace('__PIPELINE__', guide.pipeline_html(rows))
    summary = read(ANS/'summary.json')['groups']['all']['methods']
    html = html.replace('__SAVED__',f"{summary[SAVED]['mIoU']:.4f}").replace('__RERUN__',f"{summary['V+none']['mIoU']:.4f}")
    assert not BAD.search(html) and not BAD.search(js.replace('q.greedy', 'q.saved')) and '__PIPELINE__' not in html
    atomic(WEB/'detail.css',css)
    atomic(WEB/'detail.js',js)
    atomic(D/'detail.html',build_index.add_navigation(build_index.ROOT / D.relative_to(E) / 'detail.html',html))
    write(GROUP/'view_groups.json',dict(report_only_appendix=True,open_in_new_tab=True))


def check_documents():
    count = 0
    for p in D.glob('*.md'):
        text = p.read_text()
        assert not BAD.search(text), (p, BAD.search(text))
        for url in re.findall(r'\]\(([^)\s]+)\)',text):
            u = urlsplit(url)
            if u.scheme:
                continue
            target = (D/unquote(u.path)).resolve()
            assert target.is_relative_to(E) and target.is_file(),(p,url)
            count += 1
        columns = None
        for line in text.splitlines():
            if line.startswith('|'):
                if columns is None:
                    columns = line.count('|')
                assert line.count('|')==columns, (p,line)
            else:
                columns = None
    for file in ['REPORT.md','detail.html']:
        text=(D/file).read_text()
        for term in [name for _,name,*_ in guide.METHODS]+['decision threshold','upper bound','temporal grouping',
                         'frame-level score','frame-level label','133.2','149.8','0.6629']:
            assert term in text, (file,term)
    return count


def main():
    before = time.monotonic()
    rows = readqueries()
    records = inputs(rows)
    summary, comparisons, cost = map(read, (ANS/'summary.json',ANS/'comparisons.json',COST/'summary.json'))
    checked = audit(rows,summary)
    values = {m: np.array([r['iou'] for r in v]) for m,v in records.items()}
    values[SAVED] = np.array([q['greedy_iou'] for q in rows])
    reporting.render(rows,records,summary,comparisons,values,cost)
    detail(rows,records)
    links = check_documents()
    entries = build_index.build(project='zero-shot')
    entry, = [f for f in entries if f['href']==HREF]
    assert entry['title']=='Pointwise integration' and entry['open_in_new_tab']
    assert read(GROUP/'view_manifest.json')['default']=='pilot/900/detail.html'
    write(VALID/'report.json',dict(timestamp=stamp(),seconds=time.monotonic()-before,
          reports={x.name:sha(x) for x in D.glob('*.md')},figures={x.name:sha(x) for x in (A/'figures').glob('*.png')},
          code={x.name:sha(x) for x in HERE.iterdir() if x.is_file()},local_links=links,answer_audit=checked))
    print('Checked', checked['answers'],'answers,',links,'links and',len(METHODS),'methods',flush=True)
    from report_downloads import export
    export(entry,D)
    from pointwise_integration.validate import validate
    validate()


if __name__ == '__main__':
    main()
