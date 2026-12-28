"""Greedy evaluation without annotation access, then a separate sealed scoring pass."""
from .core import *
import argparse,fcntl,subprocess

PRED=RUN/'predictions'
ARMS=('A','B')
TEST=('initial','uniform','untrained',*ARMS)

def adapter(arm,epoch):
    return RUN/'adapters'/arm/f'epoch_{epoch}'/'adapter_model.safetensors'

def training_gate():
    cfg=check_inputs()
    smoke=read(VALID/'smoke.json')
    assert smoke['passed'] and smoke['code']==signature()
    trained={}
    for arm in ARMS:
        folder=RUN/'training'/arm
        info=read(folder/'complete.json')
        assert info['arm']==arm and info['steps']==320 and info['epochs']==5
        assert info['initial_sha256']==sha(BASE) and info['order_sha256']==sha(ORDER)
        assert info['groups_sha256']==sha(folder/'groups.jsonl') and info['code']==signature()
        assert not info['access']['denied'] and bool(info['access']['train_annotation_opens'])==(arm=='B')
        for ep in range(1,6):
            assert info['checkpoints'][str(ep)]==sha(adapter(arm,ep))
        trained[arm]=info
    for i in range(4):
        assert read(VALID/f'first_A_{i}.json')==read(VALID/f'first_B_{i}.json')
    return cfg,trained

def target(scope,method,ep=5):
    return f'val/{method}/epoch_{ep}' if scope=='val' else 'test/'+method

def plan():
    for ep in range(1,6):
        for arm in ARMS:yield 'val',arm,ep
    for name in TEST:yield 'test',name,5

def capture(model,vid,scope,method,epoch):
    from .engine import sync,trace_meta
    s=vid.sample
    start=sync()
    if method in ('initial','uniform'):
        initial,imeta,ini_sec=model.baseline(vid)
        if method=='initial':result,obs=initial,imeta
        else:result,obs,_=model.baseline(vid,'U')
        art=dict(observation=trace_meta(obs),final=result,request=None)
    else:
        group,x=model.rollout(vid,seed=42,greedy=True)
        assert len(group['rollouts'])==1
        initial=group['initial']
        art=group['rollouts'][0]
        art.update(policy_input=group['policy_input'],timing=group['timing'])
    return dict(sample_key=s['sample_key'],video_id=s['video_id'],query=s['query'],duration=s['D'],
                method=method,scope=scope,epoch=epoch if method in ARMS else 0,
                initial_sha256=digest(initial),seconds=sync()-start,**art)

def eval_lock():
    lock=(RUN/'logs/evaluation.lock').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX)
    return lock

def checkpoint(method,ep,cfg):
    path=adapter(method,ep)
    info=read(path.parent/'checkpoint.json')
    assert info['config']==digest(cfg) and info['code']==signature()
    assert info['step']==ep*64 and info['epoch']==ep and sha(path)==info['weights']
    return info['weights']

def policy_manifest(cfg,trained):
    return dict(split_sha256=cfg['split_sha256'],code=signature(),eval_code=sha(Path(__file__)),
        order_sha256=sha(ORDER),initial=sha(BASE),weights={k:v['checkpoints'] for k,v in trained.items()},
        selection='epoch_5',rollouts=1,greedy=True,test_methods=list(TEST))

def jobs(scope,split,rank,count,early=False):
    for part,method,ep in plan():
        if part!=scope:continue
        if early and not (adapter(method,ep).parent/'checkpoint.json').exists():continue
        name=target(scope,method,ep)
        todo=[s for s in split[scope][rank::count] if not (PRED/name/(s['sample_key']+'.json')).exists()]
        if todo:yield method,ep,name,todo

