"""Immutable cohort, source verification and isolated state for BeliefUpdate."""
from pathlib import Path
import json, random
from functools import lru_cache
from provenance import (ROOT,LIB,SHARED,COM,ART,MODEL,REV,read,write,sha,save,append,
    stamp,digest,log,fixed,encode,verify_model,verify_code)
from voi.core import BASE,ORDER,MANIFEST,OLD,public_split,order,allowed_labels as _all_labels

NAME='finetuning_Cha-TimeLens_256_BeliefUpdate'
FAMILY='finetuning-cha-timelens-256-beliefupdate'
ARM='BeliefUpdate'
REL=Path('charades-timelens')/FAMILY/'pilot/256'
RUN=ART/'runs'/REL
OUT=ROOT/'results'/REL
META=RUN/'metadata'
VALID=RUN/'validation'
MOD=LIB/'belief_update'
SOURCE=ART/'runs/charades-timelens/free-single-grid/pilot/256'
SPLIT='03d9b5bd17ecf3b022ea00b2852a8694b35699e762dc1c44422fc63dd1f49179'
SOURCE_ID='charades-free-single-grid-03d9b5bd17ec'
RUN_ID='finetuning-cha-timelens-256-beliefupdate-03d9b5bd17ec-7b5c420e'
STEPS=192

def stage(event,**kw):
    rec=log(event,**kw)
    append(RUN/'logs/events.jsonl',rec)
    save(META/'progress.json',rec)

@lru_cache(None)
def keys(split):
    return [s['sample_key'] for s in read(MANIFEST)[split]]

def allowed_labels(scope):
    if scope=='test':assert (META/'selection.json').is_file()
    # Common annotation files cover all queries of each selected video.
    # Use only the single frozen manifest query for each video.
    raw=_all_labels(scope)
    return {k:raw[k] for k in keys(scope)}

def group_path(split,epoch,sample_key):
    assert split in ('train','val','test') and sample_key in keys(split)
    base=RUN/('training' if split=='train' else 'evaluation/'+split)
    if split!='test':
        assert epoch in range(int(split=='train'),4)
        base=base/f'epoch_{epoch}'
    return base/'groups'/(sample_key+'.json')

def checkpoint(epoch):
    return BASE if not epoch else RUN/'adapters'/f'epoch_{epoch}'/'adapter_model.safetensors'

