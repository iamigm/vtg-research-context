"""CPU-only statistics from atomic greedy evaluations. Never used to form model inputs."""
from __future__ import annotations
from functools import lru_cache
import csv
import io
import json
import math
from pathlib import Path
import numpy as np
import cohort
from confidence_analysis import boot_weights, SEED
from provenance import COM, ROOT, ART, read, save, write, encode, sha, stamp
from .core import RUN, META, ARMS, group_path

BASE = ART / 'runs/charades-timelens/zero-shot-gt-sft/pilot/256'
METRICS = RUN / 'metrics'
DRAWS = 5000
MEASURES = ('miou', 'r03', 'r05', 'r07')
COUNTS = ('initial_count', 'image_count', 'valid_frames', 'unique_frames', 'reused_initial',
          'repeated', 'gt_frames', 'blank_cells', 'image_tokens', 'requested_outside',
          'tokens', 'total_tokens', 'initial_tokens', 'policy_tokens', 'answer_tokens', 'final_tokens',
          'question_tokens', 'timestamp_tokens','truncated')
def require(ok, why):
    if not ok:
        raise ValueError(f'Free Single Grid: {why}')


def score(answer, gt):
    """Recheck the raw prediction. Keep the evaluator's unrounded tIoU for thresholds."""
    expected = 0.
    if not answer.get('failure'):
        lo, hi = answer['interval']
        require(hi > lo and math.isfinite(lo) and math.isfinite(hi), 'malformed interval')
        expected = max(0., min(hi, gt[1])-max(lo, gt[0])) / (max(hi, gt[1])-min(lo, gt[0]))
    value = answer['iou']
    require(0 <= value <= 1 and math.isclose(value, expected, abs_tol=1e-7), 'invalid tIoU')
    return value


@lru_cache(None)
def samples(scope):
    require(scope in ('val','train','test'), scope)
    if scope == 'test':
        require((META/'selection.json').is_file(), 'Test is still locked')
    rows = cohort.annotated(cohort.get_split(), scope)
    require(len(rows)==len({s['sample_key'] for s in rows})==len({s['video_id'] for s in rows})
            ==(96 if scope=='val' else 256), scope+' cohort')
    return {s['sample_key']:s for s in rows}


@lru_cache(None)
def baseline(scope):
    """Exactly the common zero-shot uniform 2 FPS run, in locked manifest order."""
    index = samples(scope)
    path = BASE/'evaluation'/scope/'responses.jsonl'
    cfg = read(BASE/'metadata/run.json')
    require(cfg['split_sha256']==sha(cohort.MANIFEST), 'baseline split hash')
    if scope!='train':
        record = read(BASE/'web/registry.json')[scope]
        require(record['files']['responses']['sha256']==sha(path) and record['order']==list(index),
                f'baseline source changed on {scope}')
    out = {}
    with path.open() as stream:
        for r in map(json.loads,stream):
            if (r['tag'],r['condition'])!=('Base','B'):
                continue
            k=r['sample_key']
            s=index[k]
            require(k not in out and (r['scope'],r['video_id'],r['query'],r['gt'],r['duration'])==
                    (scope,s['video_id'],s['query'],s['span'][0],s['D']),f'baseline identity {k}')
            inp=read(COM/'inputs'/k/'B.json')
            require(inp['input_hash']==r['input_hash'] and inp['frame_ids']==r['frame_ids'],f'baseline pixels {k}')
            score(r,r['gt'])
            out[k]=r
    require(out.keys()==index.keys(),f'incomplete baseline {scope}')
    return {k:out[k] for k in index}


def values(scores):
    x=np.asarray(scores,dtype=np.float64)
    return {m:float(a.mean()*100) for m,a in zip(MEASURES,(x,x>=.3,x>=.5,x>=.7))}


