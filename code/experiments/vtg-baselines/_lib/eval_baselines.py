"""Matched greedy evaluation. The Dev trajectory has no role in checkpoint selection."""
import gc, os, time
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from baseline_core import *
from train_gt import META, LOG, COMMON, FINAL, fixed, status, signature, restore
from safetensors.torch import load_file
from transformers import AutoProcessor
import baseline_data as data
import baseline_dev as dev

def epoch_folder(epoch):
    return FINAL.parent if epoch==5 else R/'adapters'/f'epoch_{epoch}'

def verify_training(cfg,split):
    manifest=read(META/'order.json')
    protocol=read(COMMON/'protocol.json')
    init=protocol['initial_weights_sha256']
    assert signature(load_file(str(COMMON/'initial_lora.safetensors')))==init
    ids={s['sample_key'] for s in split['train']}
    assert len(ids)==256
    history=lines(LOG)
    assert len(history)==320 and len(manifest['epochs'])==5
    assert Counter(k for row in history for k in row['keys'])==Counter({key:5 for key in ids})
    assert all(row['lr']==2e-5 and row['n']==4 and row['step']==i for i,row in enumerate(history,1))
    assert read(R/'validation/exposures.json')['total']==1280
    records=[]
    for ep,order in enumerate(manifest['epochs'],1):
        folder=epoch_folder(ep)
        rows=history[64*(ep-1):64*ep]
        assert len(order)==len(ids) and set(order)==ids and order==[k for row in rows for k in row['keys']]
        adapter=folder/'adapter_model.safetensors'
        config=read(folder/'adapter_config.json')
        state=torch.load(folder/'resume.pt',map_location='cpu',weights_only=True)
        assert state['run_id']==cfg['run_id'] and state['epoch']==ep and state['step']==config['steps']==ep*64
        assert state['row']==rows[-1] and config['init_sha256']==init
        assert state['protocol']==config['protocol_sha256']==sha(COMMON/'protocol.json')
        assert signature(state['params'])==signature(load_file(str(adapter)))==config['final_sha256']!=init
        opt=state['optimizer']
        assert len(opt['state'])==144 and opt['param_groups'][0]['lr']==2e-5
        assert all(x['step'].item()==ep*64 and x['exp_avg'].dtype==torch.float32 for x in opt['state'].values())
        assert all(k in state for k in ('rng','cuda_rng','python_rng'))
        records.append(dict(epoch=ep,steps=ep*64,adapter=str(adapter.relative_to(ROOT)),adapter_sha256=sha(adapter),
                            resume=str((folder/'resume.pt').relative_to(ROOT)),resume_sha256=sha(folder/'resume.pt')))
        del state,opt
    fixed(R/'validation/checkpoints.json',dict(run_id=cfg['run_id'],passed=True,checkpoints=records))
    return records

def input_stream(samples,is_dev,proc):
    prepare=dev.prepare if is_dev else data.prepare
    with ThreadPoolExecutor(1) as executor:
        it=iter(samples)
        def advance():
            s=next(it,None)
            return (s,executor.submit(prepare,s,proc)) if s is not None else None
        task=advance()
        while task:
            sample,job=task
            x,d=job.result()
            task=advance()
            assert not d.get('uses_gt',False)
            key=sample['sample_key']
            info=dict(sample_key=key,video_id=sample['video_id'],hashes=d['hashes'],input_tokens=d['input_tokens'],
                      visual_tokens=d['visual_tokens'],hw=d['hw'],frame_ids=d['plan']['frame_ids'],pts=d['plan']['source_pts'])
            fixed(COMMON/'inputs'/(key+'.json'),info)
            yield sample,x,d
            del x

