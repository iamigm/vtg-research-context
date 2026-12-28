"""Frozen first-divergence generation. A branch contains no target annotations.

One video prefill yields both a greedy trace and a complete native K/V prefix.
Rows start at their actual branch depths; inactive rows keep the untouched
greedy cache. No padding tokens, text suffix replay or video duplication.
"""
from __future__ import annotations
import math
import os
import random
from functools import lru_cache

import torch
from safetensors.torch import save_file
from transformers.cache_utils import DynamicCache
import decoding
from voi.engine import sync
from voi.answers import gpu
from image_reasoning_frozen.engine import brief
from .core import RUN, COM, read, sha
from . import proposals

LIMIT=64
SYMBOLS='0123456789.'


@lru_cache(maxsize=2)
def vocabulary(tok):
    pieces=[tok.encode(c,add_special_tokens=False) for c in SYMBOLS]
    assert all(len(x)==1 for x in pieces) and len({p[0] for p in pieces})==11
    return tuple(x[0] for x in pieces)


def decode(tok,ids):
    return tok.decode(ids,skip_special_tokens=True,clean_up_tokenization_spaces=False)


def greedy_trace(engine,ids,z):
    """Reuse the exact top-30 entropy helper and TimeLens integer roles."""
    text=decode(engine.tok,ids)
    lp=z.float().log_softmax(-1)
    values,top=torch.topk(lp.exp(),30,dim=1)
    raw=z.gather(1,top).float().tolist()
    scores=lp.gather(1,torch.tensor(ids,device=z.device)[:,None]).flatten().tolist()
    steps=[]
    for i,(probs,indices,h,logp) in enumerate(zip(values.tolist(),top.tolist(),decoding.entropy(lp).tolist(),scores)):
        h30=decoding.entropy_top30({'top30':[{'probability':p} for p in probs]})
        steps.append(dict(logp=logp,entropy=h,h30=h30,top30_mass=math.fsum(probs),top30_logits=raw[i],
                          top30_ids=indices,top30_probs=probs,decision=False,probability=None))
    row=dict(answer=text,ids=ids,steps=steps,**decoding.parsed(text,ids[-1] in engine.eos))
    row.update(decoding.features(row,engine.tok))
    return row


def candidates_for(engine,initial,z):
    """Prune nothing. Accumulate only FP32 valid-choice log probabilities."""
    v=vocabulary(engine.tok)
    slots=[]
    error=initial['failure'] or ('clock_format' if initial['clock'] else None)
    if error:return [],None,error
    for side in ('start','end'):
        positions=initial[side+'_indices']
        if not positions or positions!=list(range(positions[0],positions[-1]+1)):
            return [],None,'missing_or_mixed_digits'
        dot=positions[-1]+1
        if dot>=len(initial['steps']) or side+'.seconds.decimal_separator' not in initial['steps'][dot]['roles']:
            return [],None,'missing_decimal_point'
        for number,j in enumerate([*positions,dot]):
            allowed=v[:10] if number==0 else v[10:] if initial['ids'][positions[0]]==v[0] else v
            if initial['ids'][j] not in allowed:return [],None,'leading_zero_or_mixed_token'
            slots.append((side,j,number,allowed))
    if [x[1] for x in slots]!=sorted(set(x[1] for x in slots)):return [],None,'overlapping_decisions'
    # Mask the same eleven vocabulary entries for every greedy site in one operation.
    zz=z[:,list(v)].float().cpu()
    logprefix=0.
    out=[]
    for side,j,number,allowed in slots:
        step=initial['steps'][j]
        indices=[v.index(a) for a in allowed]
        logits=zz[j,indices]
        lp=logits.log_softmax(-1).tolist()
        greedy_idx=allowed.index(step['token_id'])
        step.update(decision=True,log_prefix=logprefix,probability=math.exp(lp[greedy_idx]),
                    valid_ids=list(allowed),valid_logits=logits.tolist(),valid_probabilities=list(map(math.exp,lp)))
        for a,ix,l in zip(allowed,indices,lp):
            if a==step['token_id']:continue
            identity=f'{j}-{a}'
            out.append(dict(id=identity,position=j,number=number,side=side,token_id=a,piece=SYMBOLS[ix],
                     conditional=math.exp(l),log_prefix=logprefix,log_probability=logprefix+l,
                     probability=math.exp(logprefix+l)))
        logprefix+=lp[greedy_idx]
    out.sort(key=lambda x:(-x['log_probability'],x['position'],x['token_id']))
    for rank,b in enumerate(out,1):b['rank']=rank
    greedy_mass=math.exp(logprefix)
    assert abs(math.fsum(b['probability'] for b in out)+greedy_mass-1)<2e-6
    return out,greedy_mass,None


