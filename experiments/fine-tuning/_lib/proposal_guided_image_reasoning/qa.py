"""Integer-only teacher forcing. GT is appended as target after the prompt is closed."""
import re
import torch
from torch.nn import functional as F
import baseline_core,decoding
from image_reasoning_frozen.engine import with_ids
from voi.answers import pack,gpu
from . import policy

def encode(tok,s):
    return tok.encode(s,add_special_tokens=False)

def decode(tok,ids):
    return tok.decode(ids,skip_special_tokens=False,clean_up_tokenization_spaces=False)

def isolate(tok,x,question):
    """Remove all absolute times, source question and conversation from this view."""
    seq=x['input_ids'][0].tolist()
    start=tok.convert_tokens_to_ids('<|vision_start|>')
    end=tok.convert_tokens_to_ids('<|vision_end|>')
    spans=[]
    for i,v in enumerate(seq):
        if v==start:spans+=seq[i:seq.index(end,i)+1]
    prompt=policy.REASONER.format(question=question)
    ids=encode(tok,policy.USER.lstrip())+spans+encode(tok,prompt+policy.ANSWER)
    return with_ids(x,ids),prompt

def evidence(h,answer=True):
    pts=', '.join(f'{p:.6f}' for p in h['observation']['source_pts'])
    times=f'Observed frame times (seconds): {pts}'
    note='\nQuestion: '+h['task']+'\nAnswer: '+h['answer']
    return times+(note if answer else '')

def reader(tok,cpu,rounds,before=False):
    """Preserve all original visual spans and their temporal positions."""
    seq=cpu['input_ids'][0].tolist()
    v=tok.convert_tokens_to_ids('<|vision_end|>')
    i=len(seq)-seq[::-1].index(v)
    end=tok.convert_tokens_to_ids(policy.END)
    j=len(seq)-seq[::-1].index(end)-1
    assert seq[j:]==encode(tok,policy.ANSWER)
    original=decode(tok,seq[i:j])
    history='\n'.join(evidence(h,not before or k<len(rounds)-1) for k,h in enumerate(rounds))
    prompt=policy.READER.format(original_timelens_prompt=original,timestamped_qa=history)
    ids=seq[:i]+encode(tok,prompt)+seq[j:]
    return with_ids(cpu,ids),prompt

def target(tok,gt,eos):
    ids=baseline_core.gt_ids(tok,gt,eos)
    roles=dict(decoding.det.sites(ids,tok))
    js=[j for j,tags in roles.items() if tags and all(re.search(r'\.10\^\d+$',r) for r in tags)]
    assert all(decode(tok,[ids[j]]).strip().isdigit() for j in js)
    assert ''.join(decode(tok,[ids[j]]).strip() for j in js)==''.join(f'{s:.1f}'.split('.')[0] for s in gt)
    return ids,js

def example(tok,vid,row,turn):
    rounds=row['rounds'][:turn]
    if turn==3:
        m=row['merged_input']
        x=row['_merged_cpu']
    else:
        x,m=vid.merge([h['observation'] for h in rounds])
    before,b=reader(tok,x,rounds,True)
    after,a=reader(tok,x,rounds)
    addition='\nQuestion: '+rounds[-1]['task']+'\nAnswer: '+rounds[-1]['answer']
    assert a==b+addition
    v0=before['input_ids'][0].tolist()
    v1=after['input_ids'][0].tolist()
    # BPE can merge the newline into the preceding token.
    cut=next((i for i,(p,q) in enumerate(zip(v0,v1)) if p!=q),min(len(v0),len(v1)))
    assert v0[:cut]==v1[:cut] and cut>v0.index(tok.convert_tokens_to_ids('<|vision_end|>'))
    return with_ids(x,v0[:cut]),dict(turn=turn,before_input_ids=v0,after_input_ids=v1,
            before_prompt=b,after_prompt=a,frame_ids=m['frame_ids'],source_pts=m['source_pts'],shared_tokens=cut)

@torch.inference_mode()
def score(engine,vid,rows,turn,gt,probe=False):
    """One visual prefill per trajectory, both teacher-forced suffixes in one call."""
    tok=engine.tok
    model=engine.model
    assert not any(p.requires_grad for p in model.parameters())
    t,js=target(tok,gt,engine.eos[0])
    parts=[example(tok,vid,r,turn) for r in rows]
    batch=pack(engine,[x for x,_ in parts])
    n,p=batch['input_ids'].shape
    base=model.model(**batch,use_cache=True)
    cache=base.past_key_values
    cache.batch_repeat_interleave(2)
    suffixes=[a[k+'_input_ids'][a['shared_tokens']:]+t[:-1] for _,a in parts for k in ('before','after')]
    width=max(map(len,suffixes))
    pads=[width-len(s) for s in suffixes]
    ids=torch.tensor([[tok.pad_token_id]*pad+s for pad,s in zip(pads,suffixes)],device='cuda')
    live=torch.tensor([[0]*pad+[1]*len(s) for pad,s in zip(pads,suffixes)],device='cuda')
    mask=torch.cat([batch['attention_mask'].repeat_interleave(2,dim=0),live],dim=1)
    start=p+base.rope_deltas.repeat_interleave(2,dim=0)
    pos=(start+live.cumsum(-1)-1).masked_fill(live==0,1)
    dec=model.model.language_model(input_ids=ids,attention_mask=mask,position_ids=pos,
                                  past_key_values=cache,use_cache=True)
    # Shift by one. The last prompt token predicts target[0].
    z=model.lm_head(dec.last_hidden_state[:,[width-len(t)+j for j in js]]).float()
    labels=torch.tensor([t[j] for j in js],device='cuda').expand(2*n,-1)
    costs=F.cross_entropy(z.transpose(1,2),labels,reduction='none').cpu().tolist()
    for i,(r,(x,a)) in enumerate(zip(rows,parts)):
        ce0,ce1=costs[2*i:2*i+2]
        b=sum(ce0)/len(js)
        c=sum(ce1)/len(js)
        a.update(target_ids=t,integer_indices=js,before=b,after=c,reward=b-c,
                 before_token_ce=ce0,after_token_ce=ce1,teacher_forcing=True)
        if probe and i==0:
            # Independent full-context pass with no shared decoder state.
            diffs=[]
            for k,expect in [('before',b),('after',c)]:
                inp=with_ids(x,a[k+'_input_ids']+t[:-1])
                raw=model(**gpu(inp),logits_to_keep=len(t),use_cache=False).logits[0].float()
                ref=float(F.cross_entropy(raw[js],labels[0]))
                a[k+'_unshared']=ref
                diffs.append(abs(ref-expect))
            assert max(diffs)<.25,('CE replay drift',diffs)
            a['unshared_max_abs']=max(diffs)
        r['qa']=a
    return [r['qa']['reward'] for r in rows]

