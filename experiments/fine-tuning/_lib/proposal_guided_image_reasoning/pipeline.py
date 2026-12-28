"""Single-GPU proposal pass and measured launch configuration. No training on profile data."""
import time,random,json,math,gc,statistics,sys
from functools import lru_cache
from .core import *
from voi.core import OLD

def announce(reason,**data):
    append(RUN/'logs/publication.jsonl',dict(time=stamp(),reason=reason,**data))

def notify_sample(path):
    save(META/'latest_sample.json',dict(path=str(path.relative_to(RUN)),time=stamp()))

def samples16(split):
    bylen=sorted(split['train'],key=lambda a:(a['D'],a['sample_key']))
    return [bylen[i*17] for i in range(16)]

def smoke_samples(split):
    return [split['train'][0],samples16(split)[-1]]

def verify_identity(d):
    p=read(COM/'protocol.json')
    assert sha(MANIFEST)==p['split'] and verify_model()['sha256']==p['model']
    verify_code(p['code'])
    order(d)
    import torch
    assert torch.cuda.device_count()==1 and 'H200' in torch.cuda.get_device_name(0)
    schedule(d)
    return {'split':sha(MANIFEST),'model':p['model'],'spec':sha(META/'spec.md'),'seed':42,
            'branch_code':{k:sha(MOD/k) for k in ['branch.py','proposals.py','vision.py']},
            'gpu':torch.cuda.get_device_name(0),'revision':REV,'initial':sha(BASE)}

@lru_cache(None)
def baseline(scope):
    if scope=='test':assert (META/'selection.json').is_file()
    data={}
    for x in map(json.loads,(OLD/'evaluation'/scope/'responses.jsonl').read_text().splitlines()):
        if x['tag']=='Base' and x['condition'] in ('B','U'):
            data[x['sample_key'],x['condition']]=x
    assert len(data)==2*len(keys(scope)),(scope,len(data))
    return data

def checkinitial(row,scope):
    s=baseline(scope)[row['sample_key'],'B']
    assert s['video_id']==row['video_id'] and s['query']==row['query']
    return {'identical_greedy':s['ids']==row['initial']['ids'],
            'reference_confidence':s.get('confidence'),'reference_iou':s['iou']}

def annotate(row,s,scope,gt,identity):
    from .proposals import analyze
    assert row['sample_key']==s['sample_key'] and row['video_id']==s['video_id']
    row.update(gt=gt,split=scope,source_fps=s['source_fps'],provenance=digest(identity))
    row['analysis']=analyze(row,gt)
    row['reference']=checkinitial(row,scope)
    row['initial']['iou']=next(iter(row['analysis'].values()))['initial_iou']
    return row

def release(model):
    import torch
    model.bank.clear()
    gc.collect()
    torch.cuda.empty_cache()

def tune(model,split,identity):
    from . import branch
    import torch
    samples=smoke_samples(split)
    proof=VALID/'branch_smoke.json'
    if proof.exists():
        x=read(proof)
        assert x['passed'] and x['identity']==identity
        return x['selected']
    trials=[]
    for i,s in enumerate(samples):
        stage('Phase 1 smoke',index=i+1,key=s['sample_key'],duration=s['D'])
        row=branch.run(model,s,microbatch=8,smoke=True)
        row=annotate(row,s,'train',allowed_labels('train')[s['sample_key']],identity)
        save(VALID/f'branch_smoke_{i}.json',row)
        assert row['reference']['identical_greedy'],row['reference']
        if row.get('confidence') is not None:
            assert abs(row['confidence']-row['reference']['reference_confidence'])<1e-4
        stage('greedy and branch smoke verified',key=s['sample_key'],initial=row['initial']['answer'],
              confidence=row.get('confidence'),peak_gib=row['peak_gib'])
    for b in (8,16,40):
        ok=True
        metrics=[]
        for i,s in enumerate(samples):
            try:
                r=branch.run(model,s,microbatch=b)
                proof_row=read(VALID/f'branch_smoke_{i}.json')
                assert r['initial']['ids']==proof_row['initial']['ids']
                metrics.append(dict(key=s['sample_key'],seconds=r['timing']['total'],peak_gib=r['peak_gib'],
                                    actual=r['actual_microbatch'],tokens=r['tokens'],forwards=r['forwards'],
                                    same_selections=all(c['proposals']==proof_row['conditions'][k]['proposals'] for k,c in r['conditions'].items())))
                save(VALID/f'branch_batch_{b}_{i}.json',r)
            except torch.cuda.OutOfMemoryError:
                ok=False
                break
        if not ok:release(model)
        limit=.90*torch.cuda.get_device_properties(0).total_memory/2**30
        ok=ok and all(m['peak_gib']<limit for m in metrics)
        trials.append(dict(batch=b,safe=ok,metrics=metrics,seconds=sum(m['seconds'] for m in metrics)))
        stage('branch batch benchmark',**trials[-1])
    best=min((r for r in trials if r['safe']),key=lambda r:r['seconds'])['batch']
    save(proof,dict(passed=True,at=stamp(),identity=identity,trials=trials,selected=best))
    stage('Phase 1 smoke passed',microbatch=best)
    return best

