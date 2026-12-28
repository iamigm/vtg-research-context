"""Immutable cohort and paths shared by online collection and CPU publication."""
from pathlib import Path
from provenance import (ROOT,LIB,SHARED,COM,ART,MODEL,REV,read,write,sha,save,append,
    stamp,digest,log,fixed,encode,verify_model,verify_code)
from voi.core import BASE, ORDER, MANIFEST, public_split, order, allowed_labels
from functools import lru_cache

REL=Path('charades-timelens/free-single-grid/pilot/256')
RUN=ART/'runs'/REL
OUT=ROOT/'results'/REL
META=RUN/'metadata'
VALID=RUN/'validation'
MOD=LIB/'free_single_grid'
ARMS=('Single','Grid')
STEPS=192

def stage(event,**kw):
    rec=log(event,**kw)
    append(RUN/'logs/events.jsonl',rec)
    save(META/'progress.json',rec)

def signature():
    files=[MOD/f for f in ('core.py','vision.py','policy.py','engine.py','train.py','smoke.py','qa.py','features.py')]
    files += [LIB/'proposal_guided_image_reasoning'/f for f in ('vision.py','policy.py','qa.py')]
    files += [LIB/'image_reasoning_frozen'/f for f in ('engine.py','vision.py')]
    files += [LIB/'image_reasoning'/f for f in ('engine.py','policy.py','frames.py')]
    files += [LIB/'voi'/f for f in ('answers.py','engine.py','core.py','video.py')]
    files += [SHARED/'_shared/timelens/_lib/baseline_core.py']
    return {str(f.relative_to(SHARED)):sha(f) for f in files}

def group_path(split,arm,epoch,sample_key):
    assert split in ('train','val','test') and arm in ARMS
    base=RUN/('training' if split=='train' else 'evaluation/'+split)/arm
    if split!='test':
        assert epoch in range(4)
        base=base/f'epoch_{epoch}'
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
    cfg=dict(name='finetuning_Cha-TimeLens_FreeSingleGrid',run_id='charades-free-single-grid-'+sha(MANIFEST)[:12],
        family='free-single-grid',scope='pilot',queries=256,train=256,val=96,test=256,seed=42,
        model=str(MODEL),revision=REV,model_sha256=protocol['model'],split_sha256=sha(MANIFEST),
        split_manifest=str(MANIFEST.relative_to(ROOT)),order_sha256=sha(ORDER),initial_sha256=sha(BASE),
        base_protocol_sha256=sha(COM/'protocol.json'),input_order='video_query',reuse_initial_zero_shot=True,
        dtype='bfloat16',attention='flash_attention_2',fps=2,image_factor=2,images_per_turn=1,rounds=3,
        arms={a:a for a in ARMS},prompts=policy.PROMPTS,
        lora=dict(targets=['q_proj','v_proj'],rank=8,alpha=16,dropout=0),algorithm='GRPO',
        reward='final tIoU advantage + selected question only 0.5 clip(CE before - CE after, -1, 1)',lr=1e-5,optimizer='AdamW',warmup=0,
        clip_ratio=.2,kl_coef=0.,weight_decay=0.,clip_grad_norm=1.,queries_per_update=4,
        epochs=3,updates=192,rollouts=4,temperature=1.,prompt=protocol['prompt'],bootstrap=dict(draws=5000,seed=42,unit='video'),question_tokens=36,timestamp_tokens=12,
        thresholds=[.3,.5,.7],selection='max Val mIoU, epochs 0-3, earliest tie',
        training='on-policy, 1 update per 4 groups, within-query population std + 1e-6, token mean per rollout',
        policy_budget=48,reasoner_budget=48,conversation='one video then 3 separate image messages',answer_tokens=48,vtg_tokens=64,grid={'step_seconds':0.125,'window':0.5,'gap_pixels':8},code=signature())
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
    # Retain exactly the previous Free auxiliary-question schedule without its proposal keys.
    from random import Random
    from itertools import permutations
    ids=[s['sample_key'] for s in split['train']]
    Random('42:proposal_assignment').shuffle(ids)
    plans=list(permutations([1,2,3]))*21+[(1,2,3),(2,3,1)]
    Random('42:question_rotation').shuffle(plans)
    out={key:list(plans[i//2]) for i,key in enumerate(ids)}
    assert all(sorted(v)==[1,2,3] for v in out.values())
    fixed(META/'schedule.json',out)
    return out

@lru_cache(None)
def turns():
    return read(META/'schedule.json')

@lru_cache(None)
def initial_replies(scope):
    import json
    from voi.core import OLD
    if scope=='test':assert (META/'selection.json').is_file()
    path=OLD/'evaluation'/scope/'responses.jsonl'
    rows={}
    for x in map(json.loads,path.read_text().splitlines()):
        if x['tag']=='Base' and x['condition']=='B':
            assert x['sample_key'] not in rows
            rows[x['sample_key']]={k:x[k] for k in ('video_id','query','input_hash','frame_ids','ids','answer','eos','failure','interval','clock')}
    assert set(rows)==set(keys(scope))
    fixed(META/f'baseline_{scope}.json',dict(path=str(path.relative_to(ROOT)),sha256=sha(path),tag='Base',condition='B',count=len(rows)))
    return rows

def request(sample,arm,scope,epoch,seed,gt,smoke=False):
    k=sample['sample_key']
    return dict(sample=sample,arm=arm,split=scope,epoch=epoch,seed=seed,gt=gt,smoke=smoke,
                initial=initial_replies('train' if scope=='greedy' else scope)[k],
                qa_turn=turns()[k][epoch-1] if scope=='train' else None)

def release(model):
    import gc,torch
    model.bank.clear()
    model.images.clear()
    gc.collect()
    torch.cuda.empty_cache()
