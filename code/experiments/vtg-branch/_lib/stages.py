"""Fixed-cohort adaptation, matched behavioral evaluation and activation controls."""
import gc,sys,traceback
import torch
import data,mechanism,pilot
from experiment import prefetch,check_prefix
from core import *
from safetensors.torch import save_file, load_file

def adapter_file(cond):
    return R/'adapters'/cond/'adapter_model.safetensors'
def set_params(params,tensors):
    assert params.keys()==tensors.keys()
    with torch.no_grad():
        for k,p in params.items():p.copy_(tensors[k])
def train_one(engine,cond,samples,rows,plan):
    """Restart from a single last-step state. Do not save the underlying VLM."""
    out=adapter_file(cond)
    path=R/'training'/(cond+'.jsonl')
    state=R/'training'/(cond+'.resume.pt')
    out.parent.mkdir(parents=True,exist_ok=True)
    path.parent.mkdir(parents=True,exist_ok=True)
    if out.exists():
        assert len(lines(path))==plan['steps']
        return
    m=engine.model
    seed()
    torch.cuda.reset_peak_memory_stats()
    params=install(m)
    initial=pilot.clone(params)
    sig=pilot.signature(params)
    assert sig==read(R/'validation/smoke.json')['adapters'][cond]['init_sha256']
    meta=dict(type='LoRA',rank=8,alpha=16,dropout=0,model=str(MODEL),condition=cond,
              modules={k:list(v.shape) for k,v in params.items()},trainable=sum(p.numel() for p in params.values()),
              init_sha256=sig,optimizer='AdamW',target_prefix_only=cond!='GT-SFT',train_manifest_sha256=sha(R/'metadata/train.json'))
    save(out.parent/'adapter_config.json',meta)
    opt=pilot.optimizer(params)
    progress=lines(path)
    if state.exists():
        d=torch.load(state,map_location='cpu',weights_only=True)
        assert d['manifest']==meta['train_manifest_sha256'] and d['condition']==cond
        set_params(params,d['tensors'])
        opt.load_state_dict(d['optimizer'])
        if len(progress)==d['step']-1:
            append(path,d['entry'])
            progress.append(d['entry'])
        assert len(progress)==d['step'] and progress[-1]==d['entry']
        del d
    else:assert not progress
    order=plan['order']
    start=time.monotonic()
    offset=len(progress)
    batches=[order[i:i+4] for i in range(0,len(order),4)]
    bykey={r['sample_key']:r for r in rows}
    pending=batches[offset:]
    force_ckpt=False
    try:
        with prefetch([samples[k] for batch in pending for k in batch]):
            for j,keys in enumerate(pending,offset+1):
                batch=[bykey[k] for k in keys]
                # The frozen visual front end has no trainable activations. Long
                # text contexts use non-reentrant checkpointing for q/v gradients.
                ckpt=force_ckpt or max(r['input_tokens'] for r in batch)>6000
                if ckpt:m.model.language_model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False})
                else:m.model.language_model.gradient_checkpointing_disable()
                entry=pilot.step(engine,batch,samples,cond,params,opt)
                entry.update(step=j,cumulative_norm=pilot.distance(params,initial),
                             checkpointing=ckpt,timestamp=pilot.stamp())
                assert all(math.isfinite(entry[k]) for k in ('loss','grad_norm','update_norm','cumulative_norm'))
                tmp=state.with_suffix('.tmp')
                torch.save(dict(optimizer=opt.state_dict(),step=j,condition=cond,manifest=meta['train_manifest_sha256'],
                                tensors={k:p.detach() for k,p in params.items()},entry=entry),tmp)
                os.replace(tmp,state)
                append(path,entry)
                pilot.status('train '+cond,j-offset,len(pending),start,step=j,loss=entry['loss'],
                             grad=entry['grad_norm'],update=entry['update_norm'],peak_gib=entry['peak_gib'])
        assert len(lines(path))==plan['steps'] and pilot.distance(params,initial)>0
        meta.update(final_sha256=pilot.signature(params),steps=plan['steps'])
        save(out.parent/'adapter_config.json',meta)
        tmp=out.with_suffix('.tmp')
        save_file({k:v.detach().cpu().contiguous() for k,v in params.items()},str(tmp))
        os.replace(tmp,out)
        verified=load_file(str(out))
        assert pilot.signature({k:verified[k] for k in params})==meta['final_sha256']
        state.unlink(missing_ok=True)
    finally:
        m.model.language_model.gradient_checkpointing_disable()
        uninstall(m)

