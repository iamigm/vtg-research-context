"""Detached, CPU-only renderer. Reads atomic commits and never takes a trainer lock."""
import argparse
import fcntl
import os
import sys
import time
import traceback
import publish as shared
import report_downloads
from provenance import encode
from .core import RUN,OUT,META,COM,VALID,MOD,stamp,read,save,sha
from . import metrics,view,report

def publish(events,first,terminal,manual=False):
    data=metrics.collect(events)
    state=report.status(data)
    at=stamp()
    if first or manual or terminal:view.assets()
    view.refresh(data,at,state)
    report.publish(data,state)
    has_new=any(x['groups'] for x in data['rows']['val'])
    validate=first or manual or terminal or (has_new and not (VALID/'first_batch_view.json').exists()) or (data['steps'] and not (VALID/'first_train_view.json').exists())
    result=dict(at=at,final=data['final'],failed=terminal=='failed',commits=len(events),steps=len(data['steps']),
                queries={s:sum(bool(x['groups']) for x in rows) for s,rows in data['rows'].items()},md=sha(OUT/'REPORT.md'))
    with (COM/'publication.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        backup=None
        try:
            if data['final']:
                from . import board
                backup=board.snapshot()
                bundle=board.register()
            members=shared.build_index.build(project='fine-tuning')
            entries={e['family']:e for e in members if e['project']=='fine-tuning'}
            entry=entries[metrics.FAMILY]
            report_downloads.export(entry,OUT)
            if validate:
                view.validate(entry,full=data['final'])
                if has_new:save(VALID/'first_batch_view.json',result)
                if data['steps']:save(VALID/'first_train_view.json',result)
            if data['final']:
                report_downloads.export(entries['method-comparison'],board.COMPARE)
                result['comparisons']=board.validate(bundle)
            result['pdf']=sha(RUN/'web/REPORT.pdf')
            save(VALID/'published.json',result)
            if data['final']:save(VALID/'complete.json',result)
        except Exception:
            if backup is not None:
                board.restore(backup)
                shared.build_index.build(project='fine-tuning')
            raise
    print('published',encode(result),flush=True)
    return data,at

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--once',action='store_true')
    args=parser.parse_args()
    logs=RUN/'logs';logs.mkdir(parents=True,exist_ok=True)
    with (logs/'publisher.lock').open('a') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            print('게시 프로세스가 실행 중입니다.',flush=True);return
        signature=lambda:tuple((p.name,p.stat().st_mtime_ns) for p in sorted(MOD.glob('*')) if p.stem in ('view','report','board','metrics','dialogue','publisher') and p.is_file())
        start=signature();last=None;errors=0;heartbeat=0
        while True:
            try:
                if not args.once and signature()!=start:
                    os.execv(sys.executable,[sys.executable,'-B','-m','belief_update.publisher'])
                logs=metrics.events()
                terminal='complete' if (META/'scored.json').is_file() else 'failed' if (META/'failed.json').is_file() else ''
                key=(len(logs),terminal,(META/'selection.json').exists(),(VALID/'smoke.json').exists(),
                     len(list((RUN/'evaluation').glob('**/complete.json'))))
                if key!=last or args.once:
                    data,at=publish(logs,last is None,terminal,args.once)
                    last=key;errors=0;heartbeat=time.monotonic()
                elif time.monotonic()-heartbeat>5:
                    save(metrics.WEB/'latest.json',dict(version=at,status=report.status(data),final=data['final']))
                    heartbeat=time.monotonic()
                if terminal or args.once:return
                time.sleep(1)
            except Exception:
                errors+=1;traceback.print_exc()
                if args.once or (terminal and errors>=4):raise
                time.sleep(min(4*errors,45))

if __name__=='__main__':main()