def schedule(d):
    rot=read(SOURCE/'metadata/schedule.json')
    assert digest(rot)==read(SOURCE/'metadata/run.json')['schedule_sha256']
    result={}
    for epoch,seq in enumerate(order(d)[:3],1):
        for start in range(0,256,4):
            kinds=['Ga','Ga','aB','aB']
            random.Random(f'42:belief:{epoch}:{start}').shuffle(kinds)
            for idx,(key,kind) in enumerate(zip(seq[start:start+4],kinds,strict=True)):
                result.setdefault(key,[]).append(dict(turn=rot[key][epoch-1],kind=kind,
                    seed=42+256*(epoch-1)+start+idx,step=64*(epoch-1)+start//4+1))
    assert set(result)==set(keys('train')) and all(sorted(x['turn'] for x in v)==[1,2,3] for v in result.values())
    fixed(META/'schedule.json',result)
    return result

@lru_cache(None)
def initial_replies(scope):
    if scope=='test':assert (META/'selection.json').is_file()
    base=read(SOURCE/'metadata'/f'baseline_{scope}.json')
    path=OLD/'evaluation'/scope/'responses.jsonl'
    assert base['sha256']==sha(path) and ROOT/base['path']==path
    rows={}
    for x in map(json.loads,path.read_text().splitlines()):
        if x['tag']=='Base' and x['condition']=='B':
            assert x['sample_key'] not in rows
            rows[x['sample_key']]={k:x[k] for k in ('video_id','query','input_hash','frame_ids','ids','answer','eos','failure','interval','clock')}
    assert set(rows)==set(keys(scope))
    fixed(META/f'baseline_{scope}.json',base)
    return rows

def verify_source(deep=False):
    import cohort
    src=read(SOURCE/'metadata/run.json')
    assert src['run_id']==SOURCE_ID and sha(MANIFEST)==src['split_sha256']==SPLIT
    assert src['revision']==REV=='0c351dd01ed87e9c1b53cbc748cba10e6187ff3b'
    assert src['order_sha256']==sha(ORDER) and src['initial_sha256']==sha(BASE)
    assert src['split_manifest']==str(MANIFEST.relative_to(ROOT))
    assert read(SOURCE/'metadata/scored.json')['config_sha256']==digest(src)
    assert read(SOURCE/'metadata/scored.json')['complete'] and read(SOURCE/'validation/complete.json')['final']
    protocol=read(COM/'protocol.json')
    assert src['base_protocol_sha256']==sha(COM/'protocol.json')
    verify_code(src['code']);verify_code(protocol['code'])
    files=verify_model()
    registry=read(MODEL.parents[1]/'manifests/registry.json')
    assert any(r['name']==MODEL.name and r['revision']==REV and Path(r['path']).resolve()==MODEL.resolve() for r in registry)
    assert files['sha256']==protocol['model']==src['model_sha256']
    d=public_split()
    assert [len(d[k]) for k in ('train','val','test')]==[256,96,256]
    samples=sum(d.values(),[])
    for field in ('sample_key','query_id','video_id','source_sha256'):
        assert len({s[field] for s in samples})==608
    for s in samples:cohort.load_plan(s)
    for scope in d:
        assert sha(COM/'ground_truth'/f'{scope}.json')==read(MANIFEST)['label_sha256'][scope]
    plan=schedule(d)
    if deep:
        from concurrent.futures import ThreadPoolExecutor
        def check(s):
            assert sha(s['video_path'])==s['source_sha256'],s['sample_key']
        with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(check,samples))
        for f,meta in files['files'].items():assert sha(MODEL/f)==meta['sha256'],f
        save(VALID/'sources.json',dict(at=stamp(),run_id=RUN_ID,split_sha256=SPLIT,revision=REV,
            sha256=files['sha256'],model_files=len(files['files']),videos=len(samples),plans=len(samples),
            split_counts={k:len(v) for k,v in d.items()},source_sha256=digest(src),schedule_sha256=digest(plan)))
    return d,src,plan

def signature():
    files=[MOD/f for f in ('core.py','policy.py','engine.py','scoring.py','rewards.py',
        'test_rewards.py','train.py','campaign.py','smoke.py')]
    files+=[LIB/'proposal_guided_image_reasoning'/f for f in ('branch.py','proposals.py','vision.py')]
    files+=[LIB/f for f in ('decoding.py','inputs.py','cohort.py','provenance.py')]
    return {str(f.relative_to(SHARED)):sha(f) for f in files}

def initialize(seal=True):
    from .policy import PROMPTS,LIMITS
    d,src,plan=verify_source()
    v=read(VALID/'sources.json')
    assert (v['source_sha256'],v['revision'],v['videos'],v['schedule_sha256'])==(digest(src),REV,608,digest(plan))
    inherited='scope queries train val test seed model revision model_sha256 split_sha256 split_manifest order_sha256 initial_sha256 base_protocol_sha256 input_order reuse_initial_zero_shot dtype attention fps image_factor images_per_turn rounds lora lr optimizer warmup clip_ratio kl_coef weight_decay clip_grad_norm queries_per_update epochs updates rollouts temperature prompt thresholds selection question_tokens timestamp_tokens answer_tokens vtg_tokens'.split()
    cfg={k:src[k] for k in inherited}
    assert [cfg[k] for k in ('epochs','updates','seed','lr','queries_per_update','rollouts','temperature','fps')]==[3,192,42,1e-5,4,4,1.,2]
    assert cfg['lora']==dict(targets=['q_proj','v_proj'],rank=8,alpha=16,dropout=0)
    cfg.update(name=NAME,run_id=RUN_ID,family=FAMILY,arm=ARM,source_run_id=SOURCE_ID,
        source_config_sha256=digest(src),schedule_sha256=digest(plan),prompts=PROMPTS,limits=LIMITS,
        algorithm='sibling-centered clipped policy gradient',reward={'G':'gated EVPI','a':'EIG in bits','B':'tIoU(y3,GT)-tIoU(y_previous,GT)'},
        evaluation='one greedy path; Val epochs 0,1,2,3; one Test after selection',gate_fps=8,
        training='2 Ga + 2 aB per update, 6 sampled nodes/query, token mean per node, no standardization; only sibling comparisons',
        sampling='raw full-vocabulary categorical, no top-k or nucleus filtering; all other fields greedy',
        betas=[.9,.999],eps=1e-8,source_arm='Single',image='Single',code=signature() if seal else {})
    dest=META/'run.json'
    if (VALID/'smoke.json').exists() or (RUN/'training/resume.pt').exists():fixed(dest,cfg)
    elif seal or not dest.exists():save(dest,cfg)
    return d,cfg,plan

if __name__=='__main__':
    d,src,plan=verify_source(True)
    stage('source verification passed',run_id=RUN_ID,split_sha256=SPLIT,revision=REV,videos=608)

