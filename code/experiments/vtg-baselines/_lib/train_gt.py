"""Pilot GT-SFT. Exactly one pass through each fixed epoch, with response-only CE."""
import datetime, sys, time, subprocess, uuid, traceback, fcntl, gc
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
import flash_attn, transformers
from transformers import AutoProcessor, AutoModelForImageTextToText
from safetensors.torch import save_file, load_file
from evaluation.utils import GROUNDER_PROMPT
import baseline_data as data
from baseline_core import *

META=R/'metadata'
LOG=R/'training/GT-SFT.jsonl'
STATE=R/'training/resume.pt'
FINAL=R/'adapters/GT-SFT/adapter_model.safetensors'
EPOCHS=5
ACC=4
LR=2e-5
WARMUP=0
STEPS=EPOCHS*(256//ACC)
TOTAL=256*EPOCHS+2*96
COMMON=ROOT/'artifacts/common/charades_pilot'
def now():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()

def status(stage,done=0,total=1,start=None,offset=0,**extra):
    spent=time.monotonic()-start if start else 0
    eta=(total-done)*spent/(done-offset) if done>offset and start else None
    state=dict(timestamp=now(),stage=stage,completed=done,total=total,progress=round(100*done/total,2),
               elapsed=round(spent,2),eta_seconds=round(eta,1) if eta is not None else None,
               eta_scope=stage,**extra)
    save(META/'status.json',state)
    print(json.dumps(state,ensure_ascii=False),flush=True)

def fixed(path, obj):
    if path.exists():
        if read(path)!=obj:raise RuntimeError(f'Inconsistent frozen record: {path}')
    else:save(path,obj)

def plan(split):
    train=split['train']
    ev=split['eval']
    assert len(train)==256==len({s['video_id'] for s in train})
    assert len(ev)==96==len({s['video_id'] for s in ev})
    assert not ({s['video_id'] for s in train}&{s['video_id'] for s in ev})
    assert all(len(s['span'])==1 and all(round(t,1)==t for t in s['span'][0]) for s in train)
    keys=[s['sample_key'] for s in train]
    assert len(set(keys))==256
    epochs=[]
    for i in range(EPOCHS):
        order=list(keys)
        random.Random(42+i).shuffle(order)
        assert sorted(order)==sorted(keys)
        epochs.append(order)
    fixed(META/'order.json',dict(seed=42,epoch_seeds=[42+i for i in range(EPOCHS)],epochs=epochs,batch_size=ACC,eval=[s['sample_key'] for s in ev]))
    cfg_path=META/'config.json'
    uid=read(cfg_path)['run_id'] if cfg_path.exists() else 'charades-gt-sft-'+uuid.uuid4().hex[:12]
    cfg=dict(run_id=uid,model=str(MODEL),revision=(MODEL/'.cache/huggingface/download/config.json.metadata').read_text().splitlines()[0],
        seed=42,conditions=CONDS,train=len(train),eval=len(ev),fps=2,area=100352,input_order='video_query',
        prompt=GROUNDER_PROMPT,gt_format=serialize([1.2,3.4]),max_tokens=CAP,dtype='bfloat16',attention='flash_attention_2',
        lora=dict(rank=8,alpha=16,dropout=0,targets=['q_proj','v_proj']),trainable=3833856,
        optimizer=dict(name='AdamW',lr=LR,betas=[0.9,0.999],eps=1e-8,weight_decay=0,clip=1,accumulation=ACC,
                       microbatch=1,epochs=EPOCHS,schedule='constant',warmup_steps=WARMUP),
        steps_per_epoch=64,total_steps=STEPS,split_sha256=sha(data.SPLIT),order_sha256=sha(META/'order.json'),
        loss='Ground-truth interval and EOS only, full vocabulary cross entropy',
        checkpoint_selection='last epoch',train_filter=None,eval_batch_size=1)
    fixed(cfg_path,cfg)
    if not (META/'environment.json').exists():
        save(META/'environment.json',dict(python=sys.version,executable=sys.executable,torch=torch.__version__,
            transformers=transformers.__version__,flash_attn=flash_attn.__version__,gpu=torch.cuda.get_device_name(0),
            gpu_stats=subprocess.check_output(['nvidia-smi'],text=True),working_directory=str(ROOT),created=now(),
            dependencies={p.name:sha(p) for p in [ROOT.parent/'zero-shot/_lib'/f for f in
                       ('fps_spatial_control.py','rollout_cache.py','deterministic_rollout300.py','deterministic_rollout300_report.py')]}))
    return cfg,epochs

def signature(params):
    h=hashlib.sha256()
    for k in sorted(params):
        h.update(k.encode())
        h.update(params[k].detach().float().cpu().numpy().tobytes())
    return h.hexdigest()

def protocol(cfg, init_hash):
    paths={'split_manifest':data.SPLIT,'order':META/'order.json','initial_weights':COMMON/'initial_lora.safetensors'}
    fixed(COMMON/'protocol.json',dict(
        shared={k:v for k,v in cfg.items() if k not in ('loss','conditions','run_id')},
        files={k:{'path':str(p.relative_to(ROOT)),'sha256':sha(p)} for k,p in paths.items()},
        initial_weights_sha256=init_hash,lr_by_optimizer_step=[lr_at(i) for i in range(1,STEPS+1)],
        ordered_input_metadata=str((COMMON/'inputs').relative_to(ROOT)),batch_boundaries='consecutive groups of four within each epoch'))
    return sha(COMMON/'protocol.json')

def lr_at(step):
    return LR

def store_weights(path,params):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.partial')
    save_file({k:v.detach().cpu().contiguous() for k,v in params.items()},str(tmp))
    assert signature(load_file(str(tmp)))==signature(params)
    os.replace(tmp,path)

def restore(params,weights):
    assert params.keys()==weights.keys()
    with torch.no_grad():
        for k,p in params.items():p.copy_(weights[k])

def cpu_input(s,proc):
    x,d=data.prepare(s,proc)
    key=s['sample_key']
    assert not d.get('uses_gt',False)
    info=dict(sample_key=key,video_id=s['video_id'],hashes=d['hashes'],input_tokens=d['input_tokens'],
              visual_tokens=d['visual_tokens'],hw=d['hw'],frame_ids=d['plan']['frame_ids'],pts=d['plan']['source_pts'])
    fixed(COMMON/'inputs'/(key+'.json'),info)
    return x,d

def stream(items,proc):
    it=iter(items)
    with ThreadPoolExecutor(max_workers=1) as ex:
        def next_item():
            s=next(it,None)
            if s is not None:return s,ex.submit(cpu_input,s,proc)
        item=next_item()
        while item is not None:
            s,ticket=item
            x,info=ticket.result()
            item=next_item()
            yield s,x,info
            del x

def forward(engine,x,s,ckpt):
    lm=engine.model.model.language_model
    if ckpt:lm.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False})
    else:lm.gradient_checkpointing_disable()
    return response_loss(engine,x,dict(gt=s['span'][0]))

