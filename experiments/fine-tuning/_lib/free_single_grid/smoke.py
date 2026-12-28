"""Two real Train examples; no optimizer step. Check each condition and train/greedy path."""
import torch,time,math
from .core import *
from . import policy as p
from .train import validate
from .vision import select
from .vision_check import check_clock

def audit(model,g,req):
    tok=model.engine.tok
    enc=lambda s:p.encode(tok,s)
    initial=g['initial_input_ids'];init=g['initial']
    assert init['cache_verified'] and len(init['ids'])<=64
    validate(g,req['sample'],g['arm'],g['split'],g['epoch'],req['gt'])
    plan=read(COM/'plans'/(g['sample_key']+'.json'))
    for r in g['rollouts']:
        ids=r['context_ids']
        expected=initial+init['ids'];end=tok.convert_tokens_to_ids(p.END)
        def close():
            if expected[-1]!=end:expected.append(end)
        close()
        assert len(r['actions'])==6 and len(r['rounds'])==3
        allow=[]
        for j,h in enumerate(r['rounds']):
            assert len(expected)==r['audit']['turn_starts'][j]
            q,s=r['actions'][2*j:2*j+2]
            for a,field,msg in [(q,'question',p.QUESTION),(s,'timestamp',p.TIMESTAMP.format(duration=g['duration']))]:
                assert a['field']==field and a['prompt']==msg and a['turn']==j+1
                expected+=enc(p.USER)+enc(msg+p.ANSWER)
                assert a['start']==len(expected)
                allow.append([len(expected),len(expected)+len(a['ids'])])
                expected+=a['ids'];close()
            assert h['task']==q['text'] and h['timestamp_raw']==s['text'] and h['requested']==p.timestamp(s['text'])
            obs=h['observation']
            assert select(plan,h['requested'],'Single')['center_frame_id']==select(plan,h['requested'],'Grid')['center_frame_id']==obs['center_frame_id']
            expected+=enc(p.USER)
            vision=enc('<|vision_start|>'+'<|image_pad|>'*obs['visual_tokens']+'<|vision_end|>')
            assert len(vision)==obs['visual_tokens']+2
            assert r['image_spans'][j]==[len(expected),len(expected)+len(vision)]
            expected+=vision+enc(p.LAYOUT[g['arm']]+'\n'+p.IMAGE_ANSWER+p.ANSWER)
            assert len(expected)==h['answer_start']
            expected+=h['answer_ids'];close()
        expected+=enc(p.USER)+enc(p.FINAL.format(query=g['query'])+p.ANSWER)
        assert len(expected)==r['final_start'] and expected==ids[:r['final_start']]
        expected+=r['final']['ids'];close()
        assert ids==expected and r['action_ranges']==allow
        assert ids.count(model.model.config.image_token_id)==3*obs['visual_tokens']
        assert ids.count(model.model.config.video_token_id)==g['initial_input']['visual_tokens']
        assert len(r['audit']['on'])==6 and [c['images'] for c in r['audit']['off']]==[0,1,2,3,3]
        if g['split']=='train':
            assert r['gradient_replay']['score_gradient_probe']>0
            a=r['qa'];j=a['turn']-1
            assert a['history_sha256']==digest(ids[:r['audit']['turn_starts'][j]])
            assert a['after_prompt']=='\nQuestion: '+r['rounds'][j]['task']+'\nAnswer: '+r['rounds'][j]['answer']+a['before_prompt']
            assert a['before_input_ids'][:a['shared_tokens']]==a['after_input_ids'][:a['shared_tokens']]
            assert a['before_input_ids'].count(model.model.config.image_token_id)==(j+1)*obs['visual_tokens']
            assert a['positions_checked']
    return dict(arm=g['arm'],key=g['sample_key'],duration=g['duration'],split=g['split'],rewards=g['rewards'],
        tokens=g['tokens'],seconds=g['seconds'],peak_gib=g['peak_gib'],qa_rewards=g['qa_rewards'],
        image_tokens=obs['visual_tokens'],verify_full_history=True,positions=True,gt_excluded=True,action_mask=True,
        max_cache_logit_rel=max(c['rel'] for role in ('on','off') for c in r['audit'][role]),
        max_ce_abs=g['rollouts'][0].get('qa',{}).get('unshared_max_abs'),
        max_logprob_mae=max(z.get('gradient_replay',{}).get('replay_mean_abs',0.) for z in g['rollouts']))

