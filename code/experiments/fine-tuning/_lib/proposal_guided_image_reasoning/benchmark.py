"""Use only Train samples, without stepping the optimizer. Freeze sizes for deterministic resumption."""
import torch, math,time
from .core import *
from .pipeline import request,release,announce,smoke_samples,samples16
from .train import validate

def benchmark(model,d,cfg):
    from . import smoke
    p=VALID/'smoke.json'
    if p.exists():
        proof=read(p)
        assert proof['code']==signature() and proof['passed'] and proof['split_sha256']==sha(MANIFEST)
        return
    gt=allowed_labels('train')
    pair=smoke_samples(d)
    x=smoke.run(model,[request(s,'B','train',1+i,42+i,gt[s['sample_key']]) for i,s in enumerate(pair)])
    assert x['passed'] and len(x['checks'])==8
    stage('two-query Phase 2 checks passed',train=x['train_batch_size'],evaluation=x['eval_batch_size'])
    profile=samples16(d)
    limit=.9*torch.cuda.get_device_properties(0).total_memory/2**30
    trials=[]
    for mode in ['train','eval']:
        training=mode=='train'
        sizes=[x['train_batch_size'],4] if training else sorted(set([x['eval_batch_size'],4,8,16]))
        samples=profile[3::4] if training else profile
        reqs=[request(s,'B','train',1,42+i,gt[s['sample_key']]) for i,s in enumerate(samples)]
        if not training:
            for r in reqs:r.update(split='greedy',qa_turn=None)
        for n in sizes:
            model.reset()
            release(model)
            stage('throughput trial',mode=mode,batch=n,queries=len(samples))
            result=[]
            try:
                t0=time.perf_counter()
                for i in range(0,len(reqs),n):
                    model.prefetch(samples[i+n:i+2*n])
                    result.extend((model.train_batch if training else model.eval_batch)(reqs[i:i+n]))
                elapsed=time.perf_counter()-t0
            except torch.cuda.OutOfMemoryError:
                result=None
            if result is None:
                model.reset()
                release(model)
                trials.append(dict(mode=mode,batch=n,safe=False,oom=True))
                stage('profile memory limit',mode=mode,batch=n)
                break
            assert len(result)==len(samples)
            for i,(g,r) in enumerate(zip(result,reqs)):
                validate(g,r['sample'],'B',r['split'],r['epoch'],r['gt'])
                save(VALID/'performance'/f'{mode}_batch{n}_{i}.json',g)
            peak=max(g['peak_gib'] for g in result)
            total=sum(len(z['final']['ids'])+sum(h['policy_tokens']+h['answer_tokens'] for h in z['rounds']) for g in result for z in g['rollouts'])
            trial=dict(mode=mode,batch=n,queries=len(result),seconds=elapsed,qps=len(result)/elapsed,
                       peak_gib=peak,safe=peak<limit,tokens=total,tokens_per_second=total/elapsed)
            trials.append(trial)
            stage('throughput measured',**trial)
            if peak>=limit:break
        options=[t for t in trials if t['mode']==mode and t['safe']]
        if options:x[mode+'_batch_size']=max(options,key=lambda t:t['qps'])['batch']
    model.reset()
    release(model)
    x.update(performance=trials,code=signature(),split_sha256=sha(MANIFEST),
             initial_sha256=sha(BASE),config_sha256=digest(cfg),at=stamp())
    assert x['code']==cfg['code']
    save(p,x)
    stage('Phase 2 smoke and throughput checks passed',train=x['train_batch_size'],evaluation=x['eval_batch_size'])
    announce('performance')
