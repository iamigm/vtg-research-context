"""Stage pilot conversions under maintenance. Verify before replacing any input."""
from __future__ import annotations
import concurrent.futures as cf
import fcntl
import gzip
import json
import os
from pathlib import Path
import sys
import time
import traceback
from datetime import datetime
from rollout_storage import digest, encode, packed_path, pack_target, unpack_target

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT/'artifacts/runs'
DEST = ROOT/'artifacts/maintenance/rollout_compaction'
WORK = DEST/'staged'
ATTR = RUNS/'attribution/greedy_attribution/pilot/900'
DET = RUNS/'rollout/deterministic/pilot/900'
RECO = DET/'reconsideration'
STOCH = RUNS/'rollout/stochastic/pilot/300/samples/records/qwen25'


def require(test, message):
    if not test:
        raise ValueError(str(message))


def atomic(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name('.'+p.name+'.part')
    with tmp.open('wb') as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(p)


def record(path, original, new_path, content, restore=None):
    rel = str(path.relative_to(RUNS))
    rel_new = str(new_path.relative_to(RUNS))
    dst = WORK/rel_new
    atomic(dst, content)
    saved = dst.read_bytes()
    require(saved == content, dst)
    if restore:
        require(restore(saved) == original, path)
    return dict(source=rel, original_sha256=digest(original), original_bytes=len(original),
                stored=rel_new, sha256=digest(saved), bytes=len(saved))


def attribution(q):
    data = json.loads(q.read_bytes())
    key = q.stem
    result = []
    for info in data['targets']:
        path = ATTR/info['data_file']
        require(path.parent == ATTR/'targets'/key, path)
        original = path.read_bytes()
        require(digest(original) == info['sha256'] and len(original) == info['bytes'], path)
        packed = pack_target(original, data['input']['grid'], data['context']['visual_positions'])
        result.append(record(path, original, packed_path(path), packed, unpack_target))
    require(len(result) == len(list((ATTR/'targets'/key).glob('*.json.gz'))), q)
    return result


def task(arg):
    mode, file = arg
    marker = DEST/'receipts'/mode/(digest(str(file.relative_to(RUNS)).encode())+'.json')
    if marker.exists():
        data = json.loads(marker.read_bytes())
        if all(r.get('keep') and mode=='deterministic' or (WORK/r['stored']).is_file() and digest((WORK/r['stored']).read_bytes()) == r['sha256']
               for r in data):
            return data
    data = globals()[mode](file)
    atomic(marker, encode(data))
    return data


def now():
    return datetime.now().astimezone().isoformat(timespec='seconds')


def stage(mode, paths, workers):
    DEST.mkdir(exist_ok=True, parents=True)
    status = DEST/(mode+'.json')
    with (DEST/(mode+'.lock')).open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        start = time.monotonic()
        rows, done = [], 0
        def report(state, **fields):
            seconds = time.monotonic()-start
            s = dict(timestamp=now(), state=state, stage=mode, completed=done, total=len(paths),
                     files=len(rows), elapsed_seconds=round(seconds,1), workers=workers,
                     eta_seconds=round(seconds*(len(paths)-done)/done) if done else None,
                     model='CPU only', eta_scope='current conversion only',
                     original_bytes=sum(x['original_bytes'] for x in rows),
                     stored_bytes=sum(x['bytes'] for x in rows), **fields)
            atomic(status, encode(s)+b'\n')
            print(json.dumps(s), flush=True)
            return time.monotonic()
        last = report('running')
        try:
            with cf.ProcessPoolExecutor(workers) as pool:
                jobs = {pool.submit(task, (mode, p)): p for p in paths}
                while jobs:
                    ready, _ = cf.wait(jobs, timeout=2, return_when=cf.FIRST_COMPLETED)
                    for job in ready:
                        rows.extend(job.result())
                        jobs.pop(job)
                        done += 1
                    if time.monotonic()-last >= 18:
                        last = report('running')
            require(len({r['source'] for r in rows}) == len(rows), 'duplicate sources')
            require(len({r['stored'] for r in rows}) == len(rows), 'duplicate destinations')
            atomic(DEST/(mode+'.manifest.json.gz'), gzip.compress(encode(sorted(rows,key=lambda r:r['source'])),1,mtime=0))
            report('verified')
        except BaseException:
            report('failed', error=traceback.format_exc())
            raise



def search(p):
    original = p.read_bytes()
    require(isinstance(json.loads(original), dict), p)
    gz = gzip.compress(original, compresslevel=1, mtime=0)
    return [record(p, original, packed_path(p), gz, gzip.decompress)]


def distribution(v):
    import numpy as np
    positive = v[v>0].astype(np.float64)
    total = float(positive.sum())
    require(abs(total-1) < 3e-5 and np.isfinite(v).all() and v.min()>=0, 'invalid distribution')
    cut = np.partition(v, len(v)-30)[-30]
    high = np.flatnonzero(v>cut)
    ids = np.r_[high, np.flatnonzero(v==cut)[:30-len(high)]]
    ids = ids[np.lexsort((ids, -v[ids]))]
    return dict(top30=[[int(i), float(v[i])] for i in ids],
                entropy_nats=float(-(positive*np.log(positive)).sum()),
                omitted_mass=max(0., total-float(v[ids].sum(dtype=np.float64))))


def stochastic(p):
    import numpy as np
    import base64
    original = p.read_bytes()
    data = json.loads(original)
    require(data['model_key']=='qwen25' and data['variant']=='top_p', p)
    for step, tok in zip(data['steps'], data['generated_ids'], strict=True):
        d = step.pop('dense')
        require(d['ids']=='all' and list(d['arrays'])==['probability'] and
                d['aliases']==dict(raw_probability='probability', prefilter_probability='probability'), p)
        raw = gzip.decompress(base64.b64decode(d['arrays']['probability'], validate=True))
        values = np.frombuffer(raw, '<f4')
        require(len(values)==d['vocab_size']==step['candidate_count'] and
                step['token_id']==tok and float(values[tok])==step['selected_probability'] and
                int((values>0).sum())==step['positive_probability_count'], p)
        step.update(distribution(values))
        require(tok in dict(step['top30']), p)
    data['storage'] = 'top30_and_selected_v1'
    data['source_sha256'] = digest(original)
    gz = gzip.compress(encode(data), compresslevel=1, mtime=0)
    require(json.loads(gzip.decompress(gz))==data, p)
    return [dict(record(p, original, packed_path(p), gz), nodes=len(data['steps']))]


def vectors(folder, rows, summary):
    import numpy as np
    paths = {p.name for p in folder.glob('*.f32.gz')}
    require(paths == set(rows), folder)
    removed = []
    for name, row in rows.items():
        path = folder/name
        orig = path.read_bytes()
        require(len(orig)==row['bytes'] and digest(orig)==row['sha256'] and
                path.is_file() and not path.is_symlink() and path.stat().st_nlink==1, path)
        removed.append([str(path.relative_to(RUNS)), row['sha256'], len(orig)])
        if summary is None:
            require(len(row['top'])==30 and row['entropy_nats']>=0 and
                    sum(e['probability'] for e in row['top'])>=.999 and
                    {e['id']:e['probability'] for e in row['observed']}.items() <=
                    {e['id']:e['probability'] for e in row['top']}.items(), path)
            continue
        values = np.frombuffer(gzip.decompress(orig), '<f4')
        require(len(values)==151936, path)
        result = distribution(values)
        require(result['top30'][:10]==[[r['id'],r['after']] for r in row['top']],path)
        result['source_sha256'] = row['sha256']
        summary[name] = result
    return removed


def deterministic(p):
    source = p.read_bytes()
    meta = json.loads(source)
    rows = {r['file']:r for r in meta['nodes'].values()}
    require(len(rows)==len(meta['nodes']) and meta['validation']['passed'], p)
    removed = vectors(p.parent, rows, None)
    return [dict(source=str(p.relative_to(RUNS)), original_bytes=len(source), original_sha256=digest(source),
                 stored=str(p.relative_to(RUNS)), bytes=len(source), sha256=digest(source),
                 keep=True, retire=removed, nodes=len(rows))]


def reconsideration(p):
    original = p.read_bytes()
    data = json.loads(original)
    summary = {}
    rows = {Path(n['file']).name:n for v in data['variants'].values()
            for probe in v['probes'] for n in probe['nodes']}
    folder = RECO/'token_traces'/p.stem
    removed = vectors(folder, rows, summary)
    packed = gzip.compress(encode(summary), compresslevel=1, mtime=0)
    require(json.loads(gzip.decompress(packed))==summary, p)
    return [dict(record(p, original, folder/'summary.json.gz', packed),
                 keep=True, retire=removed, nodes=len(rows))]


def files_for(mode):
    if mode=='attribution':
        return sorted((ATTR/'queries').glob('*.json'))
    if mode=='search':
        s = RUNS/'search'
        return sorted((s/'probability_budget/pilot/900/search').glob('*/*.json')) + \
               sorted((s/'event_tree_search/pilot/900/responses').glob('*.json')) + \
               sorted((s/'temporal_mode_search/pilot/900/capped_rollouts/responses').glob('*.json'))
    if mode=='stochastic':
        return sorted(STOCH.glob('*/top_p_*.json'))
    if mode=='deterministic':
        return sorted((DET/'token_traces').glob('*/index.json'))
    if mode=='reconsideration':
        return sorted((RECO/'responses').glob('*.json'))
    raise ValueError(mode)


if __name__ == '__main__':
    mode = sys.argv[1]
    require(not (DEST/(mode+'.switch.json')).exists(), 'Already published or switching. Do not restage.')
    files = files_for(mode)
    require(len(files)==dict(search=4500, stochastic=1500).get(mode,900), (mode,len(files)))
    stage(mode,files,int(sys.argv[2]))
