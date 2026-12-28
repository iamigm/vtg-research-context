"""Online multimodal dialogue and token-level on-policy GRPO.
Only emitted assistant spans are scored. The frozen initial reply, all user turns
and the exact video patches are condition variables, including in gradient replay.
"""
import math,re
import torch
from voi.answers import gpu
from provenance import digest
import decoding

PROMPTS={
 'purpose':["What specific visual information would help you check your current interval for the original query? State one observation goal in a short sentence.",48],
 'hypothesis':["Give one testable visual hypothesis addressing that goal. State a single observable claim, without explanation.",48],
 'timestamp':["Choose one time anywhere in this {duration:.3f} second video to inspect nearby unseen frames and improve localization of the original query. Return only a single number in seconds, without units.",24],
 'retry':["Please give your chosen time as just one number in seconds.",24],
 'caption':["Describe concrete visible facts in these new frames relevant to your observation goal. Mention only what you see, in one short sentence.",72],
 'verification':["Test your visual hypothesis using these new frames. Begin with Supported, Contradicted or Unclear. Give one short reason grounded in the visible evidence.",80],
 'assessment':["Considering the original query and all visual evidence so far, is the current predicted interval still valid? Briefly explain whether to keep or revise it in one sentence.",64],
 'prediction':["Give your current best interval for the original query using all frames observed so far. Keep or revise the previous prediction. Output only: The event happens in <start time> - <end time> seconds.",48],
}
END='<|im_end|>'
USER='\n<|im_start|>user\n'
ANSWER='<|im_end|>\n<|im_start|>assistant\n'

def timestamp(text):
    # No grammar mask and no candidate list. Accept one decimal or clock time.
    text=text.strip().replace('−','-')
    vals=re.findall(r'[-+]?(?:\d+:){0,2}(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][-+]?\d+)?',text)
    if len(vals)!=1:return None
    try:
        parts=vals[0].lstrip('+-').split(':')
        t=sum(float(x)*60**i for i,x in enumerate(reversed(parts)))
        if vals[0].startswith('-'):t=-t
        if math.isfinite(t):return t
    except (ValueError,OverflowError):pass

def verdict(text):
    m=re.search(r'\b(supported|contradicted|unclear)\b',text,re.I)
    return m[1].capitalize() if m else 'Unparsed'

def parse_prediction(turn):
    return dict(answer=turn['text'],ids=turn['ids'],**decoding.parsed(turn['text'],turn['eos']))

def visual_items(data):
    return {k:torch.cat([x[k] for x in data]) for k in ('pixel_values_videos','video_grid_thw')}

class Trace:
    def __init__(self,initial,answer,tok):
        self.tok=tok
        self.ids=initial['input_ids'][0].tolist()+answer['ids']
        self.chunks=[initial]
        self.offset=0
        self.grids_from=0
        self.actions=[]
        self.stop=tok.convert_tokens_to_ids(END)
        self.start=len(self.ids)
        self.pos=[]

    def append_prompt(self,prompt,extra):
        encode=lambda text:self.tok.encode(text,add_special_tokens=False)
        if self.ids[-1]!=self.stop:self.ids.append(self.stop)
        self.ids+=encode(USER)
        if extra is not None:
            self.ids+=extra['input_ids'][0].tolist()
            self.chunks.append(extra)
        self.ids+=encode(prompt+ANSWER)

    def replay(self):
        ids=torch.tensor([self.ids],dtype=torch.long)
        return dict(input_ids=ids,attention_mask=torch.ones_like(ids),**visual_items(self.chunks))

    def spans(self):
        idx=[];old=[]
        for a in self.actions:
            i=a['start']
            assert i>self.start and self.ids[i:i+len(a['ids'])]==a['ids']
            assert not idx or idx[-1]<i-1
            idx+=range(i,i+len(a['ids']))
            old+=a['logp']
        assert len(idx)==len(old)>0
        return idx,old

    def audit(self,model):
        x=self.replay()
        pos,_=model.model.get_rope_index(x['input_ids'],video_grid_thw=x['video_grid_thw'],attention_mask=x['attention_mask'])
        # Cached suffix positions are checked on every turn, including after
        # unequal-length completions and the addition of new visual patches.
        for start,end,p in self.pos:
            assert torch.equal(p,pos[:,0,start:end]),(start,end)
        ix,_=self.spans()
        assert min(ix)>self.start and len(self.chunks)==4
        assert not set(self.ids[i] for i in ix)&{model.config.video_token_id,model.config.image_token_id}
        return dict(positions_checked=True,policy_tokens=len(ix),context_tokens=len(self.ids),
                    initial_frozen_tokens=self.start,excluded_tokens=len(self.ids)-len(ix),spans=len(self.actions))