def train(engine,split,order,cfg):
    params=install(engine.model)
    init=signature(params)
    initial=COMMON/'initial_lora.safetensors'
    if not initial.exists():store_weights(initial,params)
    assert signature(load_file(str(initial)))==init
    protocol_sha=protocol(cfg,init)
    adapter_cfg=dict(model=str(MODEL),revision=cfg['revision'],**cfg['lora'],trainable=sum(p.numel() for p in params.values()),
                     modules={k:list(p.shape) for k,p in params.items()},init_sha256=init,protocol_sha256=protocol_sha)
    train_by_key={s['sample_key']:s for s in split['train']}
    assert {k for k,p in engine.model.named_parameters() if p.requires_grad}==set(params)
    assert len(params)==144 and sum(p.numel() for p in params.values())==3833856
    assert all(p.dtype==torch.float32 for p in params.values())
    batches=[ep[i:i+ACC] for ep in order for i in range(0,len(ep),ACC)]
    assert len(batches)==STEPS
    opt=torch.optim.AdamW(params.values(),lr=LR,weight_decay=0,foreach=True)
    done=0
    if STATE.exists():
        saved=torch.load(STATE,map_location='cpu',weights_only=True)
        assert saved['protocol']==protocol_sha and saved['run_id']==cfg['run_id']
        random.setstate(saved['python_rng'])
        torch.set_rng_state(saved['rng'])
        torch.cuda.set_rng_state(saved['cuda_rng'])
        restore(params,saved['params'])
        opt.load_state_dict(saved['optimizer'])
        done=saved['step']
        # A crash between the atomic state commit and the JSONL append is recoverable.
        raw=LOG.read_bytes().splitlines(keepends=True) if LOG.exists() else []
        assert done-1<=len(raw)<=done
        if len(raw)==done and not raw[-1].endswith(b'\n'):
            with LOG.open('r+b') as w:w.truncate(sum(map(len,raw[:-1])))
        if len(lines(LOG))==done-1:append(LOG,saved['row'])
        assert lines(LOG)[-1]==saved['row']
        del saved
    elif FINAL.exists():
        assert len(lines(LOG))==STEPS
        assert signature(load_file(str(FINAL)))==read(FINAL.parent/'adapter_config.json')['final_sha256']
        uninstall(engine.model)
        return
    else:assert not lines(LOG)
    assert [r['keys'] for r in lines(LOG)]==batches[:done]
    engine.model.train()
    samples=(train_by_key[k] for batch in batches[done:] for k in batch)
    feed=stream(samples,engine.proc)
    tick=time.monotonic()
    status('train GT-SFT',done,STEPS,tick,done,queries=done*ACC,total_queries=1280)
    for j,keys in enumerate(batches[done:],done+1):
        t=time.monotonic()
        torch.cuda.reset_peak_memory_stats()
        opt.zero_grad(set_to_none=True)
        losses=[]
        first=[]
        lr=lr_at(j)
        for g in opt.param_groups:g['lr']=lr
        batch=[next(feed) for _ in keys]
        checked=any(d['input_tokens']>6000 for _,_,d in batch)
        for k,(s,cpu,d) in zip(keys,batch):
            assert k==s['sample_key']
            x=cpu.to('cuda')
            loss=forward(engine,x,s,checked)
            if j==1:
                target=gt_ids(engine.tok,s['span'][0],engine.eos[0])
                assert engine.tok.decode(target[:-1])==serialize(s['span'][0]) and target[-1] in engine.eos
                first.append(dict(key=k,target_tokens=len(target),prompt_tokens=d['input_tokens'],eos=target[-1]))
            losses.append(loss.detach().item())
            (loss/len(keys)).backward()
            del loss,x,cpu
        del batch
        if j==1:
            assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in params.values())
            assert all(p.grad is None for p in engine.model.parameters() if not p.requires_grad)
        grad=torch.nn.utils.clip_grad_norm_(params.values(),1.,error_if_nonfinite=True).item()
        opt.step()
        if j==1:
            assert grad>0 and math.isfinite(sum(losses)) and signature(params)!=init
            assert all(opt.state[p]['exp_avg'].dtype==torch.float32 for p in params.values())
            save(R/'validation/smoke.json',dict(passed=True,first_batch=first,initial_sha256=init,causal_shift=True,
                masked_prompt=True,eos=True,full_vocabulary=True,modules=72,trainable=3833856,frozen_gradients=True,
                individual_loss=losses,loss=sum(losses)/len(keys),gradient_accumulation=len(keys),grad_norm=grad,
                optimizer_updates=1,lr=lr,checkpointing=checked))
        ep=(j-1)//64+1
        row=dict(step=j,epoch=ep,epoch_step=(j-1)%64+1,n=len(keys),keys=keys,loss=sum(losses)/len(keys),
                 grad_norm=grad,lr=lr,peak_gib=peak(),seconds=time.monotonic()-t,checkpointing=checked,timestamp=now())
        assert math.isfinite(row['loss'])
        tmp=STATE.with_suffix('.partial')
        torch.save(dict(params={k:p.detach() for k,p in params.items()},optimizer=opt.state_dict(),step=j,
                        rng=torch.get_rng_state(),cuda_rng=torch.cuda.get_rng_state(),python_rng=random.getstate(),
                        run_id=cfg['run_id'],epoch=ep,epoch_step=row['epoch_step'],
                        protocol=protocol_sha,row=row),tmp)
        os.replace(tmp,STATE)
        append(LOG,row)
        if j%64==0:
            dest=FINAL if ep==EPOCHS else R/'adapters'/f'epoch_{ep}'/'adapter_model.safetensors'
            store_weights(dest,params)
            # Atomic state files are replaced, never modified through these links.
            resume=dest.parent/'resume.pt'
            if not resume.exists():os.link(STATE,resume)
            save(dest.parent/'adapter_config.json',dict(**adapter_cfg,epoch=ep,steps=j,final_sha256=signature(params)))
        if j==done+1 or j%5==0 or j%64==0:
            status('train GT-SFT',j,STEPS,tick,done,epoch=ep,epoch_step=row['epoch_step'],queries=j*ACC,
                   total_queries=1280,loss=row['loss'],lr=lr,grad_norm=grad,peak_gib=peak())
    feed.close()
    if not FINAL.exists() or not (FINAL.parent/'adapter_config.json').exists():
        store_weights(FINAL,params)
        save(FINAL.parent/'adapter_config.json',dict(**adapter_cfg,epoch=EPOCHS,steps=STEPS,final_sha256=signature(params)))
    assert signature(params)==signature(load_file(str(FINAL)))!=init
    assert [r['keys'] for r in lines(LOG)]==batches
    from collections import Counter
    counts=Counter(k for row in lines(LOG) for k in row['keys'])
    assert counts==Counter({k:5 for k in train_by_key})
    save(R/'validation/exposures.json',dict(queries=len(counts),total=sum(counts.values()),counts=dict(counts)))
    engine.model.model.language_model.gradient_checkpointing_disable()
    uninstall(engine.model)
    STATE.unlink(missing_ok=True)


def main():
    assert data.RUN==R
    assert torch.cuda.device_count()==1 and 'H200' in torch.cuda.get_device_name(0)
    seed()
    torch.set_num_threads(2)
    split=data.get_split()
    cfg,order=plan(split)
    status('loading',run_id=cfg['run_id'])
    proc=AutoProcessor.from_pretrained(MODEL,local_files_only=True,do_resize=False)
    m=AutoModelForImageTextToText.from_pretrained(MODEL,local_files_only=True,dtype=torch.bfloat16,
        attn_implementation='flash_attention_2',device_map={'':'cuda:0'}).eval()
    m.requires_grad_(False)
    eos=m.generation_config.eos_token_id
    engine=SimpleNamespace(model=m,proc=proc,tok=proc.tokenizer,eos=eos if isinstance(eos,list) else [eos])
    train(engine,split,order,cfg)
    gc.collect()
    torch.cuda.empty_cache()
    from eval_baselines import evaluate_all
    evaluate_all(engine,split,cfg)
    status('GPU complete',1,1,run_id=cfg['run_id'])

if __name__=='__main__':
    try:main()
    except Exception as e:
        status('failed',error=repr(e))
        traceback.print_exc()
        sys.exit(1)