class PrefixBatch(DynamicCache):
    """Preallocate one K/V slab per layer and append by absolute depth."""
    def __init__(self,source,n,b,position):
        super().__init__()
        self.at=position
        self.buffers=[]
        for layer in source.layers:
            assert type(layer).__name__=='DynamicLayer'
            def allocate(src):
                x=src.new_empty(b,src.size(1),n+LIMIT,src.size(3))
                x[:,:,:src.size(2)].copy_(src)
                return x
            self.buffers.append((allocate(layer.keys),allocate(layer.values)))

    def get_seq_length(self,layer_idx=0):
        return self.at

    def get_mask_sizes(self,cache_position,layer_idx=0):
        return self.at+cache_position.shape[0],0

    def update(self,key_states,value_states,layer_idx,cache_kwargs=None):
        k,v=self.buffers[layer_idx]
        b=key_states.shape[0]
        a=self.at
        assert key_states.size(-2)==1
        k[:b,:,a:a+1].copy_(key_states)
        v[:b,:,a:a+1].copy_(value_states)
        return k[:b,:,:a+1],v[:b,:,:a+1]


def _step_decision(phase,greedy_index):
    # The separator and fractional part stay native greedy. Resume stochastic
    # integer decoding at the first digit of the following timestamp only.
    if phase=='integer':return range(11)
    if phase=='zero':return range(10,11)
    if phase=='separator' and 0<=greedy_index<10:return range(10)
    return ()


def _consume(state,raw,v):
    # One small host transfer per active batch. Use independent CPU RNG streams
    # only for numerical decisions. Raw FP32 softmaxes were computed together.
    if state['done']:return
    gre=int(raw[0])
    gi=v.index(gre) if gre in v else -1
    old=state['phase']
    allowed=_step_decision(old,gi)
    step=dict(decision=bool(allowed),forced=False,greedy_id=gre,probability=None)
    t=gre
    if allowed:
        if old=='separator':state['side']='end'
        probs=raw[2:13] if len(allowed)==11 else raw[13:23] if len(allowed)==10 else [1.]
        code=state['rng'].choices(allowed,weights=probs,k=1)[0] if len(allowed)>1 else 10
        t=v[code]
        step.update(probability=probs[0] if len(allowed)==1 else probs[code],
                    valid_ids=[v[i] for i in allowed],valid_probabilities=probs)
        state['phase']='fraction' if code==10 else 'zero' if code==0 and old=='separator' else 'integer'
    elif old=='fraction' and not (0<=gi<10):
        state['phase']='separator' if state['side']=='start' else 'done'
    step.update(token_id=t,logp=raw[1] if t==gre else raw[23+v.index(t)])
    state['steps'].append(step)
    state['ids'].append(t)
    state['done']=t in state['eos']


def _state(c,initial,key,eos):
    j,t=c['position'],c['token_id']
    mode='fraction' if c['piece']=='.' else 'zero' if c['number']==0 and c['piece']=='0' else 'integer'
    seed=proposals.seed(key,'continuation',c['id'])
    return dict(ids=initial['ids'][:j]+[t],position=j,steps=[dict(decision=True,forced=True,token_id=t,
                probability=c['conditional'],greedy_id=initial['ids'][j])],side=c['side'],phase=mode,
                done=False,seed=seed,rng=random.Random(seed),eos=eos)


def _finish(state,c,engine,initial):
    seq=state['ids']
    j=state['position']
    assert seq[:j]==initial['ids'][:j] and seq[j]==c['token_id'] and seq[j]!=initial['ids'][j]
    text=decode(engine.tok,seq)
    roles=dict(decoding.det.sites(seq,engine.tok))
    steps=[dict(token_id=st['token_id'],decision=st['decision'],probability=st['probability'],
                forced=False,prefix=True,logp=st['logp']) for st in initial['steps'][:j]]+state['steps']
    assert len(steps)==len(seq)
    for i,st in enumerate(steps):
        st.update(piece=decode(engine.tok,[seq[i]]),roles=roles.get(i,[]))
    return dict(id=c['id'],position=j,seed=state['seed'],ids=seq,answer=text,steps=steps,
                **decoding.parsed(text,seq[-1] in engine.eos))


