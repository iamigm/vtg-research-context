"""Single-site start-token intervention, fixed-candidate losses and evaluation."""
import os, math, re, json, time, random, hashlib
from pathlib import Path
from collections import Counter
import torch
from torch import nn
from torch.nn import functional as F
import deterministic_rollout300 as det
from rollout_cache import Evaluator, validate_cache
from deterministic_rollout300_report import overlap

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'artifacts/runs/grounding/start_branch/pilot/96'
MODEL=Path(os.environ.get('VTG_MODEL','/home/irteam/backbones/models/Qwen3-VL-8B-Instruct'))
CONDS=['Base','GT-SFT','Branch-SFT','Branch-RFT']
CAP=64
TIE=1e-9
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+'.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False,indent=2)+'\n')
    os.replace(tmp,p)
def read(p):
    return json.loads(p.read_bytes())
def append(p,row):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('a') as f:
        f.write(json.dumps(row,ensure_ascii=False,allow_nan=False)+'\n')
        f.flush()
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
def parse_candidate(c):
    p=c['parsed']
    error=('truncated' if not c['stopped_on_eos'] else 'parse' if p is None else 'nonpositive' if not p['positive'] else None)
    return dict(ids=c['ids'],answer=c['answer'],eos=c['stopped_on_eos'],failure=error,
                interval=[p['start'],p['end']] if p else None,clock=bool(p and p['format']=='clock'))
def score(c,gt,duration):
    return dict(c,iou=0.0 if c['failure'] else overlap(c['interval'],gt),
                over=bool(c['interval'] and max(c['interval'])>duration))
def usable(row):
    if len(row['candidates'])<2:return row.get('reason') or 'no_alternative'
    r=[c['iou'] for c in row['candidates']]
    if max(r)-min(r)<=1e-6:return 'flat_reward'
    return None
def find_position(ev,ids,tok,allowed):
    pool=[]
    for j,roles in det.sites(ids,tok):
        if not any(r.startswith('start.') and (r.endswith('decimal_separator') or re.search(r'\.10\^\d+$',r)) for r in roles):continue
        z=ev.get(ids[:j]).float()
        p=z.softmax(-1)
        alts=sorted([a for a in allowed if a!=ids[j] and p[a].item()>=1e-4],key=lambda a:(-p[a].item(),a))[:3]
        if alts:pool.append((p[alts[0]].item(),-j,roles,alts,z,p))
    if not pool:return None
    _,neg,roles,alts,z,p=max(pool,key=lambda v:v[:2])
    j=-neg
    actions=[ids[j],*alts]
    assert int(z.argmax())==ids[j]
    return dict(position=j,roles=roles,prefix_ids=ids[:j],action_ids=actions,
                logits=z[actions].tolist(),probs=p[actions].tolist())

