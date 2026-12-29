"""T only. Independent, unpadded prompts and KV rows. One CUDA graph for all active text conditions."""
from study import *
from scoring import score_fields
from decode_graph import GraphDecoder
import pointwise_probe_runtime as rt

class TextBatch(GraphDecoder):
    def __init__(self,engine):
        super().__init__(engine)
        del self.buf
        self.shape=None
    def configure(self,b,cap):
        if self.shape==(b,cap):return
        t=self.torch
        self.graphs.clear()
        if hasattr(self,'buf'):del self.buf
        self.buf=t.empty((36,2,b,cap,8,128),device='cuda',dtype=t.bfloat16)
        assert self.buf.numel()*2<=rt.KV_BUDGET
        self.token=t.zeros((b,1),device='cuda',dtype=t.long)
        self.pos=t.zeros(b,device='cuda',dtype=t.long)
        self.idx=t.arange(b,device='cuda')
        self.delta=t.zeros_like(self.pos)
        self.shape=b,cap
    def forward_step(self,capacity):
        t=self.torch
        b=self.shape[0]
        h=self.lm.embed_tokens(self.token)
        position=(self.pos+self.delta).view(1,b,1).expand(3,-1,-1)
        cos,sin=self.lm.rotary_emb(h,position)
        n=(self.pos+1).int()
        for i,layer in enumerate(self.lm.layers):
            u=layer.input_layernorm(h)
            a=layer.self_attn
            q=a.q_norm(a.q_proj(u).view(b,1,32,128)).transpose(1,2)
            k=a.k_norm(a.k_proj(u).view(b,1,8,128)).transpose(1,2)
            v=a.v_proj(u).view(b,1,8,128)
            q,k=self.rotate(q,k,cos,sin)
            kc=self.buf[i,0];vc=self.buf[i,1]
            kc[self.idx,self.pos]=k[:,:,0]
            vc[self.idx,self.pos]=v[:,0]
            y=self.flash(q.transpose(1,2),kc,vc,cache_seqlens=n,causal=True,softmax_scale=a.scaling)
            h=h+a.o_proj(y.reshape(b,1,-1))
            h=h+layer.mlp(layer.post_attention_layernorm(h))
        logits=self.model.lm_head(self.lm.norm(h))[:,-1]
        self.token.copy_(t.log_softmax(logits.float(),-1).argmax(-1,keepdim=True))
        self.pos.add_(1)
        return logits
    def many(self,work):
        torch=self.torch;engine=self.engine
        order=sorted(work,key=lambda x:len(x[2]))
        b=len(order);assert 0<b<=72 and all(m.startswith('T+') for k,m,ids in order)
        lengths=[len(x[2]) for x in order]
        cap=max(1280,((max(lengths)+511+127)//128)*128)
        self.configure(b,cap)
        g=self.graph(cap)[0]
        start=time.monotonic()
        prefill=0.;n_prefills=0
        i=0
        while i<b:
            length=lengths[i]
            j=i+1
            while j<b and lengths[j]==length and j-i<16:j+=1
            inputs=torch.tensor([x[2] for x in order[i:j]],device='cuda',dtype=torch.long)
            out,dt,vision=engine.forward(input_ids=inputs,attention_mask=torch.ones_like(inputs),use_cache=True)
            assert vision==0
            self.token[i:j].copy_(torch.log_softmax(out.logits[:,-1].float(),-1).argmax(-1,keepdim=True))
            self.delta[i:j].copy_(engine.model.model.rope_deltas.reshape(-1))
            self.pos[i:j].fill_(length)
            for li,layer in enumerate(out.past_key_values.layers):
                self.buf[li,0,i:j,:length].copy_(layer.keys.transpose(1,2))
                self.buf[li,1,i:j,:length].copy_(layer.values.transpose(1,2))
            prefill+=dt;n_prefills+=1
            del out,inputs
            i=j
        assert self.delta.count_nonzero().item()==0
        t0=time.monotonic()
        buffers=[[] for _ in range(b)]
        for step in range(512):
            if step:g.replay()
            for buf,y in zip(buffers,self.token.view(-1).tolist()):
                if not buf or buf[-1] not in self.stops:buf.append(y)
            if all(buf[-1] in self.stops for buf in buffers):break
        dt=time.monotonic()-t0
        wall=time.monotonic()-start
        rows={}
        for (k,m,ids),buf in zip(order,buffers):
            raw=engine.tok.decode(buf,skip_special_tokens=True,clean_up_tokenization_spaces=False)
            eof=buf[-1] in self.stops
            assert eof or len(buf)==512
            rows[k,m]=dict(method=m,raw=raw,ids=buf,**score_fields(raw,eof),scoring='readable_interval',
                input_tokens=len(ids),visual_tokens=0,batch_size=b,batch_steps=step+1,batch_wall_seconds=wall,
                batch_forward_seconds=prefill+dt,suffix_tokens=len(ids),decoder_input_tokens=step,
                input_sha256=digest(ids),decoder='cuda_graph_text_batch',decode_seconds=dt,
                prompt_forward_seconds=prefill,prefill_groups=n_prefills)
        assert len(rows)==b
        return rows

