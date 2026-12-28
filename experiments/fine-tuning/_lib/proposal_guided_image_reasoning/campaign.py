"""Detached single-device worker with a separate restartable CPU publisher."""
import argparse,os,sys,subprocess,fcntl,time,traceback
from .core import *
from .pipeline import phase1,announce

def worker(task):
    import torch
    from .engine import Model
    if task in ('branch','branch-smoke'):
        d=public_split()
        model=Model()
        phase1(model,d,only=task.endswith('smoke'))
    else:
        from . import train,smoke
        from .pipeline import verify_identity
        from .benchmark import benchmark
        d,cfg=initialize()
        identity=verify_identity(d)
        assert read(META/'profile.json')['identity']==identity
        for scope in ('train','val'):
            seal=read(META/f'proposals_{scope}.json')
            assert seal['identity']==identity and seal['hashes']=={k:sha(branch_path(scope,k)) for k in keys(scope)}
        model=Model()
        benchmark(model,d,cfg)
        if task=='train':train.main(model,d,cfg)

def cmd(*args):
    return [sys.executable,'-B','-m','proposal_guided_image_reasoning.campaign',*args]

def execute(task):
    for i in range(3):
        stage('GPU worker start',task=task,attempt=i+1)
        rc=subprocess.call(cmd('--worker',task))
        if rc==0:return
        stage('worker failed',task=task,attempt=i+1,returncode=rc)
        if i<2:time.sleep(10*(i+1))
    raise RuntimeError('failed '+task)

def supervise(opts):
    log=RUN/'logs'
    gpu=None
    if not opts.report_only:
        with (log/'gpu.csv').open('a') as f:
            gpu=subprocess.Popen(['nvidia-smi','-i','0','--query-gpu=timestamp,utilization.gpu,utilization.memory,memory.used,memory.total,power.draw','--format=csv,noheader,nounits','-l','1'],stdout=f)
    cpu=None
    if not opts.branch_smoke:
        with (log/'publication.log').open('a') as f:
            cpu=subprocess.Popen(cmd('--worker','publisher','--parent',str(os.getpid())),
                env=dict(os.environ,CUDA_VISIBLE_DEVICES=''),stdout=f,stderr=subprocess.STDOUT)
    try:
        if opts.report_only:announce('manual')
        elif opts.branch_smoke:execute('branch-smoke')
        else:
            if not (META/'proposals_val.json').exists():execute('branch')
            if not opts.phase1_only and not (META/'scored.json').exists():
                execute('train-smoke' if opts.smoke_only else 'train')
            if (META/'scored.json').exists():announce('final')
    finally:
        if gpu:
            gpu.terminate()
            gpu.wait()
        if cpu:
            announce('drain',parent=os.getpid())
            rc=cpu.wait()
            if rc!=0:
                stage('retrying publication on CPU',exitcode=rc)
                subprocess.run(cmd('--worker','publish-once'),env=dict(os.environ,CUDA_VISIBLE_DEVICES=''),check=True)
    stage('requested stages complete',scored=(META/'scored.json').exists())

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    modes=parser.add_mutually_exclusive_group()
    for name in ['branch-smoke','phase1-only','smoke-only','report-only']:
        modes.add_argument('--'+name,action='store_true')
    parser.add_argument('--worker',choices=['branch','branch-smoke','train','train-smoke','publisher','publish-once'])
    parser.add_argument('--parent',type=int)
    opts=parser.parse_args()
    if opts.worker in ('publisher','publish-once'):
        from .publisher import serve
        serve(opts.parent)
    elif opts.worker:
        with (RUN/'logs/worker.lock').open('a') as lk:
            fcntl.flock(lk,fcntl.LOCK_EX|fcntl.LOCK_NB)
            worker(opts.worker)
    else:
        try:supervise(opts)
        except BaseException as e:
            stage('failed',error=repr(e),trace=traceback.format_exc())
            raise
