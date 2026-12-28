"""Val-only checkpoint comparisons. The publisher holds the shared publication lock."""
import csv
import math
from urllib.parse import urljoin, urlencode

import publish as shared
from provenance import ROOT, SHARED, read, save, sha, digest, write, encode
from image_reasoning.statistics_report import scored
from .core import ARMS, MANIFEST, META, OUT, RUN, group_path, checkpoint
from .view import BASE, BOARD, REGISTRY, IDS, check, projection

INTERIM = RUN.parent/'96'
FORMAT = 'frozen_reasoner_val'
NAMES = {'B':'Pre-observation · 가설 검증'}
KEYS = {'B':'pre'}


def identity(arm, epoch):
    check(arm in KEYS and type(epoch) is int and epoch==0, 'unknown Val checkpoint')
    return f'frozen-{KEYS[arm]}-val-epoch-{epoch}'


def comparison_path(arm, epoch):
    return INTERIM/'web/comparison/val'/(identity(arm,epoch)+'.jsonl')


def interim_projection(group):
    arm, epoch = group['arm'], group['epoch']
    row = projection(group, arm)
    # Pin pilot/96 explicitly so saved sample links remain valid after Test publication.
    detail = shared.href(OUT.parent.parent/'viewer.html', BOARD)+'?view=pilot%2F96%2Fdetail.html'
    left, right = ('A0', arm+str(epoch)) if arm!='A' or epoch else ('A0','B0')
    row['trajectory'] = detail+'#'+urlencode(dict(sample=group['sample_key'],split='val',left=left,right=right))
    return row


def verified_rows(arm, epoch, samples):
    """Yield only complete Val groups bound to the exact checkpoint, recipe and cohort."""
    cfg = read(META/'run.json')
    check(sha(MANIFEST)==cfg['split_sha256'], 'different split')
    header = read(group_path('val',arm,epoch,'x').parent.parent/'complete.json')
    keys = [s['sample_key'] for s in samples]
    check(len(samples)==len(set(keys))==header['queries']==cfg['val']==96, 'incomplete Val')
    check(keys==[s['sample_key'] for s in read(MANIFEST)['val']] and
          set(keys)==set(header['groups']), 'Val subset or order changed')
    check((header['arm'],header['split'],header['epoch'])==(arm,'val',epoch) and
          header['config_sha256']==digest(cfg) and header['weights_sha256']==sha(checkpoint(arm,epoch)),
          'Val header or weights changed')
    scores = []
    for key, sample in zip(keys, samples, strict=True):
        path = group_path('val',arm,epoch,key)
        check(sha(path)==header['groups'][key], 'changed Val group '+key)
        group = read(path)
        check((group['arm'],group['split'],group['epoch'],group['sample_key'])==(arm,'val',epoch,key)
              and len(group['rollouts'])==1 and len(group['rollouts'][0]['rounds'])==3
              and all(group[k]==header[k] for k in ('config_sha256','weights_sha256')), 'wrong Val group '+key)
        shared._match(group,sample)
        row = interim_projection(group)
        scores.append(scored(row,row['gt']))
        yield row
    check(math.isclose(math.fsum(scores)/len(scores),header['miou'],abs_tol=1e-12)
          and all(sum(s>=t for s in scores)/len(scores)==header['recall'][str(t)] for t in (.3,.5,.7)),
          'Val metric disagreement')


def checked_projection(item, scope, samples, folder):
    """Recheck the JSONL used by the browser against the original 96 trajectories."""
    arm, epoch = item['method'], item['epoch']
    check(scope=='val' and set(item['splits'])=={'val'} and folder.resolve()==RUN.resolve()
          and item['id']==identity(arm,epoch), 'invalid interim registration')
    path = comparison_path(arm,epoch)
    check(sha(path)==item['splits']['val'], 'Val comparison digest changed')
    values = {}
    for row, expected in zip(shared.lines(path),verified_rows(arm,epoch,samples),strict=True):
        check(row==expected,'changed Val projection '+expected['sample_key'])
        values[row['sample_key']] = row['iou']
    return path,values