def run(model,d,cfg):
    proof=VALID/'smoke.json'
    if proof.exists():
        assert read(proof)['code']==signature() and read(proof)['passed']
        return
    check_clock()
    gt=allowed_labels('train')
    pair=d['train'][:2];checks=[]
    for arm in ARMS:
        for mode in ('train','greedy'):
            model.reset()
            reqs=[request(s,arm,mode,i+1,42+i,gt[s['sample_key']],True) for i,s in enumerate(pair)]
            stage('smoke start',arm=arm,mode=mode,keys=[s['sample_key'] for s in pair])
            rows=(model.train_batch if mode=='train' else model.eval_batch)(reqs)
            if mode=='train':
                assert all(v.grad is not None for v in model.params.values())
                norm=float(torch.stack([v.grad.float().square().sum() for v in model.params.values()]).sum().sqrt())
                assert math.isfinite(norm) and norm>0,norm
            else:
                norm=0.
                assert all(v.grad is None for v in model.params.values())
            for i,(g,req) in enumerate(zip(rows,reqs)):
                save(VALID/'smoke'/f'{arm}_{mode}_{i}.json',g)
                result=audit(model,g,req)
                checks.append(result)
                stage('smoke verified',grad_norm=norm,**result)
            model.reset()
            release(model)
    for a,b in zip(checks[:4],checks[4:]):
        assert (a['key'],a['image_tokens'])==(b['key'],b['image_tokens'])
    save(VALID/'two_queries.json',dict(at=stamp(),checks=checks,passed=True,code=signature()))
    stage('both conditions passed two-query checks')
    profile(model,d,cfg,checks)

def profile(model,d,cfg,checks):
    gt=allowed_labels('train')
    bylen=sorted(d['train'],key=lambda s:s['D'])
    subset=[bylen[i*17] for i in range(16)]
    cap=.90*torch.cuda.get_device_properties(0).total_memory/2**30
    trials=[];chosen={}
    for mode,sizes,examples in [('train',[2,4],subset[3::4]),('eval',[8,16],subset)]:
        training=mode=='train'
        for n in sizes:
            model.reset();release(model)
            reqs=[request(s,'Grid','train' if training else 'greedy',1,42+i,gt[s['sample_key']]) for i,s in enumerate(examples)]
            stage('profiling',mode=mode,batch=n,queries=len(examples))
            t=time.perf_counter();out=[]
            try:
                for i in range(0,len(reqs),n):
                    model.prefetch(examples[i+n:i+2*n])
                    out.extend((model.train_batch if training else model.eval_batch)(reqs[i:i+n]))
            except torch.cuda.OutOfMemoryError:
                out=None
            if out is None:
                model.reset();release(model)
                trials.append(dict(mode=mode,batch=n,safe=False,oom=True))
                stage('profile OOM recovered',mode=mode,batch=n)
                break
            elapsed=time.perf_counter()-t
            for row,req in zip(out,reqs,strict=True):validate(row,req['sample'],'Grid',req['split'],1,req['gt'])
            peak=max(r['peak_gib'] for r in out)
            tokens=sum(r['tokens'] for r in out)
            trial=dict(mode=mode,batch=n,queries=len(out),seconds=elapsed,qps=len(out)/elapsed,peak_gib=peak,
                       safe=peak<cap,tokens=tokens,tokens_per_second=tokens/elapsed,
                       seconds_by_stage={k:sum(r['timing'][k] for r in out) for k in out[0]['timing']})
            trials.append(trial)
            save(META/'profile.json',trials)
            stage('profile measured',**trial)
            if peak>=cap:break
        usable=[t for t in trials if t['mode']==mode and t['safe']]
        chosen[mode+'_batch_size']=max(usable,key=lambda t:t['qps'])['batch'] if usable else (1 if training else 4)
    model.reset();release(model)
    assert signature()==cfg['code']
    report=dict(**chosen,performance=trials,passed=True,checks=checks,code=signature(),
                config_sha256=digest(cfg),split_sha256=sha(MANIFEST),at=stamp())
    save(VALID/'smoke.json',report)
    stage('profile complete',**chosen)
