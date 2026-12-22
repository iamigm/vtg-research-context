"""Start one detached, logged pipeline. A fresh invocation can resume after a system restart."""
import subprocess,os,fcntl,sys
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
folder=root/'artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/logs'
folder.mkdir(parents=True,exist_ok=True)
with (folder/'campaign.lock').open('a') as lock:
    try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:sys.exit('A campaign is already running')
    with (folder/'campaign.log').open('ab') as f:
        p=subprocess.Popen(['bash','run.sh',*(sys.argv[1:] or ['all'])],cwd=root,stdin=subprocess.DEVNULL,
            stdout=f,stderr=subprocess.STDOUT,start_new_session=True,pass_fds=(lock.fileno(),))
    (folder/'campaign.pid').write_text(str(p.pid)+'\n')
    print(p.pid,folder/'campaign.log')
