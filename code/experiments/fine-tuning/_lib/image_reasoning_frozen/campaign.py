"""Detached supervisor: verify inputs, run the one-device campaign, then publish on CPU."""
import os,sys,subprocess,fcntl,traceback,time,argparse
from .core import (RUN,OUT,META,VALID,MANIFEST,BASE,ARMS,stage,read,save,sha,stamp,
                   signature,digest,initialize)

def verified():
    p=VALID/'smoke.json'
    if not p.exists():return False
    x=read(p)
    return bool(x.get('passed') and x['code']==signature() and x['split_sha256']==sha(MANIFEST)
                and x['initial_sha256']==sha(BASE) and len(x['checks'])==4 and x['rollouts']==16 and len(x['greedy_checks'])==4)

def compute(smoke_only):
    from .engine import Model
    from . import smoke,train
    split,cfg=initialize()
    model=Model()
    if not verified():
        assert not any((RUN/'training').glob('*/resume.pt')),'Unverified implementation change'
        smoke.run(model,split)
    assert verified()
    if not smoke_only:train.main(model,split,cfg)

def publish():
    cfg=read(META/'run.json')
    sealed=read(META/'scored.json')
    assert sealed['complete'] and sealed['config_sha256']==digest(cfg)
    assert sha(META/'selection.json')==sealed['selection_sha256']
    assert all(sha(RUN/'training'/a/'complete.json')==sealed['train'][a] for a in ARMS)
    from . import report,view,audit
    stage('checking on-policy records and all frozen reader inputs')
    audit.verify_all()
    stage('analyzing complete paired data')
    report.main()
    stage('publishing trajectories and comparisons')
    result=view.publish()
    assert (OUT/'REPORT.md').is_file() and (OUT/'detail.html').is_file()
    save(VALID/'complete.json',dict(complete=True,at=stamp(),run_id=cfg['run_id'],
         scored_sha256=sha(META/'scored.json'),report_sha256=sha(OUT/'REPORT.md'),validation=result))
    stage('complete',report=str(OUT/'REPORT.md'))

def supervise(mode):
    if mode!='report' and (mode=='smoke' or not (META/'scored.json').exists()):
        if not (mode=='smoke' and verified()):
            execute('compute_smoke' if mode=='smoke' else 'compute',True)
        if mode=='smoke':
            assert verified()
            stage('smoke checks complete')
            return
    assert read(META/'scored.json')['complete']
    execute('publish',False)

def execute(task,gpu):
    cmd=[sys.executable,'-B','-m','image_reasoning_frozen.campaign','--worker',task]
    for i in range(3):
        stage('worker start',task=task,attempt=i+1)
        proc=subprocess.run(cmd,env=dict(os.environ,CUDA_VISIBLE_DEVICES='0' if gpu else ''))
        if proc.returncode==0:return
        stage('worker error',task=task,attempt=i+1,returncode=proc.returncode)
        if i<2:time.sleep(10*(i+1))
    raise RuntimeError('Repeated failure in '+task+'; inspect campaign.log and relaunch to resume.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    args=parser.add_mutually_exclusive_group()
    args.add_argument('--report-only',action='store_true')
    args.add_argument('--smoke-only',action='store_true')
    args.add_argument('--worker',choices=['compute','compute_smoke','publish'])
    opts=parser.parse_args()
    if opts.worker:
        with (RUN/'logs/worker.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            if opts.worker=='publish':publish()
            else:compute(opts.worker=='compute_smoke')
    else:
        try:
            supervise('report' if opts.report_only else 'smoke' if opts.smoke_only else 'full')
        except BaseException as e:
            stage('failed',error=repr(e),trace=traceback.format_exc())
            raise

