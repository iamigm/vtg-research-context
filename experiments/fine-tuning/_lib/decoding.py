"""Independent greedy prefills; retain only small token statistics and one B state."""
import math,re,random,time
from types import SimpleNamespace
import numpy as np
import torch
from transformers import AutoModelForImageTextToText
import deterministic_rollout300 as det
from deterministic_rollout300_report import overlap
from token_uncertainty_metrics import entropy_top30
from provenance import MODEL

FORMULA="C = minₜ(1 − H₃₀,ₜ / ln 30), start·end 정수부 raw top-30 재정규화"
SOURCE="experiments/zero-shot/_lib/confidence_overlap.py 및 token_uncertainty_metrics.py"
def load():
    import inputs
    assert torch.cuda.device_count()==1 and 'H200' in torch.cuda.get_device_name(0)
    random.seed(42); np.random.seed(42); torch.manual_seed(42); torch.cuda.manual_seed_all(42)
    torch.set_num_threads(2)
    proc=inputs.load_processor(MODEL)
    model=AutoModelForImageTextToText.from_pretrained(MODEL,local_files_only=True,dtype=torch.bfloat16,
        attn_implementation='flash_attention_2',device_map={'':'cuda:0'}).eval().requires_grad_(False)
    eos=model.generation_config.eos_token_id
    return SimpleNamespace(model=model,proc=proc,tok=proc.tokenizer,eos=eos if isinstance(eos,list) else [eos])

def parsed(answer,eos):
    p=det.parse(answer)
    pair=[p['start'],p['end']] if p and all(math.isfinite(p[k]) for k in ('start','end')) else None
    failure='truncated' if not eos else 'parse' if pair is None else 'nonpositive' if not 0<=pair[0]<pair[1] else None
    return dict(interval=pair,clock=bool(p and p['format']=='clock'),failure=failure,eos=eos)

def evaluate(row,sample):
    gt=sample['span'][0]
    assert row['sample_key']==sample['sample_key'] and row['video_id']==sample['video_id']
    v=0.0 if row['failure'] else overlap(row['interval'],gt)
    assert math.isfinite(v) and 0<=v<=1
    return dict(row,gt=gt,iou=v,gt_over=max(gt)>row['duration'],
                over=bool(row['interval'] and max(row['interval'])>row['duration']))

def entropy(logp):
    p=logp.exp()
    return -torch.where(p>0,p*logp,0.).sum(-1)

def features(row,tokenizer):
    ids=row['ids']
    words=[tokenizer.decode([i],clean_up_tokenization_spaces=False,skip_special_tokens=True) for i in ids]
    text=''.join(words)
    matches=det.time_matches(text)
    canonical=len(matches)==2 and all(re.fullmatch(r'(?:0|[1-9][0-9]*)(?:\.[0-9])?',m['text']) for m in matches)
    rolemap=dict(det.sites(ids,tokenizer))
    flags=[]
    if not canonical:flags.append("outside_canonical_seconds")
    if text!=row['answer']:flags.append('piece_decode_mismatch')
    d=dict(confidence=None,c_int=None,integer_logp=None,format_flags=flags)
    offset=0
    for j,(word,st) in enumerate(zip(words,row['steps'])):
        st.update(token_id=ids[j],piece=word,offset=[offset,offset+len(word)],roles=rolemap.get(j,[]))
        offset+=len(word)
    values=[]
    for side in ('start','end'):
        digits=[]
        for j,roles in rolemap.items():
            tags=[r for r in roles if r.startswith(side+'.') and re.search(r'\.10\^\d+$',r)]
            if not tags:continue
            if len(tags)!=len(roles) or not words[j].strip().isdigit():
                flags.append('mixed_token')
                continue
            digits.append(j)
        d[side+'_indices']=digits
        d[side+'_digits']=sum(sum(c.isdigit() for c in words[j]) for j in digits)
        for attr,out in [('entropy','entropy'),('logp','logp')]:
            d[side+'_'+out]=math.fsum(row['steps'][j][attr] for j in digits)/len(digits) if digits else None
        values.extend(1-row['steps'][j]['h30']/math.log(30) for j in digits)
    if d['start_indices'] and d['end_indices'] and 'mixed_token' not in flags:
        d['integer_logp']=(d['start_logp']+d['end_logp'])/2
        d['c_int']=1/((d['start_entropy']+d['end_entropy'])/2+1e-8)
        if canonical:d['confidence']=min(values)
    return d

def shift(inputs,ids):
    """Predict y_j at prefix length n+j, including the first completion at n-1."""
    l=len(ids)
    assert l and inputs['attention_mask'].all()
    cat=torch.cat((inputs['input_ids'],inputs['input_ids'].new_tensor([ids[:-1]])),1)
    return dict(inputs,input_ids=cat,attention_mask=torch.ones_like(cat))

