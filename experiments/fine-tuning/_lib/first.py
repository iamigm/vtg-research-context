"""Validate two Train videos before initializing an independent GT-SFT optimizer."""
import time,sys,random,copy
from unittest.mock import patch
import numpy as np
import torch
import runtime as rt
import train_sft as sft
import selected,policy,confidence_analysis
from provenance import *
import decoding,cohort,inputs,sampling

R=rt.run(rt.FAMILY)
SMOKE=R/'validation/train_smoke.json'

def reset():
    random.seed(42)
    np.random.seed(42)
    torch.manual_seed(42)
    torch.cuda.manual_seed_all(42)

def verify_base(engine,samples):
    assert not engine.model.training and not any(isinstance(m,sft.Adapter) for m in engine.model.modules())
    assert not any(p.requires_grad for p in engine.model.parameters())
    checks=[]
    for sample in samples:
        # Construct the same public input from a sample with an arbitrary, corrupted label.
        s=rt.public(dict(sample,span=[[999.,1000.]],gt=[-1.,0.],iou=-1))
        assert s==rt.public(sample)
        video=rt.prepared(s,cohort.load_plan(s),engine.proc)
        cpu,meta=inputs.build_input(video,'B',engine.proc)
        base=rt.cached(s,'B')
        assert meta['input_hash']==base['input_hash']
        replay,h=decoding.greedy(engine,{k:v.to('cuda') for k,v in cpu.items()},initial=True)
        assert replay['ids']==base['ids'] and replay['answer']==base['answer']
        ref=np.load(base['hidden_path'],allow_pickle=False)
        assert np.allclose(h,ref,atol=1e-5,rtol=1e-5)
        checks.append(dict(key=s['sample_key'],input_hash=meta['input_hash'],tokens=digest(replay['ids']),
                       hidden_max_abs=float(np.abs(h-ref).max()),adapter_count=0))
    return checks

def smoke_lora(engine,ss):
    reset()
    params=sft.install(engine.model)
    try:
        init=sft.signature(params)
        assert len(params)==144 and sum(p.numel() for p in params.values())==3833856
        assert {k for k,p in engine.model.named_parameters() if p.requires_grad}==set(params)
        opt=torch.optim.AdamW(params.values(),lr=sft.LR,weight_decay=0,foreach=True)
        engine.model.train()
        samples=[(s,*sft.cpu_input(rt.public(s),engine.proc)) for s in ss*2]
        with patch.object(sft,'R',R/'validation/smoke_step'):
            stats=sft._update(engine,params,opt,samples,1,[s['sample_key'] for s in ss*2],init)
        return dict(stats,initial_sha256=init,trainable=3833856,unique_videos=2,accumulation=4)
    finally:
        engine.model.model.language_model.gradient_checkpointing_disable()
        sft.uninstall(engine.model)
        reset()

def smoke(engine,train):
    start=time.monotonic()
    ss=[train[0],next(s for s in train if s['D']!=train[0]['D'])]
    checks=dict(sampling=sampling.unit_tests(),statistics=confidence_analysis.self_test(),
                decoding=decoding.self_test(engine.tok),policy=policy.unit_tests())
    save(R/'validation/unit.json',checks)
    records=[]
    for i,s in enumerate(ss):
        raw=rt.generate(engine,rt.public(s),sampling.CONDITIONS,R,verify=True)
        assert len(raw)==7 and all(x['shift_check'] for x in raw.values())
        valid=read(R/'validation/inputs/Base'/(s['sample_key']+'.json'))
        assert valid['pilot_complete'] and valid['all_pts_matched'] and valid['max_time_rounding']<.050001
        # Probe teacher scoring even if a deterministic fallback would normally skip it.
        action=next((c for c in (('U','L2','L3','L4','L1') if i==0 else ('L3','L4','L1','L2','U'))
                    if raw[c]['integer_logp'] is not None),None)
        if action and raw['B']['integer_logp'] is not None:
            evid=selected.safe_evidence(engine,rt.public(s),selected.light(raw['B']),selected.light(raw[action]),
                          R/'validation/smoke_step',probe=True)
            assert evid['causal_shift_verified']
        else: raise ValueError('cannot verify teacher shift on both Train smoke videos')
        result=dict(**valid,D=s['D'],n0=raw['B']['n0'],nadd=raw['B']['nadd'],
                    replay={c:x['shift_check'] for c,x in raw.items()},seconds=sum(x['seconds'] for x in raw.values()),
                    peak_gib=max(x['peak_gib'] for x in raw.values()),probe=action,placebo_identity_zero=True)
        records.append(result)
        rt.stage(R,'Train smoke video',video=s['video_id'],seconds=result['seconds'],D=s['D'],
                 frames=[result['n0'],result['nadd']],max_entropy_mae=max(v['mean_abs'] for v in result['replay'].values()))
    step=smoke_lora(engine,ss)
    rt.cleanup()
    rerun=verify_base(engine,ss)
    elapsed=time.monotonic()-start
    obs=sum(x['seconds'] for x in records)
    result=dict(passed=True,protocol=rt.SIGNATURE,scope='train',videos=records,generated=14,
                replay_forwards=14,gt_changed_base_replays=rerun,smoke_optimizer=step,
                elapsed=elapsed,checked_generation_seconds=obs,checked_responses_per_second=14/obs,
                tolerances=dict(pts_rounding_seconds=.050001,hidden_rtol=1e-5,hidden_atol=1e-5,
                    entropy_mae_nats=.18,alignment='MAE below both adjacent shifts or max error < 0.025',
                    teacher_logp=1e-6,equal_reward_gradient=1e-7))
    fixed(SMOKE,result)
    rt.stage(R,'Train smoke passed',elapsed=elapsed,loss=step['loss'],grad_norm=step['grad_norm'],
             peak_gib=step['peak_gib'],responses_per_second=14/obs)
    reset()

def main():
    split=cohort.get_split()
    cohort.verify(split)
    assert [len(split[s]) for s in ('train','val','test')]==[256,96,256]
    rt.configure()
    cfg=rt.setup(rt.FAMILY)
    assert not (R/'metadata/evaluation_lock.json').exists()
    train=cohort.annotated(split,'train')
    rt.stage(R,'Train preflight',run_id=cfg['run_id'],split_sha256=cfg['split_sha256'])
    if (R/'validation/checkpoints.json').exists():
        sft.verify_training(dict(split,train=train))
        return
    start=time.monotonic()
    engine=decoding.load()
    rt.stage(R,'loaded original model',seconds=time.monotonic()-start)
    if not SMOKE.exists():smoke(engine,train)
    assert read(SMOKE)['passed'] and read(SMOKE)['protocol']==rt.SIGNATURE
    if '--smoke-only' in sys.argv:return
    reset()
    rt.cleanup()
    tick=time.monotonic()
    audit=sft.train(engine,dict(split,train=train))
    assert audit['initial_sha256']==read(SMOKE)['smoke_optimizer']['initial_sha256']
    append(R/'metadata/elapsed.jsonl',dict(stage='GT-SFT',seconds=time.monotonic()-tick,at=stamp()))
    rt.stage(R,'GT-SFT validated',exposures=audit['training_exposures'],updates=audit['steps'])

if __name__=='__main__':main()
