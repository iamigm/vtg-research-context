"""Training-only, paired full-history CE. Never attach a teacher token to a live dialogue."""
import torch
import torch.nn.functional as F
from transformers.cache_utils import DynamicCache
from proposal_guided_image_reasoning.qa import target
from .policy import encode,USER,ANSWER,FINAL,LAYOUT,visual,positions,axis,pad,gpu
from .core import digest

def example(t,r,turn,arm,query):
    h=r['rounds'][turn-1]
    # Keep the actual preceding chat. Only this turn is written as a matched evidence
    # message, so that both probes see identical current pixels and inspection time.
    prefix=t.ids[:t.turn_starts[turn-1]]
    current='Inspection time in seconds: '+h['timestamp_raw']+'\n'+LAYOUT[arm]+'\n'
    pic=t.image_ids(t.chunks[turn])
    same=prefix+encode(t.tok,USER+current)+pic
    qa='\nQuestion: '+h['task']+'\nAnswer: '+h['answer']
    tail='\n'+FINAL.format(query=query)+ANSWER
    suffix=[encode(t.tok,s+tail) for s in ('',qa)]
    return same,suffix,dict(turn=turn,shared_tokens=len(same),common_prompt=current,before_prompt=tail,after_prompt=qa+tail,
        before_input_ids=same+suffix[0],after_input_ids=same+suffix[1],history_sha256=digest(prefix),
        image=h['observation']['image'],frame_ids=r['_initial_frames']+[i for o in r['rounds'][:turn] for i in o['observation']['frame_ids']],
        source_pts=h['observation']['source_pts'])

@torch.no_grad()
def score(engine,ts,rs,turn,arm,query,gt,off,offset,probe):
    model,tok=engine.model,engine.tok
    assert not any(p.requires_grad for p in model.parameters())
    label,js=target(tok,gt,engine.eos[0])
    parts=[example(t,r,turn,arm,query) for t,r in zip(ts,rs)]
    # Slice the OFF cache at the initial response, prior to any generated action.
    # A new KV container is built from views, never mutated by generation or policy training.
    width=off.base_width; start=ts[0].start
    assert all(t.ids[:t.start]==ts[0].ids[:start] for t in ts)
    def part(x):return x[offset:offset+len(ts),:,:width,:]
    cache=DynamicCache([(part(k),part(v)) for k,v in off.cache.to_legacy_cache()])
    ids,live,pads=pad([prefix[start:] for prefix,_,_ in parts],tok.pad_token_id)
    vis=visual([x for t in ts for x in t.chunks[1:turn+1]])
    base_mask=off.mask[offset:offset+len(ts),:width]
    mask=torch.cat((base_mask,live),1)
    assert (base_mask.sum(1)==start).all()
    rope=positions(model,ids,live,vis)+off.base_next[offset:offset+len(ts)][None,:,None]
    for i,(prefix,_,_) in enumerate(parts):
        full=torch.tensor([prefix])
        rp=positions(model,full,torch.ones_like(full),visual(ts[i].chunks[:turn+1]))
        assert torch.equal(rope[:,i,pads[i]:],rp[:,0,start:])
        assert int(mask[i].sum())==len(prefix)
    o=model.model(**gpu(dict(input_ids=ids,attention_mask=mask,position_ids=axis(rope,mask),**vis)),past_key_values=cache,use_cache=True)
    cache=o.past_key_values
    cache.batch_repeat_interleave(2)
    seqs=[s+label[:-1] for _,choices,_ in parts for s in choices]
    text,active,lp=pad(seqs,tok.pad_token_id)
    mask=torch.cat((mask.repeat_interleave(2,0),active),1)
    nextpos=(rope.masked_fill(live[None]==0,-1).amax((0,2))+1).repeat_interleave(2)
    pos=(nextpos[:,None]+active.cumsum(1)-1).masked_fill(active==0,1)
    dec=model.model.language_model(input_ids=text.cuda(),attention_mask=mask.cuda(),position_ids=pos.cuda(),
                                  past_key_values=cache,use_cache=True)
    z=model.lm_head(dec.last_hidden_state[:,[text.size(1)-len(label)+j for j in js]]).float()
    labels=torch.tensor([label[j] for j in js],device='cuda').expand(len(seqs),-1)
    costs=F.cross_entropy(z.transpose(1,2),labels,reduction='none').tolist()
    for i,(t,r,(_,_,a)) in enumerate(zip(ts,rs,parts)):
        before,after=costs[2*i:2*i+2];b=sum(before)/len(js);c=sum(after)/len(js)
        a.update(target_ids=label,integer_indices=js,before=b,after=c,reward=b-c,before_token_ce=before,
                 after_token_ce=after,teacher_forcing=True,positions_checked=True)
        if probe and i==0:
            diffs=[]
            for k,expected in [('before',b),('after',c)]:
                x=torch.tensor([a[k+'_input_ids']+label[:-1]])
                full_vis=visual(t.chunks[:turn+1])
                ref=model(**gpu(dict(input_ids=x,attention_mask=torch.ones_like(x),**full_vis)),use_cache=False,
                          logits_to_keep=len(label)).logits[0].float()
                ce=float(F.cross_entropy(ref[js],labels[0]))
                a[k+'_unshared']=ce
                diffs.append(abs(ce-expected))
            assert max(diffs)<.25,('CE reference',diffs)
            a['unshared_max_abs']=max(diffs)
        r['qa']=a
    return [r['qa']['reward'] for r in rs]
