"""Start/resume one detached Image Reasoning campaign on the single visible H200."""
import sys,os,subprocess,fcntl
from pathlib import Path
root=Path(__file__).resolve().parents[2]
os.chdir(root)
logs=root/'artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/256/logs'
logs.mkdir(exist_ok=True,parents=True)
with (logs/'campaign.lock').open('a') as lock:
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:sys.exit('Image Reasoning campaign running: '+str(logs/'campaign.log'))
    with (logs/'campaign.log').open('ab',buffering=0) as log:
        child=subprocess.Popen(['bash','-c','set -e; source env.sh; exec "$PY" -B -m image_reasoning_frozen.campaign "$@"','image-reasoning-frozen',*sys.argv[1:]],
            stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,pass_fds=(lock.fileno(),),
            start_new_session=True,cwd=root)
    (logs/'campaign.pid').write_text(str(child.pid)+'\n')
    print('PID',child.pid,logs/'campaign.log')
