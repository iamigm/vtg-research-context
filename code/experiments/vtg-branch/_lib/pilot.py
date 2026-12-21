"""Entry point. Run from the project with bash run.sh."""
from core import *
import data, mechanism
from transformers import AutoProcessor, AutoModelForImageTextToText, BatchFeature
import sys, traceback, subprocess, datetime, fcntl, uuid, gc, platform
import transformers, importlib.util
from evaluation.utils import GROUNDER_PROMPT
from safetensors.torch import save_file, load_file

def stamp():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
def status(stage,done=0,total=1,started=None,**more):
    elapsed=time.monotonic()-started if started else 0
    info=dict(timestamp=stamp(),stage=stage,completed=done,total=total,elapsed=elapsed,
              progress=round(100*done/total,2) if total else 100,
              eta_seconds=round(elapsed*(total-done)/done,1) if elapsed and done else None,eta_scope=stage,**more)
    save(R/'metadata/status.json',info)
    print(json.dumps(info,ensure_ascii=False),flush=True)
def get_data(s,engine):
    cpu,d=data.prepare(s,engine.proc)
    return cpu.to('cuda'),d
def init():
    import flash_attn
    seed()
    torch.set_num_threads(2)
    assert torch.cuda.device_count()==1 and 'H200' in torch.cuda.get_device_name()
    conf=R/'metadata/config.json'
    if not conf.exists():
        cfg=dict(run_id='charades-start-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8],
                 created=stamp(),model=str(MODEL),revision=(MODEL/'.cache/huggingface/download/config.json.metadata').read_text().splitlines()[0],
                 seed=42,train=256,eval=96,fps=2,area=100352,input_order='video_query',prompt=GROUNDER_PROMPT,
                 gt_format=serialize([1.2,3.4]),max_tokens=CAP,min_probability=1e-4,alternatives=3,
                 dtype='bfloat16',attention='flash_attention_2',lora=dict(rank=8,alpha=16,dropout=0,targets=['q_proj','v_proj']),
                 optimizer=dict(name='AdamW',lr=2e-5,weight_decay=0,clip=1,accumulation=4,microbatch=1,epochs=2,max_steps=32),
                 eligibility=1e-6,tie=TIE,conditions=CONDS)
        save(conf,cfg)
    env=dict(python=sys.version,executable=sys.executable,torch=torch.__version__,flash_attn=flash_attn.__version__,
             transformers=transformers.__version__,peft=None if importlib.util.find_spec('peft') is None else 'present',
             gpu=torch.cuda.get_device_name(),gpu_stats=subprocess.check_output(['nvidia-smi'],text=True),
             quota={k:(Path('/sys/fs/cgroup')/k).read_text().strip() for k in ['cpu.max','memory.max','cpuset.cpus.effective']},
             model_config_sha256=sha(MODEL/'config.json'),working_directory=str(ROOT),
             registry_sha256=sha(ROOT.parents[1]/'backbones/manifests/registry.json'),
             repo='workspace contains no .git',timelens_commit=subprocess.check_output(['git','-C',str(ROOT.parent/'_shared/timelens/vendor/TimeLens'),'rev-parse','HEAD'],text=True).strip(),
             base_code={k:sha(ROOT.parent/'zero-shot/_lib'/k) for k in ['fps_spatial_control.py','rollout_cache.py','deterministic_rollout300.py','deterministic_rollout300_report.py']})
    if not (R/'metadata/environment.json').exists():save(R/'metadata/environment.json',env)
    status('loading')
    proc=AutoProcessor.from_pretrained(MODEL,local_files_only=True,do_resize=False)
    m=AutoModelForImageTextToText.from_pretrained(MODEL,local_files_only=True,dtype=torch.bfloat16,
                        attn_implementation='flash_attention_2',device_map={'':'cuda:0'}).eval()
    m.requires_grad_(False)
    return Engine(m,proc)
def collect_one(engine,s,check=False):
    t=time.monotonic()
    torch.cuda.reset_peak_memory_stats()
    inputs,detail=get_data(s,engine)
    collected=engine.collect(inputs,check)
    gt=s['span'][0]
    row={**{k:s[k] for k in ('sample_key','video_id','duration','query','dataset')},
         **collected,'input_hashes':detail['hashes'],'input_tokens':detail['input_tokens'],'visual_tokens':detail['visual_tokens'],'gt':gt}
    row['candidates']=[score(c,gt,s['duration']) for c in collected['candidates']]
    row.update(seconds=time.monotonic()-t,peak_gib=peak())
    row['pair']=engine.forced_pair(row) if s['dataset']=='charades-timelens' else None
    return row
def tests():
    checks=mechanism.synthetic_tests()
    stub=[dict(video_id=x) for x in ['a','b','c']]
    split=data.select_split(stub,stub[-1:],['a'],1,1)
    assert split['train'][0]['video_id']=='b'
    assert abs(overlap([1,3],[2,4])-1/3)<1e-9 and overlap([2,3],[3,4])==0
    assert not det.parse('2 - 1')['positive'] and det.parse('0:03 - 00:05')['end']==5
    assert usable(dict(candidates=[{}]))=='no_alternative'
    assert usable(dict(candidates=[dict(iou=0),dict(iou=1e-7)]))=='flat_reward'
    z=torch.tensor([-.25,.6],requires_grad=True)
    rewards=torch.tensor([.2,.9])
    a,b=[torch.autograd.grad(branch_loss(z,rewards,cond),z)[0] for cond in CONDS[2:]]
    assert torch.allclose(b,.7*z.softmax(0)[1]*a,atol=1e-7)
    assert torch.allclose(branch_loss(z,torch.ones(2),CONDS[2]),-z.log_softmax(0).mean())
    assert torch.allclose(torch.autograd.grad(branch_loss(z,torch.ones(2),CONDS[3]),z)[0],torch.zeros(2),atol=1e-7)
    assert score(dict(interval=[0,4],failure='truncated'),[0,4],3)['iou']==0.
    checks.update(split=True,gradient=True,tiou=True,empty_tied=True)
    print('unit checks',checks)
    return checks
