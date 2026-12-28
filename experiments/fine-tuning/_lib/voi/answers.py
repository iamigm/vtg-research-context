"""Free greedy grounding with the original parser and FP32 top-30 entropy."""
import math
import torch
import decoding
from deterministic_rollout300_report import overlap

def tiou(row,gt):
    return 0. if row['failure'] else float(overlap(row['interval'],gt))

def valid_H(r):
    if r['failure']:return math.log(30)
    means=[]
    for side in ('start','end'):
        ix=r[side+'_indices']
        if not ix:raise ValueError('Parsed answer has no integer token: '+r['answer'])
        means.append(math.fsum(r['steps'][i]['h30'] for i in ix)/len(ix))
    return sum(means)*.5

def check_entropy(r):
    # Separate scalar check using a max-shifted log partition function.
    if r['failure']:return math.log(30)
    means=[]
    for edge in ('start','end'):
        values=[]
        for i in r[edge+'_indices']:
            z=r['steps'][i]['top30_logits']
            p=[math.exp(x-max(z)) for x in z]
            den=math.fsum(p)
            values.append(-math.fsum((x/den)*math.log(x/den) for x in p if x))
        means.append(math.fsum(values)/len(values))
    return sum(means)/2

def gpu(cpu):
    return {k:v.to('cuda',non_blocking=True) for k,v in cpu.items()}

def pack(engine,items):
    maxlen=max(x['input_ids'].shape[1] for x in items)
    pad=engine.tok.pad_token_id
    def stack(k,val):
        return torch.cat([torch.nn.functional.pad(x[k],(maxlen-x[k].size(1),0),value=val) for x in items])
    return gpu(dict(input_ids=stack('input_ids',pad),attention_mask=stack('attention_mask',0),
        pixel_values_videos=torch.cat([x['pixel_values_videos'] for x in items]),
        video_grid_thw=torch.cat([x['video_grid_thw'] for x in items])))

@torch.inference_mode()
def greedy(engine,items):
    x=pack(engine,items) if len(items)>1 else gpu(items[0])
    batch,n=x['input_ids'].shape
    assert not engine.model.training
    mask=x['attention_mask']
    o=engine.model(**x,use_cache=True,logits_to_keep=1)
    ids=[];best=[];tops=[]
    ends=torch.tensor(engine.eos,device='cuda')
    finished=torch.zeros(batch,dtype=torch.bool,device='cuda')
    for j in range(64):
        z=o.logits[:,-1].float()
        t=z.argmax(-1)
        values,inds=torch.topk(z,30,dim=-1)
        ids.append(t);best.append(inds);tops.append(values)
        finished|=(t[:,None]==ends).any(-1)
        if j==63 or (j>=6 and bool(finished.all())):break
        mask=torch.cat((mask,mask.new_ones(batch,1)),1)
        o=engine.model(input_ids=t[:,None],attention_mask=mask,past_key_values=o.past_key_values,
            cache_position=torch.tensor([n+j],device='cuda'),use_cache=True,logits_to_keep=1)
    z=torch.stack(tops,1)
    lp=torch.log_softmax(z.float(),-1)
    h=decoding.entropy(lp).tolist()
    chosen=torch.stack(ids,1).tolist()
    raw=z.tolist();indices=torch.stack(best,1).tolist()
    result=[]
    for b,seq in enumerate(chosen):
        length=next((i+1 for i,x in enumerate(seq) if x in engine.eos),len(seq))
        seq=seq[:length]
        answer=engine.tok.decode(seq,skip_special_tokens=True,clean_up_tokenization_spaces=False)
        # Reuse token roles from the original deterministic rollout.
        roles=dict(decoding.det.sites(seq,engine.tok))
        r=dict(answer=answer,ids=seq,steps=[dict(h30=h[b][j],top30_ids=indices[b][j],
                 top30_logits=raw[b][j]) for j in range(length)],**decoding.parsed(answer,seq[-1] in engine.eos))
        for edge in ('start','end'):
            r[edge+'_indices']=[j for j,tags in roles.items() if any(tag.startswith(edge+'.') and
                decoding.re.search(r'\.10\^\d+$',tag) for tag in tags)]
        r['H']=valid_H(r)
        assert abs(r['H']-check_entropy(r))<2e-6 and 0<=r['H']<=math.log(30)+2e-6
        result.append(r)
    return result

def reward(arm,initial,final,gt=None):
    if arm=='A':
        assert gt is None
        return initial['H']-final['H']
    assert arm=='B' and gt is not None
    return tiou(final,gt)-tiou(initial,gt)

def advantages(rewards):
    t=torch.tensor(rewards,dtype=torch.float64)
    return ((t-t.mean())/(t.std(correction=0)+1e-6)).tolist()