def evaluate(engine,proc,samples,scope,name):
    stage=scope+' '+name
    folder=R/'evaluation'
    if scope=='Dev':folder=folder/'dev'
    out=folder/(name+'.jsonl')
    if out.exists():
        raw=out.read_bytes()
        if raw and not raw.endswith(b'\n'):
            with out.open('r+b') as f:f.truncate(raw.rfind(b'\n')+1)
    done=lines(out)
    assert [r['sample_key'] for r in done]==[s['sample_key'] for s in samples[:len(done)]]
    assert all(r['condition']==name and r['scope']==scope for r in done)
    offset=len(done)
    if offset==len(samples):return done
    torch.cuda.reset_peak_memory_stats()
    t0=time.monotonic()
    status(stage,offset,len(samples),t0,offset)
    t=time.monotonic()
    for i,(s,x,d) in enumerate(input_stream(samples[offset:],scope=='Dev',proc),offset+1):
        with torch.inference_mode():
            decoder=Evaluator(engine.model,x.to('cuda'),torch)
            candidate=parse_candidate(det.complete(decoder,engine.tok,engine.eos,(),0.))
            free=score(candidate,s['span'][0],s['duration'])
            assert len(free['ids'])<=64
            row={k:s[k] for k in ('sample_key','video_id','query','duration')}
            row.update(gt=s['span'][0],free=free,input_hashes=d['hashes'],input_tokens=d['input_tokens'],
                       visual_tokens=d['visual_tokens'],seconds=time.monotonic()-t,peak_gib=peak(),condition=name,scope=scope)
            append(out,row)
            del decoder,x
        if i==offset+1 or i%10==0 or i==len(samples):
            status(stage,i,len(samples),t0,offset,peak_gib=peak())
        t=time.monotonic()
    return lines(out)

def evaluate_all(engine,split,cfg):
    records=verify_training(cfg,split)
    development=dev.get_dev()
    assert dev.DEV_CHECK.exists() and len(development)==96
    assert not {s['video_id'] for s in development}&{s['video_id'] for s in split['train']+split['eval']}
    assert len({s['sample_key'] for s in development+split['train']+split['eval']})==448
    fixed(META/'evaluation_plan.json',dict(run_id=cfg['run_id'],dev_manifest_sha256=sha(dev.DEV_MANIFEST),
        Dev=['Base']+[f'epoch_{k}' for k in range(1,6)],Pilot=['Base','GT-SFT'],primary_epoch=5,
        dev_queries=96,pilot_queries=96,greedy=True,cap=64,base_checkpoint=str(MODEL)))
    det.CONFIG={**det.CONFIG,'max_new_tokens':64}
    proc=AutoProcessor.from_pretrained(MODEL,local_files_only=True,do_resize=False)
    reference={}
    for epoch in range(6):
        assert not any(isinstance(m,Adapter) for m in engine.model.modules())
        if epoch:
            params=install(engine.model)
            weights=load_file(str(epoch_folder(epoch)/'adapter_model.safetensors'))
            restore(params,weights)
            assert signature(params)==signature(weights)
            del params,weights
        engine.model.eval()
        try:
            for scope,samples in [('Dev',development),('Pilot',split['eval'])]:
                if scope=='Pilot' and epoch not in (0,5):continue
                name='Base' if not epoch else ('GT-SFT' if scope=='Pilot' else f'epoch_{epoch}')
                obs=evaluate(engine,proc,samples,scope,name)
                assert len(obs)==96
                if not epoch:reference[scope]=obs
                for a,b,s in zip(reference[scope],obs,samples):
                    assert a['sample_key']==s['sample_key'] and a['gt']==s['span'][0]
                    for field in ('input_hashes','query','video_id','sample_key','gt','duration'):
                        assert a[field]==b[field]
        finally:
            uninstall(engine.model)
            gc.collect()
            torch.cuda.empty_cache()
    files=sorted((COMMON/'inputs').glob('*.json'))
    assert len(files)==448
    fixed(COMMON/'input_hashes.json',{p.stem:sha(p) for p in files})
    fixed(COMMON/'evaluation.json',dict(dev_manifest=str(dev.DEV_MANIFEST.relative_to(ROOT)),
        dev_sha256=sha(dev.DEV_MANIFEST),input_hashes_sha256=sha(COMMON/'input_hashes.json'),
        evaluation_plan=str((META/'evaluation_plan.json').relative_to(ROOT)),primary_epoch=5))
    save(R/'validation/comparison.json',dict(run_id=cfg['run_id'],passed=True,identical_eval_inputs=96,
        identical_dev_inputs=96,dev_responses=576,pilot_responses=192,epochs=5,queries_per_epoch=256,
        steps=320,training_exposures=1280,adapter_sha256=sha(FINAL),order_sha256=sha(META/'order.json'),
        inputs_sha256=sha(COMMON/'input_hashes.json'),protocol_sha256=sha(COMMON/'protocol.json')))