def load(engine,cond):
    m=engine.model
    uninstall(m)
    if cond!='Base':
        p=adapter_file(cond)
        params=install(m)
        set_params(params,load_file(str(p)))
        assert pilot.signature(params)==read(p.parent/'adapter_config.json')['final_sha256']
    m.eval()
    torch.cuda.reset_peak_memory_stats()

def behavior(engine,cond,rows,samples):
    path=R/'evaluation'/(cond+'.jsonl')
    done=lines(path)
    check_prefix(done,[samples[r['sample_key']] for r in rows])
    if len(done)==len(rows):return
    load(engine,cond)
    start=time.monotonic()
    pending=rows[len(done):]
    with prefetch([samples[r['sample_key']] for r in pending]):
        for i,row in enumerate(pending,1):
            t=time.monotonic()
            inputs,d=pilot.get_data(samples[row['sample_key']],engine)
            assert d['hashes']==row['input_hashes']
            out=engine.evaluate(inputs,row,cond)
            out.update(seconds=time.monotonic()-t,peak_gib=peak(),input_hashes=d['hashes'])
            append(path,out)
            if i==1 or i%5==0 or i==len(pending):
                pilot.status('evaluation '+cond,i,len(pending),start,key=row['sample_key'],peak_gib=peak(),resumed_from=len(done))
            del inputs

def interventions(engine,cond,cases,samples):
    path=R/'mechanism'/(cond+'.jsonl')
    done=lines(path)
    check_prefix(done,[samples[r['sample_key']] for r in cases])
    if len(done)==len(cases):return
    load(engine,cond)
    pending=cases[len(done):]
    start=time.monotonic()
    with prefetch([samples[r['sample_key']] for r in pending]):
        for i,case in enumerate(pending,1):
            out=pilot.diagnostic(engine,samples[case['sample_key']],case)
            out['peak_gib']=peak()
            append(path,out)
            pilot.status('patch '+cond,i,len(pending),start,key=case['sample_key'],peak_gib=peak(),resumed_from=len(done))

def finish(engine,split,train,ev,plan):
    samples={s['sample_key']:s for group in split.values() for s in group}
    failures=[]
    def attempt(stage,fn,*args):
        try:
            fn(*args)
        except Exception as exc:
            traceback.print_exc()
            failures.append(dict(stage=stage,error=repr(exc),timestamp=pilot.stamp()))
            save(R/'validation/failures.json',failures)
        finally:
            uninstall(engine.model)
            gc.collect()
            torch.cuda.empty_cache()
    if plan['steps']:
        for cond in CONDS[1:]:
            attempt('train '+cond,train_one,engine,cond,samples,train,plan)
    chosen=[c for c in CONDS if c=='Base' or adapter_file(c).is_file()]
    for cond in chosen:
        attempt('behavior '+cond,behavior,engine,cond,ev,samples)
    path=R/'metadata/plan.json'
    intervention=mechanism.make_plan(split['eval'],engine.tok,lambda s:read(R/'inputs'/(s['sample_key']+'.json')))
    if path.exists():assert read(path)==intervention
    else:save(path,intervention)
    for cond in chosen:
        attempt('patch '+cond,interventions,engine,cond,intervention['cases'],samples)
    # Complete the report on CPU, even if an independent stage failed.
    del engine.model
    gc.collect()
    torch.cuda.empty_cache()
    import report
    info=report.generate()
    if failures or not info['complete']:
        raise RuntimeError(f'Check stage logs, incomplete run: {failures}')
    save(R/'validation/source.json',{p.name:sha(p) for p in [ROOT/'run.sh',*sorted((ROOT/'_lib').glob('*.py'))]})
    pilot.status('complete',1,1,run_id=info['run_id'])
