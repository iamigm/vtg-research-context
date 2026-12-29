"""Handoff and restart entry for the same pilot. Acquire the normal exclusive run lock."""
from study import *
import run,graph_runtime
import fcntl,signal,subprocess
class Progress(run.Progress):
    def __init__(self):
        self.completed_sets=collections.defaultdict(set)
        super().__init__()
    def add(self,q,batch):
        with self.lock:
            seen=self.completed_sets[q['sample_key']]
            assert not set(batch).intersection(seen)
            seen.update(batch)
            d=self.data
            d['completed']+=len(batch)
            for m in batch:
                d['completed_by_condition'][m]=d['completed_by_condition'].get(m,0)+1
            if len(seen)==len(METHODS):
                d['completed_queries']+=1
                ds=q['dataset'];d['completed_by_dataset'][ds]=d['completed_by_dataset'].get(ds,0)+1
def handoff(pid):
    v=graph_runtime.verification()
    assert all(v['passed'].values())
    proc=Path('/proc')/str(pid)
    def guard():
        assert (proc/'cwd').resolve()==A
        assert (proc/'cmdline').read_bytes().split(b'\0')[-2]==b'code/run.py'
        st=read(META/'status.json')
        assert st['pid']==pid and st['stage']=='main' and not st.get('finished')
        return st
    st=guard()
    assert sha(META/'queries.json')==read(META/'manifest.json')['queries_sha256']
    for name,h in read(META/'execution.json')['code'].items():assert sha(CODE/name)==h
    assert read(VALID/'batch_single.json')['limit']==1
    # Wait for the next atomic save to avoid losing a completed generation.
    def count():return sum(len(os.listdir(p)) for p in (A/'checkpoints').iterdir() if p.is_dir())
    n=count()
    while count()==n:
        time.sleep(.04)
        if not proc.exists():raise RuntimeError('Original worker stopped before handoff')
    st=guard()
    os.kill(pid,signal.SIGTERM)
    with (META/'run.lock').open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        saved=[(str(p.relative_to(A)),sha(p)) for p in sorted((A/'checkpoints').glob('*/*.json'))]
        info=dict(time=stamp(),original_pid=pid,previous=st,completed=len(saved),checkpoint_sha256=digest(saved),
                  check_mode='exact token match',decoder_sha256=sha(CODE/'decode_graph.py'))
        write(META/'handoff.json',info)
        print('Handoff from',pid,'reusing',len(saved),'completed records',flush=True)
if __name__=='__main__':
    if len(sys.argv)>1:handoff(int(sys.argv[1]))
    run.Progress=Progress
    run.execute=graph_runtime.execute
    run.main()