class Dialogue:
    """Reuse only the current policy's KV prefix. Branches never share sampled text."""
    def __init__(self,engine,traces,seed,greedy):
        self.e=engine
        self.ts=traces
        self.gen=torch.Generator(device='cuda').manual_seed(seed)
        self.greedy=greedy
        self.clear()

    def clear(self):
        self.cache=None
        self.mask=None
        self.next=torch.zeros(len(self.ts),dtype=torch.long)
        for t in self.ts:t.offset=t.grids_from=0

    @torch.no_grad()
    def ask(self,field,turn,duration,extras=None):
        template,limit=PROMPTS[field]
        prompt=template.format(duration=duration)
        model=self.e.model
        ts=self.ts
        n=len(ts)
        for i,t in enumerate(ts):t.append_prompt(prompt,extras[i] if extras else None)
        first=self.cache is None and all(t.ids==ts[0].ids for t in ts) and len(ts[0].chunks)==1
        items=ts[:1] if first else ts
        seqs=[t.ids[t.offset:] for t in items]
        width=max(map(len,seqs))
        pads=[width-len(s) for s in seqs]
        ids=torch.tensor([[self.e.tok.pad_token_id]*p+s for p,s in zip(pads,seqs)])
        mask=torch.tensor([[0]*p+[1]*len(s) for p,s in zip(pads,seqs)])
        vids=[x for t in items for x in t.chunks[t.grids_from:]]
        visual=visual_items(vids) if vids else {}
        pos,_=model.model.get_rope_index(ids,video_grid_thw=visual.get('video_grid_thw'),attention_mask=mask)
        pos=pos+self.next[:len(items)][None,:,None]
        self.next=(pos.amax((0,2))+1).expand(n).clone()
        for i,t in enumerate(ts):
            j=0 if first else i
            t.pos.append((t.offset,len(t.ids),pos[:,j,pads[j]:].clone()))
            t.offset=len(t.ids)
            t.grids_from=len(t.chunks)
        mask=mask.to('cuda')
        if self.mask is not None:mask=torch.cat([self.mask,mask],1)
        # Cached visual turns have repeated temporal RoPE IDs and no local zero.
        # Give FA2 the separate, monotonic sequence axis supported by Qwen3-VL,
        # retaining the three original time/height/width axes for rotary encoding.
        if self.cache is not None and visual:
            seq_pos=mask.long().cumsum(-1)[:,-width:]-1
            pos=torch.cat([seq_pos.cpu().unsqueeze(0),pos],dim=0)
        o=model(input_ids=ids.to('cuda'),position_ids=pos.to('cuda'),attention_mask=mask,
                **gpu(visual),past_key_values=self.cache,use_cache=True,logits_to_keep=1)
        self.cache=o.past_key_values
        if first and n>1:
            self.cache.batch_repeat_interleave(n)
            mask=mask.expand(n,-1)
        self.mask=mask
        length=mask.shape[1]
        assert self.cache.get_seq_length()==length
        z=o.logits[:,-1].expand(n,-1).float()
        del o
        ends=torch.tensor(self.e.eos,device='cuda')
        positions=self.next.to('cuda')[:,None]
        emitted=[];probs=[]
        done=torch.zeros(n,dtype=torch.bool,device='cuda')
        # Text completions are sampled freely from the normal model logits.
        for j in range(limit):
            lp=z.log_softmax(-1)
            token=(z if self.greedy else z-torch.empty_like(z).exponential_(generator=self.gen).log()).argmax(-1)
            emitted.append(token)
            probs.append(lp.gather(-1,token[:,None])[:,0])
            done|=(token[:,None]==ends).any(-1)
            if bool(done.all()) or j==limit-1:break
            mask=torch.cat([mask,mask.new_ones(n,1)],1)
            o=model.model.language_model(input_ids=token[:,None],attention_mask=mask,
                position_ids=positions+j,past_key_values=self.cache,use_cache=True)
            z=model.lm_head(o.last_hidden_state[:,-1]).float()
        # Reconsume each true answer (with EOS) once in the following user
        # prefill, so no artificial post-EOS tokens can enter a later turn.
        self.cache.crop(length)
        results=[]
        for t,seq,logs in zip(ts,torch.stack(emitted,1).tolist(),torch.stack(probs,1).tolist()):
            stop=next((i+1 for i,x in enumerate(seq) if x in self.e.eos),len(seq))
            seq=seq[:stop]
            assert not set(seq)&{model.config.video_token_id,model.config.image_token_id,model.config.vision_start_token_id}
            text=self.e.tok.decode(seq,skip_special_tokens=True,clean_up_tokenization_spaces=False)
            action=dict(field=field,turn=turn,prompt=prompt,ids=seq,logp=logs[:stop],
                        start=len(t.ids),text=text,eos=seq[-1] in self.e.eos)
            t.actions.append(action)
            t.ids+=seq
            results.append(action)
        return results

