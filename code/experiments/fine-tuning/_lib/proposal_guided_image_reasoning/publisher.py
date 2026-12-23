"""CPU-only reader of completed atomic snapshots. Never blocks GPU work."""
import os,sys,time,traceback,subprocess,json,importlib
from .core import *

def refresh():
    from . import view
    view.refresh(final=False)

def publish():
    from . import view,report
    importlib.reload(view)
    importlib.reload(report)
    final=(META/'scored.json').is_file()
    if final:
        seal=read(META/'scored.json')
        assert seal['complete'] and seal['selection_sha256']==sha(META/'selection.json')
        assert seal['config_sha256']==digest(read(META/'run.json'))
        assert all(seal['train'][a]==sha(RUN/'training'/a/'complete.json') for a in ARMS)
    report.main(final=final)
    view.publish(final=final)
    assert all(x.is_file() for x in [OUT/'REPORT.md',OUT/'detail.html',RUN/'web/REPORT.pdf'])
    record=dict(final=final,at=stamp(),md=sha(OUT/'REPORT.md'),pdf=sha(RUN/'web/REPORT.pdf'))
    save(VALID/'published.json',record)
    if final:save(VALID/'complete.json',record)
    print('published',encode(record),flush=True)

def serve(parent):
    if not parent:
        publish()
        return
    path=RUN/'logs/publication.jsonl'
    progress=META/'latest_sample.json'
    last=0
    queue=0
    next_try=0
    last_err=''
    while True:
        try:
            events=[json.loads(t) for t in path.read_text().splitlines() if t.endswith('}')] if path.is_file() else []
            new=events[queue:]
            done=any(e.get('parent')==parent and e['reason']=='drain' for e in new)
            dirty=any(e['reason']!='drain' for e in new)
            if progress.exists() and progress.stat().st_mtime_ns!=last:
                t=progress.stat().st_mtime_ns
                refresh()
                last=t
            if dirty and (done or time.monotonic()>=next_try):
                print(stamp(),new[-1],flush=True)
                publish()
                queue=len(events)
            if done:return
        except Exception as e:
            if str(e)!=last_err:
                traceback.print_exc()
                last_err=str(e)
            if locals().get('done'):raise
            next_try=time.monotonic()+8
            time.sleep(2)
        if os.getppid()!=parent:return
        time.sleep(.5)
