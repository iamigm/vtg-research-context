"""Retire only verified rollout backups after publication, CPU and UI checks."""
import argparse
import fcntl
import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from compact_rollouts import DET, ROOT, RUNS, DEST, WORK, require, now, atomic
from publish_compact_rollouts import BACKUP, ALL, rows, retiring, check, state
from rollout_storage import digest, encode
from rollout_tree import RUN, STORE


def read(name):
    return json.loads((DEST / (name + '.json')).read_bytes())


def inventory(root):
    stack = [root]
    while stack:
        with os.scandir(stack.pop()) as items:
            for item in items:
                require(not item.is_symlink(), item.path)
                if item.is_dir(follow_symlinks=False):
                    stack.append(item.path)
                else:
                    yield item.path, item.stat(follow_symlinks=False)


def publication():
    original = {}
    groups = {}
    marker = json.loads((DET/'token_traces/storage.json').read_bytes())
    require(marker['full_vectors'] is False, 'marker')

    def verify(r):
        check(RUNS/r['stored'], r['sha256'], r['bytes'])
        if r.get('keep') and r['source'] != r['stored']:
            check(RUNS/r['source'], r['original_sha256'], r['original_bytes'])

    for group in ALL:
        entries = rows(group)
        receipt = read(group+'.switch')
        require(receipt['state']=='switched', group)
        if group=='deterministic':
            require(marker['index_sha256']=={Path(r['source']).parent.name:r['sha256'] for r in entries}, group)
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(verify, entries))
        items = [item for r in entries for item in retiring(r)]
        for name, sha, size in items:
            require(name not in original, name)
            original[name] = (sha, size)
        require(len(items)==receipt['originals_held'] and sum(v[2] for v in items)==receipt['original_bytes'], group)
        groups[group] = dict(files=len(items), original_bytes=receipt['original_bytes'],
                             replacement_bytes=receipt['stored_bytes'],
                             manifest_sha256=digest((DEST/(group+'.manifest.json.gz')).read_bytes()))
        print(now(), group, 'published hashes passed', flush=True)
    require(len(original)==263905, 'incomplete inventory')
    precision = json.loads((RUN/'validation/precision.json').read_bytes())
    require(len(precision['sha256'])==6, 'tree inventory')
    for name, sha in precision['sha256'].items():
        require(digest((STORE/name).read_bytes())==sha, name)
    return original, groups


def retire(original, groups):
    checkpoint = DEST/'retirement.json'
    key = digest(encode(groups))
    resumed = checkpoint.exists()
    if resumed:
        require(read('retirement')['publication']==key, 'publication changed')
    require(BACKUP.resolve()==BACKUP and BACKUP.parent==DEST, BACKUP)
    pending = []
    if BACKUP.exists():
        for name, st in inventory(BACKUP):
            rel = os.path.relpath(name, BACKUP)
            require(rel in original and st.st_size==original[rel][1] and st.st_nlink==1, name)
            pending.append((name, st.st_ino, st.st_mtime_ns))
    require(resumed or len(pending)==len(original), 'missing rollback files')
    state('retirement', state='verified', publication=key, pending=len(pending))
    last = time.monotonic()
    for i, (name, ino, mtime) in enumerate(pending, 1):
        st = os.lstat(name)
        require(st.st_ino==ino and st.st_mtime_ns==mtime and st.st_nlink==1, name)
        os.unlink(name)
        if time.monotonic()-last>18:
            state('retirement',state='retiring',publication=key,pending=len(pending)-i)
            last = time.monotonic()
    receipts = DEST/'receipts'
    if receipts.exists():
        for name, _ in inventory(receipts):
            path = Path(name)
            require(path.parent.parent==receipts and path.parent.name in ALL and
                    re.fullmatch('[a-f0-9]{64}[.]json',path.name), path)
            path.unlink()
    for root in (BACKUP, WORK, receipts):
        for directory, _, _ in os.walk(root, topdown=False):
            os.rmdir(directory)
        require(not root.exists(), root)
    state('retirement',state='done',publication=key,pending=0)


def size():
    total = files = 0
    for scope in (RUNS, ROOT/'results'):
        for topic in ('rollout','search','attribution','intervention'):
            for directory, _, names in os.walk(scope/topic):
                for name in names:
                    total += os.lstat(os.path.join(directory,name)).st_size
                    files += 1
    return total, files


def main(commit):
    if (DEST/'validation.json').exists() and read('validation')['state']=='completed':
        print('Already completed')
        return
    checks = {k:read(k) for k in ('core_audit','attribution_audit','preservation','browser')}
    require(all(r['state']=='passed' for r in checks.values()), 'incomplete audit')
    original, groups = publication()
    before = checks['preservation']['before_bytes']
    after, files = size()
    delta = sum(v['original_bytes']-v['replacement_bytes'] for v in groups.values())
    require(abs(before-after-delta)<1024**2, 'size mismatch')
    report = dict(timestamp=now(), state='ready', scope=checks['preservation']['scope'],
                  before_bytes=before, after_bytes=after, released_logical_bytes=before-after,
                  files_after=files, retired_files=len(original), conversions=groups, checks=checks,
                  notes=['Retained full-vocabulary entropy and selected probabilities. Unretained token probabilities are unavailable.',
                         'Search JSON and original attribution gzip bytes restored losslessly. RGB frames unchanged.',
                         'Historical file references and hashes in prior reports describe the original capture.'])
    if commit:
        retire(original, groups)
        require(size()==(after,files),'post-retirement inventory changed')
        report.update(timestamp=now(),state='completed')
    atomic(DEST/'validation.json',(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    print(report['state'],before,after,files)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--retire-verified-backups',action='store_true')
    args = parser.parse_args()
    with (DEST/'publication.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        main(args.retire_verified_backups)
