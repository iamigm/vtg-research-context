"""Immutable cohort and paths shared by online collection and CPU publication."""
from pathlib import Path
from provenance import (ROOT,LIB,SHARED,COM,ART,MODEL,REV,read,write,sha,save,append,
    stamp,digest,log,fixed,encode,verify_model,verify_code)
from voi.core import BASE, ORDER, MANIFEST, public_split, order, allowed_labels
from functools import lru_cache

REL=Path('charades-timelens/proposal-guided-image-reasoning/pilot/256')
RUN=ART/'runs'/REL
OUT=ROOT/'results'/REL
META=RUN/'metadata'
VALID=RUN/'validation'
MOD=LIB/'proposal_guided_image_reasoning'
ARMS=('A','B')
STEPS=192

def stage(event,**kw):
    rec=log(event,**kw)
    append(RUN/'logs/events.jsonl',rec)
    save(META/'progress.json',rec)

def signature():
    files=[MOD/f for f in ('core.py','vision.py','policy.py','engine.py','train.py','smoke.py','branch.py','proposals.py','pipeline.py','benchmark.py')]
    files += [MOD/f for f in ('qa.py','branch_profile.py') if (MOD/f).is_file()]
    files += [LIB/'image_reasoning_frozen'/f for f in ('engine.py','vision.py')]
    files += [LIB/'image_reasoning'/f for f in ('engine.py','policy.py','frames.py')]
    files += [LIB/'voi'/f for f in ('answers.py','engine.py','core.py','video.py')]
    files += [SHARED/'_shared/timelens/_lib/baseline_core.py']
    return {str(f.relative_to(SHARED)):sha(f) for f in files}

KM=((4,1),(4,2),(8,1),(8,2),(16,2))
KS=(4,8,16,32)
def branch_path(split,key):
    return RUN/'proposals'/split/(key+'.json')

def group_path(split,arm,epoch,sample_key,km=None):
    assert split in ('train','val','test') and arm in ARMS
    base=RUN/('training' if split=='train' else 'evaluation/'+split)/arm
    if split!='test':
        assert epoch in range(4)
        base=base/f'epoch_{epoch}'
    if km and tuple(km)!=(8,2):
        assert arm=='B' and split=='val' and tuple(km) in KM
        base=base/f'k{km[0]}-m{km[1]}'
    return base/'groups'/(sample_key+'.json')

@lru_cache(None)
def keys(split):
    return [s['sample_key'] for s in read(MANIFEST)[split]]

def records(split,arm,epoch=None):
    for k in keys(split):
        row=read(group_path(split,arm,epoch,k))
        assert row['split']==split and row['arm']==arm and row['sample_key']==k
        if split!='test':assert row['epoch']==epoch
        yield row

def checkpoint(arm,epoch):
    return BASE if epoch==0 else RUN/'adapters'/arm/f'epoch_{epoch}'/'adapter_model.safetensors'

def initialize():
    from . import policy
    import torch,transformers,flash_attn,sys,subprocess
    d=public_split()
    order(d)
    protocol=read(COM/'protocol.json')
    verify_code(protocol['code'])
    assert verify_model()['sha256']==protocol['model']
    for field in ('sample_key','video_id','source_sha256'):
        assert len({s[field] for p in d.values() for s in p})==608
    assert torch.cuda.device_count()==1 and 'H200' in torch.cuda.get_device_name(0)
    cfg=dict(name='finetuning_Cha-TimeLens_ProposalGuidedImageReasoning',run_id='charades-proposal-guided-image-reasoning-'+sha(MANIFEST)[:12],
        family='proposal-guided-image-reasoning',scope='pilot',queries=256,train=256,val=96,test=256,seed=42,
        model=str(MODEL),revision=REV,model_sha256=protocol['model'],split_sha256=sha(MANIFEST),
        split_manifest=str(MANIFEST.relative_to(ROOT)),order_sha256=sha(ORDER),initial_sha256=sha(BASE),
        base_protocol_sha256=sha(COM/'protocol.json'),input_order='video_query',test_reused=True,
        dtype='bfloat16',attention='flash_attention_2',fps=2,additional_ratio=.5,rounds=3,
        arms={'A':'Free Image Reasoning','B':'Proposal-Guided Image Reasoning'},
        lora=dict(targets=['q_proj','v_proj'],rank=8,alpha=16,dropout=0),algorithm='GRPO',
        reward='final tIoU advantage + selected question only 0.5 clip(CE before - CE after, -1, 1)',lr=1e-5,optimizer='AdamW',warmup=0,
        clip_ratio=.2,kl_coef=0.,weight_decay=0.,clip_grad_norm=1.,queries_per_update=4,
        epochs=3,updates=192,rollouts=4,temperature=1.,prompt=protocol['prompt'],spec_sha256=sha(META/'spec.md'),bootstrap=dict(draws=5000,seed=42,unit='video'),k_values=list(KS),val_combinations=[list(p) for p in KM],question_tokens=36,timestamp_tokens=12,
        thresholds=[.3,.5,.7],selection='max Val mIoU, epochs 0-3, earliest tie',
        training='on-policy, 1 update per 4 groups, within-query population std + 1e-6, token mean per rollout',
        policy_budget=48,reasoner_budget=48,reasoner='isolated frozen greedy',reader='greedy, frozen, 64 tokens',code=signature())
    cfg['schedule_sha256']=digest(schedule(d))
    if not (VALID/'smoke.json').exists() and not (RUN/'training').exists():
        save(META/'run.json',cfg)
    else:fixed(META/'run.json',cfg)
    if not (META/'environment.json').exists():
        save(META/'environment.json',dict(at=stamp(),gpu=torch.cuda.get_device_name(0),
             cuda=torch.version.cuda,python=sys.version,executable=sys.executable,
             transformers=transformers.__version__,torch=str(torch.__version__),flash_attn=flash_attn.__version__,
             device=subprocess.check_output(['nvidia-smi'],text=True)))
    stage('split and backbone verified',split_sha256=cfg['split_sha256'],train=256,val=96,test=256)
    return d,cfg

def schedule(split):
    """Pair complementary M patterns; independently permute balanced QA rotations."""
    from random import Random
    from collections import Counter
    from itertools import permutations
    keys=[s['sample_key'] for s in split['train']]
    Random('42:proposal_assignment').shuffle(keys)
    plans=list(permutations([1,2,3]))*21+[(1,2,3),(2,3,1)]
    Random('42:question_rotation').shuffle(plans)
    rng=Random('42:complement')
    out={}
    for i,plan in enumerate(plans):
        pattern=rng.choice(((1,1,2),(1,2,1),(2,1,1),(1,2,2),(2,1,2),(2,2,1)))
        for j in (0,1):
            out[keys[2*i+j]]=[dict(m=3-m if j else m,qa_turn=t) for m,t in zip(pattern,plan)]
    for epoch in range(3):
        counts=Counter((a[epoch]['m'],a[epoch]['qa_turn']) for a in out.values())
        assert len(counts)==6 and set(counts.values())=={42,43}
        assert all(sum(counts[m,t] for t in [1,2,3])==128 for m in (1,2))
    assert all({e['m'] for e in seq}=={1,2} and {e['qa_turn'] for e in seq}=={1,2,3} for seq in out.values())
    fixed(META/'schedule.json',out)
    return out