def summarize_row(g,path):
    scope,arm,key=g['split'],g['arm'],g['sample_key']
    b=baseline(scope)[key]
    require((b['query'],b['gt'],b['video_id'],b['duration'])==(g['query'],g['gt'],g['video_id'],g['duration']),key)
    initial,inp=g['initial'],g['initial_input']
    # Match token IDs, not just the rounded interval, and keep the baseline and
    # current initial prediction as distinct columns for independent audits.
    mismatch=any(initial[k]!=b[k] for k in ('ids','interval','answer'))
    require(not mismatch and inp['frame_ids']==b['frame_ids'] and inp['hw']==b['hw'],f'initial input/output {key}')
    require(len(g['rollouts'])==1, 'non-greedy evaluation in '+key)
    r=g['rollouts'][0]
    final,turns=r['final'],r['rounds']
    require(len(turns)==3 and [h['turn'] for h in turns]==[1,2,3],key+' turns')
    queries=[h['requested'] for h in turns]
    gt=g['gt']
    initial_score=score(initial,gt)
    final_score=score(final,gt)
    require(math.isclose(initial_score,b['iou'],abs_tol=1e-7),key+' initial tIoU')
    aid=[a for a in r['actions'] if a['field']=='question']
    tid=[a for a in r['actions'] if a['field']=='timestamp']
    require(len(aid)==len(tid)==3,key+' question/timestamp count')
    qt=sum(len(a['ids']) for a in aid)
    tt=sum(len(a['ids']) for a in tid)
    at=sum(len(h['answer_ids']) for h in turns)
    iv=len(initial['ids'])
    ft=len(final['ids'])
    ids=[]
    pts=[]
    times=[]
    blank=0
    image_tokens=0
    shape=inp['hw']
    for t,h in zip(queries,turns):
        o=h['observation']
        cells=o['cells']
        valid=[c for c in cells if not c['blank']]
        require(len(cells)==(1 if arm=='Single' else 9) and o['hw']==[2*d for d in shape],key+' image layout')
        require([c['frame_id'] for c in valid]==o['frame_ids'] and [c['pts'] for c in valid]==o['source_pts']
                and len(set(o['frame_ids']))==len(valid),key+' frame IDs or PTS')
        require(not valid or (t is not None and all(abs(c['pts']-t)<=.5+1e-8 for c in valid)),key+' image window')
        require(len(o['images'])==1 and o['images'][0]==o['image'] and o['arm']==arm,key+' observation image')
        ids.extend(o['frame_ids'])
        pts.extend(o['source_pts'])
        times.append(o['source_pts'])
        blank+=len(cells)-len(valid)
        image_tokens+=o['visual_tokens']
    initial_ids=set(inp['frame_ids'])
    require(g.get('tokens',qt+tt+at+ft)==qt+tt+at+ft, key+' decoded token accounting')
    return dict(split=scope,arm=arm,epoch=g['epoch'],sample_key=key,video_id=g['video_id'],query=g['query'],
        gt=gt,initial=initial['interval'],final=final['interval'] if not final['failure'] else None,
        iou=final_score,initial_iou=initial_score,baseline_iou=b['iou'],baseline_interval=b['interval'],
        failure=bool(final['failure']),initial_mismatch=mismatch,duration=g['duration'],source_fps=g['source_fps'],
        seconds=g.get('wall_seconds',g['seconds']),peak_gib=g['peak_gib'],path=Path(path).relative_to(RUN).as_posix(),
        requests=queries,pts=times,initial_count=len(inp['frame_ids']),image_count=len(turns),valid_frames=len(ids),
        unique_frames=len(set(ids)),reused_initial=sum(i in initial_ids for i in ids),repeated=len(ids)-len(set(ids)),
        gt_frames=sum(gt[0]<=x<=gt[1] for x in pts),blank_cells=blank,image_tokens=image_tokens,
        requested_outside=sum(t is None or not (0<=t<=g['duration']) for t in queries),
        tokens=qt+tt+at+ft,total_tokens=iv+qt+tt+at+ft,initial_tokens=iv,policy_tokens=qt+tt,question_tokens=qt,timestamp_tokens=tt,
        answer_tokens=at,final_tokens=ft,truncated=sum(bool(h.get('answer_truncated')) for h in turns)
              +sum(bool(a.get('truncated')) for a in r['actions'])+int(not final.get('eos',True)))


@lru_cache(maxsize=1536)
def _cached_row(path,mtime_ns,size):
    return summarize_row(read(path),path)


def summarize(rows):
    side=rows[0]
    n=len(rows)
    a=np.asarray([x['initial_iou'] for x in rows])
    b=np.asarray([x['iou'] for x in rows])
    wrong=int((a<.5).sum())
    corrected=int(((a<.5)&(b>=.5)).sum())
    harmed=int(((a>=.5)&(b<.5)).sum())
    require(int((b>=.5).sum())==n-wrong+corrected-harmed,'transition accounting')
    scored=values(b)
    base=values([x['baseline_iou'] for x in rows])
    return dict(split=side['split'],arm=side['arm'],epoch=side['epoch'],n=n,**scored,
        **{'baseline_'+name:base[name] for name in MEASURES},
        **{'vs_baseline_'+name:scored[name]-base[name] for name in MEASURES},
        corrected=corrected,wrong=wrong,harmed=harmed,correct=n-wrong,
        correction=100*corrected/wrong if wrong else None,harm=100*harmed/(n-wrong) if n>wrong else None,
        up=int((b>a).sum()),down=int((b<a).sum()),same=int((b==a).sum()),
        failure=sum(x['failure'] for x in rows),initial_mismatch=sum(x['initial_mismatch'] for x in rows),
        initial_miou=values(a)['miou'],
        seconds=math.fsum(x['seconds'] for x in rows),peak_gib=max(x['peak_gib'] for x in rows),
        **{k:sum(x[k] for x in rows) for k in COUNTS})