def remove_interim(registry, run_id):
    """Only this run's temporary Val entries are superseded by the final methods."""
    registry['methods'][:] = [m for m in registry['methods'] if not (
        m.get('format')==FORMAT and m.get('run_id')==run_id and
        m['run']==RUN.relative_to(ROOT).as_posix() and set(m['splits'])=={'val'})]


def register(split, available):
    """Called under the same lock and rollback boundary as the family publication."""
    registry = read(REGISTRY)
    run_id = read(META/'run.json')['run_id']
    check(not any(m['id'] in IDS.values() for m in registry['methods']), 'final comparison already published')
    previous = read(BASE/'web/registry.json')['test']
    remove_interim(registry,run_id)
    entries = []
    # Only the previously published hypothesis check remains available.
    for arm in ('B',):
        for epoch in sorted(available['val'].get(arm,[])):
            path = comparison_path(arm,epoch)
            write(path,''.join(encode(row)+'\n' for row in verified_rows(arm,epoch,split['val'])))
            stage = f'epoch {epoch}' if epoch else '학습 전'
            entries.append(dict(id=identity(arm,epoch),label=f'{NAMES[arm]} · Val {stage}',
                                run=RUN.relative_to(ROOT).as_posix(),run_id=run_id,format=FORMAT,
                                method=arm,epoch=epoch,control=False,splits=dict(val=sha(path))))
    check(entries and len({e['id'] for e in entries})==len(entries),'missing or repeated Val methods')
    registry['methods'].extend(entries)
    save(REGISTRY,registry)
    bundle,_ = shared.render(BASE,BOARD,split)
    check(bundle['test']==previous,'existing Test changed during Val publication')
    return bundle,entries


def check_board(browser, bundle, entries):
    """Verify sample navigation, all directed comparisons, exact deltas and CSV order."""
    from baseline_validate import fits
    page = browser.new_page(viewport={'width':1380,'height':1024})
    errors = []
    page.on('pageerror', lambda e:errors.append(str(e)))
    try:
        val = bundle['val']
        new = {e['id'] for e in entries}
        ids = {m['id'] for m in val['methods']}
        check(new<=ids and new.isdisjoint(m['id'] for m in bundle['test']['methods']), 'scope leakage')
        target = entries[-1]['id']
        url = urljoin(shared.BASE,(BOARD.parent.parent/'viewer.html').relative_to(SHARED).as_posix())
        page.goto(url+'#ref=B&vs='+target+'&split=val')
        frame = page.frame_locator('#detail-frame')
        frame.locator('body[data-split="val"] #board[data-pair="B/'+target+'"]').wait_for()
        frame.locator('#observation[data-ready] .rgb-grid canvas').nth(3).wait_for()
        fits(frame)
        link = frame.locator('#observation a[href*="image-reasoning-frozen/viewer.html"]')
        check(link.count()==1 and 'pilot%2F96%2Fdetail.html' in link.get_attribute('href'), 'interim trajectory')
        pairs = [x for x in val['pairs'] if x['left'] in new or x['right'] in new]
        expected = len(ids)*(len(ids)-1)-(len(ids)-len(new))*(len(ids)-len(new)-1)
        check(len(pairs)==expected and all(p['n']==96 for p in pairs),'incomplete Val comparisons')
        total = frame.locator('body').evaluate("""(body,pairs)=>{
          for(const {left,right,delta,n} of pairs){
            changePair(byId(left),byId(right));
            const actual=[...document.querySelectorAll('#scores tbody tr:last-child td')].map(e=>e.textContent);
            if(JSON.stringify(actual)!==JSON.stringify(delta)||document.querySelectorAll('.sample').length!==n)
              throw Error('incorrect comparison '+left+' / '+right);
          }return pairs.length;
        }""", pairs)
        with page.expect_download() as download:
            frame.locator('#export').click()
        with download.value.path().open(encoding='utf-8-sig',newline='') as stream:
            rows = list(csv.DictReader(stream))
        check([r['sample_key'] for r in rows]==val['order'] and all(r['split']=='val' for r in rows), 'CSV samples')
        check(not errors,errors)
        return dict(val=total,queries=len(rows),test_unchanged=True)
    finally:
        page.close()