@torch.inference_mode()
def teacher(model,inputs,ids):
    z=model(**shift(inputs,ids),use_cache=False,logits_to_keep=len(ids)).logits[0].float()
    assert z.size(0)==len(ids)
    lp=z.log_softmax(-1)
    chosen=lp.gather(1,z.new_tensor(ids,dtype=torch.long)[:,None]).flatten()
    return dict(logp=chosen.tolist(),entropy=entropy(lp).tolist(),argmax=z.argmax(-1).tolist())

def check_shift(row,ref):
    # The two BF16 GEMM shapes can differ. Test the alignment against both adjacent shifts.
    h=np.array([v['entropy'] for v in row['steps']]); expected=np.array(ref['entropy'])
    lp=np.array([v['logp'] for v in row['steps']])
    assert np.isfinite(expected).all() and np.isfinite(h).all()
    absdiff=np.abs(h-expected); adj=[float(np.mean(abs(h[:-1]-expected[1:]))),float(np.mean(abs(h[1:]-expected[:-1])))] if len(h)>1 else []
    item=dict(steps=len(h),generated_h=h.tolist(),replay_h=expected.tolist(),mean_abs=float(absdiff.mean()),
              max_abs=float(absdiff.max()),adjacent_mae=adj,lp_mae=float(abs(lp-ref['logp']).mean()),
              top1_matches=int(np.sum(np.array(row['ids'])==ref['argmax'])))
    assert item['mean_abs']<.18 and (not adj or item['mean_abs']<min(adj) or item['max_abs']<.025),item
    return item

@torch.inference_mode()
def greedy(engine,inputs,initial=False,verify=False):
    model=engine.model
    assert not model.training and inputs['input_ids'].shape[0]==1
    n=inputs['input_ids'].size(1)
    hidden=[]
    def capture(mod,args):
        hidden.append(args[0][0,-1].detach().float().cpu().numpy().copy())
    hook=model.lm_head.register_forward_pre_hook(capture) if initial else None
    try:o=model(**inputs,use_cache=True,logits_to_keep=1)
    finally:
        if hook:hook.remove()
    if initial:assert len(hidden)==1 and hidden[0].ndim==1 and np.isfinite(hidden[0]).all()
    ids=[];steps=[]
    for j in range(64):
        z=o.logits[0,-1].float()
        lp=z.log_softmax(-1)
        p=lp.exp()
        top,best=torch.topk(p,30)
        t=int(z.argmax())
        h=float(entropy(lp))
        # Same conditional top-30 distribution as the full 9,404-query script.
        top=top.tolist()
        h30=entropy_top30({'top30':[{'probability':v} for v in top]})
        steps.append(dict(logp=float(lp[t]),entropy=h,h30=h30,top30_mass=math.fsum(top),
                          top30_ids=best.tolist(),top30_probs=top))
        ids.append(t)
        if t in engine.eos or len(ids)==64:break
        o=model(input_ids=inputs['input_ids'].new_tensor([[t]]),
            attention_mask=inputs['attention_mask'].new_ones((1,n+len(ids))),past_key_values=o.past_key_values,
            cache_position=inputs['input_ids'].new_tensor([n+j]),use_cache=True,logits_to_keep=1)
    del o,lp,z,p
    answer=engine.tok.decode(ids,skip_special_tokens=True,clean_up_tokenization_spaces=False)
    row=dict(ids=ids,answer=answer,steps=steps,**parsed(answer,ids[-1] in engine.eos))
    row.update(features(row,engine.tok))
    if verify:
        ref=teacher(model,inputs,ids)
        row['shift_check']=check_shift(row,ref)
    return row,hidden[0] if hidden else None

def self_test(tok):
    assert parsed('The event happens in 1.0 - 3.0 seconds.',True)['interval']==[1.,3.]
    for text,eos,why in [('1 - 2',False,'truncated'),('n/a',True,'parse'),('6.0 - 3.0',True,'nonpositive')]:
        assert parsed(text,eos)['failure']==why
    text='The event happens in 12.3 - 45.6 seconds.'
    ids=tok.encode(text,add_special_tokens=False)
    row=dict(ids=ids,answer=text,steps=[dict(h30=i/100.,entropy=float(i+1),logp=-i/10) for i in range(len(ids))])
    f=features(row,tok)
    idx=f['start_indices']+f['end_indices']
    assert ''.join(row['steps'][i]['piece'] for i in idx)=='1245'
    assert abs(f['confidence']-(1-max(idx)/100/math.log(30)))<1e-9
    assert abs(f['c_int']-1/(np.mean(idx)+1+1e-8))<1e-10
    x=torch.tensor([[1,2,3]])
    v=shift(dict(input_ids=x,attention_mask=torch.ones_like(x)),[4,5,6])
    assert v['input_ids'].tolist()==[[1,2,3,4,5]]
    assert abs(float(entropy(torch.tensor([[.25,.75,0.]]).log()))-.562335145)<1e-6
    assert overlap([1,3],[2,4])==1/3
    return dict(shift=True,entropy=True,integer_mask=True,EOS=True,continuous=True)
