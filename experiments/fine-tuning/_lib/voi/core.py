"""Durable VoI run state and annotation access boundaries."""
import os,sys,random,math,time,hashlib
from pathlib import Path
from provenance import ROOT,LIB,SHARED,COM,ART,MODEL,REV,read,write,sha,save,append,stamp,digest,log,fixed,encode
RUN=ART/'runs/charades-timelens/entropy-rl-tiou-rl/pilot/256'
META=RUN/'metadata'
VALID=RUN/'validation'
OLD=ART/'runs/charades-timelens/zero-shot-gt-sft/pilot/256'
BASE=OLD/'adapters/initial_lora.safetensors'
ORDER=OLD/'metadata/order.json'
MANIFEST=COM/'split_manifest.json'
SPEC=ROOT.parent.parent/'specifications/TimeLens_VoI.md'
MOD=LIB/'voi'
STEPS=320
def stage(event,**kw):
    z=log(event,**kw)
    append(RUN/'logs/events.jsonl',z)
    save(META/'progress.json',z)

def guard(arm,phase):
    """Installed in a fresh process before ML imports. No labelled or previous policy input for A."""
    permit_train=arm=='B' and phase in ('train','smoke')
    allowed=COM/'ground_truth/train.json'
    audit={'arm':arm,'phase':phase,'train_annotation_opens':0,'denied':[]}
    def hook(event,args):
        if event!='open' or not isinstance(args[0],(str,bytes)):return
        raw=os.fsdecode(args[0])
        if not any(w in raw for w in ('ground_truth','charades-timelens.json','/evaluation/','/annotations/','/charades-timelens/zero-shot-gt-sft/','/training/B/','/scoring/','/gt_','/GT-')):return
        f=Path(raw).resolve()
        if f==allowed and permit_train:
            audit['train_annotation_opens']+=1
            return
        if f in (BASE,ORDER,OLD/'metadata/training_protocol.json'):return
        if (f.is_relative_to(COM/'ground_truth') or f.is_relative_to(OLD) or
            f.name.lower()=='charades-timelens.json' or '/annotations/' in str(f) or
            f.is_relative_to(RUN/'evaluation') or f.is_relative_to(RUN/'scoring') or
            (arm=='A' and f.is_relative_to(RUN/'training/B'))):
            audit['denied'].append(str(f))
            raise PermissionError('Forbidden annotation or evaluation access: '+str(f))
    sys.addaudithook(hook)
    return audit

def public_split():
    import cohort
    split=cohort.get_split()
    assert [len(split[s]) for s in ('train','val','test')]==[256,96,256]
    assert sha(MANIFEST)==read(COM/'protocol.json')['split']
    keys=('sample_key','query_id','video_id','video_path','query','source_sha256','source_fps','plan_sha256','D')
    return {k:[{f:s[f] for f in keys} for s in split[k]] for k in ('train','val','test')}

def order(split):
    keys=[s['sample_key'] for s in split['train']]
    meta=read(OLD/'metadata/training_protocol.json')
    assert sha(ORDER)==meta['order_sha256'] and sha(BASE)==meta['initial_file_sha256']
    lst=read(ORDER)['epochs']
    for i in range(5):
        e=keys[:];random.Random(42+i).shuffle(e)
        assert e==lst[i] and len(e)==256
    return lst

def allowed_labels(scope):
    p=COM/'ground_truth'/(scope+'.json')
    assert sha(p)==read(MANIFEST)['label_sha256'][scope]
    return {k:v['span'][0] for k,v in read(p).items()}

def initialize():
    from provenance import verify_model
    split=public_split()
    order(split)
    protocol=read(COM/'protocol.json')
    from provenance import verify_code
    verify_code(protocol["code"])
    assert verify_model()['sha256']==protocol['model']
    cfg=dict(run_id='charades-voi-'+sha(SPEC)[:12],family='voi',scope='pilot',queries=256,train=256,val=96,test=256,
        model=str(MODEL),revision=REV,model_sha256=protocol['model'],split_sha256=sha(MANIFEST),seed=42,
        split_manifest=str(MANIFEST.relative_to(ROOT)),order_sha256=sha(ORDER),initial_sha256=sha(BASE),
        spec_sha256=sha(SPEC),base_protocol_sha256=sha(COM/'protocol.json'),test_reused=True,
        dtype='bfloat16',lora=dict(targets=['q_proj','v_proj'],rank=8,alpha=16,dropout=0),
        lr=5e-6,optimizer='AdamW',warmup=0,weight_decay=0,clip=1.,queries_per_update=4,
        epochs=5,updates=STEPS,rollouts=4,temperature=1.,prompt=protocol['prompt'],thresholds=[.3,.5,.7],
        bootstrap=dict(draws=2000,seed=42,unit='video'),selection='fixed epoch 5')
    fixed(META/'run.json',cfg)
    if not (META/'TimeLens_VoI.md').exists():write(META/'TimeLens_VoI.md',SPEC.read_text())
    assert sha(META/'TimeLens_VoI.md')==cfg['spec_sha256']
    stage('frozen split and source verified',**{k:cfg[k] for k in ('run_id','train','val','test','split_sha256')})

def signature():
    live={f:sha(MOD/f) for f in ('core.py','answers.py','video.py','policy.py','engine.py','train.py')}
    # The completed run predates the shared-library move. Validate both sides
    # before comparing with the original execution signature.
    if (META/'scored.json').exists():
        from provenance import verify_code
        source='timelens-vtg/_lib/voi/core.py'
        old=read(VALID/'smoke.json')['code']['core.py']
        verify_code({source:old})
        live['core.py']=old
    return live

def check_inputs():
    cfg=read(META/'run.json')
    assert cfg['initial_sha256']==sha(BASE) and cfg['order_sha256']==sha(ORDER)
    assert cfg['split_sha256']==sha(MANIFEST) and cfg['base_protocol_sha256']==sha(COM/'protocol.json')
    assert cfg['spec_sha256']==sha(META/'TimeLens_VoI.md')
    from provenance import verify_code
    verify_code(read(COM/"protocol.json")["code"])
    return cfg

if __name__=='__main__':initialize()
