"""Run in a detached process with an inherited campaign lock."""
import fcntl,os,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
os.chdir(root)
logs=root/'artifacts/runs/charades-timelens/observation-bias/pilot/96/logs'
logs.mkdir(exist_ok=True,parents=True)
with (logs/'worker.lock').open('a') as lock:
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:sys.exit('Worker already running')
    with (logs/'campaign.log').open('ab',buffering=0) as log:
        child=subprocess.Popen(['bash','_lib/observation_bias/run.sh',*sys.argv[1:]],stdin=subprocess.DEVNULL,stdout=log,
            stderr=subprocess.STDOUT,pass_fds=(lock.fileno(),),start_new_session=True,cwd=root)
    (logs/'worker.pid').write_text(str(child.pid)+'\n')
    print('PID',child.pid,logs/'campaign.log')
