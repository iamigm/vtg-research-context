"""CPU-only, restartable observer of committed training and evaluation batches."""
import argparse,fcntl,os,subprocess,sys,time,traceback
from pathlib import Path
from urllib.request import urlopen
from .core import RUN,OUT,META,VALID,COM,SHARED,sha,digest,save,read,stamp,encode
from . import metrics,report,view
import publish as shared
import report_downloads

def ready():
    try:
        with urlopen(shared.BASE,timeout=4) as r:assert r.status==200
    except OSError:
        subprocess.run([sys.executable,str(SHARED/'_lib/refresh_result_servers.py')],check=True)

def publish(events,first,terminal,changed,manual=False):
    final=terminal=='complete'
    failed=terminal=='failed'
    if final:
        seal=read(META/'scored.json')
        assert seal['complete'] and seal['selection_sha256']==sha(META/'selection.json')
        assert seal['config_sha256']==digest(read(META/'run.json'))
    data=metrics.refresh()
    train,steps=view.train(events)
    version=stamp()
    counts=view.refresh(data,train,version,final=final,failed=failed)
    report.publish(data,steps,final=final,failed=failed)
    has_data=bool(counts)
    if final:
        assert len(steps)==384 and len(data['summary'])==10 and all(r['n']==view.SIZES[r['split']] for r in data['summary'])
    refresh_pdf=first or bool(terminal) or manual or any(e['split'] in ('train','val','test') for e in changed)
    validate=first or bool(terminal) or manual or (has_data and not (OUT/'preview_desktop.png').exists())
    result=dict(at=version,final=final,failed=failed,commits=len(events),steps=len(steps),queries=counts,
                md=sha(OUT/'REPORT.md'))
    if refresh_pdf or validate:
        ready()
        with (COM/'publication.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            if first or manual or terminal:view.assets()
            if final:
                from . import board
                backup=board.snapshot()
            try:
                if final:bundle,entries=board.register()
                families=shared.build_index.build(project='fine-tuning')
                by_name={e['family']:e for e in families if e['project']=='fine-tuning'}
                entry=by_name[view.FAMILY]
                report_downloads.export(entry,OUT)
                if final:report_downloads.export(by_name['method-comparison'],board.COMPARE)
                if validate:view.validate(entry,full=final)
                if final:
                    from baseline_validate import sync_playwright
                    with sync_playwright() as pw:
                        b=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
                        try:result['comparisons']=board.validate(b,bundle,entries)
                        finally:b.close()
                result['pdf']=sha(RUN/'web/REPORT.pdf')
                save(VALID/'published.json',result)
                if final:save(VALID/'complete.json',result)
            except Exception:
                if final:
                    board.restore(backup)
                    shared.build_index.build(project='fine-tuning')
                raise
    print('published',encode(result),flush=True)

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--once',action='store_true')
    opts=cli.parse_args()
    logdir=RUN/'logs';logdir.mkdir(parents=True,exist_ok=True)
    with (logdir/'publisher.lock').open('a') as guard:
        try:fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            print('기존 게시 프로세스가 실행 중입니다.',flush=True)
            return
        last=None;seen=0;fails=0
        paths=[Path(__file__).with_name(x) for x in ('publisher.py','report.py','view.py','metrics.py','board.py','view.js','view.css','dialogue.js','dialogue.css','layout.html')]
        signature=lambda:tuple(p.stat().st_mtime_ns for p in paths if p.is_file())
        started=signature()
        print(stamp(),'publisher ready',os.getpid(),flush=True)
        while True:
            try:
                if not opts.once and signature()!=started:
                    print(stamp(),'CPU publishing code changed, reloading',flush=True)
                    os.execv(sys.executable,[sys.executable,'-B','-m','free_single_grid.publisher'])
                terminal='complete' if (META/'scored.json').is_file() else 'failed' if (META/'failed.json').is_file() else ''
                if not (META/'run.json').exists():
                    if terminal or opts.once:raise RuntimeError('실행 설정 파일이 없습니다.')
                    time.sleep(1)
                    continue
                events=view.events()
                key=(len(events),terminal,(META/'selection.json').exists(),(VALID/'smoke.json').exists())
                if key!=last:
                    publish(events,last is None,terminal,events[seen:],opts.once)
                    last=key;seen=len(events);fails=0
                if opts.once or terminal:return
                time.sleep(.7)
            except Exception:
                fails+=1
                print(stamp(),f'publisher error (시도 {fails})',flush=True)
                traceback.print_exc()
                if opts.once or (terminal and fails>=4):raise
                time.sleep(min(10*fails,60))

if __name__=='__main__':main()