def decode_batch(engine,cache,n,key,initial,choices):
    assert choices and choices==sorted(choices,key=lambda r:r['position'])
    v=vocabulary(engine.tok)
    states=[_state(c,initial,key,engine.eos) for c in choices]
    j0=choices[0]['position']
    kv=PrefixBatch(cache,n,len(choices),n+j0)
    rope=engine.model.model.rope_deltas
    assert rope.numel()==1
    offsets=torch.arange(n,n+LIMIT,device='cuda')
    positions=offsets+rope.reshape(-1)
    vocab=torch.tensor(v,device='cuda')
    calls=0;active=0;actual=0
    for j in range(j0,LIMIT-1):
        while active<len(states) and states[active]['position']<=j:active+=1
        if active==len(states) and all(s['done'] for s in states):break
        if all(s['done'] for s in states[:active]):continue
        now=states[:active]
        kv.at=n+j
        assert all(s['done'] or len(s['ids'])==j+1 for s in now)
        seq=torch.tensor([[s['ids'][-1]] for s in now],device='cuda')
        out=engine.model(input_ids=seq,position_ids=positions[j].view(1,1,1).expand(3,active,1),
            past_key_values=kv,cache_position=offsets[j:j+1],use_cache=True,logits_to_keep=1)
        calls+=1
        actual+=active
        z=out.logits[:,-1].float()
        sym=z.index_select(1,vocab)
        gre=z.argmax(-1,keepdim=True)
        normalizer=z.logsumexp(-1,keepdim=True)
        info=torch.cat((gre.float(),z.gather(1,gre)-normalizer,sym.softmax(-1),
                        sym[:,:10].softmax(-1),sym-normalizer),dim=1).tolist()
        for state,raw in zip(now,info):_consume(state,raw,v)
    return {c['id']:_finish(state,c,engine,initial) for c,state in zip(choices,states)},calls,actual


def adaptive(cache,n,microbatch):
    free,total=torch.cuda.mem_get_info()
    reusable=torch.cuda.memory_reserved()-torch.cuda.memory_allocated()
    kv_bytes=sum((n+LIMIT)*t.shape[1]*t.shape[3]*t.element_size()
                 for layer in cache.layers for t in (layer.keys,layer.values))
    capacity=max(1,int((free+reusable-max(total*.12,8*2**30))/(kv_bytes*1.18+10*2**20)))
    return min(capacity,microbatch),kv_bytes


