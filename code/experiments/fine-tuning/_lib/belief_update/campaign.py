"""Detached, restartable one-device experiment and independent CPU publication."""
from .core import *
import os,sys,subprocess,time,traceback,random
def run():
    import numpy as np,torch
    from . import train,smoke
    from .engine import Model
    torch.manual_seed(42);np.random.seed(42);random.seed(42)
    from .test_rewards import test_rewards
    from .policy import center
    from .scoring import PROMPTS as probes
    import flash_attn,transformers
    tests=test_rewards()
    nodes=[dict(field=f,parent=p,reward=r,identity=str(i)) for f,p,vs in
        [('G','root',[1.,.2]),('a','G0',[.3,.3]),('a','G1',[None,0.])] for i,r in enumerate(vs)]
    assert [n['advantage'] for n in center(nodes)]==[.4,-.4,0.,0.,None,None]
    save(VALID/'cpu.json',dict(at=stamp(),passed=True,sibling_center=True,**tests))
    assert (VALID/'published.json').is_file() and len(read(VALID/'viewer.json')['layouts'])==2
    assert torch.cuda.device_count()==1 and 'H200' in torch.cuda.get_device_name(0)
    save(META/'environment.json',dict(at=stamp(),gpu=torch.cuda.get_device_name(0),pid=os.getpid(),
        python=sys.version,executable=sys.executable,torch=str(torch.__version__),cuda=torch.version.cuda,
        flash_attn=flash_attn.__version__,transformers=transformers.__version__,
        device=subprocess.check_output(['nvidia-smi'],text=True)))
    d,cfg,plan=initialize()
    fixed(META/'scoring_prompts.json',probes)
    stage('CPU rewards and presentation verified',**tests)
    stage('starting',run_id=cfg['run_id'],gpu=torch.cuda.get_device_name(0))
    model=Model()
    try:
        smoke.run(model,d,cfg)
        assert read(VALID/'smoke_view.json')['branches']
        train.main(model,d,cfg)
    finally:model.close()

def main():
    logs=RUN/'logs';logs.mkdir(exist_ok=True,parents=True)
    failure=META/'failed.json'
    if failure.exists():failure.rename(logs/f'failed-{time.time_ns()}.json')
    gpu=pub=None
    def publish():
        with (logs/'publisher.log').open('ab',buffering=0) as f:
            return subprocess.Popen([sys.executable,'-B','-m','belief_update.publisher'],
                   stdout=f,stderr=subprocess.STDOUT,env=dict(os.environ,CUDA_VISIBLE_DEVICES=''))
    def maintain():
        nonlocal pub
        if (MOD/'publisher.py').exists() and (META/'run.json').is_file() and (pub is None or pub.poll() is not None):
            pub=publish()
            (logs/'publisher.pid').write_text(str(pub.pid)+'\n')
    try:
        with (logs/'gpu.csv').open('a') as f:
            gpu=subprocess.Popen(['nvidia-smi','-i','0','--query-gpu=timestamp,utilization.gpu,utilization.memory,memory.used,memory.total,power.draw','--format=csv,noheader,nounits','-l','1'],stdout=f)
        for retry in range(3):
            busy=subprocess.check_output(['nvidia-smi','-i','0','--query-compute-apps=pid','--format=csv,noheader,nounits'],text=True).strip()
            if busy:raise RuntimeError('GPU already in use, leaving other processes untouched: '+busy)
            proc=subprocess.Popen([sys.executable,'-B','-m','belief_update.campaign','--worker'])
            (logs/'worker.pid').write_text(str(proc.pid)+'\n')
            while proc.poll() is None:
                maintain();time.sleep(4)
            if proc.returncode==0:break
            if not (VALID/'smoke.json').exists():break
            stage('worker will resume last commit',attempt=retry+1,rc=proc.returncode)
            time.sleep(10)
        if proc.returncode or not (META/'scored.json').exists():
            raise RuntimeError('worker stopped '+str(proc.returncode))
    except BaseException:
        save(META/'failed.json',dict(at=stamp(),error=traceback.format_exc()))
        raise
    finally:
        if gpu:
            gpu.terminate();gpu.wait()
        if pub and pub.poll() is None:pub.wait()
    if not (VALID/'complete.json').exists():
        subprocess.run([sys.executable,'-B','-m','belief_update.publisher','--once'],env=dict(os.environ,CUDA_VISIBLE_DEVICES=''),check=True)
    assert read(VALID/'complete.json')['final']
    stage('training evaluation and publication complete')

if __name__=='__main__':
    if '--worker' in sys.argv:run()
    else:main()

