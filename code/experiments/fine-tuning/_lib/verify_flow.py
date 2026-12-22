"""CPU integration check of real training/selection/commit code on fictional rows only."""
from contextlib import ExitStack
import tempfile,hashlib,shutil
from unittest.mock import patch
from types import SimpleNamespace
import numpy as np
import study,develop,final
from study import *

def main():
    with tempfile.TemporaryDirectory() as tmp, ExitStack() as stack:
        root=Path(tmp);r=root/'run';meta=r/'metadata';val=r/'validation'
        def replace(module,**entries):
            for name,value in entries.items():stack.enter_context(patch.object(module,name,value,create=True))
        for mod in (study,develop,final):
            replace(mod,R=r,META=meta,VAL=val,LOCK=meta/'evaluation_lock.json',SEALED=meta/'predictions_frozen.json',
                FINALIZED=meta/'scored.json',ACTIONS=val/'test_actions.json',TEST_CHOICES=val/'frozen_decisions.json',
                VAL_CHOICES=val/'val_decisions.json',audit_inputs=lambda *args:None)
        rng=np.random.default_rng(42)
        data={};gt={};raw={};events=[];calls=[]
        for scope,n in [('train',32),('val',11),('test',13)]:
            data[scope]=[];gt[scope]=[]
            for i in range(n):
                key=f'simulation_{scope}_{i}'
                s=dict(sample_key=key,query_id=key,video_id=key,query=key,video_path=key,source_sha256=key,
                    source_fps=30,D=30.,plan_sha256=key)
                h=root/(key+'.npy')
                np.save(h,rng.normal(size=24))
                data[scope].append(s)
                gt[scope].append(dict(s,span=[[i%7,i%7+8]]))
        order=sorted(data['train'],key=lambda s:cohort.key('fold',s['video_id']))
        data['folds']=[[s['sample_key'] for s in order[i::4]] for i in range(4)]
        testids={s['sample_key'] for s in data['test']}
        def get(s,c,tag='Base',weights=None,mandatory=True):
            return raw[s['sample_key'],tag,c]
        def batch(engine,samples,conditions,run,label,tag='Base',weights=None,**kw):
            events.append(label)
            for s in samples:
                k=s['sample_key']
                assert 'span' not in s
                for c in conditions(s) if callable(conditions) else conditions:
                    idx=(k,tag,c)
                    if idx in raw:continue
                    if k in testids:
                        assert final.LOCK.exists()
                        if c!='B':assert final.ACTIONS.exists()
                        if tag!='Base' or c.startswith('P'):assert final.TEST_CHOICES.exists()
                        if c!='B' and not final.TEST_CHOICES.exists():assert c==read(final.ACTIONS)['actions'][k]
                    calls.append(idx)
                    name=c.removeprefix('P_') if c!='P' else 'U'
                    j=(int(k.rsplit('_',1)[1])+('B','U','L1','L2','L3','L4').index(name))%9
                    raw[idx]=dict(sample_key=k,video_id=k,condition=c,query=k,tag=tag,key=digest(idx),frame_ids=[1,2],
                        answer=str(j),interval=[j,j+8],ids=[j,13],input_hash=k+c,hidden_path=str(root/(k+'.npy')),
                        duration=30.,confidence=.5,c_int=1.,start_entropy=.3,end_entropy=.4,start_digits=1,end_digits=1,
                        integer_logp=-1.,failure=None,eos=True,seconds=.1,peak_gib=1.,input_tokens=10,n0=60,nadd=30)
        def evidence(engine,s,b,a,run):
            k=s['sample_key'];act=a['condition'];pa=sel.placebo(act)
            cost=dict(seconds=.1,peak_gib=1.,input_tokens=20,output_tokens=0,teacher_tokens=10,forwards=1)
            d=dict(candidate_sha256=sel.pair_sha(b,a),action=act,pa=pa,m0=.2,ma=.3,v=.1,mp=.2,
                   teacher={c:dict(cost=cost) for c in ('B',act,pa)})
            save(r/'scoring'/k/(act+'.json'),d)
            return d
        replace(rt,batch=batch,cached=get,stage=lambda *a,**kw:None,cleanup=lambda:None)
        replace(sel,cached=get,safe_evidence=evidence,stage=lambda *a,**kw:None)
        replace(decoding,load=lambda:None)
        replace(sft,load_epoch=lambda *a:None,epoch_folder=lambda epoch:root/'weights')
        write(root/'weights/adapter_model.safetensors','synthetic')
        replace(final,check_lock=lambda:None)
        save(meta/'run.json',dict(run_id='simulated'))
        save(val/'train_smoke.json',dict(gt_changed_base_replays=[]))
        save(val/'unit.json',dict(policy=policy.unit_tests()))
        dv,dd,frozen=develop.train_policy(None,data,gt)
        assert not any(k in testids for k,_,_ in calls)
        batch(None,data['val'],sampling.CONDITIONS,r,'val complete')
        study.write_decisions('val',gt['val'],dv,dd,frozen)
        assert len(study.lines(r/'evaluation/dev.jsonl'))==11*15
        save(final.LOCK,dict(simulated=True))
        final.generate_test(data['test'])
        snapshot=read(final.SEALED)
        assert snapshot==final.inventory(data['test'])
        test_calls=[k for k in calls if k[0] in testids]
        assert len(set(test_calls))==len(test_calls)==13*9+snapshot['additional_pa']
        features,det,chosen=final.restore_pairs(data['test'])
        study.evaluation('test',gt['test'])
        study.write_decisions('test',gt['test'],features,det,chosen)
        assert len(study.lines(r/'evaluation/test/responses.jsonl'))==13*9
        n=len(calls)
        assert final.inventory(data['test'])==snapshot and len(calls)==n
        result=dict(passed=True,synthetic_only=True,queries=dict(train=32,val=11,test=13),
                    epoch_validation_rows=165,test_predictions=len(test_calls),extra_diagnostic=snapshot['additional_pa'],
                    generation_order=events,duplicated_test_calls=0,production_data_accessed=False)
    save(VAL/'driver.json',result)
    print(encode(result))
if __name__=='__main__':main()