def signature(params):
    h=hashlib.sha256()
    for k,v in params.items():h.update(v.detach().cpu().numpy().tobytes())
    return h.hexdigest()
def optimizer(params):
    return torch.optim.AdamW(params.values(),lr=2e-5,weight_decay=0,foreach=True)
def distance(params,before):
    return torch.stack([(p.detach()-u).square().sum() for p,u in zip(params.values(),before)]).sum().sqrt().item()
def clone(params):
    return [v.detach().clone() for v in params.values()]
def step(engine,batch,samples,cond,params,opt):
    t=time.monotonic()
    losses=[]
    before=clone(params)
    opt.zero_grad(set_to_none=True)
    engine.model.train()
    for row in batch:
        inputs,detail=get_data(samples[row['sample_key']],engine)
        assert detail['hashes']==row['input_hashes']
        loss=train_loss(engine,inputs,row,cond)
        losses.append(float(loss.detach()))
        (loss/len(batch)).backward()
        del inputs,loss
    grad=torch.nn.utils.clip_grad_norm_(params.values(),1.,error_if_nonfinite=True).item()
    opt.step()
    update=distance(params,before)
    return dict(n=len(batch),keys=[r['sample_key'] for r in batch],grad_norm=grad,update_norm=update,
                loss=sum(losses)/len(losses),peak_gib=peak(),seconds=time.monotonic()-t)
def diagnostic(engine,sample,case,smoke=False):
    x,_=get_data(sample,engine)
    return mechanism.run_case(engine.model,engine.tok,x,case,lambda v:engine.greedy(BatchFeature(data=v)),smoke)
def smoke(engine,split,unit):
    t=time.monotonic()
    tr,ev=split['train'][:8],split['eval'][:4]
    rows=[]
    for i,s in enumerate(tr+ev):
        row=collect_one(engine,s,not any(x.get('cache_audit') for x in rows))
        rows.append(row)
        status('smoke collection',i+1,12,t,key=s['sample_key'],k=len(row['candidates']))
    assert any(x.get('cache_audit') for x in rows)
    batch=[r for r in rows[:8] if not usable(r)][:4]
    assert batch,'No train signal in smoke cohort'
    samples={s['sample_key']:s for s in tr+ev}
    audit=dict(unit=unit,train=8,eval=4,train_ids=[s['sample_key'] for s in tr],eval_ids=[s['sample_key'] for s in ev],
               cache=[r['cache_audit'] for r in rows if 'cache_audit' in r],
               branch=[r['branch_audit'] for r in rows if 'branch_audit' in r],adapters={})
    inputs,_=get_data(tr[0],engine)
    with torch.no_grad():
        z0=engine.model(**inputs,use_cache=False,logits_to_keep=1).logits[0,-1].clone()
    for cond in CONDS[1:]:
        params=install(engine.model)
        try:
            with torch.no_grad():
                assert torch.equal(z0,engine.model(**inputs,use_cache=False,logits_to_keep=1).logits[0,-1])
            sig=signature(params)
            opt=optimizer(params)
            info=step(engine,batch,samples,cond,params,opt)
            assert info['grad_norm']>0 and info['update_norm']>0, info
            info['init_sha256']=sig
            engine.model.eval()
            test_input,_=get_data(ev[0],engine)
            info['check']=engine.evaluate(test_input,rows[8],cond)
            audit['adapters'][cond]=info
            status('smoke '+cond,1,1,grad=info['grad_norm'],update=info['update_norm'])
            del opt,test_input
        finally:uninstall(engine.model)
        del params
    assert len({i['init_sha256'] for i in audit['adapters'].values()})==1
    with torch.no_grad():
        assert torch.equal(z0,engine.model(**inputs,use_cache=False,logits_to_keep=1).logits[0,-1])
    # Smoke uses an aligned case independently of model output.
    plan=mechanism.make_plan(ev,engine.tok,lambda s:data.prepare(s,engine.proc)[1],1)
    if not plan['cases']:
        plan=mechanism.make_plan(split['eval'],engine.tok,lambda s:data.prepare(s,engine.proc)[1],1)
    if plan['cases']:
        case=plan['cases'][0]
        sample=next(s for s in split['eval'] if s['sample_key']==case['sample_key'])
        audit['mechanism']=diagnostic(engine,sample,case,True)
    else:audit['no_case']=plan
    audit.update(passed=True,seconds=time.monotonic()-t,base_restored=True)
    save(R/'validation/smoke.json',audit)
    status('smoke passed',1,1,t)
    seed()
def main():
    lock=R/'metadata/experiment.lock'
    lock.parent.mkdir(parents=True,exist_ok=True)
    with lock.open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        action=sys.argv[1] if len(sys.argv)>1 else 'run'
        if action=='report':
            import report
            report.generate()
            return
        unit=tests()
        if action=='test':return
        split=data.ensure_split()
        engine=init()
        check=R/'validation/smoke.json'
        if not check.exists() or not read(check)['passed'] or action=='smoke':smoke(engine,split,unit)
        if action=='smoke':return
        from experiment import run
        run(engine,split)
if __name__=='__main__':
    try:main()
    except Exception as e:
        traceback.print_exc()
        if not isinstance(e,BlockingIOError):status('failed',error=repr(e))
        raise