def continuations(engine,cache,n,key,initial,choices,microbatch):
    limit,kv_bytes=adaptive(cache,n,microbatch)
    ordered=sorted(choices,key=lambda b:b['position'])
    rows={};calls=0;actual=0;batches=[];retries=0
    while len(rows)<len(ordered):
        group=ordered[len(rows):len(rows)+limit]
        try:
            results,steps,inputs=decode_batch(engine,cache,n,key,initial,group)
        except torch.cuda.OutOfMemoryError:
            if len(group)<=1:raise
            retries+=1
            limit=max(1,len(group)//2)
            continue
        rows.update(results)
        calls+=steps;actual+=inputs
        batches.append(len(group))
    return rows,dict(branch_forwards=calls,branch_decoder_inputs=actual,
          branch_tokens=sum(len(x['ids'])-x['position'] for x in rows.values()),
          kv_reused_tokens=sum(n+x['position'] for x in rows.values()),
          kv_bytes_per_row=kv_bytes,actual_microbatch=max(batches,default=0),
          requested_microbatch=microbatch,batch_sizes=batches,oom_retries=retries)


def smoke_check(engine,row,x,z,cache):
    proof=proposals.self_test()
    initial=row['initial']
    assert row['supported'] and row['branches']
    ref=read(COM/'responses/Base'/row['sample_key']/'B.json')['response']
    assert ref['ids']==initial['ids'] and ref['input_hash']==row['initial_input']['input_hash']
    assert initial['confidence'] is not None and abs(initial['confidence']-ref['confidence'])<1.e-4
    decisions=[i for i,s in enumerate(initial['steps']) if s['decision']]
    assert len(decisions)==2+len(initial['start_indices'])+len(initial['end_indices'])
    assert sum(initial['steps'][i]['piece']=='.' for i in decisions)==2
    prefix=1.
    for j in decisions:
        s=initial['steps'][j]
        assert not any('10^-' in role for role in s['roles'])
        support=s['valid_ids']
        p=z[j,support].double().softmax(-1).tolist()
        for b in row['candidates']:
            if b['position']==j:
                assert abs(b['probability']-prefix*p[support.index(b['token_id'])])<2.e-6
        prefix*=p[support.index(s['token_id'])]
    assert abs(row['greedy_mass']-prefix)<2.e-6
    changes=[]
    for b in row['branches'].values():
        assert b['steps'][b['position']]['forced']
        if not b['failure']:
            old=[len(v['text'].split('.')[0]) for v in decoding.det.time_matches(initial['answer'])]
            new=[len(v['text'].split('.')[0]) for v in decoding.det.time_matches(b['answer'])]
            if old!=new:changes.append(b['id'])
    # An explicit changed prefix is replayed once through a fresh native cache.
    # Prefer the path whose greedy successor differs most clearly from the old suffix.
    eligible=[b for b in row['branches'].values() if len(b['ids'])>b['position']+1]
    b=max(eligible,key=lambda t:(t['steps'][t['position']+1]['greedy_id']!=initial['ids'][t['position']+1],
                                  t['id'] in changes))
    j=b['position']
    prefix_ids=b['ids'][:j+1]
    xy=decoding.shift(x,prefix_ids+[0])
    fresh=engine.model(**xy,use_cache=False,logits_to_keep=1).logits[0,-1].float()
    actual=b['steps'][j+1]
    # Replay with a production-format (unbatched) DynamicCache as a second check.
    # This slice includes only the prefix before the forced position.
    n=x['input_ids'].size(1)
    restored=DynamicCache()
    for i,l in enumerate(cache.layers):
        restored.update(l.keys[:,:,:n+j],l.values[:,:,:n+j],i)
    # The previous fresh forward may change model.rope_deltas. Recompute the
    # absolute text position from the replayed prefix and its original input.
    offset=engine.model.model.rope_deltas
    out=engine.model(input_ids=z.new_tensor([[prefix_ids[-1]]],dtype=torch.long),past_key_values=restored,
                     cache_position=torch.tensor([n+j],device='cuda'),use_cache=True,logits_to_keep=1)
    check=out.logits[0,-1].float()
    token=actual['greedy_id']
    post_gap=float(check.max()-check[token])
    replay_gap=float(fresh.max()-fresh[token])
    # BF16 kernels can flip a near-tie between independent prefill/decoder shapes.
    assert post_gap<=1. and replay_gap<=1.25,(post_gap,replay_gap,b['id'])
    proof.update(initial_ids=True,raw_top30=True,decimal_positions=True,prefix_mass=True,
                 changed_width=changes,native_replay_id=b['id'],forced_prefix=prefix_ids,
                 batch_greedy=token,fresh_greedy=int(fresh.argmax()),cache_greedy=int(check.argmax()),
                 native_gap=post_gap,fresh_gap=replay_gap,
                 original_successor=initial['ids'][j+1],after_forced_successor=token)
    assert changes and token!=initial['ids'][j+1],proof
    return proof


def _generate(model,sample,ks,microbatch,smoke=False):
    engine=model.engine
    key=sample['sample_key']
    t0=sync()
    torch.cuda.reset_peak_memory_stats()
    future=model.pending.pop(key,None)
    vid,cpu,meta,prepared=future.result() if future is not None else model._prepare(sample)
    x=gpu(model.bank.start(vid,cpu,meta,prepared=prepared))
    assert model.off and not any(p.requires_grad for p in model.model.parameters())
    n=x['input_ids'].size(1)
    t1=sync()
    o=engine.model(**x,use_cache=True,logits_to_keep=1)
    t2=sync()
    logits=[];ids=[]
    for j in range(LIMIT):
        z=o.logits[0,-1]
        logits.append(z)
        t=int(z.argmax())
        ids.append(t)
        if t in engine.eos or len(ids)==LIMIT:break
        o=engine.model(input_ids=x['input_ids'].new_tensor([[t]]),attention_mask=x['attention_mask'].new_ones((1,n+j+1)),
            past_key_values=o.past_key_values,cache_position=x['input_ids'].new_tensor([n+j]),
            use_cache=True,logits_to_keep=1)
    z=torch.stack(logits)
    initial=greedy_trace(engine,ids,z)
    candidates,greedy_mass,unsupported=candidates_for(engine,initial,z)
    t3=sync()
    choices={str(k):proposals.choose(key,candidates,k) for k in ks}
    need={s['id'] for c in choices.values() for s in c['selected']}
    chosen=[b for b in candidates if b['id'] in need]
    branches,counters=continuations(engine,o.past_key_values,n,key,initial,chosen,microbatch)
    t4=sync()
    assert set(branches)==need
    greedy=initial['interval'] if unsupported is None else None
    conditions={k:proposals.complete(c,branches,greedy,sample['D']) for k,c in choices.items()}
    t5=sync()
    timing=dict(preparation=t1-t0,prefill=t2-t1,greedy=t3-t2,branch=t4-t3,selection=t5-t4,total=t5-t0)
    row=dict(sample_key=key,video_id=sample['video_id'],query=sample['query'],duration=sample['D'],
         initial=initial,initial_input=brief(meta),initial_input_ids=cpu['input_ids'][0].tolist(),
         prompt=vid._video['prompt'],confidence=initial['confidence'],supported=unsupported is None,
         unsupported=unsupported,greedy_mass=greedy_mass,
         mass_error=(math.fsum(c['probability'] for c in candidates)+greedy_mass-1) if greedy_mass is not None else None,
         candidates=candidates,branches=branches,conditions=conditions,timing=timing,
         greedy_tokens=len(ids),tokens=len(ids)+counters['branch_tokens'],forwards=len(ids)+counters['branch_forwards'],
         unique_branches=len(branches),reused_branches=sum(len(c['selected']) for c in choices.values())-len(branches),
         peak_gib=torch.cuda.max_memory_allocated()/2**30,visual_cache=dict(model.bank.stats),**counters)
    if smoke:row['smoke']=smoke_check(engine,row,x,z,o.past_key_values)
    return row,z


@torch.inference_mode()
def run(model,sample,ks=(4,8,16,32),microbatch=40,smoke=False,profile=False):
    assert microbatch>0 and ks and set(ks)<={4,8,16,32}
    assert not set(sample)&{'span','gt','target','annotation','label'}
    with model.grounder():
        row,z=_generate(model,sample,ks,microbatch,smoke=smoke)
        # All native vocabulary logits, before masking or normalisation. Keep
        # recording I/O outside measured model time and reuse the same blob.
        path=RUN/'proposals/logits'/(row['sample_key']+'.safetensors')
        path.parent.mkdir(parents=True,exist_ok=True)
        raw=z.contiguous().cpu()
        if not path.is_file():
            temp=path.with_suffix('.'+str(os.getpid())+'.tmp')
            save_file({'logits':raw},str(temp))
            temp.replace(path)
        else:
            from safetensors.torch import load_file
            assert torch.equal(load_file(str(path))['logits'],raw)
        row['greedy_logits']=dict(path=str(path.relative_to(RUN)),sha256=sha(path),shape=list(z.shape),dtype=str(z.dtype))
        del z,raw
        if profile:
            row['independent']={}
            for k in ks:
                independent,raw=_generate(model,sample,(k,),microbatch)
                del raw
                assert independent['initial']['ids']==row['initial']['ids']
                assert independent['conditions'][str(k)]['selected']==row['conditions'][str(k)]['selected']
                diff={bid:r for bid,r in independent['branches'].items() if r['ids']!=row['branches'][bid]['ids']}
                # Preserve any BF16 shape-dependent differences from the separate executions.
                row['independent'][str(k)]={name:value for name,value in independent.items() if name in (
                   'timing','peak_gib','forwards','greedy_tokens','branch_tokens','tokens','branch_forwards',
                   'kv_reused_tokens','branch_decoder_inputs','actual_microbatch','batch_sizes','oom_retries',
                   'kv_bytes_per_row','requested_microbatch','visual_cache','unique_branches')}
                row['independent'][str(k)].update(distinct_completions=diff,
                    condition=independent['conditions'][str(k)] if diff else None)
    return row
