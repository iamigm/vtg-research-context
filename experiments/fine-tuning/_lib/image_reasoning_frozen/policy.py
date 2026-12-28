"""LoRA policy, environment injection and exact shared-prefix GRPO graph."""
import math,re
import torch
from transformers.cache_utils import DynamicCache
from voi.answers import gpu
from image_reasoning.policy import Trace as Original, visual_items, END, USER, ANSWER, verdict
from provenance import digest

PROMPTS={
 'question':['Identify an unresolved visual detail that would help localize the original event. Write just one short open-ended question answerable from a single image. Do not include a time or an explanation.',36],
 'hypothesis':['Identify an unresolved visual detail that would help localize the original event. State just one short, specific visual hypothesis testable from a single image. Do not include a time or an explanation.',36],
 'timestamp':['Choose one time anywhere in this {duration:.3f} second video to resolve this visual task using nearby unseen frames. Return only a number in decimal seconds.',12],
 'A':['Answer the following question using only what is visible in these images. Give one concise sentence. Question: ',48],
 'B':['Check this claim using only what is visible in these images. Start with Supported, Contradicted or Unclear and give a short visual reason in one sentence. Hypothesis: ',48],
}
HEADER=dict(question='Question:',hypothesis='Hypothesis:',timestamp='Timestamp: ')

def first_digit(z,tok):
    # Syntactic first digit only. Every digit is sampled and scored, no time bins or location prior.
    digit=[tok.encode(str(i),add_special_tokens=False)[0] for i in range(10)]
    out=torch.full_like(z,-torch.inf)
    out[...,digit]=z[...,digit]
    return out

def seconds(text):
    m=re.match(r'(\d+(?:\.\d*)?)',text)
    assert m,text
    return float(m[1])

class Trace(Original):
    def __init__(self,*args):
        super().__init__(*args)
        self.observed=[]
    def prompt(self,prompt,header):
        if self.ids[-1]!=self.stop:self.ids.append(self.stop)
        self.ids+=self.tok.encode(USER+prompt+ANSWER+header,add_special_tokens=False)
    def observe(self,x,task,ans):
        start=len(self.ids)
        if self.ids[-1]!=self.stop:self.ids.append(self.stop)
        self.ids+=self.tok.encode(USER+'New frames:\n',add_special_tokens=False)
        self.ids+=x['input_ids'][0].tolist()
        self.chunks.append(x)
        self.ids+=self.tok.encode('\n'+task+'\nImage evidence: '+ans+END,add_special_tokens=False)
        self.observed.append([start,len(self.ids)])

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
        for t in ts:
            t.prompt(prompt,HEADER[field])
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
            if field=='timestamp' and j==0:
                z=first_digit(z,self.e.tok)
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
            action=dict(header=HEADER[field],truncated=seq[-1] not in self.e.eos,field=field,turn=turn,prompt=prompt,ids=seq,logp=logs[:stop],
                        start=len(t.ids),text=text,eos=seq[-1] in self.e.eos)
            t.actions.append(action)
            t.ids+=seq
            results.append(action)
        return results

def backward(model,traces,rows,adv,probe=False):
    # Build the shared differentiable prefix once. Each branch consumes its own
    # shallow KV container. Propagate the accumulated leaf gradients once.
    t0=traces[0]
    cut=t0.actions[0]['start']
    prefix=t0.ids[:cut]
    pre=torch.tensor([prefix],device='cuda')
    o=model.model(input_ids=pre,attention_mask=torch.ones_like(pre),
                  **gpu(visual_items(t0.chunks[:1])),use_cache=True)
    shared=[o.last_hidden_state[:,-1:]]+[v for kv in o.past_key_values.to_legacy_cache() for v in kv]
    leaf=[v.detach().requires_grad_(True) for v in shared]
    total=0.
    for b,(t,row,weight) in enumerate(zip(traces,rows,adv)):
        assert t.ids[:cut]==prefix
        ix,old=t.spans()
        assert ix[0]==cut and ix[-1]+1==t.observed[-1][0]
        # The third image and reply occur after the last action and have no loss.
        ids=torch.tensor([t.ids[:ix[-1]]])
        visual=visual_items(t.chunks[:3])
        mask=torch.ones_like(ids)
        rope,_=model.model.get_rope_index(ids,video_grid_thw=visual['video_grid_thw'],attention_mask=mask)
        fullpos=torch.cat([torch.arange(ids.size(1)).view(1,1,-1),rope])
        cache=DynamicCache(list(zip(leaf[1::2],leaf[2::2])))
        dec=model.model(input_ids=ids[:,cut:].cuda(),attention_mask=mask.cuda(),
            **gpu(visual_items(t.chunks[1:3])),position_ids=fullpos[:,:,cut:].cuda(),
            past_key_values=cache,use_cache=True)
        places=torch.tensor(ix,device='cuda')-cut
        h=torch.cat([leaf[0],dec.last_hidden_state],dim=1)[0,places]
        z=model.lm_head(h).float()
        ts=[ix.index(a['start']) for a in t.actions if a['field']=='timestamp']
        z=z.index_copy(0,torch.tensor(ts,device='cuda'),first_digit(z[ts],t.tok))
        labels=torch.tensor([t.ids[j] for j in ix],device='cuda')
        raw=z.log_softmax(-1).gather(1,labels[:,None]).flatten()
        old=z.new_tensor(old)
        err=(raw.detach()-old).abs()
        ratio=(raw-raw.detach()).exp()
        loss=-torch.minimum(ratio*weight,ratio.clamp(.8,1.2)*weight).mean()
        assert torch.isfinite(loss) and torch.isfinite(err).all()
        probe_norm=None
        if probe and not b:
            # Check the trainable dependency even for a tied reward, without changing .grad.
            grads=torch.autograd.grad(raw.mean(),[p for p in model.parameters() if p.requires_grad],retain_graph=True)
            probe_norm=float(torch.stack([v.float().square().sum() for v in grads]).sum().sqrt())
            assert probe_norm>0
            del grads
        (loss/16).backward()
        row['gradient_replay']=dict(tokens=len(ix),prefix=cut,score_gradient_probe=probe_norm,
             replay_mean_abs=float(err.mean()),replay_max_abs=float(err.max()),loss=float(loss.detach()))
        total+=float(loss.detach())/4
        del dec,cache,z,h,raw,loss
    pairs=[(v,k.grad) for v,k in zip(shared,leaf) if v.requires_grad]
    assert all(g is not None for v,g in pairs)
    torch.autograd.backward([v for v,g in pairs],[g for v,g in pairs])
    return total
