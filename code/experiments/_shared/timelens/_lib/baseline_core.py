"""Shared TimeLens LoRA and checkpoint utilities."""
import json, math, random, re, torch
from torch import nn
from torch.nn import functional as F

def lines(p):
    if not p.exists():return []
    return [json.loads(s) for s in p.read_text().splitlines() if s.strip()]

def seed():
    random.seed(42)
    torch.manual_seed(42)
    torch.cuda.manual_seed_all(42)

def peak():
    return torch.cuda.max_memory_allocated()/2**30

def serialize(gt):
    return f'The event happens in {gt[0]:.1f} - {gt[1]:.1f} seconds.'

def gt_ids(tok,gt,eos):
    return tok.encode(serialize(gt),add_special_tokens=False)+[eos]

def extend(inputs,ids):
    assert inputs.input_ids.size(0)==1 and inputs.attention_mask.all()
    more=inputs.input_ids.new_tensor([ids])
    text=torch.cat((inputs.input_ids,more),1)
    return {**inputs,'input_ids':text,'attention_mask':torch.ones_like(text)}

class Adapter(nn.Module):
    """LoRA master weights and optimizer states are FP32. Matrix multiplies use BF16."""
    def __init__(self,linear):
        super().__init__()
        self.base=linear
        self.A=nn.Parameter(torch.empty(8,linear.in_features,device=linear.weight.device,dtype=torch.float32))
        self.B=nn.Parameter(torch.zeros(linear.out_features,8,device=linear.weight.device,dtype=torch.float32))
        nn.init.kaiming_uniform_(self.A,a=math.sqrt(5))
    def forward(self,x):
        return self.base(x)+2*F.linear(F.linear(x,self.A.to(x.dtype)),self.B.to(x.dtype))

def install(model):
    seed()
    model.requires_grad_(False)
    layers=model.model.language_model.layers
    assert len(layers)==36
    for layer in layers:
        for name in ('q_proj','v_proj'):
            lin=getattr(layer.self_attn,name)
            assert isinstance(lin,nn.Linear)
            setattr(layer.self_attn,name,Adapter(lin))
    params={k:p for k,p in model.named_parameters() if p.requires_grad}
    assert len(params)==144 and all(re.fullmatch(r'model.language_model.layers.\d+.self_attn.[qv]_proj.[AB]',k) for k in params)
    assert sum(p.numel() for p in params.values())==36*8*(4096+4096+4096+1024)
    return params

def uninstall(model):
    for layer in model.model.language_model.layers:
        for name in ('q_proj','v_proj'):
            module=getattr(layer.self_attn,name)
            if isinstance(module,Adapter):setattr(layer.self_attn,name,module.base)
    model.eval()

def response_loss(engine,inputs,row):
    target=gt_ids(engine.tok,row['gt'],engine.eos[0])
    assert inputs.input_ids.shape[0]==1 and inputs.attention_mask.all()
    n=inputs.input_ids.shape[1]
    kw=extend(inputs,target)
    ids=kw['input_ids']
    labels=torch.full_like(ids,-100)
    labels[:,n:]=ids[:,n:]
    labels.masked_fill_(kw['attention_mask']==0,-100)
    # Teacher forcing: first prediction comes from the last prompt token.
    # Skip computing unused output logits for the masked visual and prompt positions.
    kw['input_ids']=ids[:,:-1]
    kw['attention_mask']=kw['attention_mask'][:,:-1]
    shifted=labels[:,1:]
    assert (shifted[:,:n-1]==-100).all() and shifted[0,n-1:].tolist()==target
    assert target[-1]==engine.eos[0] and kw['input_ids'].size(1)-len(target)==n-1
    z=engine.model(**kw,use_cache=False,logits_to_keep=len(target)).logits[0].float()
    assert z.size(0)==len(target)
    return F.cross_entropy(z,shifted[0,n-1:],ignore_index=-100)
