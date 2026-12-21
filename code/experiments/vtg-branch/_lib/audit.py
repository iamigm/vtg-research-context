"""CPU-only checks on saved tokens, gradients, matched conditions and adapters."""
from collections import Counter
from types import SimpleNamespace
import json, sys, math, re
import torch
from transformers import AutoTokenizer, BatchFeature
from safetensors.torch import load_file
from core import (R, ROOT, MODEL, CONDS, CAP, read, save, lines, sha, det, usable,
                  Engine, train_loss, find_position)

def check_shift():
    x=BatchFeature(data={'input_ids':torch.tensor([[3,2,1,0]]),'attention_mask':torch.ones(1,4)})
    scores=torch.randn(1,8,12, generator=torch.Generator().manual_seed(42),requires_grad=True)
    class Mock:
        def __call__(self,input_ids,attention_mask,logits_to_keep,use_cache):
            assert not use_cache and attention_mask.shape==input_ids.shape and attention_mask.all()
            assert input_ids.tolist()==[[3,2,1,0,5,6,7]] if logits_to_keep==4 else input_ids.tolist()==[[3,2,1,0,7,8]]
            n=input_ids.shape[1]
            return SimpleNamespace(logits=scores[:,n-logits_to_keep:n])
    toy=SimpleNamespace(model=Mock(),tok=SimpleNamespace(encode=lambda *a,**k:[5,6,7]),eos=[9])
    row=dict(gt=[0,1],prefix_ids=[7,8],action_ids=[2,4,5],candidates=[dict(iou=y) for y in (.1,.7,.7)])
    loss=train_loss(toy,x,row,'GT-SFT')
    expected=-sum(scores[0,i].log_softmax(0)[j] for i,j in enumerate([5,6,7,9],3))/4
    torch.testing.assert_close(loss,expected)
    grad=torch.autograd.grad(loss,scores)[0][0]
    assert grad.abs().sum(1).nonzero().flatten().tolist()==[3,4,5,6]
    for cond in CONDS[2:]:
        loss=train_loss(toy,x,row,cond)
        grad=torch.autograd.grad(loss,scores)[0][0]
        assert grad.nonzero().tolist()==[[5,2],[5,4],[5,5]]
        assert grad[5,2]>0 and grad[5,4]+grad[5,5]<0
    return True

def check_rollouts():
    tok=AutoTokenizer.from_pretrained(MODEL,local_files_only=True)
    valid={tok.encode(s,add_special_tokens=False)[0] for s in '0123456789.'}
    smoke=read(R/'validation/smoke.json')
    manifest=read(R/'metadata/split_manifest.json')
    engine=SimpleNamespace(tok=tok)
    eos=read(MODEL/'generation_config.json')['eos_token_id']
    eos={eos} if isinstance(eos,int) else set(eos)
    result={}
    for group,n in [('train',256),('eval',96)]:
        rows=lines(R/'rollouts'/(group+'.jsonl'))
        assert len(rows)==n and [r['sample_key'] for r in rows[:len(smoke[group+'_ids'])]]==smoke[group+'_ids']
        tokens=set()
        for s,r in zip(manifest[group],rows):
            assert s['sample_key']==r['sample_key'] and s['video_id']==r['video_id'] and s['span'][0]==r['gt']
            d=read(R/'inputs'/(r['sample_key']+'.json'))
            assert not d['uses_gt'] and d['hashes']==r['input_hashes']
            greedy=r['candidates'][0]
            actions=r['action_ids']
            if actions:
                assert 2<=len(actions)==len(set(actions))==len(r['candidates'])<=4
                tokens.update(actions)
                assert set(actions)<=valid and min(r['probs'][1:])>=1e-4
                assert r['probs']==sorted(r['probs'],reverse=True)
                assert r['position']==len(r['prefix_ids'])
                assert any(re.fullmatch(r'start\..*\.(10\^\d+|decimal_separator)',role) for role in r['roles'])
                assert all(c['ids'][:r['position']+1]==r['prefix_ids']+[a] for a,c in zip(actions,r['candidates']))
                p=torch.tensor(r['probs'])
                torch.testing.assert_close(p/p.sum(),torch.tensor(r['logits']).softmax(0))
            else:
                assert r['reason'] and r['position'] is None and len(r['candidates'])==1
            for c in r['candidates']:
                ids=c['ids']
                assert len(ids)<=CAP and c['eos']==(ids[-1] in eos)
                assert tok.decode(ids,skip_special_tokens=True).strip()==c['answer'].strip()
                y=0.
                if c['interval'] and c['eos']:
                    a,b=c['interval']
                    u,v=r['gt']
                    if a<b:
                        y=max(0,min(b,v)-max(a,u))/(max(b,v)-min(a,u))
                assert abs(c['iou']-y)<1e-10
            if group=='eval':
                assert Engine.forced_pair(engine,r)==r['pair']
                if r['pair']:
                    starts={c['interval'][0] for c in r['candidates'] if c['interval'] and 0<=c['interval'][0]<r['gt'][1]}
                    dev=[abs(x-r['gt'][0]) for x in starts]
                    assert [abs(r['pair'][k]['start']-r['gt'][0]) for k in ('near','far')]==[min(dev),max(dev)]
        result[group]=dict(queries=n,action_ids=sorted(tokens),candidates=sum(len(r['candidates']) for r in rows),
            usable=sum(not usable(r) for r in rows),pairs=sum(bool(r['pair']) for r in rows),
            k=dict(Counter(len(r['candidates']) for r in rows)))
    return result

