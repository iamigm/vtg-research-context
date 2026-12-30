"""Compare the published archive to the frozen pilot on CPU, without writing results."""
import gzip
import json
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from urllib.request import urlopen

from compact_rollouts import DET, RECO, DEST, ROOT, RUNS, STOCH, now, require
from publish_compact_rollouts import rows, state
from rollout_storage import digest, ArchivePath, read_bytes, target_json
from rollout_tree import STORE, RUN
from rollout_tree.sources import samples, merge_query


def remerge(q):
    meta, nodes, _, stats = merge_query(q)
    return len(nodes), meta['input_hash'], stats


def serve(rel):
    with urlopen('http://127.0.0.1:8780/zero-shot/artifacts/runs/'+rel,timeout=60) as response:
        require(response.status==200, rel)
        return response.read()


def validate_core():
    import csv
    report=json.loads((RUN/'metrics/merge.json').read_bytes())
    precision=json.loads((RUN/'validation/precision.json').read_bytes())
    require(len(precision['sha256'])==6, 'tree inventory')
    for name,h in precision['sha256'].items():
        require(digest((STORE/name).read_bytes())==h,name)
    inputs={row['sample_key']:row['input_hash'] for row in csv.DictReader((STORE/'queries.csv').open())}
    queries=samples()
    require(len(queries)==len(inputs)==900, 'cohort')
    totals = {name:Counter() for name in report['sources']}
    n=0
    last=0
    with ProcessPoolExecutor(5) as pool:
        for i,(count,h,stats) in enumerate(pool.map(remerge,queries),1):
            require(h==inputs[queries[i-1]['sample_key']],i)
            n+=count
            for name,obs in stats.items():
                totals[name].update(obs)
            if time.monotonic()-last>=18:
                last=time.monotonic()
                state('core_audit',state='running',stage='merge',completed=i,total=len(queries),nodes=n)
    require(n==report['nodes'],(n,report['nodes']))
    for name,counts in totals.items():
        for k,v in counts.items():
            require(report['sources'][name][k]==v,(name,k,v,report['sources'][name][k]))
    all_search=rows('search')
    for i in (0,2699,2700,3599,3600,4499):
        r=all_search[i]
        require(digest(serve(r['source']))==r['original_sha256'],r['source'])
    reviewed=0
    for r in rows('reconsideration'):
        meta=json.loads((RUNS/r['source']).read_bytes())
        data=json.loads(gzip.decompress((RUNS/r['stored']).read_bytes()))
        for v in meta['variants'].values():
            for p in v['probes']:
                for item in p['nodes']:
                    obj=data[Path(item['file']).name]
                    require(obj['source_sha256']==item['sha256'] and len(obj['top30'])==30 and
                            obj['top30'][:10]==[[t['id'],t['after']] for t in item['top']] and
                            abs(sum(p for _,p in obj['top30'])+obj['omitted_mass']-1)<3e-5,item['file'])
                    reviewed+=1
    stochastic=0
    for i,r in enumerate(rows('stochastic')):
        data=read_bytes(RUNS/r['source'])
        if i%500==0:
            require(serve(r['source'])==data,r['source'])
        obj=json.loads(data)
        require(obj['source_sha256']==r['original_sha256'],r['source'])
        for tok,s in zip(obj['generated_ids'],obj['steps'],strict=True):
            require(len(s['top30'])==30 and tok==s['token_id'] and
                    dict(s['top30'])[tok]==s['selected_probability'] and
                    abs(sum(p for _,p in s['top30'])+s['omitted_mass']-1)<3e-5,r['source'])
            stochastic+=1
    require(stochastic==26738 and reviewed==37290,(stochastic,reviewed))
    state('core_audit',state='passed',stage='merge',completed=900,total=900,nodes=n,
          source_counts_and_input_hashes_match=True,tree_files_matched=6,review_steps=reviewed,
          stochastic_steps=stochastic,logical_http_paths=9)


def validate_attr():
    from attribution.greedy_attribution_core import sha
    records=rows('attribution')
    for i in range(0,len(records),700):
        r=records[i]
        p=RUNS/r['source']
        require(not p.exists() and sha(p)==r['original_sha256'] and
                digest(serve(r['source']))==r['original_sha256'],p)
        require(target_json(p)['pixel_frames']['gradient_norm'],p)
    state('attribution_audit',state='passed',stage='restored_targets',completed=len(records),
          total=len(records),original_byte_checks_during_pack=len(records),
          logical_and_http_read_samples=len(records[::700]))


if __name__=='__main__':
    if sys.argv[1]=='core':
        validate_core()
    elif sys.argv[1]=='attribution':
        validate_attr()
    else:
        raise ValueError(sys.argv[1])
