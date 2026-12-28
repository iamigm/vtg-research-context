"""Validated, per-condition generation cache. The model boundary never receives labels."""
import gc,random,traceback,time,subprocess,sys
import numpy as np
import torch,transformers,flash_attn
from provenance import *
import inputs,cohort,sampling,decoding
from evaluation.utils import GROUNDER_PROMPT
FAMILY='holdout'
def folder(family):return {'holdout':'zero-shot-gt-sft','voi':'entropy-rl-tiou-rl'}.get(family,family)
def run(family,n=256):return ART/'runs/charades-timelens'/folder(family)/'pilot'/str(n)
def out(family,n=256):return ROOT/'results/charades-timelens'/folder(family)/'pilot'/str(n)
def paths(s,c,tag='Base'):
    path=COM/'responses'/tag/s['sample_key']/(c+'.json')
    return path, COM/'inputs'/s['sample_key']/(c+'.json')
def protocol():
    z=SHARED/'zero-shot/_lib'
    capture=[LIB/k for k in ('cohort.py','sampling.py','inputs.py','decoding.py','runtime.py')]
    capture += [z/k for k in ('deterministic_rollout300.py','deterministic_rollout300_report.py','fps_spatial_control.py','token_uncertainty_metrics.py','confidence_overlap.py')]
    p=dict(model=verify_model()['sha256'],revision=REV,split=sha(cohort.MANIFEST),seed=42,
           fps=2,target_pixels=100352,additional_ratio=.5,conditions=list(sampling.CONDITIONS),
           generation='independent raw greedy',tokens=64,attention='flash_attention_2',batch=1,
           dtype='bfloat16',order='video_query',prompt=GROUNDER_PROMPT,
           confidence=decoding.FORMULA,control='all logits FP32 endpoint-balanced inverse entropy',
           code={str(f.relative_to(SHARED)):sha(f) for f in capture},
           torch=str(torch.__version__),transformers=transformers.__version__,flash_attn=flash_attn.__version__)
    if (COM/'protocol.json').exists():
        p['code']=verify_code(read(COM/'protocol.json')['code'])
    return p
def configure():
    global SIGNATURE, TEST_KEYS, TEST_ACCESS
    TEST_KEYS={v["sample_key"] for v in read(cohort.MANIFEST)["test"]}
    TEST_ACCESS=False
    p=protocol()
    SIGNATURE=digest(p)
    fixed(COM/'protocol.json',p)
    return SIGNATURE
def setup(family,n=256):
    r=run(family,n)
    uid='charades-'+family.replace('_','-')+'-'+SIGNATURE[:12]
    cfg=dict(run_id=uid,family=family,scope='pilot',queries=n,protocol_sha256=SIGNATURE,
             model=str(MODEL),revision=REV,split_sha256=sha(cohort.MANIFEST),test_order='single holdout after evaluation_lock',
             split_manifest=str(cohort.MANIFEST.relative_to(ROOT)),train=256,val=96,test=n)
    fixed(r/'metadata/run.json',cfg)
    if not (r/'metadata/environment.json').exists():
        save(r/'metadata/environment.json',dict(python=sys.version,executable=sys.executable,
             gpu=torch.cuda.get_device_name(0),cuda=torch.version.cuda,gpu_count=torch.cuda.device_count(),
             environment=read(COM/'protocol.json'),device=subprocess.check_output(['nvidia-smi'],text=True),started=stamp()))
    return cfg
def stage(r,name,**extra):
    obj=log(name,**extra)
    append(r/'logs/events.jsonl',obj)
    save(r/'metadata/progress.json',obj)
def public(s):
    return {k:s[k] for k in ('sample_key','query_id','video_id','video_path','query','source_sha256','source_fps','plan_sha256','D')}
def signature(s,c,tag,weights):
    return digest([SIGNATURE,public(s),c,tag,weights])
def guard(s):
    if s['sample_key'] in TEST_KEYS and not TEST_ACCESS:
        raise RuntimeError('Test sealed until evaluation_lock is verified')
def cached(s,c,tag='Base',weights=None,mandatory=True):
    guard(s)
    p,mp=paths(s,c,tag)
    if not p.exists():
        if mandatory:raise FileNotFoundError(p)
        return None
    obj=read(p)
    r=obj['response']
    if (r['key']!=signature(s,c,tag,weights) or digest(r)!=obj['sha256'] or
        sha(mp)!=r['input_metadata_sha256'] or read(mp)['input_hash']!=r['input_hash']):
        raise RuntimeError('cache signature changed '+str(p))
    if r.get('hidden_path') and sha(r['hidden_path'])!=r['hidden_sha256']:raise ValueError('changed hidden')
    return r