def collect(model,s,split,gt,identity,b,ks=KS,profile=False):
    import torch
    from . import branch
    path=branch_path(split,s['sample_key'])
    if path.exists():
        row=read(path)
        assert row['provenance']==digest(identity) and row['gt']==gt and row['split']==split
        assert sorted(map(int,row['conditions']))==list(ks)
        assert not profile or 'independent' in row
        return row
    while True:
        try:
            row=branch.run(model,s,ks=ks,microbatch=b,profile=profile)
            break
        except torch.cuda.OutOfMemoryError:
            if b==1:raise
            b=max(1,b//2)
            stage('branch OOM retry',key=s['sample_key'],microbatch=b)
        release(model)
    row=annotate(row,s,split,gt,identity)
    save(path,row)
    notify_sample(path)
    return row

COUNTERS=['tokens','forwards','branch_tokens','branch_forwards','kv_reused_tokens','peak_gib']
def profile(model,split,identity,b):
    target=META/'profile.json'
    if target.exists():
        obj=read(target)
        assert obj['identity']==identity
        return obj
    rows=[]
    gt=allowed_labels('train')
    for i,s in enumerate(samples16(split)):
        r=collect(model,s,'train',gt[s['sample_key']],identity,b,profile=True)
        def stats(v):
            return dict(**{k:v.get(k) for k in COUNTERS},**v['timing'])
        rows.append(dict(key=s['sample_key'],duration=s['D'],shared=stats(r),
                         separate={k:stats(x) for k,x in r['independent'].items()}))
        stage('length-stratified profiling',done=i+1,total=16,key=s['sample_key'],seconds=r['timing']['total'],
              peak_gib=r['peak_gib'],forwards=r['forwards'])
    avg={k:{field:statistics.mean(r['separate'][k][field] for r in rows if r['separate'][k].get(field)!=None)
            for field,v in rows[0]['separate'][k].items() if isinstance(v,(float,int))}
            for k in map(str,KS)}
    obj=dict(rows=rows,identity=identity,branch_batch=b,independent=avg,
             union_seconds=sum(r['shared']['total'] for r in rows),
             separate_seconds=sum(x['total'] for r in rows for x in r['separate'].values()))
    save(target,obj)
    stage('Phase 1 profiling complete',branch_batch=b,union_seconds=obj['union_seconds'],separate_seconds=obj['separate_seconds'])
    announce('profile')
    return obj

def generate(model,split,scope,identity,b,ks=KS):
    if scope=='test':assert (META/'selection.json').exists() and len(ks)==1
    seal=META/f'proposals_{scope}.json'
    samples=split[scope]
    if seal.exists():
        obj=read(seal)
        assert obj['identity']==identity and obj['ks']==list(ks)
        assert obj['hashes']=={s['sample_key']:sha(branch_path(scope,s['sample_key'])) for s in samples}
        return
    gt=allowed_labels(scope)
    existing=[s for s in samples if branch_path(scope,s['sample_key']).exists()]
    pending=[s for s in samples if not branch_path(scope,s['sample_key']).exists()]
    hashes={}
    start=time.monotonic()
    for i,s in enumerate(existing+pending,1):
        k=s['sample_key']
        if i>=len(existing) and i<len(samples):model.prefetch((existing+pending)[i:i+2])
        row=collect(model,s,scope,gt[k],identity,b,ks)
        hashes[k]=sha(branch_path(scope,k))
        if i>len(existing) and (i%4==0 or i==len(existing)+1):
            stage('proposal query',split=scope,done=i,total=len(samples),sample=k,
                  seconds=row['timing']['total'],peak_gib=row['peak_gib'],
                  throughput_qps=(i-len(existing))/(time.monotonic()-start))
        if i>len(existing) and i%32==0 and i<len(samples):announce('proposals',split=scope,done=i)
    assert len(hashes)==len(samples)
    fixed(seal,dict(identity=identity,hashes=hashes,ks=list(ks)))
    stage('proposals complete',split=scope,queries=len(hashes))
    announce('proposals',split=scope,done=len(samples))

def phase1(model,d,only=False):
    identity=verify_identity(d)
    batch=tune(model,d,identity)
    if only:return
    profile(model,d,identity,batch)
    for scope in ('train','val'):generate(model,d,scope,identity,batch)
    release(model)

@lru_cache(None)
def assignment():
    return read(META/'schedule.json')

@lru_cache(640)
def prepared(scope,key):
    r=read(branch_path(scope,key))
    first={k:r['initial'][k] for k in ('ids','answer','interval','eos','failure','clock') if k in r['initial']}
    return first,{k:v['proposals'] for k,v in r['conditions'].items()}

def request(s,arm,scope,epoch,seed,gt,km=None):
    key=s['sample_key']
    first,p=prepared(scope,key)
    turn=None
    if scope=='train':
        assign=assignment()[key][epoch-1]
        turn=assign['qa_turn']
        km=(8,assign['m'])
    if arm=='A':km=None
    elif not km:km=(8,2)
    props=[] if not km else list(p[str(km[0])][:km[1]])
    random.Random('42:order:'+key).shuffle(props)
    return dict(sample=s,arm=arm,split=scope,epoch=epoch,seed=seed,gt=gt,
                proposals=props,qa_turn=turn,initial=dict(first))

def finish_group(g,req,km=None):
    s=req['sample']
    if g['arm']=='A':k,m=0,0
    elif g['split']=='train':k,m=8,assignment()[s['sample_key']][g['epoch']-1]['m']
    else:k,m=km or (8,2)
    g.update(k=k,m=m,proposals=req['proposals'],qa_turn=req['qa_turn'])
    g.setdefault('wall_seconds',g['seconds'])
    assert len(g['proposals'])<=m and g['initial']['ids']==req['initial']['ids']
    return g

