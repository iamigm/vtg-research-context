"""Single-sequence Qwen3-VL greedy decode using a fixed-address KV buffer.
All input and prompt processing and the first token use the original forward.
Only subsequent one-token text steps are captured. No early exit besides EOS.
"""
from study import *
import pointwise_probe_runtime as rt

class GraphDecoder:
    def __init__(self,engine):
        import torch
        from flash_attn import flash_attn_with_kvcache
        from transformers.models.qwen3_vl.modeling_qwen3_vl import apply_rotary_pos_emb
        self.flash=flash_attn_with_kvcache
        self.rotate=apply_rotary_pos_emb
        self.torch=torch
        self.engine=engine;self.model=engine.model
        self.lm=engine.model.model.language_model
        cfg=self.lm.config
        assert cfg.num_key_value_heads==8 and cfg.head_dim==128 and cfg.num_attention_heads==32
        assert len(self.lm.layers)==36 and cfg._attn_implementation=='flash_attention_2'
        self.graphs=collections.OrderedDict()
        self.buf=torch.empty((36,2,1,27648,8,128),device='cuda',dtype=torch.bfloat16)
        self.token=torch.zeros((1,1),device='cuda',dtype=torch.long)
        self.pos=torch.zeros(1,device='cuda',dtype=torch.long)
        self.delta=torch.zeros(1,device='cuda',dtype=torch.long)
        self.stream=torch.cuda.Stream()
        self.capture_seconds=0.;self.captures=0
        eos=self.model.generation_config.eos_token_id
        self.stops=set(eos if isinstance(eos,list) else [eos])
    def forward_step(self,capacity):
        t=self.torch
        h=self.lm.embed_tokens(self.token)
        position=(self.pos+self.delta).view(1,1,1).expand(3,-1,-1)
        cos,sin=self.lm.rotary_emb(h,position)
        n=(self.pos+1).int()
        for i,layer in enumerate(self.lm.layers):
            u=layer.input_layernorm(h)
            a=layer.self_attn
            q=a.q_norm(a.q_proj(u).view(1,1,32,128)).transpose(1,2)
            k=a.k_norm(a.k_proj(u).view(1,1,8,128)).transpose(1,2)
            v=a.v_proj(u).view(1,1,8,128)
            q,k=self.rotate(q,k,cos,sin)
            kc=self.buf[i,0,:,:capacity];vc=self.buf[i,1,:,:capacity]
            kc.index_copy_(1,self.pos,k.transpose(1,2))
            vc.index_copy_(1,self.pos,v)
            y=self.flash(q.transpose(1,2),kc,vc,cache_seqlens=n,causal=True,softmax_scale=a.scaling)
            h=h+a.o_proj(y.reshape(1,1,-1))
            h=h+layer.mlp(layer.post_attention_layernorm(h))
        logits=self.model.lm_head(self.lm.norm(h))[:,-1]
        self.token.copy_(t.log_softmax(logits.float(),-1).argmax(-1,keepdim=True))
        self.pos.add_(1)
        return logits
    def graph(self,cap):
        if cap in self.graphs:
            self.graphs.move_to_end(cap)
            return self.graphs[cap]
        torch=self.torch
        # Capture before loading a real sequence. Do not mutate an in-flight KV buffer.
        t0=time.monotonic()
        torch.cuda.synchronize()
        if len(self.graphs)>=24:self.graphs.popitem(last=False)
        with torch.cuda.stream(self.stream):
            self.pos.zero_();self.delta.zero_();self.token.zero_()
            for _ in range(2):self.forward_step(cap)
            self.stream.synchronize()
            g=torch.cuda.CUDAGraph()
            with torch.cuda.graph(g,stream=self.stream):
                logits=self.forward_step(cap)
        torch.cuda.synchronize()
        self.graphs[cap]=(g,logits)
        self.captures+=1;self.capture_seconds+=time.monotonic()-t0
        return g,logits
    @staticmethod
    def bucket(n):
        return 2048 if n<=2048 else ((n+127)//128)*128
    def generate(self,engine,methods,seqs,item,state):
        assert len(methods)==1 and engine is self.engine
        torch=self.torch;m=methods[0];vid=m[0]=='V'
        p=item['prefix'] if vid else 0
        length=len(seqs[m]);total=p+length
        assert total+511<=self.buf.shape[3]
        # Last index written by decoder step j=1..511 is total+j-1.
        caps=list(dict.fromkeys(self.bucket(total+j) for j in range(1,512)))
        graphs={cap:self.graph(cap)[0] for cap in caps}
        start=time.monotonic()
        ids=torch.tensor([seqs[m]],device='cuda',dtype=torch.long)
        kw=dict(input_ids=ids,attention_mask=torch.ones((1,total),device='cuda',dtype=torch.long),use_cache=True)
        if vid:
            engine.model.model.rope_deltas=state['rope'].clone()
            kw.update(past_key_values=rt.batch_cache(state['base'],1),cache_position=torch.arange(p,total,device='cuda'))
        out,prefill,vision=engine.forward(**kw)
        assert vision==0
        t0=time.monotonic()
        self.token.copy_(torch.log_softmax(out.logits[:,-1].float(),-1).argmax(-1,keepdim=True))
        self.delta.copy_(engine.model.model.rope_deltas.reshape(1))
        self.pos.fill_(total)
        for i,layer in enumerate(out.past_key_values.layers):
            self.buf[i,0,:,:total].copy_(layer.keys.transpose(1,2))
            self.buf[i,1,:,:total].copy_(layer.values.transpose(1,2))
        del out,kw,ids
        buf=[int(self.token.item())]
        while len(buf)<512 and buf[-1] not in self.stops:
            graphs[self.bucket(total+len(buf))].replay()
            buf.append(int(self.token.item()))
        dt=time.monotonic()-t0
        wall=time.monotonic()-start
        raw=engine.tok.decode(buf,skip_special_tokens=True,clean_up_tokenization_spaces=False)
        r=dict(method=m,raw=raw,ids=buf,**parse_result(raw,buf[-1] in self.stops),input_tokens=total,
               visual_tokens=item['meta']['visual'] if vid else 0,batch_size=1,batch_steps=len(buf),
               batch_wall_seconds=wall,batch_forward_seconds=prefill+dt,suffix_tokens=length,decoder_input_tokens=len(buf)-1,
               input_sha256=digest((item['ids'][:p] if vid else [])+seqs[m]),decoder='cuda_graph',
               decode_seconds=dt,prompt_forward_seconds=prefill)
        return {m:r}