class Engine:
    def __init__(self,model,proc):
        self.model=model
        self.proc=proc
        self.tok=proc.tokenizer
        eos=model.generation_config.eos_token_id
        self.eos=eos if isinstance(eos,list) else [eos]
        self.allowed=sorted(i for s,i in self.tok.get_vocab().items() if re.fullmatch(r'[0-9.]',s) and i not in self.tok.all_special_ids)
        assert all(self.tok.encode(s,add_special_tokens=False)[0] in self.allowed for s in '0123456789.')
        # Only the cap of the imported pure completion loop is changed in this process.
        det.CONFIG={**det.CONFIG,'max_new_tokens':CAP}

    def complete(self,ev,prefix=()):
        return parse_candidate(det.complete(ev,self.tok,self.eos,prefix,0.))
    def greedy(self,inputs):
        return self.complete(Evaluator(self.model,inputs,torch))
    def collect(self,inputs,check=False):
        # The collector deliberately has no sample, duration or annotation argument.
        ev=Evaluator(self.model,inputs,torch)
        c=self.complete(ev)
        ids=c['ids']
        pos=find_position(ev,ids,self.tok,self.allowed) if c['interval'] is not None else None
        candidates=[c]
        if pos:
            for a in pos['action_ids'][1:]:
                pre=pos['prefix_ids']+[a]
                branch=self.complete(ev,pre)
                assert branch['ids'][:len(pre)]==pre
                candidates.append(branch)
        info=pos or dict(position=None,roles=[],action_ids=[],logits=[],probs=[],prefix_ids=[])
        info.update(candidates=candidates,decoder_tokens=ev.text_tokens,forward_calls=ev.calls,
                    prefill_seconds=ev.prefill_seconds,reason=None if pos else ('unparsed_start' if not c['interval'] else 'no_alternative'))
        if check and pos:
            info['cache_audit']=validate_cache(ev,inputs,pos['prefix_ids'],self.tok,torch)
            # Check the actual branching location as well as the two rollback probes.
            z=ev.get(pos['prefix_ids'])
            with torch.no_grad():
                ref=self.model(**extend(inputs,pos['prefix_ids']),use_cache=False,logits_to_keep=1).logits[0,-1].float().cpu()
            audit=dict(top1_equal=int(z.argmax())==int(ref.argmax()),l1=float((z.softmax(0)-ref.softmax(0)).abs().sum()),
                       max_logit_delta=float((z-ref).abs().max()))
            info['branch_audit']=audit
            assert audit['top1_equal'] or audit['l1']<.10,audit
        return info

    def forced_pair(self,row):
        # The comparison is selected using starts, delimiter IDs and GT alone.
        pairs=[]
        for c in row['candidates']:
            p=det.parse(c['answer'])
            if not p or not 0<=p['start']<row['gt'][1]:continue
            ids=c['ids']
            roles=det.sites(ids,self.tok)
            start_positions=[i for i,rs in roles if any(s.startswith('start.') for s in rs)]
            end_positions=[i for i,rs in roles if any(s.startswith('end.') for s in rs)]
            if not start_positions or not end_positions:continue
            sep=ids[max(start_positions)+1:min(end_positions)]
            if not sep:continue
            pairs.append((p['start'],ids[:min(end_positions)],sep))
        pairs.sort(key=lambda t:(abs(t[0]-row['gt'][0]),t[0]))
        for a in pairs:
            for b in reversed(pairs):
                if a[0]!=b[0] and a[2]==b[2] and abs(a[0]-row['gt'][0])<=abs(b[0]-row['gt'][0]):
                    return {k:dict(start=t[0],prefix=t[1],separator=t[2]) for k,t in [('near',a),('far',b)]}
        return None

    def evaluate(self,inputs,row,condition):
        ev=Evaluator(self.model,inputs,torch)
        free=row['candidates'][0] if condition=='Base' else score(self.complete(ev),row['gt'],row['duration'])
        branch=None
        if not usable(row):
            actions=row['action_ids']
            z=ev.get(row['prefix_ids']).float()
            old=torch.tensor(row['logits']).double().log_softmax(0)
            logp=z[actions].double().log_softmax(0)
            rewards=[c['iou'] for c in row['candidates']]
            best=[i for i,r in enumerate(rewards) if abs(max(rewards)-r)<=TIE]
            idx=int(logp.argmax())
            full=int(z.argmax())
            branch=dict(n=len(actions),best=idx in best,best_mass=logp.exp()[best].sum().item(),
                        full_best=full in [actions[i] for i in best],full_in=full in actions,
                        kl=max(0.,(old.exp()*(old-logp)).sum().item()),
                        rank_changed=old.argsort(descending=True,stable=True).tolist()!=logp.argsort(descending=True,stable=True).tolist(),
                        top_changed=idx!=int(old.argmax()),probs=logp.exp().tolist(),action_ids=actions,
                        full_argmax=full,selected=actions[idx],best_indices=best,logits=z[actions].tolist())
            if condition=='Base':assert branch['kl']<1e-7
        forced=None
        if row['pair']:
            forced={}
            for name,pre in row['pair'].items():
                c=self.complete(ev,pre['prefix'])
                end=c['interval'][1] if not c['failure'] else None
                forced[name]=dict(**pre,**c,end=end,mae=abs(end-row['gt'][1]) if end is not None else None)
        return {**{k:row[k] for k in ('sample_key','video_id','query','gt','duration')},
                'free':free,'branch':branch,'forced':forced,'decoder_tokens':ev.text_tokens}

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
def branch_loss(z,rewards,cond):
    z=z.float()
    if cond=='Branch-RFT':return -(z.softmax(-1)*rewards.detach().float()).sum()
    assert cond=='Branch-SFT'
    mask=(rewards.max()-rewards).abs()<=TIE
    return -z.log_softmax(-1)[mask].mean()
def train_loss(engine,inputs,row,cond):
    if cond=='GT-SFT':
        target=gt_ids(engine.tok,row['gt'],engine.eos[0])
        # Last prompt token predicts first response. Last non-EOS token predicts EOS.
        kw=extend(inputs,target[:-1])
        z=engine.model(**kw,use_cache=False,logits_to_keep=len(target)).logits[0].float()
        assert z.size(0)==len(target)
        return F.cross_entropy(z,z.new_tensor(target,dtype=torch.long))
    kw=extend(inputs,row['prefix_ids'])
    y=engine.model(**kw,use_cache=False,logits_to_keep=1).logits[0,-1]
    rewards=torch.tensor([c['iou'] for c in row['candidates']],device=y.device,dtype=torch.float64)
    return branch_loss(y[row['action_ids']],rewards,cond)