def worker(scope,rank,count,early=False):
    assert 0<=rank<count<=2 and scope in ('val','test')
    audit=guard('inference','prefetch' if early else 'generate')
    if early:
        assert scope=='val' and count==1
        if (META/'policies_frozen.json').exists():return
        cfg=check_inputs()
        smoke=read(VALID/'smoke.json')
        assert smoke['passed'] and smoke['code']==signature()
        for i in range(4):assert read(VALID/f'first_A_{i}.json')==read(VALID/f'first_B_{i}.json')
    else:
        cfg,trained=training_gate()
        assert read(META/'policies_frozen.json')==policy_manifest(cfg,trained)
        if scope=='test':
            gate=read(META/'evaluation_lock.json')
            assert gate['config_sha256']==sha(META/'policies_frozen.json') and gate['epoch']==5
            assert len(gate['val'])==960 and all(sha(RUN/p)==h for p,h in gate['val'].items())
    split=public_split()
    from . import engine
    torch=engine.torch
    start=time.monotonic()
    def progress(event,**info):
        log(event,pid=os.getpid(),scope=scope,rank=rank,workers=count,early=early,**info)
    # Keep the active trainer's progress.json separate from validation progress.
    engine.stage=progress
    limit=42 if early else (52 if count==2 else 110)
    if early and torch.cuda.mem_get_info()[0]<58*2**30:
        progress('validation deferred',reason='free VRAM below 58 GiB')
        return
    torch.cuda.set_per_process_memory_fraction(min(1.,limit*2**30/torch.cuda.get_device_properties(0).total_memory))
    model=None
    processed=0
    for method,ep,name,todo in jobs(scope,split,rank,count,early):
        if early and (RUN/'training/B/complete.json').exists():break
        if model is None:model=engine.Model()
        weights=sha(BASE)
        if method in ARMS:
            weights=checkpoint(method,ep,cfg)
            if not early:assert weights==trained[method]['checkpoints'][str(ep)]
            model.reset(adapter(method,ep))
        elif method=='untrained':model.reset()
        for j,sample in enumerate(todo,1):
            if early and (RUN/'training/B/complete.json').exists():break
            dst=PRED/name/(sample['sample_key']+'.json')
            assert not dst.exists()
            row=capture(model,model.prepare(sample),scope,method,ep)
            assert not audit['denied'] and not audit['train_annotation_opens']
            row.update(weights_sha256=weights,eval_code=sha(Path(__file__)),split_sha256=cfg['split_sha256'])
            save(dst,row)
            processed+=1
            if j==1 or j%8==0 or j==len(todo):
                progress('greedy evaluation',condition=name,done=j,total=len(todo),processed=processed,
                  peak_gib=torch.cuda.max_memory_allocated()/2**30,free_gib=torch.cuda.mem_get_info()[0]/2**30,
                  elapsed_seconds=time.monotonic()-start)
    progress('worker finished',processed=processed,audit=audit,elapsed_seconds=time.monotonic()-start,
             peak_gib=torch.cuda.max_memory_allocated()/2**30)

