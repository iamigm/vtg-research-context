"""Transient last-query attention interventions, isolated from both grounding passes."""
import math,random
from contextlib import contextmanager
import torch
import numpy as np
from transformers.models.qwen3_vl import modeling_qwen3_vl as qwen
from .common import digest

def windows(x,model,meta,duration,key):
    video_id=model.config.video_token_id
    ids=x['input_ids'][0].cpu()
    pos=torch.where(ids==video_id)[0]
    centers=meta['centers']; per=meta['visual_tokens_per_pair']
    assert len(pos)==len(centers)*per==meta['visual_tokens']
    count=sum(c<duration*.1 for c in centers)
    seed=int(digest([42,key,'windows'])[:15],16)
    starts=[0]+random.Random(seed).sample(range(count,len(centers)-count+1),3)
    assert count>0 and len(set(starts))==4
    bins=pos.reshape(len(centers),per)
    assert torch.all(bins[:,1:]-bins[:,:-1]==1)
    assert list((bins[:,0]-1).numpy())==meta['vision_start_positions']
    mask=torch.zeros((len(ids),5),dtype=torch.float32)
    mask[pos,0]=1
    for j,start in enumerate(starts):
        mask[bins[start:start+count].flatten(),j+1]=1
    assert not mask[ids!=video_id].any() and not (mask[:,1:2]*mask[:,2:]).any()
    return mask.cuda(),dict(seed=seed,starts=starts,blocks=count,visual_token_count=len(pos),
                            window_tokens=per*count,centers=centers,per_block=per,
                            visual_starts=bins[:,0].tolist(),fraction=count/len(centers))

class Trace:
    """Base output is native FA2. Add the FP32 change (softmax(z+b)-softmax(z)) @ V.
    Full prefill only needs its last query row. The 2-token suffix after a digit
    includes the comma and its causal predecessor. Both query rows are modified.
    """
    def __init__(self,model,mask,arm=None,strength=-math.log(4)):
        self.layers={layer.self_attn:i for i,layer in enumerate(model.model.language_model.layers) if 8<=i<=21}
        self.n=len(mask)
        self.mask=mask
        self.arm=arm
        self.strength=strength
        self.cache={i:[] for i in self.layers.values()}
        self.native=qwen.ALL_ATTENTION_FUNCTIONS['flash_attention_2']
    def __call__(self,module,q,k,v,attention_mask,*args,**kw):
        output,weights=self.native(module,q,k,v,attention_mask,*args,**kw)
        if module not in self.layers:return output,weights
        assert attention_mask is None and q.shape[0]==1 and not module.training
        length=k.shape[2]
        m=1 if length==self.n else q.shape[2]
        assert 1<=m<=2 and length>=self.n
        kv=k.shape[1]; heads=q.shape[1]; groups=heads//kv
        query=q[0,:,-m:].reshape(kv,groups*m,-1).float()
        z=torch.bmm(query,k[0].float().transpose(1,2))*kw['scaling']
        if m==2:z[:,::2,-1]=-torch.inf
        masks=self.mask
        original=z.softmax(-1)
        def masses(p):
            return torch.mm(p.reshape(heads*m,length)[:,:self.n],masks).reshape(heads,m,5).transpose(0,1)
        before=masses(original)
        if self.arm is not None:
            z[:,:,:self.n].add_(masks[:,1+self.arm],alpha=self.strength)
            post=z.softmax(-1)
            after=masses(post)
            delta=torch.bmm(post-original,v[0].float()).reshape(heads,m,-1).transpose(0,1)
            # Preserve FA2's original rounding when the intervention is zero.
            output[:,-m:]=(output[:,-m:].float()+delta).to(output.dtype)
        else:after=before
        self.cache[self.layers[module]].append(torch.stack([before,after],dim=-1))
        return output,weights

    @contextmanager
    def active(self):
        original=qwen.ALL_ATTENTION_FUNCTIONS
        qwen.ALL_ATTENTION_FUNCTIONS={'flash_attention_2':self}
        try:yield
        finally:qwen.ALL_ATTENTION_FUNCTIONS=original

    def finish(self,text):
        # [next-token query, decoder layer, head, region, pre/post]
        a=torch.stack([torch.cat(self.cache[i]) for i in range(8,22)],1).cpu().numpy()
        self.cache.clear()
        assert len(a)==len(text) and a.shape[1]==14 and np.isfinite(a).all()
        ix=np.array([s.isdigit() for s in text])
        digits=a[ix]
        if self.arm is not None and self.strength:
            m=digits[:,:,:,1+self.arm,:]
            expected=m[...,0]/(4-3*m[...,0])
            assert np.max(abs(expected-m[...,1]))<2.e-5 and m[...,0].mean()>m[...,1].mean()
        # All regions use the same video-wide denominator.
        avg=digits.astype(float).mean(axis=(1,2))
        return digits,dict(digit_offsets=np.where(ix)[0].tolist(),digit_mean=avg.tolist(),
            mass=avg.mean(0).tolist(),first_digit=avg[0].tolist(),
            visual_share=(avg[:,1:,1].sum(0)/avg[:,0,1].sum()).tolist())
