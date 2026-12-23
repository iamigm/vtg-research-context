"""Check two real Train queries before enabling Phase 2; never update a weight here."""
import gc
import math
import torch
from .core import BASE, VALID, save, stage, stamp, sha
from . import policy,qa

def examine(g,model):
    tok=model.engine.tok
    enc=lambda x:qa.encode(tok,x)
    text=lambda ids:qa.decode(tok,ids)
    h0=g['initial_input']
    vision='<|vision_start|>'+'<|video_pad|>'*(h0['hw'][0]*h0['hw'][1]//1024)+'<|vision_end|>'
    for r in g['rollouts']:
        ids=r['context_ids']
        assert r['audit']['positions_checked'] and ids[:len(g['initial_input_ids'])]==g['initial_input_ids']
        assert ids[len(g['initial_input_ids']):r['audit']['initial_frozen_tokens']]==g['initial']['ids']
        assert len(r['actions'])==6 and len(r['rounds'])==3
        assert r['policy_tokens']==sum(e-s for s,e in r['action_ranges'])
        assert r['reader_history'] in text(r['reader_input_ids'])
        assert g['query'] in r['reader_history']
        assert 'Additional temporal proposals:' not in r['reader_history']
        assert 'Initial temporal prediction:' not in r['reader_history']
        expected=[]
        for j,h in enumerate(r['rounds']):
            a,b=r['actions'][2*j:2*j+2]
            assert a['field']=='question' and b['field']=='timestamp'
            assert a['prompt']==policy.question(g['query'],g['initial'],g['proposals'] if not j else ())
            assert b['prompt']==policy.TIMESTAMP.format(duration=g['duration'])
            assert ('Additional temporal proposals:' in a['prompt'])==bool(not j and g['proposals'])
            for turn in (a,b):
                start=turn['start']
                assert ids[start:start+len(turn['ids'])]==turn['ids']
                assert text(ids[:start]).endswith(turn['header'])
                assert not set(turn['ids'])&{model.model.config.video_token_id,model.model.config.image_token_id}
                expected.append([start,start+len(turn['ids'])])
            isolated=enc(policy.USER.lstrip())+enc(vision)*(len(h['observation']['frame_ids'])//2)
            isolated+=enc(policy.REASONER.format(question=a['text'])+policy.ANSWER)
            assert h['reasoner_input_ids']==isolated
            left,right=h['environment_span']
            assert h['answer'] in text(ids[left:right]) and h['task'] in text(ids[left:right])
            assert not any(s<right and e>left for s,e in r['action_ranges'])
            if j<2:assert right<r['actions'][2*j+2]['start']
            assert qa.evidence(h) in r['reader_history']
        assert expected==r['action_ranges']
        if g['split']=='train':
            a=r['qa']
            j=a['turn']
            current=r['rounds'][j-1]
            expected_ids=sorted(h0['frame_ids']+[i for h in r['rounds'][:j] for i in h['observation']['frame_ids']])
            assert a['frame_ids']==expected_ids
            assert a['after_prompt']==a['before_prompt']+'\nQuestion: '+current['task']+'\nAnswer: '+current['answer']
            assert a['before_prompt'] in text(a['before_input_ids'])
            assert a['after_prompt'] in text(a['after_input_ids'])
            assert all(qa.evidence(h) in a['before_prompt'] for h in r['rounds'][:j-1])
            assert a['before_prompt'].endswith(qa.evidence(current,False))
            target,js=qa.target(tok,g['gt'],model.engine.eos[0])
            assert a['target_ids']==target and a['integer_indices']==js
            assert all(math.isfinite(v) and v>=0 for v in a['before_token_ce']+a['after_token_ce'])
            assert math.isclose(a['reward'],sum(a['before_token_ce'])/len(js)-sum(a['after_token_ce'])/len(js),abs_tol=1e-6)
            assert sum(act['qa_selected'] for act in r['actions'])==1
            assert r['gradient_replay']['tokens']==r['policy_tokens']
            assert r['gradient_replay']['replay_mean_abs']<.25,r['gradient_replay']
    assert g['visual_cache']['requests']>g['visual_cache']['encoded_pairs']
    if g['split']=='train':
        assert 'unshared_max_abs' in g['rollouts'][0]['qa']
        assert g['rollouts'][0]['gradient_replay']['score_gradient_probe']>0
        # Unit probe of a trajectory tie, using the real sampled action lengths.
        for sign in (1.,-1.):
            row=g['rollouts'][0]
            probe=dict(actions=[dict(a) for a in row['actions']],policy_tokens=row['policy_tokens'])
            w=policy.assign(probe,0.,g['qa_turn'],sign*2.)
            lp=torch.zeros(len(w),requires_grad=True)
            ratio=lp.exp()
            weights=torch.tensor(w)
            deriv=torch.autograd.grad(-torch.minimum(ratio*weights,ratio.clamp(.8,1.2)*weights).mean(),lp)[0]
            offset=0
            for act in probe['actions']:
                n=len(act['ids'])
                expected=-sign*.5/len(w) if act['field']=='question' and act['turn']==g['qa_turn'] else 0.
                assert torch.allclose(deriv[offset:offset+n],torch.full((n,),expected))
                offset+=n
            assert int(deriv.count_nonzero())>0

def run(model,requests):
    from .train import validate
    assert len(requests)==2 and len({r['sample']['sample_key'] for r in requests})==2
    assert all(r['split']=='train' for r in requests)
    checks=[]
    for arm in ('A','B'):
        model.reset()
        for train in (True,False):
            for i,request in enumerate(requests):
                r=dict(request,arm=arm,smoke=True,split='train' if train else 'greedy',
                       proposals=request['proposals'] if arm=='B' else [],qa_turn=request['qa_turn'] if train else None)
                model.model.zero_grad(set_to_none=True)
                stage('Phase 2 smoke',scope=r['split'],arm=arm,sample=r['sample']['sample_key'])
                g=model.group(**r)
                validate(g,r['sample'],arm,r['split'],r['epoch'],r['gt'])
                examine(g,model)
                assert all(p.grad is None for p in model.model.parameters() if not p.requires_grad)
                assert {id(p) for p in model.params.values()}=={id(p) for p in model.model.parameters() if p.requires_grad}
                grad=0.
                if train:
                    assert all(p.grad is not None for p in model.params.values())
                    grad=float(torch.nn.utils.clip_grad_norm_(list(model.params.values()),1.,error_if_nonfinite=True))
                    assert (grad>0)==any(any(row['token_advantages']) for row in g['rollouts'])
                else:assert all(p.grad is None for p in model.params.values())
                save(VALID/f"smoke_{r['split']}_{arm}_{i}.json",g)
                item=dict(arm=arm,scope=r['split'],key=g['sample_key'],duration=g['duration'],seconds=g['seconds'],
                          peak_gib=g['peak_gib'],grad=grad,rewards=g['rewards'],qa_rewards=g['qa_rewards'],
                          cache=g['visual_cache'],max_relative_error=max(g['rollouts'][0]['feature_rel_error']),
                          qa_unshared_error=g['rollouts'][0].get('qa',{}).get('unshared_max_abs'),
                          budgets=g['budgets'],tied=g['tied'])
                checks.append(item)
                stage('Phase 2 smoke verified',**item)
    # Timings do not include audits, duplicate validation passes or checkpoint writes.
    model.reset()
    trials=[]
    best={}
    limit=.90*torch.cuda.get_device_properties(0).total_memory/2**30
    for kind in ('train','eval'):
        train=kind=='train'
        reqs=[dict(r,split='train' if train else 'greedy',smoke=False,qa_turn=r['qa_turn'] if train else None) for r in requests]
        for n in (1,2):
            model.model.zero_grad(set_to_none=True)
            outputs=[]
            ok=True
            try:
                for i in range(0,2,n):
                    batch=reqs[i:i+n]
                    outputs.extend((model.train_batch if train else model.eval_batch)(batch))
            except torch.cuda.OutOfMemoryError:
                ok=False
            if not ok:
                model.model.zero_grad(set_to_none=True)
                model.bank.clear()
                gc.collect()
                torch.cuda.empty_cache()
                trials.append(dict(mode=kind,batch=n,safe=False,oom=True))
                continue
            for i,(g,r) in enumerate(zip(outputs,reqs)):
                validate(g,r['sample'],r['arm'],r['split'],r['epoch'],r['gt'])
                save(VALID/f'profile_{kind}_batch{n}_{i}.json',g)
            elapsed=sum(g['seconds'] for g in outputs)
            peak=max(g['peak_gib'] for g in outputs)
            item=dict(mode=kind,batch=n,safe=peak<limit,seconds=elapsed,peak_gib=peak,qps=2/elapsed,
                      trajectories_per_second=sum(len(g['rollouts']) for g in outputs)/elapsed,
                      tokens=sum(r['policy_tokens']+sum(h['answer_tokens'] for h in r['rounds'])+len(r['final']['ids'])
                                 for g in outputs for r in g['rollouts']))
            trials.append(item)
            stage('Phase 2 batch measurement',**item)
        best[kind+'_batch_size']=min((x for x in trials if x['mode']==kind and x['safe']),key=lambda x:x['seconds'])['batch']
    model.reset()
    stage('Phase 2 smoke passed',**best)
    return dict(passed=True,at=stamp(),initial_sha256=sha(BASE),queries=2,checks=checks,trials=trials,**best)

