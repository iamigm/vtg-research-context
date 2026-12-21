"""One ordered train/evaluation run. Immutable per-query rows are also restart markers."""
from core import *
import pilot
import data,mechanism,contextlib,concurrent.futures
from transformers import AutoProcessor

@contextlib.contextmanager
def prefetch(samples):
    # Only one producer touches the auxiliary processor's timestamp callback.
    # GPU execution and tokenizer used for decoding stay on the main thread.
    if not samples:
        yield
        return
    it=iter(samples)
    proc=AutoProcessor.from_pretrained(MODEL,local_files_only=True,do_resize=False)
    with concurrent.futures.ThreadPoolExecutor(1) as pool:
        def advance():
            s=next(it,None)
            if s is not None:return (s['sample_key'],pool.submit(data.prepare,s,proc))
        state=[advance()]
        def get(s,engine):
            key,future=state[0]
            assert s['sample_key']==key,(s['sample_key'],key)
            cpu,d=future.result()
            state[0]=advance()
            return cpu.to('cuda'),d
        prev=pilot.get_data
        pilot.get_data=get
        try:yield
        finally:pilot.get_data=prev

def check_prefix(rows,samples):
    assert [r['sample_key'] for r in rows]==[s['sample_key'] for s in samples[:len(rows)]]
    for r,s in zip(rows,samples):
        if 'duration' in r:assert (r['gt'],r['video_id'],r['query'])==(s['span'][0],s['video_id'],s['query'])

def collect(engine,samples,split):
    path=R/'rollouts'/(split+'.jsonl')
    existing=lines(path)
    check_prefix(existing,samples)
    pending=samples[len(existing):]
    start=time.monotonic()
    with prefetch(pending):
        for n,s in enumerate(pending,1):
            row=pilot.collect_one(engine,s)
            append(path,row)
            if n==1 or n%5==0 or n==len(pending):
                pilot.status('Base '+split,n,len(pending),start,key=s['sample_key'],k=len(row['candidates']),
                             resumed_from=len(existing),peak_gib=row['peak_gib'])
    rows=lines(path)
    check_prefix(rows,samples)
    assert len(rows)==len(samples)
    return rows

def make_train(rows):
    keys=[r['sample_key'] for r in rows if not usable(r)]
    # Seeded common order, at most two sweeps. No replacement within an epoch.
    rng=random.Random(42)
    order=[]
    for i in range(2):
        ids=list(keys)
        rng.shuffle(ids)
        order.extend(ids)
    order=order[:128]
    plan=dict(keys=keys,order=order,steps=math.ceil(len(order)/4),
              videos=len({r['video_id'] for r in rows if not usable(r)}),
              excluded=dict(Counter(usable(r) for r in rows if usable(r))),
              used_unique=len(set(order)),rollouts_sha256=sha(R/'rollouts/train.jsonl'))
    path=R/'metadata/train.json'
    if path.exists():assert read(path)==plan
    else:save(path,plan)
    return plan

def run(engine,split):
    assert read(R/'validation/smoke.json')['passed']
    assert read(R/'validation/frame_check.json')['train_eval_sha_overlap']==0
    train=collect(engine,split['train'],'train')
    ev=collect(engine,split['eval'],'eval')
    plan=make_train(train)
    from stages import finish
    finish(engine,split,train,ev,plan)