def check_outputs():
    plan=read(R/'metadata/train.json')
    ev=lines(R/'rollouts/eval.jsonl')
    paths=read(R/'metadata/plan.json')['cases']
    hashes={}
    init=set()
    original_matches={}
    for cond in CONDS:
        if cond!='Base':
            a=R/'adapters'/cond
            meta=read(a/'adapter_config.json')
            weights=load_file(str(a/'adapter_model.safetensors'))
            assert len(weights)==144 and all(re.fullmatch(r'model\.language_model\.layers\.\d+\.self_attn\.[qv]_proj\.[AB]',k) for k in weights)
            assert set(weights)==set(meta['modules']) and meta['trainable']==sum(t.numel() for t in weights.values())
            assert all(torch.isfinite(t).all() for t in weights.values())
            hashes[cond]=sha(a/'adapter_model.safetensors')
            init.add(meta['init_sha256'])
            logs=lines(R/'training'/(cond+'.jsonl'))
            assert len(logs)==plan['steps'] and sum((x['keys'] for x in logs),[])==plan['order']
            assert all(x['grad_norm']>0 and x['update_norm']>0 for x in logs)
        out=lines(R/'evaluation'/(cond+'.jsonl'))
        assert len(ev)==len(out)==96
        for r,o in zip(ev,out):
            assert r['sample_key']==o['sample_key'] and r['input_hashes']==o['input_hashes']
            assert bool(o['branch']) == (not usable(r))
            if o['branch']:
                assert o['branch']['action_ids']==r['action_ids']
            if cond=='Base':assert o['free']==r['candidates'][0]
            assert bool(o['forced'])==bool(r['pair'])
            for name,info in (r['pair'] or {}).items():
                t=o['forced'][name]
                assert t['ids'][:len(info['prefix'])]==info['prefix']==t['prefix']
                if t['interval']:assert t['interval'][0]==info['start']
        mech=lines(R/'mechanism'/(cond+'.jsonl'))
        assert [c['sample_key'] for c in mech]==[c['sample_key'] for c in paths]
        by_id={x['sample_key']:x for x in out}
        original_matches[cond]=sum(row['free'][row['original_index']]['ids']==by_id[row['sample_key']]['free']['ids'] for row in mech)
        assert original_matches[cond]==len(paths)
    assert len(init)==1 and len(set(hashes.values()))==3
    assert read(R/'validation/report.json')['complete']
    return dict(adapter_sha256=hashes,matched=True,interventions=len(paths),original_video_replay=original_matches)

if __name__=='__main__':
    summary=dict(causal_shift=check_shift(),rollouts=check_rollouts())
    if '--rollouts' not in sys.argv:
        summary.update(check_outputs())
        save(R/'validation/audit.json',summary)
    print(json.dumps(summary,ensure_ascii=False))
