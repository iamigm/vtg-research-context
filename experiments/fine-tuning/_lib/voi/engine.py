"""One Qwen3-VL, switched between a trainable request policy and a frozen grounder."""
import time, math, random, os
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import torch, numpy as np
import baseline_core, decoding
from safetensors.torch import load_file,save_file
from . import video,policy,answers
from .core import RUN, META, BASE, COM, read, save, fixed, sha, digest, stage, stamp, signature

def sync():
    torch.cuda.synchronize()
    return time.perf_counter()

def store(path,params):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.partial')
    save_file({k:v.detach().cpu().contiguous() for k,v in params.items()},str(tmp))
    tmp.replace(path)

def trace_meta(m):
    return {k:m[k] for k in ('sample_key','video_id','input_hash','frame_ids','source_pts','added','time_strings','centers',
        'input_tokens','visual_tokens','frames','hw','new_frames','requested_pairs','request_ticks','request_prompt','K','width','max_tick') if k in m}

def frozen_weights(params,weights):
    assert params.keys()==weights.keys()
    with torch.no_grad():
        for k,p in params.items():p.copy_(weights[k])

class Model:
    def __init__(self):
        self.engine=decoding.load()
        torch.set_num_threads(1)
        self.pack_pool=ThreadPoolExecutor(max_workers=4)
        self.model=self.engine.model
        self.params=baseline_core.install(self.model)
        self.model.eval()
        self.modules=[(layer.self_attn,k,getattr(layer.self_attn,k)) for layer in self.model.model.language_model.layers for k in ('q_proj','v_proj')]
        self.off=False
        self.reset()
        decoding.self_test(self.engine.tok)
        assert torch.cuda.device_count()==1
        stage('model ready',gpu=torch.cuda.get_device_name(0),parameters=sum(p.numel() for p in self.params.values()))

    def reset(self,path=BASE):
        frozen_weights(self.params,load_file(str(path),device='cpu'))
        self.model.zero_grad(set_to_none=True)
        if path==BASE:
            assert not any(p.count_nonzero().item() for k,p in self.params.items() if k.endswith('.B'))

    @contextmanager
    def grounder(self):
        assert not self.off
        self.off=True
        for layer,name,adapter in self.modules:setattr(layer,name,adapter.base)
        try:
            yield
        finally:
            for layer,name,adapter in self.modules:setattr(layer,name,adapter)
            self.off=False

    def prepare(self,sample):
        return video.prepare(sample,self.engine.proc,RUN/'cache/pixels')

    def baseline(self,vid,condition='B',live=False):
        key=vid.sample['sample_key']
        path=RUN/'cache/grounder'/key/(condition+'.json')
        cpu,meta=vid.initial() if condition=='B' else vid.uniform()
        if path.exists() and not live:
            obj=read(path)
            assert obj['input_hash']==meta['input_hash'] and obj['sha256']==digest(obj['answer'])
            return obj['answer'],meta,obj['seconds']
        t=sync()
        with self.grounder():
            row=answers.greedy(self.engine,[cpu])[0]
        duration=sync()-t
        if not live:
            save(path,dict(answer=row,sha256=digest(row),seconds=duration,input_hash=meta['input_hash']))
        return row,meta,duration

    def rollout(self,vid,seed,greedy=False,live=False):
        start=sync()
        initial,imeta,seconds=self.baseline(vid,live=live)
        cpu,pm=vid.policy(initial['answer'])
        x=answers.gpu(cpu)
        p=vid.plan
        assert not self.off and pm['K']==(p['N0']+2)//4
        assert pm['max_tick']==math.floor(10*p['D'])
        t=sync()
        requests=policy.sample(self.model,self.engine.tok,x,p['D'],p['K'],seed=seed,greedy=greedy)
        u=sync()
        assert len(requests)==(1 if greedy else 4)
        packed=list(self.pack_pool.map(vid.observe,(r['ticks'] for r in requests)))
        v=sync()
        with self.grounder():
            finals=answers.greedy(self.engine,[item[0] for item in packed])
        w=sync()
        results=[]
        for r,(_,m),out in zip(requests,packed,finals):
            assert len(r['ticks'])==p['K'] and m['frames']==p['N0']+2*p['K']
            assert len(set(m['frame_ids']))==m['frames'] and m['new_frames']==2*p['K']
            assert m['time_strings']==[f'<{a:.1f} seconds>' for a in m['centers']]
            assert [z for i,z in enumerate(m['frame_ids']) if not m['added'][i//2]]==imeta['frame_ids']
            results.append(dict(request=r,observation=trace_meta(m),final=out))
        return dict(sample_key=vid.sample['sample_key'],video_id=vid.sample['video_id'],duration=p['D'],query=vid.sample['query'],
                 seed=seed,initial=initial,initial_input=trace_meta(imeta),policy_input=trace_meta(pm),rollouts=results,
                 timing=dict(initial=seconds,setup=t-start,policy=u-t,packing=v-u,answer=w-v)),x

    def group(self,vid,arm,seed,gt=None,smoke=False):
        t=sync()
        rec,x=self.rollout(vid,seed,live=smoke)
        assert (arm=='A')==(gt is None)
        rs=[answers.reward(arm,rec['initial'],r['final'],gt) for r in rec['rollouts']]
        adv=answers.advantages(rs)
        rows=[r['request'] for r in rec['rollouts']]
        tied=max(rs)==min(rs)
        begin=sync()
        if not tied or smoke:
            lp=policy.log_probs(self.model,self.engine.tok,x,vid.plan['D'],vid.plan['K'],rows)
            loss=-(lp*lp.new_tensor(adv)).mean()
            assert torch.isfinite(loss)
            (loss/4).backward()
            value=float(loss.detach())
        else:
            value=0.
        expected=-sum(a*r['logp'] for a,r in zip(adv,rows))/4
        assert math.isclose(value,expected,abs_tol=5e-5,rel_tol=1e-5),(value,expected)
        done=sync()
        rec.update(arm=arm,rewards=rs,advantages=adv,loss=value,tied=tied,seconds=done-t)
        rec['timing']['backward']=done-begin
        return rec
