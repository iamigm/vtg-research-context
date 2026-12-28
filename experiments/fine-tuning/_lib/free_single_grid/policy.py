"""One append-only conversation, two disjoint adapter-specific KV streams."""
import torch
from transformers.cache_utils import DynamicCache
from voi.answers import gpu
from image_reasoning.policy import END, USER, ANSWER, timestamp,parse_prediction
from proposal_guided_image_reasoning.policy import assign

QUESTION="""Use the original video, the target event, and all observations so far.
What is still uncertain about when the event occurs? Choose one unresolved
visual fact whose answer could change or confirm the predicted interval.
Ask one short, open-ended question that a new image could answer.
Build on earlier answers. Revisit a fact only if checking it at another
time could resolve a remaining uncertainty. Output only the question."""
TIMESTAMP="""Choose the one moment where looking again is most likely to resolve
the uncertainty behind your question and help locate the full event.
You may inspect any time in the video, including outside the initial estimate.
Video duration: {duration} seconds. Output only one timestamp in seconds."""
IMAGE_ANSWER="""Answer your latest visual question in one short sentence using
what is visible in the new image. If the relevant detail is unclear, say so.
Do not infer it from your earlier prediction."""
FINAL="""Use the original video and all observations to locate the full event
described by the original query: '{query}'.
The inspection times are where you looked. They do not define the event's
boundaries. Keep or revise the initial estimate according to the evidence.
Output only: The event happens in <start time> - <end time> seconds."""
LAYOUT={'Single':'The image shows the frame nearest the requested time. Ignore gray padding or a missing frame.',
        'Grid':'This one image is a 3 by 3 grid in time order from top left to bottom right, spaced 0.125 seconds apart. The center is the frame nearest the requested time. Distinguish the center from the earlier and later views. Ignore empty gray cells and gaps.'}
PROMPTS=dict(question=QUESTION,timestamp=TIMESTAMP,answer=IMAGE_ANSWER,final=FINAL,layout=LAYOUT)
LIMITS=dict(question=36,timestamp=12,answer=48,final=64)
def encode(tok,s):return tok.encode(s,add_special_tokens=False)
def visual(chunks):
    return {k:torch.cat([x[k] for x in chunks if k in x]) for k in
            ('pixel_values_videos','video_grid_thw','pixel_values','image_grid_thw') if any(k in x for x in chunks)}

def positions(model,ids,live,vis):
    rope,_=model.model.get_rope_index(ids,attention_mask=live,video_grid_thw=vis.get('video_grid_thw'),image_grid_thw=vis.get('image_grid_thw'))
    return rope

def pad(seqs,token):
    width=max(map(len,seqs))
    pads=[width-len(x) for x in seqs]
    ids=torch.tensor([[token]*p+x for x,p in zip(seqs,pads)])
    mask=torch.tensor([[0]*p+[1]*len(x) for x,p in zip(seqs,pads)])
    return ids,mask,pads

def axis(rope,mask):
    # FA2 receives the linear text positions separately from Qwen's three M-RoPE axes.
    pos=(mask.cumsum(-1)-1).masked_fill(mask==0,1)
    return torch.cat([pos[None,:,-rope.shape[-1]:],rope])

class Trace:
    def __init__(self,video,initial,tok):
        self.tok=tok
        self.ids=video['input_ids'][0].tolist()+initial['ids']
        self.chunks=[video]
        self.actions=[]
        self.messages=[]
        self.turn_starts=[]
        self.image_spans=[]
        self.stop=tok.convert_tokens_to_ids(END)
        self.close()
        self.start=len(self.ids)
    def close(self):
        if self.ids[-1]!=self.stop:self.ids.append(self.stop)
    def user(self,field,prompt,chunk=None):
        if field=='question':self.turn_starts.append(len(self.ids))
        self.ids+=encode(self.tok,USER)
        if chunk is not None:
            assert field=='answer'
            self.chunks.append(chunk)
            pic=self.image_ids(chunk)
            self.image_spans.append([len(self.ids),len(self.ids)+len(pic)])
            self.ids+=pic
        self.ids+=encode(self.tok,prompt+ANSWER)
    def image_ids(self,x):
        nt=int(x['image_grid_thw'].prod())//4
        conv=self.tok.convert_tokens_to_ids
        return [conv('<|vision_start|>')]+[conv('<|image_pad|>')]*nt+[conv('<|vision_end|>')]
    def spans(self):
        offsets=[];logs=[]
        for a in self.actions:
            u=a['start'];v=u+len(a['ids'])
            assert u>self.start and self.ids[u:v]==a['ids']
            offsets.extend(range(u,v));logs.extend(a['logp'])
        return offsets,logs
    def full(self,model,stop=None,n=None):
        ids=torch.tensor([self.ids[:stop]])
        vis=visual(self.chunks[:n])
        mask=torch.ones_like(ids)
        return ids,mask,vis,positions(model,ids,mask,vis)

