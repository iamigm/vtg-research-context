"""Shared training worker. Separate OS processes for A and B. No labelled inputs in A."""
import argparse, os, math, time, json
from .core import *

def identity(row):
    return digest([row['sample_key'],row['initial_input']['input_hash'],row['initial']['ids'],
        row['policy_input']['input_hash'],[(x['request']['ids'],x['request']['ticks'],
        x['observation']['frame_ids'],x['observation']['input_hash'],x['final']['ids']) for x in row['rollouts']]])

def smoke(model,arm,split,labels,audit):
    from .answers import reward,valid_H,tiou,advantages
    import torch
    assert advantages([1,1,1,1])==[0,0,0,0]
    for f in ('truncated','parse','nonpositive'):
        bad=dict(failure=f)
        assert valid_H(bad)==math.log(30) and tiou(bad,[0,1])==0
    records=[]
    for i,s in enumerate(split['train'][:2]):
        vid=model.prepare(s)
        rec=model.group(vid,arm,42+i,gt=labels.get(s['sample_key']),smoke=True)
        norm=float(torch.nn.utils.clip_grad_norm_(list(model.params.values()),1.,error_if_nonfinite=True))
        rec.update(gradient_norm=norm,identity=identity(rec),peak_gib=torch.cuda.max_memory_allocated()/2**30)
        model.model.zero_grad(set_to_none=True)
        stage('smoke rollout',arm=arm,video=s['video_id'],D=s['D'],K=vid.plan['K'],rewards=rec['rewards'],
              gradient_norm=norm,peak_gib=rec['peak_gib'],seconds=rec['seconds'])
        records.append(rec)
    assert audit['train_annotation_opens']==(2 if arm=='B' else 0) and not audit['denied'],audit
    save(VALID/('smoke_'+arm+'.json'),dict(arm=arm,records=records,audit=audit,code=signature(),initial_sha256=sha(BASE)))

def validate_smoke():
    import numpy as np
    cfg=check_inputs()
    a,b=[read(VALID/('smoke_'+arm+'.json')) for arm in ('A','B')]
    assert a['code']==b['code']==signature() and a['initial_sha256']==b['initial_sha256']==sha(BASE)
    assert a['audit']['train_annotation_opens']==0 and b['audit']['train_annotation_opens']>0
    actual=public_split()['train'][:2]
    labels=allowed_labels('train')
    def entropy(r):
        if r['failure']:return math.log(30)
        sides=[]
        for side in ('start','end'):
            vals=[]
            for i in r[side+'_indices']:
                z=np.array(r['steps'][i]['top30_logits'],dtype=np.float64)
                p=np.exp(z-z.max());p/=p.sum()
                vals.append(-np.sum(p*np.log(p)))
            sides.append(np.mean(vals))
        return float(np.mean(sides))
    def score(r,gt):
        if r['failure']:return 0.
        start,end=r['interval']
        overlap=max(0.,min(gt[1],end)-max(gt[0],start))
        return overlap/(end-start+gt[1]-gt[0]-overlap)
    checks=[]
    for i,s in enumerate(actual):
        ra,rb=a['records'][i],b['records'][i]
        assert ra['sample_key']==rb['sample_key']==s['sample_key']
        assert identity(ra)==identity(rb) and len(ra['rollouts'])==len(rb['rollouts'])==4
        gt=labels[s['sample_key']]
        for rec,calc in [(ra,lambda f:entropy(ra['initial'])-entropy(f)),
                         (rb,lambda f:score(f,gt)-score(rb['initial'],gt))]:
            re=np.array([calc(r['final']) for r in rec['rollouts']])
            assert np.allclose(re,rec['rewards'],atol=2e-6,rtol=0)
            exact=np.array(rec['rewards'])
            adv=(exact-exact.mean())/(exact.std()+1e-6)
            assert np.allclose(adv,rec['advantages'],atol=1e-8)
            for r in rec['rollouts']:
                req=r['request']
                assert abs(math.fsum(req['token_logp'])-req['logp'])<1e-5
                assert math.isfinite(req['replay_logp'])
                assert len(req['ticks'])==(rec['initial_input']['frames']+2)//4
        checks.append(dict(sample_key=s['sample_key'],video_id=s['video_id'],D=s['D'],K=ra['policy_input']['K'],
              equal_lists_frames_answers=True,identity=identity(ra),A=ra['rewards'],B=rb['rewards'],
              grad_A=ra['gradient_norm'],grad_B=rb['gradient_norm']))
    assert len(checks)==2 and checks[0]['D']!=checks[1]['D']
    save(VALID/'smoke.json',dict(passed=True,at=stamp(),split_sha256=cfg['split_sha256'],code=signature(),
        checks=checks,initial_sha256=sha(BASE),seed=42,audit_A=a['audit'],audit_B=b['audit']))
    stage('smoke passed',checks=checks)

def seed_for(step,idx):
    return 42+(step-1)*4+idx

