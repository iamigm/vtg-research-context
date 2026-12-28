import math,torch
from .core import *
from .train import validate
from . import policy

def examine(g,model):
    tok=model.engine.tok
    enc=lambda x:tok.encode(x,add_special_tokens=False)
    def text(seq):return tok.decode(seq,skip_special_tokens=False,clean_up_tokenization_spaces=False)
    vision='<|vision_start|>'+'<|video_pad|>'*(g['initial_input']['hw'][0]*g['initial_input']['hw'][1]//1024)+'<|vision_end|>'
    for r in g['rollouts']:
        ids=r['context_ids']
        assert r['audit']['positions_checked'] and ids[:len(g['initial_input_ids'])]==g['initial_input_ids']
        assert len(r['actions'])==6 and len(r['rounds'])==3
        assert r['policy_tokens']==sum(e-s for s,e in r['action_ranges'])
        assert r['reader_history'] in text(r['reader_input_ids'])
        for j,h in enumerate(r['rounds']):
            a,b=r['actions'][2*j:2*j+2]
            assert a['field']==('question' if g['arm']=='A' else 'hypothesis') and b['field']=='timestamp'
            for turn in (a,b):
                start=turn['start']
                assert ids[start:start+len(turn['ids'])]==turn['ids']
                assert text(ids[:start]).endswith(turn['header'])
                assert not set(turn['ids'])&{model.model.config.video_token_id,model.model.config.image_token_id}
            isolated=enc(policy.USER.lstrip())+enc(vision)*(len(h['observation']['frame_ids'])//2)
            isolated+=enc(policy.PROMPTS[g['arm']][0]+a['text']+policy.ANSWER)
            assert h['reasoner_input_ids']==isolated
            left,right=h['environment_span']
            assert h['answer'] in text(ids[left:right]) and h['task'] in text(ids[left:right])
            assert not any(s<right and e>left for s,e in r['action_ranges'])
            if j<2:assert right<r['actions'][2*j+2]['start']
            assert h['answer'] in r['reader_history'] and h['task'] in r['reader_history']
            assert str(h['requested'])+' seconds' in r['reader_history']
        if 'gradient_replay' in r:
            assert r['gradient_replay']['tokens']==r['policy_tokens']
            assert r['gradient_replay']['replay_mean_abs']<.25,r['gradient_replay']
    assert g['visual_cache']['requests']>g['visual_cache']['encoded_pairs']

def run(model,split):
    code=signature()
    labels=allowed_labels('train')
    samples=[split['train'][0],max(split['train'],key=lambda s:s['D'])]
    stats=[];evals=[]
    for arm in ARMS:
        model.reset()
        for i,s in enumerate(samples):
            for scope in ['train','greedy']:
                model.model.zero_grad(set_to_none=True)
                stage('smoke start',scope=scope,arm=arm,sample=s['sample_key'])
                with torch.set_grad_enabled(scope=='train'):
                    g=model.group(s,arm,scope,0,42+i,labels[s['sample_key']],smoke=True)
                validate(g,s,arm,scope,0,g['gt'])
                examine(g,model)
                assert all(p.grad is None for p in model.model.parameters() if not p.requires_grad)
                assert {id(p) for p in model.params.values()}=={id(p) for p in model.model.parameters() if p.requires_grad}
                grad=0.
                if scope=='train':
                    assert all(p.grad is not None for p in model.params.values())
                    grad=float(torch.nn.utils.clip_grad_norm_(list(model.params.values()),1.,error_if_nonfinite=True))
                    assert (grad==0.)==g['tied']
                else:assert all(p.grad is None for p in model.params.values())
                save(VALID/f'{scope}_{arm}_{i}.json',g)
                item=dict(arm=arm,scope=scope,key=s['sample_key'],duration=s['D'],seconds=g['seconds'],
                    peak_gib=g['peak_gib'],grad=grad,rewards=g['rewards'],cache=g['visual_cache'],
                    max_relative_error=max(g['rollouts'][0]['feature_rel_error']),budgets=g['budgets'])
                (stats if scope=='train' else evals).append(item)
                stage('smoke verified',**item)
    assert signature()==code
    model.reset()
    save(VALID/'smoke.json',dict(passed=True,code=code,split_sha256=sha(MANIFEST),initial_sha256=sha(BASE),
        checks=stats,greedy_checks=evals,rollouts=16,queries=2,at=stamp()))
    stage('smoke passed',train_rollouts=16,greedy=4)

if __name__=='__main__':
    from .engine import Model
    d=public_split()
    order(d)
    verify_code(read(COM/'protocol.json')['code'])
    assert verify_model()['sha256']==read(COM/'protocol.json')['model']
    run(Model(),d)