def collect(engine,vid,initial,arm,seed,greedy):
    count=1 if greedy else 4
    traces=[Trace(vid.initial()[0],initial,engine.tok) for _ in range(count)]
    chat=Dialogue(engine,traces,seed,greedy)
    rows=[dict(rounds=[]) for t in traces]
    for turn in (1,2,3):
        start=[len(t.actions) for t in traces]
        items=[dict(purpose='',caption='',hypothesis='',verification='',verdict='',assessment='') for t in traces]
        def ask(field,extras=None):
            acts=chat.ask(field,turn,vid.plan['D'],extras)
            for r,a in zip(items,acts):
                if field=='prediction':r['prediction']=parse_prediction(a)
                elif field=='timestamp':r['timestamp_raw']=a['text']
                else:r[field]=a['text']
        if arm in 'DE':ask('purpose')
        if arm=='E':ask('hypothesis')
        ask('timestamp')
        extras=[]
        for i,(t,r,row) in enumerate(zip(traces,items,rows)):
            req=timestamp(r['timestamp_raw'])
            if req is None:
                # Request only a format repair on the offending branch. The
                # malformed response and correction both count toward policy loss.
                chat.clear()
                single=Dialogue(engine,[t],seed+1000000*turn+10000*i,greedy)
                for _ in range(4):
                    retry=single.ask('retry',turn,vid.plan['D'])[0]
                    r['timestamp_raw']=retry['text']
                    req=timestamp(retry['text'])
                    if req is not None:break
                if req is None:raise ValueError(('no single timestamp',t.actions[-5:]))
                del single
                chat.clear()
            r['requested']=req
            chunk,r['observation']=vid.take(req,[v['observation'] for v in row['rounds']])
            extras.append(chunk)
        if arm=='D':ask('caption',extras)
        if arm=='E':
            ask('verification',extras)
            for r in items:r['verdict']=verdict(r['verification'])
        if arm in 'DE':ask('assessment')
        ask('prediction',extras if arm=='C' else None)
        for row,r,t,j in zip(rows,items,traces,start):
            r['policy_tokens']=sum(len(a['ids']) for a in t.actions[j:])
            row['rounds'].append(r)
    del chat
    for t,r in zip(traces,rows):
        idx,_=t.spans()
        r.update(actions=t.actions,policy_tokens=len(idx),context_ids=t.ids,context_sha256=digest(t.ids))
        assert len(idx)==sum(x['policy_tokens'] for x in r['rounds'])
    return rows,traces

def backward(model,t,adv,denom=16,probe=False):
    """One PPO-style GRPO update at the behavior weights, beta=0.
    Evaluate only the next-token logits at action positions. In exact arithmetic
    the ratio at the first update is 1. Record the BF16 replay deviation as well.
    """
    ix,logp=t.spans()
    x=gpu(t.replay())
    actions=torch.tensor(ix,device='cuda')
    targets=x['input_ids'][0,actions]
    old=torch.tensor(logp,device='cuda',dtype=torch.float32)
    z=model(**x,use_cache=False,logits_to_keep=actions-1).logits[0].float()
    assert z.shape[0]==len(ix)
    raw=z.log_softmax(-1).gather(1,targets[:,None]).flatten()
    error=(raw.detach()-old).abs()
    # Same parameters, single optimizer iteration. Forward uses the actual
    # cached-generation log p; gradients come from the full causal replay.
    current=old+(raw-raw.detach())
    ratio=(current-old).exp()
    loss=-torch.minimum(ratio*adv,ratio.clamp(.8,1.2)*adv).mean()
    assert torch.isfinite(loss) and torch.isfinite(error).all()
    # A tied group must produce zero real gradient. Separately check that the
    # policy score itself remains differentiable without accumulating a gradient
    # or assigning an artificial reward to any rollout.
    probe_norm=None
    if probe:
        params=[p for p in model.parameters() if p.requires_grad]
        grads=torch.autograd.grad(raw.mean(),params,retain_graph=True)
        probe_norm=float(torch.stack([g.float().square().sum() for g in grads]).sum().sqrt())
        assert math.isfinite(probe_norm) and probe_norm>0
        del grads
    (loss/denom).backward()
    return dict(score_gradient_probe=probe_norm,tokens=len(ix),replay_mean_abs=float(error.mean()),replay_max_abs=float(error.max()),
                loss=float(loss.detach()),surprisal=float(-old.mean()))