def dispatch(scope,split,lock):
    if not any(jobs(scope,split,0,1)):return
    free=int(subprocess.check_output(['nvidia-smi','-i','0','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True))
    count=2 if free>=116*1024 else 1
    for n in ([2,1] if count==2 else [1]):
        stage('evaluation dispatch',scope=scope,workers=n,free_mib=free)
        children=[]
        try:
            for rank in range(n):
                if any(jobs(scope,split,rank,n)):
                    children.append(subprocess.Popen([sys.executable,'-B','-m','voi.evaluate','worker',scope,
                        str(rank),str(n)],pass_fds=(lock.fileno(),)))
        finally:
            codes=[child.wait() for child in children]
        if not any(codes):return
        stage('evaluation worker error',scope=scope,workers=n,codes=codes)
    raise RuntimeError('Evaluation failed, saved predictions retained')

def generate():
    with eval_lock() as lock:
        if (META/'predictions_frozen.json').exists():return
        audit=guard('inference','generate')
        cfg,trained=training_gate()
        split=public_split()
        frozen=policy_manifest(cfg,trained)
        fixed(META/'policies_frozen.json',frozen)
        files={};cache={}
        for scope in ('val','test'):
            if scope=='test':
                assert len(files)==960
                fixed(META/'evaluation_lock.json',dict(config_sha256=sha(META/'policies_frozen.json'),
                    run_id=cfg['run_id'],epoch=5,split_sha256=cfg['split_sha256'],val=files.copy()))
            dispatch(scope,split,lock)
            for part,method,ep in plan():
                if part!=scope:continue
                name=target(scope,method,ep)
                expected=trained[method]['checkpoints'][str(ep)] if method in ARMS else frozen['initial']
                for s in split[scope]:
                    key=s['sample_key']
                    dst=PRED/name/(key+'.json')
                    base=RUN/'cache/grounder'/key/'B.json'
                    record=read(dst)
                    assert (record['sample_key'],record['method'],record['scope'])==(key,method,scope)
                    assert record['epoch']==(ep if method in ARMS else 0)
                    assert record['weights_sha256']==expected and record['eval_code']==frozen['eval_code']
                    assert record['split_sha256']==cfg['split_sha256']
                    assert record['initial_sha256']==read(base)['sha256']
                    files[str(dst.relative_to(RUN))]=sha(dst)
                    cache[str(base.relative_to(RUN))]=sha(base)
                stage('greedy evaluation verified',condition=name,done=len(split[scope]))
        assert len(files)==96*10+256*5 and len(cache)==352 and not audit['denied']
        fixed(META/'predictions_frozen.json',dict(files=files,initial=cache,audit=audit,
            evaluation_lock_sha256=sha(META/'evaluation_lock.json'),split_sha256=cfg['split_sha256']))
        stage('predictions sealed',records=len(files))

def scoring_row(raw,initial,gt):
    from .answers import tiou,check_entropy
    f=raw['final'];m=raw['observation']
    assert raw['initial_sha256']==digest(initial)
    assert abs(check_entropy(f)-f['H'])<2e-6 and abs(check_entropy(initial)-initial['H'])<2e-6
    assert raw['sample_key']==m['sample_key'] and raw['video_id']==m['video_id']
    result={k:raw[k] for k in ('sample_key','video_id','query','duration','seconds','method','scope','epoch')}
    result.update({k:m[k] for k in ('input_hash','frame_ids','source_pts','added','centers','time_strings','hw','visual_tokens','input_tokens')})
    result.update({k:f[k] for k in ('interval','failure','eos','answer','H','ids')})
    result.update(gt=gt,iou=tiou(f,gt),initial_iou=tiou(initial,gt),initial_H=initial['H'],
                  timestamps=raw['request']['timestamps'] if raw['request'] else [],
                  requested_pairs=m.get('requested_pairs',[]))
    return result

def score():
    if (META/'scored.json').exists():return
    cfg,trained=training_gate()
    freeze=read(META/'predictions_frozen.json')
    assert freeze['evaluation_lock_sha256']==sha(META/'evaluation_lock.json')
    assert freeze['split_sha256']==cfg['split_sha256']
    assert len(freeze['files'])==2240 and len(freeze['initial'])==352
    for f,h in {**freeze['files'],**freeze['initial']}.items():assert sha(RUN/f)==h
    split=public_split()
    labels={s:allowed_labels(s) for s in ('val','test')}
    outputs={}
    for scope,method,epoch in plan():
        name=target(scope,method,epoch)
        rows=[]
        for s in split[scope]:
            key=s['sample_key']
            path=PRED/name/(key+'.json')
            assert str(path.relative_to(RUN)) in freeze['files']
            raw=read(path)
            assert (raw['query'],raw['video_id'],raw['sample_key'])==(s['query'],s['video_id'],key)
            initial=read(RUN/'cache/grounder'/key/'B.json')['answer']
            rows.append(scoring_row(raw,initial,labels[scope][key]))
        dst=RUN/'evaluation'/(name+'.jsonl')
        write(dst,''.join(encode(row)+'\n' for row in rows))
        outputs[str(dst.relative_to(RUN))]=sha(dst)
    for arm in ARMS:
        for f in ['groups.jsonl','updates.jsonl','complete.json']:
            key=f'training/{arm}/{f}'
            outputs[key]=sha(RUN/key)
    save(META/'scored.json',dict(complete=True,at=stamp(),run_id=cfg['run_id'],outputs=outputs,
        predictions_sha256=sha(META/'predictions_frozen.json'),test_reused=True,
        gpu_seconds={arm:t['seconds'] for arm,t in trained.items()},
        peak_gib={arm:t['peak_gib'] for arm,t in trained.items()},
        elapsed_seconds=time.time()-read(META/'started.json')['timestamp']))
    stage('fixed Test scored',queries=256,methods=TEST)

if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('phase',choices=('generate','score','prefetch','worker'))
    arg.add_argument('scope',nargs='?',choices=('val','test'))
    arg.add_argument('rank',nargs='?',type=int)
    arg.add_argument('count',nargs='?',type=int)
    args=arg.parse_args()
    if args.phase=='generate':generate()
    elif args.phase=='score':score()
    elif args.phase=='prefetch':
        with eval_lock():worker('val',0,1,early=True)
    else:worker(args.scope,args.rank,args.count)
