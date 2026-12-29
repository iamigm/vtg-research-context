"""Preflight on actual smoke data, entirely in a temporary validation directory."""
import analysis as an
from study import *
from preflight import sample
import tempfile
import reporting as rr
from collections import Counter
rows,rec,s,c,values=sample()
assert len(rows)==20
with tempfile.TemporaryDirectory(dir=VALID) as temp:
    folder=Path(temp)
    an.ANS=folder
    an.write_csv(rec)
    audit=an.audit(rows,s)
    cost=an.compute(rows,rec,partial=True)
    cfg=read(VALID/'smoke_1.json')
    preds=[read(f) for f in (VALID/'single').glob('*/*.json')]
    diff=sum(r['pair']!=read(VALID/'smoke_1'/r['method']/(r['sample_key']+'.json'))['pair'] for r in preds)
    checks=dict(time=stamp(),sample='smoke only',real_csv_rows=audit['answers'],groups=audit['groups_checked'],
                frame_and_token_math=True,queries=len(rows),single_rows=len(preds),different=diff)
    if (VALID/'batch_single.json').is_file():
        b=read(VALID/'batch_single.json')
        appendix=rr.appendix(rows,s,values,cost,cfg,b)
        assert 'GPU' in appendix
        checks['appendix']=True
    report=rr.overview(rows,rec,s,c,values)
    assert all(x in report for x in METHODS)
    assert report.count('![')==6
    checks['report']=True
    assert len(c['primary'])==6
    assert sum(r['input_tokens'] for m in rec.values() for r in m)==cost['stages']['smoke_1']['input_tokens']
    assert round(sum(r['computed_input_tokens'] for m in rec.values() for r in m))==sum(json.loads(l).get('prefix',0) for l in open(COST/'events.jsonl') if json.loads(l).get('stage')=='smoke_1')+sum(read(f)['suffix_tokens'] for f in (VALID/'smoke_1').glob('*/*.json'))
    print(checks)
    write(VALID/'export_preflight.json',checks)
