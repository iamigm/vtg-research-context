"""Start/resume one detached Proposal-Guided Image Reasoning campaign on the single visible H200."""
import sys,os,subprocess,fcntl
from pathlib import Path
root=Path(__file__).resolve().parents[2]
os.chdir(root)
logs=root/'artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/logs'
logs.mkdir(exist_ok=True,parents=True)
wait='--after-phase1' in sys.argv
if wait:
    sys.argv.remove('--after-phase1')
    if '--handover' not in sys.argv:
        with (logs/'campaign.log').open('ab',buffering=0) as log:
            child=subprocess.Popen([sys.executable,'-B',__file__,'--after-phase1','--handover'],
                stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True,cwd=root)
        print('Background transition',child.pid)
        sys.exit()
    sys.argv.remove('--handover')
with (logs/'campaign.lock').open('a') as lock:
    try:fcntl.flock(lock,fcntl.LOCK_EX|(0 if wait else fcntl.LOCK_NB))
    except BlockingIOError:sys.exit('Proposal-Guided Image Reasoning campaign running: '+str(logs/'campaign.log'))
    if wait and not (logs.parent/'metadata/proposals_val.json').is_file():
        sys.exit('Automatic transition blocked: Phase 1 not fully sealed')
    with (logs/'campaign.log').open('ab',buffering=0) as log:
        child=subprocess.Popen(['bash','-c','set -e; source env.sh; exec "$PY" -B -m proposal_guided_image_reasoning.campaign "$@"','proposal-guided-image-reasoning',*sys.argv[1:]],
            stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,pass_fds=(lock.fileno(),),
            start_new_session=True,cwd=root)
    (logs/'campaign.pid').write_text(str(child.pid)+'\n')
    print('PID',child.pid,logs/'campaign.log')
