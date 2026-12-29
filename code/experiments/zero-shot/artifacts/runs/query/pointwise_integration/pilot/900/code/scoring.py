"""Reparse original model output at evaluation time, keeping EOS as metadata."""
from study import *
from deterministic_rollout300 import time_matches
from collections import Counter
RULE='readable_interval'
def score_fields(raw,eos):
    parsed=parse(raw)
    ok=bool(parsed and parsed['positive'] and math.isfinite(parsed['end']))
    return dict(valid=ok,pair=[parsed['start'],parsed['end']] if ok else None,
                eos=eos,format=parsed and parsed['format'],parse_ok=parsed is not None)
def evaluated(record):
    item=score_fields(record['raw'],record['eos'])
    if record.get('scoring')==RULE or record['eos']:
        assert all(item[k]==record[k] for k in item)
    else:
        assert record['eos'] is False and record['pair'] is None and record['valid'] is False
    return dict(record,**item,scoring=RULE)
def rescore(final=False):
    counts=collections.defaultdict(Counter)
    restored={}
    for p in (A/'checkpoints').glob('*/*.json'):
        rec=read(p);r=evaluated(rec);k=p.stem;m=p.parent.name
        assert m==r['method'] and k==r['sample_key'] and r['config']==digest(CONFIG)
        counts[m]['total']+=1
        counts[m]['parsed']+=int(r['parse_ok'])
        counts[m]['valid']+=int(r['valid'])
        if not r['eos']:
            counts[m]['without_eos']+=1
            if r['valid']:
                counts[m]['readable_without_eos']+=1
                if rec['pair'] is None:restored.setdefault(k,{})[m]=r['pair']
    totals=sum(counts.values(),Counter())
    if final:assert totals['total']==17100
    # Compact lookup for the live viewer. Raw generation checkpoints stay immutable.
    write(A/'web/readable.json',restored)
    smoke=[evaluated(read(p)) for p in (VALID/'smoke_1').glob('*/*.json')]
    check=read(VALID/'batch_single.json')
    pairs=[]
    for item in check['rows']:
        k,m=item['sample_key'],item['method']
        b,s=[evaluated(read(VALID/g/m/(k+'.json')))['pair'] for g in ('smoke_1','single')]
        pairs.append(dict(key=k,method=m,batch=b,single=s,different=b!=s))
    result=dict(scoring=RULE,as_of=stamp(),final=final,totals=totals,by_method=dict(counts),
        restored_prechange=sum(len(r) for r in restored.values()),smoke_valid=sum(r['valid'] for r in smoke),
        smoke_n=len(smoke),smoke_readable_without_eos=sum(not r['eos'] and r['valid'] for r in smoke),
        batch_different=sum(r['different'] for r in pairs),batch_n=len(pairs),batch_pairs=pairs)
    write(VALID/'rescoring.json',result)
    write(META/'scoring.json',dict(rule=RULE,requires_eos=False,source='user revision, same greedy parser, positive finite interval',
        checkpoint_policy='stored raw text is canonical; legacy interval fields are recomputed, checkpoints are never overwritten',
        max_new_tokens=512,parser_sha256=sha(Z/'_lib/deterministic_rollout300.py'),scoring_sha256=sha(CODE/'scoring.py')))
    print('Scoring',totals,'restored',result['restored_prechange'],'smoke',result['smoke_valid'],'batch_different',result['batch_different'],flush=True)
    return result
if __name__=='__main__':rescore()