def store(engine,s,plan,video,c,tag,weights,verify):
    guard(s)
    p,mp=paths(s,c,tag)
    if s["sample_key"] in TEST_KEYS and (run(FAMILY)/"metadata/predictions_frozen.json").exists():raise RuntimeError("Test predictions frozen")
    cpu,meta=inputs.build_input(video,c,engine.proc)
    fixed(mp,meta)
    torch.cuda.synchronize();torch.cuda.reset_peak_memory_stats()
    t=time.perf_counter()
    x={k:v.to('cuda') for k,v in cpu.items()}
    raw,hidden=decoding.greedy(engine,x,initial=(c=='B' and tag=='Base'),verify=verify)
    torch.cuda.synchronize()
    raw.update(seconds=time.perf_counter()-t,peak_gib=torch.cuda.max_memory_allocated()/2**30)
    del x,cpu
    if hidden is not None:
        hp=COM/'hidden'/f"{s['sample_key']}.npy"
        hp.parent.mkdir(exist_ok=True,parents=True)
        with hp.with_suffix('.tmp').open('wb') as f:np.save(f,hidden,allow_pickle=False)
        hp.with_suffix('.tmp').replace(hp)
        raw.update(hidden_path=str(hp),hidden_sha256=sha(hp))
    raw.update({k:meta[k] for k in ['sample_key','video_id','condition','input_tokens','visual_tokens','input_hash','frame_ids','hw','new_frames','frames']})
    raw.update(query=s['query'],query_id=s['query_id'],duration=plan['D'],n0=plan['N0'],nadd=plan['Nadd'],
               actual_added=meta['nadd'],tag=tag,input_metadata_sha256=sha(mp),
               key=signature(s,c,tag,weights),model_sha256=read(COM/'frozen_model.json')['sha256'])
    save(p,dict(response=raw,sha256=digest(raw)))
    return raw

def cleanup():
    gc.collect()
    torch.cuda.empty_cache()

def prepared(sample,plan,processor):
    """Cache only the union of the predeclared RGB pairs. Each call to build_input selects its own RGB."""
    s=public(sample)
    guard(s)
    store_dir=COM/'pixels'/s['sample_key']
    key=digest([SIGNATURE,s])
    npy=store_dir/'rgb.npy'
    meta=store_dir/'layout.json'
    if not meta.exists():
        store_dir.mkdir(parents=True,exist_ok=True)
        vid=inputs.prepare_video(s,plan,processor)
        temp=npy.with_suffix('.pending')
        with temp.open('wb') as f:np.save(f,vid['rgb'],allow_pickle=False)
        temp.replace(npy)
        rec={k:vid[k] for k in ('public','loc','prompt','decoder_pts_max_error','decoder_pts_tolerance','rgb_sha')}
        save(meta,dict(key=key,sha256=sha(npy),data=rec))
        return vid
    record=read(meta)
    if record['key']!=key or sha(npy)!=record['sha256'] or sha(s['video_path'])!=s['source_sha256']:
        raise ValueError('cache input identity differs '+s['sample_key'])
    vid=record['data']
    for k in ('loc','rgb_sha'):vid[k]={int(i):v for i,v in vid[k].items()}
    return dict(vid,rgb=np.load(npy,mmap_mode='r',allow_pickle=False),plan=plan)

def generate(engine,s,conditions,r,tag='Base',weights=None,verify=False,allow_missing=False):
    s=public(s);plan=cohort.load_plan(s)
    results={};errors={}
    for attempt in range(3):
        missing=[]
        for c in conditions:
            row=cached(s,c,tag,weights,False)
            if row is None:missing.append(c)
            else:results[c]=row
        if not missing:break
        video=None
        try:
            video=prepared(s,plan,engine.proc)
            for c in missing:
                try:
                    results[c]=store(engine,s,plan,video,c,tag,weights,verify)
                except Exception as e:
                    errors[c]=repr(e)
                    append(r/'logs/retries.jsonl',dict(at=stamp(),sample_key=s['sample_key'],condition=c,tag=tag,
                           attempt=attempt+1,error=repr(e),trace=traceback.format_exc()))
                    if isinstance(e,(ValueError,AssertionError)):raise
        except Exception as e:
            log('retry',key=s['sample_key'],error=repr(e),attempt=attempt+1)
            for c in missing:
                if c not in results: errors[c]=repr(e)
            if isinstance(e,(ValueError,AssertionError)):raise
        finally:del video
        if len(results)==len(conditions):break
        cleanup()
    if len(results)<len(conditions):
        for c in set(conditions)-results.keys():
            save(r/'validation/missing'/tag/s['sample_key']/(c+'.json'),dict(reason=errors[c],condition=c,attempts=3))
        if not allow_missing:raise RuntimeError(errors)
    metas={c:read(paths(s,c,tag)[1]) for c in results}
    if metas:
        check=inputs.cross_check(plan,metas)
        f=r/'validation/inputs'/tag/(s['sample_key']+'.json')
        if not f.exists() or len(read(f)['conditions'])<=len(metas):save(f,check)
    return results

def batch(engine,samples,conditions,r,label,tag='Base',weights=None,allow_missing=False):
    start=time.monotonic();count=0;new=0;sec=0.
    for idx,s in enumerate(samples,1):
        cs=conditions if not callable(conditions) else conditions(s)
        before=sum(paths(s,c,tag)[0].exists() for c in cs)
        rows=generate(engine,s,cs,r,tag,weights,allow_missing=allow_missing)
        count+=len(rows);new+=len(rows)-before
        sec+=sum(row['seconds'] for row in rows.values())
        if idx<=2 or idx%8==0 or idx==len(samples):
            elapsed=time.monotonic()-start
            stage(r,label,processed=idx,total=len(samples),responses=count,new=new,elapsed=elapsed,
                  generation_seconds=sec,rate=new/elapsed,eta_seconds=elapsed*(len(samples)-idx)/idx)
    return count
