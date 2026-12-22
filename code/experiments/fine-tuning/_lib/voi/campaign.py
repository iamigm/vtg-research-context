"""Single-device sequencer. No training or scoring subprocess shares model or labels."""
from .core import *
import argparse,subprocess,traceback,fcntl

def execute(module,*args,device=False):
    cmd=[sys.executable,'-B','-m','voi.'+module,*args]
    for attempt in range(1,4):
        stage('stage launch',command=cmd,attempt=attempt)
        result=subprocess.run(cmd,env=dict(os.environ,CUDA_VISIBLE_DEVICES='0' if device else ''))
        if not result.returncode:return
        stage('stage error',command=cmd,exit_code=result.returncode,attempt=attempt)
        if attempt<3:time.sleep(8*attempt)
    raise RuntimeError('Failed repeated stage: '+str(cmd))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--report-only',action='store_true')
    p.add_argument('--smoke-only',action='store_true')
    args=p.parse_args()
    initialize()
    if not (META/'started.json').exists():
        fixed(META/'started.json',dict(at=stamp(),timestamp=time.time(),device=subprocess.check_output(['nvidia-smi'],text=True)))
    if not args.report_only:
        if not (VALID/'smoke.json').exists() or read(VALID/'smoke.json')['code']!=signature():
            assert not any((RUN/'training').glob('*/resume.pt')),'Training code differs from the verified run'
            for arm in ('A','B'):execute('train','smoke',arm,device=True)
            execute('train','verify')
        assert read(VALID/'smoke.json')['passed'] and read(VALID/'smoke.json')['code']==signature()
        if args.smoke_only:return
        for arm in ('A','B'):
            done=RUN/'training'/arm/'complete.json'
            if not done.exists():execute('train','train',arm,device=True)
            assert read(done)['steps']==STEPS and read(done)['code']==signature()
        if not (META/'predictions_frozen.json').exists():execute('evaluate','generate',device=True)
        if not (META/'scored.json').exists():execute('evaluate','score')
    assert read(META/'scored.json')['complete']
    execute('report','--run',str(RUN))
    assert read(VALID/'complete.json')['complete']
    stage('complete',run_id=read(META/'run.json')['run_id'])

if __name__=='__main__':
    with (RUN/'logs/gpu.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:main()
        except BaseException as e:
            stage('failed',error=repr(e),trace=traceback.format_exc())
            raise