def optimize(model,arm,split,labels,audit):
    from .engine import torch,sync,store,frozen_weights
    smoke=read(VALID/'smoke.json')
    assert smoke['passed'] and smoke['code']==signature() and smoke['initial_sha256']==sha(BASE)
    batches=[e[i:i+4] for e in order(split) for i in range(0,256,4)]
    samples={s['sample_key']:s for s in split['train']}
    path=RUN/'training'/arm
    resume=path/'resume.pt'
    cfg=read(META/'run.json')
    params=list(model.params.values())
    opt=torch.optim.AdamW(params,lr=5e-6,weight_decay=0.,betas=(.9,.999),eps=1e-8)
    start=0;elapsed=0.;peak=0.
    if resume.exists():
        state=torch.load(resume,map_location='cpu',weights_only=True)
        assert state['arm']==arm and state['code']==signature() and state['config']==digest(cfg)
        frozen_weights(model.params,state['params'])
        opt.load_state_dict(state['opt'])
        start=state['step'];elapsed=state['elapsed'];peak=state['peak_gib']
        assert sha(path/'steps'/f'{start:04d}.json')==state['step_sha256']
        del state
    stage('training start',arm=arm,start_step=start,order_sha256=sha(ORDER),initial_sha256=sha(BASE),annotation_opens=audit['train_annotation_opens'])
    for step in range(start+1,STEPS+1):
        ep=(step-1)//64+1
        t=sync()
        opt.zero_grad(set_to_none=True)
        groups=[]
        for i,key in enumerate(batches[step-1]):
            vid=model.prepare(samples[key])
            rec=model.group(vid,arm,seed_for(step,i),labels.get(key))
            rec.update(step=step,epoch=ep,identity=identity(rec))
            groups.append(rec)
            if step==1:
                trace=VALID/('first_'+arm+'_'+str(i)+'.json')
                fixed(trace,dict(sample_key=key,identity=rec['identity'],seed=rec['seed']))
                if arm=='B':
                    assert read(trace)==read(VALID/('first_A_'+str(i)+'.json')),'First rollout mismatch'
        # Four tied groups have a well-defined zero derivative. AdamW still
        # advances its moments and bias correction on this effective batch.
        if all(g['tied'] for g in groups):
            for param in params:param.grad=torch.zeros_like(param)
        assert all(param.grad is not None for param in params)
        norm=float(torch.nn.utils.clip_grad_norm_(params,1.,error_if_nonfinite=True))
        opt.step()
        assert int(opt.state[params[0]]['step'])==step
        if not torch.stack([torch.isfinite(x).all() for x in params]).all().item():raise FloatingPointError('nonfinite LoRA')
        sec=sync()-t
        elapsed+=sec
        peak=max(peak,torch.cuda.max_memory_allocated()/2**30)
        info=dict(arm=arm,step=step,epoch=ep,updates=STEPS,seconds=sec,elapsed_seconds=elapsed,peak_gib=peak,
            grad_norm=norm,loss=sum(g['loss'] for g in groups)/4,ties=sum(g['tied'] for g in groups),
            reward=sum(sum(g['rewards']) for g in groups)/16,lr=opt.param_groups[0]['lr'])
        stepfile=path/'steps'/f'{step:04d}.json'
        save(stepfile,dict(**info,groups=groups))
        if step%64==0:
            dest=RUN/'adapters'/arm/f'epoch_{ep}'/'adapter_model.safetensors'
            store(dest,model.params)
            save(dest.parent/'checkpoint.json',dict(**info,weights=sha(dest),config=digest(cfg),code=signature()))
        state=dict(arm=arm,params=model.params,opt=opt.state_dict(),config=digest(cfg),code=signature(),step=step,
                   elapsed=elapsed,peak_gib=peak,step_sha256=sha(stepfile))
        tmp=resume.with_suffix('.pending')
        torch.save(state,tmp)
        tmp.replace(resume)
        stage('optimizer update',**info)
        if step==1 or step%16==0:save(VALID/f'access_{arm}.json',dict(audit,through_step=step))
    # Rebuild the compact ledger from complete, atomic updates (including any resumed prefix).
    stats=[];summary=[]
    for step in range(1,STEPS+1):
        d=read(path/'steps'/f'{step:04d}.json')
        assert d['step']==step and d['arm']==arm
        groups=d.pop('groups')
        assert [r['sample_key'] for r in groups]==batches[step-1]
        for g in groups:
            summary.append({k:g[k] for k in ('sample_key','epoch','step','seed','rewards','advantages','loss','seconds','tied','identity','timing')})
        stats.append(d)
    assert len(summary)==1280 and not audit['denied']
    assert audit['train_annotation_opens']==(2 if arm=='B' else 0)
    write(path/'groups.jsonl',''.join(encode(g)+'\n' for g in summary))
    write(path/'updates.jsonl',''.join(encode(r)+'\n' for r in stats))
    checkpoints={str(ep):sha(RUN/'adapters'/arm/f'epoch_{ep}'/'adapter_model.safetensors') for ep in range(1,6)}
    assert checkpoints['5']!=sha(BASE)
    save(path/'complete.json',dict(arm=arm,steps=STEPS,epochs=5,code=signature(),initial_sha256=sha(BASE),
          order_sha256=sha(ORDER),seconds=elapsed,peak_gib=peak,checkpoints=checkpoints,access=audit,
          groups_sha256=sha(path/'groups.jsonl'),tied=sum(d['ties'] for d in stats)))
    stage('training complete',arm=arm,steps=STEPS,seconds=elapsed,peak_gib=peak)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('phase',choices=('smoke','verify','train'))
    p.add_argument('arm',choices=('A','B'),nargs='?')
    args=p.parse_args()
    if args.phase=='verify':
        validate_smoke()
    else:
        arm=args.arm
        assert arm in ('A','B')
        audit=guard(arm,args.phase)
        from .engine import Model
        check_inputs()
        split=public_split()
        labels=allowed_labels('train') if arm=='B' else {}
        model=Model()
        (smoke if args.phase=='smoke' else optimize)(model,arm,split,labels,audit)