class Stream:
    """Never pass one adapter's KV to another. Token IDs and image handles are shared."""
    def __init__(self,owner,ts,active,multiplicity,probe):
        self.owner=owner
        self.e=owner.engine
        self.ts=ts
        self.active=active
        self.probe=probe
        self.g=multiplicity
        self.cache=None
        self.offset=[0]*len(ts)
        self.next=torch.zeros(len(ts),dtype=torch.long)
        self.mask=None
        self.chunks=0
        self.checks=[]
        self.prefix=None
    @torch.no_grad()
    def prefill(self,repeat=1):
        assert self.active!=self.owner.off
        ts=self.ts[::repeat]
        if repeat>1:assert all(t.ids==ts[i//repeat].ids for i,t in enumerate(self.ts))
        ids,live,pads=pad([t.ids[self.offset[i*repeat]:] for i,t in enumerate(ts)],self.e.tok.pad_token_id)
        vis=visual([x for t in ts for x in t.chunks[self.chunks:]])
        rope=positions(self.e.model,ids,live,vis)+self.next[::repeat][None,:,None]
        self.next=(rope.masked_fill(live[None]==0,-1).amax((0,2))+1).repeat_interleave(repeat)
        mask=torch.cat([self.mask,live],1) if self.mask is not None else live
        if self.probe:
            for i,t in enumerate(ts):
                _,_,_,full=t.full(self.e.model)
                first=self.offset[i*repeat]
                assert torch.equal(rope[:,i,pads[i]:],full[:,0,first:]),(self.active,first)
                assert int(mask[i].sum())==len(t.ids)
        x=dict(input_ids=ids,attention_mask=mask,position_ids=axis(rope,mask),**vis)
        o=self.e.model(**gpu(x),past_key_values=self.cache,use_cache=True,logits_to_keep=1)
        z=o.logits[:,-1].float()
        if self.probe:
            # Independent unpadded replay including every video and image so far.
            t=ts[0]
            ii,mm,vv,full=t.full(self.e.model)
            ref=self.e.model(**gpu(dict(input_ids=ii,attention_mask=mm,position_ids=axis(full,mm),**vv)),
                             use_cache=False,logits_to_keep=1).logits[0,-1].float()
            mean=float((z[0]-ref).abs().mean())
            rel=float((z[0]-ref).norm()/ref.norm())
            assert rel<.065,(rel,mean)
            self.checks.append(dict(length=len(t.ids),images=len(t.chunks)-1,mask=True,rope=True,
                                    rel=rel,mae=mean,top1_same=bool(z[0].argmax()==ref.argmax())))
        self.cache=o.past_key_values
        if repeat>1:
            self.cache.batch_repeat_interleave(repeat)
            z=z.repeat_interleave(repeat,0)
        self.mask=mask.repeat_interleave(repeat,0)
        self.chunks=len(ts[0].chunks)
        self.offset=[len(t.ids) for t in self.ts]
        assert self.cache.get_seq_length()==self.mask.size(1)
        return z
    @torch.no_grad()
    def generate(self,field,turn,prompts,seeds,images=None):
        assert self.active==(field in ('question','timestamp')) and self.active!=self.owner.off
        if not self.active:assert not any(p.requires_grad for p in self.e.model.parameters())
        g=self.g
        if not self.active and self.cache is None:
            # Prefill the common full video and frozen initial answer once per query.
            raise AssertionError('OFF prefix must precede the first question')
        for i,t in enumerate(self.ts):
            t.user(field,prompts[i//g],images[i] if images else None)
        z=self.prefill(g if self.cache is None else 1)
        n=len(self.ts);limit=LIMITS[field];sample=self.active and g>1
        generators=[torch.Generator(device='cuda').manual_seed(seed+100000*(turn*2+(field=='timestamp'))) for seed in seeds] if sample else []
        ends=torch.tensor(self.e.eos,device='cuda')
        pos=self.next.cuda()[:,None]
        mask=self.mask.cuda()
        width=mask.shape[1]
        emitted=[];probs=[]
        done=torch.zeros(n,dtype=torch.bool,device='cuda')
        for j in range(limit):
            if sample:
                noise=torch.empty_like(z)
                for q,rng in enumerate(generators):
                    noise[q*g:(q+1)*g].exponential_(generator=rng)
                token=(z-noise.log_()).argmax(-1)
            else:token=z.argmax(-1)
            emitted.append(token)
            if self.active:probs.append(z.log_softmax(-1).gather(1,token[:,None])[:,0])
            done|=(token[:,None]==ends).any(-1)
            if j==limit-1 or bool(done.all()):break
            mask=torch.cat([mask,mask.new_ones((n,1))],1)
            o=self.e.model.model.language_model(input_ids=token[:,None],attention_mask=mask,
                  position_ids=pos+j,past_key_values=self.cache,use_cache=True)
            z=self.e.model.lm_head(o.last_hidden_state[:,-1]).float()
        # Remove padding and post-EOS generations. Each stream later reconsumes only the actual tokens.
        self.cache.crop(width)
        results=[]
        scores=torch.stack(probs,1).tolist() if probs else [None]*n
        for i,(t,seq) in enumerate(zip(self.ts,torch.stack(emitted,1).tolist())):
            seq=seq[:next((j+1 for j,v in enumerate(seq) if v in self.e.eos),len(seq))]
            assert not set(seq)&{self.e.model.config.video_token_id,self.e.model.config.image_token_id,self.e.model.config.vision_start_token_id}
            text=self.e.tok.decode(seq,skip_special_tokens=True,clean_up_tokenization_spaces=False)
            a=dict(field=field,turn=turn,header='',prompt=prompts[i//g],ids=seq,start=len(t.ids),
                   text=text,eos=seq[-1] in self.e.eos,truncated=seq[-1] not in self.e.eos)
            if self.active:
                a['logp']=scores[i][:len(seq)]
                t.actions.append(a)
            t.messages.append(a)
            t.ids+=seq
            t.close()
            results.append(a)
        return results

def backward(model,traces,rows,probe=False):
    """Differentiate one shared prompt and four batched suffixes; send dKV back once."""
    first=traces[0]
    cut=first.actions[0]['start']
    prefix=first.ids[:cut]
    ids,mask,vis,rope=first.full(model,cut,1)
    o=model.model(**gpu(dict(input_ids=ids,attention_mask=mask,position_ids=axis(rope,mask),**vis)),use_cache=True)
    shared=[o.last_hidden_state[:,-1:]]+[z for p in o.past_key_values.to_legacy_cache() for z in p]
    leaf=[v.detach().requires_grad_(True) for v in shared]
    cache=DynamicCache(list(zip(leaf[1::2],leaf[2::2])))
    cache.batch_repeat_interleave(len(traces))
    suffixes=[];points=[];labels=[];olds=[];weights=[];lens=[];positions_full=[]
    for t,r in zip(traces,rows):
        ix,old=t.spans()
        assert t.ids[:cut]==prefix and ix[0]==cut and ix[-1]<t.image_spans[2][0]
        assert len(ix)==r['policy_tokens'] and len(ix)==len(set(ix))
        tail=t.ids[cut:ix[-1]]
        suffixes.append(tail)
        points.append([i-cut for i in ix])
        labels.extend(t.ids[i] for i in ix)
        olds+=old;weights+=r['token_advantages'];lens.append(len(ix))
        _,_,_,rp=t.full(model,ix[-1],3)
        assert torch.equal(rp[:,:,:cut],rope)
        positions_full.append(rp[:,0,cut:])
    ids,live,pads=pad(suffixes,first.tok.pad_token_id)
    vs=visual([x for t in traces for x in t.chunks[1:3]])
    mask=torch.cat([mask.expand(len(traces),-1),live],1)
    rope_tail=positions(model,ids,live,vs)+rope.max()+1
    for i,(expected,p) in enumerate(zip(positions_full,pads)):
        assert torch.equal(rope_tail[:,i,p:],expected)
    dec=model.model(**gpu(dict(input_ids=ids,attention_mask=mask,position_ids=axis(rope_tail,mask),**vs)),
                    past_key_values=cache,use_cache=True)
    chosen=[]
    for i,(ix,padsize) in enumerate(zip(points,pads)):
        # Token at logical index j is scored with the immediately preceding hidden state.
        idx=torch.tensor(ix[1:],device='cuda')-1+padsize
        chosen.extend([leaf[0][0],dec.last_hidden_state[i].index_select(0,idx)])
    z=model.lm_head(torch.cat(chosen)).float()
    raw=z.log_softmax(-1).gather(1,torch.tensor(labels,device='cuda')[:,None]).flatten()
    old=raw.new_tensor(olds);weight=raw.new_tensor(weights)
    assert raw.shape==old.shape==weight.shape
    err=(raw.detach()-old).abs()
    ratio=(raw-old).exp()
    value=-torch.minimum(ratio*weight,ratio.clamp(.8,1.2)*weight)
    loss=torch.stack([p.mean() for p in value.split(lens)])
    assert torch.isfinite(loss).all()
    norm=None
    if probe:
        gradients=torch.autograd.grad(raw.mean(),[p for p in model.parameters() if p.requires_grad],retain_graph=True)
        norm=float(torch.stack([v.float().square().sum() for v in gradients]).sum().sqrt())
        assert norm>0 and float(err.mean())<.2,('GRPO replay',norm,float(err.mean()))
        del gradients
    (loss.sum()/16).backward()
    gradients=[(v,k.grad) for v,k in zip(shared,leaf) if v.requires_grad]
    assert all(g is not None for v,g in gradients)
    torch.autograd.backward([v for v,g in gradients],[g for v,g in gradients])
    for r,n,e,l in zip(rows,lens,err.split(lens),loss.detach().tolist()):
        r['gradient_replay']=dict(tokens=n,prefix=cut,score_gradient_probe=norm,positions_checked=True,
            replay_mean_abs=float(e.mean()),replay_max_abs=float(e.max()),loss=l)
    return float(loss.detach().mean())