@lru_cache(maxsize=12)
def paired_scores(scope,epoch,rows):
    # Frozen sample order is essential: our bootstrap replicates are exactly the
    # same ones used by the public cross-method board for the mIoU difference.
    n=len(rows)
    require(len({r[0] for r in rows})==n,'paired bootstrap requires unique videos')
    a,b=np.asarray([r[1:] for r in rows],dtype=float).T
    w=boot_weights(n,draws=DRAWS)
    out=[]
    for name,t in zip(MEASURES,(None,.3,.5,.7)):
        x,y=(a,b) if t is None else ((a>=t).astype(float),(b>=t).astype(float))
        delta=y-x
        lo,hi=np.percentile((w@delta)*(100/n),[2.5,97.5])
        out.append(dict(split=scope,epoch=epoch,n=n,metric=name,single=float(100*x.mean()),
            grid=float(100*y.mean()),delta=float(100*delta.mean()),lo=float(lo),hi=float(hi),
            draws=DRAWS,seed=SEED,unit='video',up=int((delta>0).sum()),down=int((delta<0).sum()),same=int((delta==0).sum())))
    return out


def _csv(name,rows):
    if not rows:return
    stream=io.StringIO(newline='')
    cols=list(rows[0])
    writer=csv.DictWriter(stream,fieldnames=cols)
    writer.writeheader()
    for r in rows:
        writer.writerow({k:encode(v) if isinstance(v,(list,dict)) else v for k,v in r.items()})
    write(METRICS/(name+'.csv'),'\ufeff'+stream.getvalue())


def _committed():
    out={}
    path=META/'updates.jsonl'
    if not path.exists():return out
    with path.open('rb') as source:
        for line in source:
            # An append can be in progress. A completed event is newline-terminated.
            if not line.endswith(b'\n'):break
            event=json.loads(line)
            if event.get('split') not in ('val','test') or 'keys' not in event:continue
            k=(event['split'],event['arm'],event['epoch'])
            out.setdefault(k,set()).update(event['keys'])
    return out


def refresh():
    """Read only committed groups; update cumulative tables without re-reading prior dialogues."""
    summary,paired,records=[],[],[]
    zeros={}
    committed=_committed()
    selected=read(META/'selection.json') if (META/'selection.json').is_file() else {}
    for scope in ('val','test'):
        if scope=='test' and not selected:continue
        order=list(samples(scope))
        base=baseline(scope)
        zeros[scope]=dict(n=len(order),**values([base[k]['iou'] for k in order]))
        for e in (range(4) if scope=='val' else [None]):
            pair={}
            for arm in ARMS:
                epoch=e if scope=='val' else selected[arm]['epoch']
                group=group_path(scope,arm,epoch,'x').parent
                if not group.is_dir():continue
                sealed=(group.parent/'complete.json').exists()
                enrolled=None if sealed else committed.get((scope,arm,epoch),set())
                files={p.stem:p for p in group.glob('*.json') if not p.name.startswith('.')}
                require(files.keys()<=base.keys(),str(group)+' split')
                if enrolled is not None:require(enrolled<=files.keys(),str(group)+' missing committed query')
                rows={}
                for k in order:
                    if k not in files or (enrolled is not None and k not in enrolled):continue
                    p=files[k]
                    st=p.stat()
                    r=_cached_row(p,st.st_mtime_ns,st.st_size)
                    require((r['split'],r['arm'],r['epoch'],r['sample_key'])==(scope,arm,epoch,k),'file or arm mismatch')
                    rows[k]=r
                if sealed:require(len(rows)==len(order),'incomplete sealed evaluation')
                if not rows:continue
                entry=summarize(list(rows.values()))
                entry['complete']=sealed
                summary.append(entry)
                records.extend(rows.values())
                pair[arm]=rows
            if set(ARMS)==pair.keys():
                a,b=pair['Single'],pair['Grid']
                both=tuple((a[k]['video_id'],a[k]['iou'],b[k]['iou']) for k in order if k in a and k in b)
                if both:paired.extend(paired_scores(scope,e,both))
    result=dict(at=stamp(),summary=summary,paired=paired,samples=records,baseline=zeros,
                seed=SEED,draws=DRAWS,unit='video',zero_shot_source=str(BASE.relative_to(ROOT)))
    _csv('zero_shot',[dict(split=s,method='Zero-shot',condition='uniform 2 FPS',**v) for s,v in zeros.items()])
    for name in ('summary','samples','paired'):_csv(name,result[name])
    save(METRICS/'latest.json',result)
    return result
