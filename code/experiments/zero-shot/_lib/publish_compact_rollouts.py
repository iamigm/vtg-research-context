"""Publish verified compressed storage. Keep the rollback copy until the final audit."""
import argparse
import concurrent.futures as cf
from contextlib import contextmanager
import fcntl
import gzip
import json
import os
from pathlib import Path
import sys
import time
import traceback
from compact_rollouts import RUNS, DEST, WORK, ROOT, DET, ATTR, RECO, STOCH, atomic, now, require
from rollout_storage import ArchivePath, digest, encode, read_bytes, packed_path

BACKUP = DEST/'pending_removal'
CORE = ('search', 'reconsideration', 'stochastic', 'deterministic')
ALL = CORE + ('attribution',)
COUNTS = dict(search=4500, stochastic=1500, deterministic=900, reconsideration=900, attribution=21426)
SIZES = dict(deterministic=199189, reconsideration=37290, stochastic=26738)


def state(name, **kw):
    data = dict(timestamp=now(), **kw)
    atomic(DEST/(name+'.json'), encode(data)+b'\n')
    print(json.dumps(data), flush=True)


def rows(group):
    meta = json.loads((DEST/(group+'.json')).read_bytes())
    require(meta['state']=='verified' and meta['completed']==meta['total'], group)
    files = json.loads(gzip.decompress((DEST/(group+'.manifest.json.gz')).read_bytes()))
    require(len(files)==COUNTS[group], group)
    if group in SIZES:
        require(sum(i['nodes'] for i in files)==SIZES[group], group)
    for r in files:
        for key in ('source','stored'):
            path=Path(r[key])
            require('..' not in path.parts and not path.is_absolute(), path)
        src=RUNS/r['source']
        dst=RUNS/r['stored']
        if group=='deterministic':
            require(src==dst and src.name=='index.json' and src.parent.parent==DET/'token_traces', src)
        elif group=='reconsideration':
            require(src.parent==RECO/'responses' and dst==RECO/'token_traces'/src.stem/'summary.json.gz',src)
        else:
            require(dst==packed_path(src) and not r.get('keep') and not r.get('retire'),src)
            if group=='attribution':
                require(src.parent.parent==ATTR/'targets' and src.name.endswith('.json.gz'),src)
            elif group=='stochastic':
                require(src.parent.parent==STOCH and src.match('top_p_*.json'),src)
            else:
                require(src.suffix=='.json' and (src.parent in (
                    RUNS/'search/event_tree_search/pilot/900/responses',
                    RUNS/'search/temporal_mode_search/pilot/900/capped_rollouts/responses')
                    or src.parent.parent==RUNS/'search/probability_budget/pilot/900/search'),src)
    return files


def retiring(r):
    if not r.get('keep'):
        yield r['source'],r['original_sha256'],r['original_bytes']
    for name,h,size in r.get('retire',[]):
        path=Path(name)
        require(path.parent==Path(r['stored']).parent and '..' not in path.parts and
                path.name.endswith('.f32.gz'),path)
        yield name,h,size


def check(p, h, size):
    require(not p.is_symlink() and p.is_file() and p.stat().st_size==size and digest(p.read_bytes())==h,p)


def publish_one(r):
    src=RUNS/r['source']
    dst=RUNS/r['stored']
    if r.get('keep'):
        check(src,r['original_sha256'],r['original_bytes'])
    if dst != src:
        staged=WORK/r['stored']
        if not dst.exists():
            check(staged,r['sha256'],r['bytes'])
            dst.parent.mkdir(parents=True,exist_ok=True)
            # Do not overwrite any other writer's data.
            os.link(staged,dst)
        check(dst,r['sha256'],r['bytes'])
        if staged.exists():
            require(staged.samefile(dst),dst)
            staged.unlink()
    for key,h,size in retiring(r):
        old=RUNS/key
        tmp=BACKUP/key
        if tmp.exists():
            require(not old.exists(),old)
            check(tmp,h,size)
            continue
        check(old,h,size)
        require(old.stat().st_nlink==1 and old.resolve().is_relative_to(RUNS),old)
        tmp.parent.mkdir(parents=True,exist_ok=True)
        old.rename(tmp)


def switch(group):
    receipt=DEST/(group+'.switch.json')
    if receipt.exists() and json.loads(receipt.read_bytes())['state']=='switched':
        return
    entries=rows(group)
    out=group+'.switch'
    last=0
    with cf.ThreadPoolExecutor(4) as pool:
        for i,_ in enumerate(pool.map(publish_one,entries),1):
            if time.monotonic()-last>=18:
                state(out,stage=group,state='switching',completed=i,total=len(entries))
                last=time.monotonic()
    if group=='deterministic':
        atomic(DET/'token_traces/storage.json',encode(dict(format='top30_and_observed_v1',
               historical_fields=['file','sha256','bytes'],full_vectors=False,
               index_sha256={Path(r['source']).parent.name:r['sha256'] for r in entries})))
    items=[item for r in entries for item in retiring(r)]
    require(len(items)==len({v[0] for v in items}),group)
    state(out,stage=group,state='switched',completed=len(entries),total=len(entries),
          originals_held=len(items),original_bytes=sum(v[2] for v in items),
          stored_bytes=sum(r['bytes'] for r in entries if r['stored']!=r['source']))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=('core','attribution'))
    args=parser.parse_args()
    with (DEST/'publication.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for group in CORE if args.stage=='core' else ('attribution',):
            switch(group)


if __name__=='__main__':
    main()
