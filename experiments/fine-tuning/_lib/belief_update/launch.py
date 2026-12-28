from pathlib import Path
import os,sys,fcntl,subprocess
root=Path(__file__).resolve().parents[2]
os.chdir(root)
logs=root/'artifacts/runs/charades-timelens/finetuning-cha-timelens-256-beliefupdate/pilot/256/logs'
logs.mkdir(parents=True,exist_ok=True)
with (logs/'campaign.lock').open('a') as lock:
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:sys.exit('Campaign already active')
    busy=subprocess.check_output(['nvidia-smi','-i','0','--query-compute-apps=pid','--format=csv,noheader,nounits'],text=True).strip()
    if busy:sys.exit('GPU already in use, leaving other processes untouched: '+busy)
    if (logs.parent/'metadata/scored.json').exists():sys.exit('Test already evaluated')
    with (logs/'campaign.log').open('ab',buffering=0) as output:
        proc=subprocess.Popen(['bash','-c','set -e; source env.sh; exec "$PY" -B -m belief_update.campaign'],
          stdin=subprocess.DEVNULL,stdout=output,stderr=subprocess.STDOUT,pass_fds=(lock.fileno(),),
          start_new_session=True,cwd=root)
    (logs/'campaign.pid').write_text(str(proc.pid)+'\n')
    print(proc.pid,logs/'campaign.log')

