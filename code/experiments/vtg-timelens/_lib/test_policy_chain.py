"""Exercise policy orchestration in a temporary directory, bypassing only model inference."""
import tempfile, json
from contextlib import ExitStack
from unittest.mock import patch
from pathlib import Path
import numpy as np
from provenance import read,save,digest
import selected as sel, ablation_report

def integration():
    rng=np.random.default_rng(88)
    with tempfile.TemporaryDirectory() as d, ExitStack() as cx:
        root=Path(d);art=root/'runs';report=root/'out'
        split={};base={}
        for scope,n in [('train',32),('val',11),('test',48)]:
            split[scope]=[]
            for i in range(n):
                k=scope+str(i);start=float(i%13)
                x=dict(sample_key=k,query_id=k,video_id='fake_'+k,query='test',video_path=k,
                    source_sha256=k,source_fps=30,D=30+i%10,plan_sha256=k,span=[[start,start+10]])
                split[scope].append(x)
                h=root/(k+'.npy')
                np.save(h,rng.normal(size=64))
                base[k]=dict(condition='B',sample_key=k,video_id=x['video_id'],query='test',
                    duration=x['D'],key=k,n0=60,nadd=30,hidden_path=str(h),confidence=float(rng.uniform()),c_int=float(rng.uniform()),
                    start_digits=1,end_digits=2,start_entropy=1.,end_entropy=2.,answer='test',failure=None,ids=[1,2],
                    peak_gib=2,seconds=.2,frame_ids=[1,2],input_tokens=50,integer_logp=-1.,eos=True,interval=[2,13],input_hash='x')
        def fake(s,c,**kwargs):
            r=base[s['sample_key']].copy()
            if c!='B':
                v=int(s['sample_key'][-1])+(1 if c[-1]=='U' or c=='P' else int(c[-1]))
                r.update(condition=c,interval=[v,v+10],key=r['key']+c)
            return r
        def evidence(e,s,b,a,r,probe=False):
            cost=dict(forwards=1,seconds=.1,peak_gib=4.,input_tokens=50,teacher_tokens=1,output_tokens=0)
            action=a['condition'];pa=sel.placebo(action)
            return dict(candidate_sha256=sel.pair_sha(b,a),v=0.,m0=0.,ma=0.,mp=0.,pa=pa,causal_shift_verified=True,
                        teacher={c:dict(cost=cost) for c in ['B',action,pa]})
        save(art/'metadata/run.json',dict(run_id='temporary'))
        save(art/'validation/smoke.json',{})
        for name,value in dict(run=lambda f:art,cached=fake,batch=lambda *a,**kw:None,generate=lambda *a,**kw:None,
                               safe_evidence=evidence,stage=lambda *a,**kw:None).items():cx.enter_context(patch.object(sel,name,value))
        cx.enter_context(patch.object(sel.rt,'SIGNATURE','tmp',create=True))
        cx.enter_context(patch.object(sel.dec,'load',lambda:None))
        sel.conduct(split)
        summary=ablation_report.generate(art,report,split)
        assert summary['complete'] and summary['candidate_hash_matches']==48
        print('Policy chain and report passed',summary['queries'])
if __name__=='__main__':integration()
