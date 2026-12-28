"""Detached, restartable one-device experiment and independent CPU publication."""
from .core import *
import os,sys,subprocess,time,traceback,random
def run():
    import numpy as np,torch
    from . import train,smoke
    from .engine import Model
    torch.manual_seed(42);np.random.seed(42);random.seed(42)
    d,cfg=initialize()
    stage('starting',run_id=cfg['run_id'],gpu=torch.cuda.get_device_name(0))
    model=Model()
    try:
        smoke.run(model,d,cfg)
        train.main(model,d,cfg)
    finally:model.close()

def main():
    logs=RUN/'logs';logs.mkdir(exist_ok=True,parents=True)
    (META/'failed.json').unlink(missing_ok=True)
    gpu=pub=None
    def publish():
        with (logs/'publisher.log').open('ab',buffering=0) as f:
            return subprocess.Popen([sys.executable,'-B','-m','free_single_grid.publisher'],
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
            proc=subprocess.Popen([sys.executable,'-B','-m','free_single_grid.campaign','--worker'])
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
        subprocess.run([sys.executable,'-B','-m','free_single_grid.publisher','--once'],env=dict(os.environ,CUDA_VISIBLE_DEVICES=''),check=True)
    stage('training evaluation and publication complete')

if __name__=='__main__':
    if '--worker' in sys.argv:run()
    else:main()
