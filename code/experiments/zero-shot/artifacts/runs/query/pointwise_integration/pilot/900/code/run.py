"""Detached entry point. Restart via bash code/start.sh under tmux."""
import fcntl, threading, traceback, subprocess
from study import *
from inference import execute,SmokeFailed
class Progress:
    def __init__(self):
        self.lock=threading.RLock();self.stop=threading.Event()
        self.t0=time.time()
        self.path=META/'status.json'
        prev=read(self.path) if self.path.exists() else {}
        self.start=prev.get('start_epoch',self.t0)
        self.data=dict(state='running',stage='prepare',pid=os.getpid(),scope='pilot 900 query',model=MODEL.name,
            start_epoch=self.start,session_start=stamp(),sessions=prev.get('sessions',0)+1,completed=0,total=17100,
            completed_queries=0,queries=900,completed_by_dataset={},completed_by_condition={},
            eta_seconds=None,eta_scope='remaining inference only; excludes report, validation and mirror',finished=False)
        self.update()
        threading.Thread(target=self.heartbeat,daemon=True).start()
    def heartbeat(self):
        while not self.stop.wait(20):self.update()
    def current(self,key):
        with self.lock:self.data['sample_key']=key
    def add(self,q,batch):
        with self.lock:
            d=self.data;d['completed']+=len(batch)
            for m in batch:d['completed_by_condition'][m]=d['completed_by_condition'].get(m,0)+1
            if METHODS[-1] in batch:
                d['completed_queries']+=1
                ds=q['dataset'];d['completed_by_dataset'][ds]=d['completed_by_dataset'].get(ds,0)+1
    def update(self,**kw):
        with self.lock:
            d=self.data;d.update(kw)
            d.update(timestamp=stamp(),elapsed_seconds=time.time()-self.start,percentage=100*d['completed']/17100)
            write(self.path,d)
            msg=(f"{d['timestamp']} {d['stage']}  {d['completed_queries']}/900 queries  {d['completed']}/17100 "
                 f"({d['percentage']:.2f}%)  {d.get('sample_key','')}  smoke={d.get('smoke_completed',0)}/380 "
                 f"check={d.get('check_completed',0)}/50  elapsed={d['elapsed_seconds']:.1f}s  "
                 f"ETA(inference)={d.get('eta_seconds')}s  datasets={d['completed_by_dataset']}  {d.get('error','')}")
            with (A/'logs/progress.log').open('a') as f:print(msg,file=f,flush=True)
            print(msg,flush=True)
def mirror():
    root=Path.home()/'.local/share/vtg-context-sync'
    entry=root/'sync_all.py'
    info=dict(started=stamp(),command='sync_all.py',repository='iamigm/vtg-research-context',verified=False)
    try:
        res=subprocess.run(['/opt/conda/bin/python3','-B',str(entry)],cwd=root,capture_output=True,text=True,timeout=1800)
        info['returncode']=res.returncode
        if res.returncode:
            reason=(res.stderr or res.stdout).strip().splitlines()[-1][:500]
            if 'BlockingIOError' in reason:
                daemon=read(root/'daemon-status.json')
                info['next_scheduled_at']=daemon.get('next_scheduled_at')
                reason+=' — sync_all.py daemon holds experiment-history.lock; no concurrent publication.'
            info['error']=reason
        else:
            tree=root/'experiment-history-repo'
            md=tree/'reports/experiments/zero-shot/results/query/pointwise_integration/pilot/900/REPORT.md'
            csvs=list(tree.glob('**/pointwise_integration/pilot/900/analyses/answer_table.csv.gz'))
            info.update(receipt=read(root/'experiment-history-last-success.json'),report_matches=md.exists() and sha(md)==sha(D/'REPORT.md'),
                        table_matches=any(sha(x)==sha(ANS/'answer_table.csv.gz') for x in csvs))
            info['verified']=info['report_matches'] and info['table_matches'] and info['receipt']['publication']=='verified'
            if not info['verified']:info['error']='Mirror command succeeded, but report or linked table hash could not be verified.'
    except Exception as exc:info['error']=str(exc)[:500]
    info['ended']=stamp()
    write(VALID/'mirror.json',info)
    return info
def main():
    with (META/'run.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if (META/'status.json').exists() and read(META/'status.json').get('finished'):return
        p=Progress()
        try:
            if not (META/'inference_complete.json').exists():
                execute(p)
                write(META/'inference_complete.json',p.data)
            else:
                info=read(META/'inference_complete.json')
                p.update(**{k:info[k] for k in info if k.startswith(('completed','batch','smoke','check'))})
            steps={}
            for name,script in [('analysis','analysis.py'),('viewer','publish.py')]:
                p.update(stage=name)
                before=time.monotonic()
                subprocess.run([sys.executable,'-B','-u',str(CODE/script)],check=True,cwd=A)
                steps[name]=time.monotonic()-before
            p.update(stage='mirror',warnings=read(ANS/'summary.json')['warnings'],report=str(D/'REPORT.md'),
                     viewer=str(D.parents[1]/'viewer.html'),publication=read(VALID/'publication.json'))
            result=mirror()
            write(COST/'wall.json',dict(postprocessing=steps,elapsed_seconds=time.time()-p.start,finished=stamp()))
            p.stop.set()
            p.update(state='complete' if result['verified'] else 'complete_with_mirror_error',stage='finished',finished=True,
                     mirror=result,mirror_error=result.get('error'))
        except SmokeFailed as exc:
            p.stop.set();p.update(state='stopped',stage='smoke_failed',error=str(exc),finished=True);raise
        except BaseException:
            p.stop.set();p.update(state='failed',failed_stage=p.data['stage'],error=traceback.format_exc(),finished=False);raise
if __name__=='__main__':main()

