"""Recompute metrics from complete, paired Image Reasoning records, without model inference."""
from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations
import math
import re
import unicodedata

import numpy as np

from confidence_analysis import boot_weights, clean
from provenance import COM, read, sha
from sampling import budget

LABEL = dict(A='Zero-shot', B='Uniform', C='Observation Only', D='Post-observation',
             E='Pre-observation', D0='Post-observation · 이미지만', E0='Pre-observation · 이미지만')
METHODS = tuple(LABEL)
POLICIES = tuple('CDE')
METRICS = ('mIoU','R@0.3','R@0.5','R@0.7')
WORDS = {'purpose':'확인 목적','caption':'장면 설명','hypothesis':'가설',
         'verification':'가설 검증','assessment':'구간 재평가','reasoning':'목적 외 전체'}
DRAWS = 2000


def check(ok, what):
    if not ok:
        raise ValueError('Image Reasoning statistics · '+str(what))


def average(v):
    return float(np.mean(v)) if len(v) else None


def token_count(value):
    return len(value) if isinstance(value, (list, tuple)) else int(value)


def scored(row,gt):
    value = 0.
    if not row.get('failure') and row.get('interval'):
        s, e = row['interval']
        overlap = max(0., min(e,gt[1])-max(s,gt[0]))
        value = overlap/(e-s+gt[1]-gt[0]-overlap) if e>s else 0.
    check(math.isclose(value,row['iou'],abs_tol=2e-7), ('tIoU',row['iou'],value))
    return row['iou']


def matrix(values):
    s = np.asarray(values, dtype=np.float64)
    check(np.isfinite(s).all() and ((0<=s)&(s<=1)).all(),'invalid tIoU')
    return np.column_stack([s, s>=.3, s>=.5, s>=.7])*100


def summary(k,scores):
    return dict(method=k,label=LABEL[k],videos=len(scores),**dict(zip(METRICS,matrix(scores).mean(axis=0))))


def comparisons(scores,failures):
    n=len(scores['A'])
    weights=boot_weights(n,draws=DRAWS)/n
    means,paired=[],[]
    arrays={k:matrix(v) for k,v in scores.items()}
    qs={k:weights@a for k,a in arrays.items()}
    for k,a in arrays.items():
        base=arrays['A'][:,2]>0
        outcome=a[:,2]>0
        row=summary(k,scores[k])
        row.update(failed=failures[k],initial_misses=int(sum(~base)),initial_hits=int(sum(base)),
                   corrected=int(sum(~base & outcome)),harmed=int(sum(base & ~outcome)))
        for j,metric in enumerate(METRICS):
            row[metric+'_lo95'],row[metric+'_hi95']=np.percentile(qs[k][:,j],[2.5,97.5])
        means.append(row)
        for b,v in arrays.items():
            if b==k: continue
            delta=a-v
            bootstrap_delta=weights@delta
            r=dict(method=k,label=LABEL[k],reference=b,reference_label=LABEL[b],videos=n,
                   improved=int(sum(delta[:,0]>0)),worse=int(sum(delta[:,0]<0)),tie=int(sum(delta[:,0]==0)))
            for j,metric in enumerate(METRICS):
                r[metric]=delta[:,j].mean()
                r[metric+'_lo95'],r[metric+'_hi95']=np.percentile(bootstrap_delta[:,j],[2.5,97.5])
            paired.append(r)
    return means,paired


def normalize(text):
    # Retain decimal points and other interior punctuation so 1.2 and 12 stay distinct.
    return re.sub(r'\s+',' ',unicodedata.normalize('NFKC',text or '').casefold()).strip().rstrip('.!? ').strip()


def repetitions(rounds,counts):
    counts.setdefault('reasoning',Counter())
    for field in WORDS:
        if field=='reasoning': continue
        seen=set()
        counts.setdefault(field,Counter())
        for j,r in enumerate(rounds):
            val=normalize(r.get(field))
            if not val: continue
            if j and seen:
                for key in ([field] if field=='purpose' else [field,'reasoning']):
                    counts[key]['eligible']+=1
                    counts[key]['repeat']+=int(val in seen)
            seen.add(val)


def verdicts(g,roll,by_label):
    before=g['initial']
    for r in roll['rounds']:
        tag=str(r.get('verdict') or '').strip().capitalize()
        if tag not in ('Supported','Contradicted','Unclear'):tag='Unparsed'
        after=r['prediction']
        diff=after['iou']-before['iou']
        c=by_label[tag]
        c['n']+=1
        c['changed']+=int(after['interval']!=before['interval'])
        c['improved']+=int(diff>0)
        c['worse']+=int(diff<0)
        c['delta_sum']+=100*diff
        c['failures']+=int(bool(after.get('failure')))
        before=after


def groups_for(manifest,labels,records,scope,k,epoch=None):
    samples={s['sample_key']:s for s in manifest[scope]}
    seen=set()
    for g in records(scope,k,epoch):
        key=g['sample_key']
        check(key in samples and key not in seen,(scope,k,epoch,key))
        seen.add(key)
        s=samples[key]
        check((s['video_id'],s['query'])==(g['video_id'],g['query']) and
              abs(s['D']-g['duration'])<1e-6 and np.allclose(g['gt'],labels[scope][key]['span'][0],rtol=0,atol=1e-6),key)
        check(len(g['rollouts'])==(4 if scope=='train' else 1),'rollout count '+key)
        for r in g['rollouts']:
            check(len(r['rounds'])==3, 'round count '+key)
            scored(r['final'],g['gt'])
        if scope=='train':
            scores=[r['final']['iou'] for r in g['rollouts']]
            check(np.allclose(scores,g['rewards'],rtol=0,atol=2e-7),'final reward '+key)
            check(bool(g['tied'])==(max(g['rewards'])==min(g['rewards'])),'variance '+key)
            if g['tied']:check(not any(g['advantages']),'tied advantages')
        yield g
    check(seen==set(samples),(scope,k,epoch,'incomplete',len(seen)))


def runtime(scope,k,ep):
    return dict(split=scope,method=k,label=LABEL[k],epoch=ep,queries=0,rollouts=0,policy_tokens=0,
                final_tokens=0,ablation_tokens=0,failed_finals=0,nonpositive_finals=0,failed_updates=0,seconds=0.,peak_gib=0.,policy_s=0.,reader_s=0.,
                backward_s=0.,preparation_s=0.,baselines_s=0.)


def account(row,g):
    row['queries']+=1
    row['rollouts']+=len(g['rollouts'])
    row['seconds']+=g.get('wall_seconds',g['seconds'])
    row['peak_gib']=max(row['peak_gib'],g['peak_gib'])
    for f in ('policy','reader','backward','preparation','baselines'):
        row[f+'_s']+=g['timing'].get(f,0.)
    for r in g['rollouts']:
        row['policy_tokens']+=token_count(r['policy_tokens'])
        row['failed_finals']+=int(bool(r['final'].get('failure')))
        row['nonpositive_finals']+=int(r['final'].get('failure')=='nonpositive')
        row['failed_updates']+=sum(bool(rr['prediction'].get('failure')) for rr in r['rounds'])
        row['final_tokens']+=len(r['final']['ids'])
        if r.get('images_only'):row['ablation_tokens']+=len(r['images_only']['ids'])


def train_epoch(k,ep,groups,cost):
    rewards,dist,frames=[],[],[]
    ties=0
    for g in groups:
        account(cost,g)
        ties+=int(g['tied'])
        rewards.extend(g['rewards'])
        for a,b in combinations(g['rollouts'],2):
            for r,s in zip(a['rounds'],b['rounds']):
                if r.get('requested') is not None and s.get('requested') is not None:
                    if 0<=r['requested']<=g['duration'] and 0<=s['requested']<=g['duration']:
                        dist.append(100*abs(r['requested']-s['requested'])/g['duration'])
                u,v=(set(it['observation']['frame_ids']) for it in (r,s))
                if u|v:frames.append(100*(1-len(u&v)/len(u|v)))
    return dict(method=k,label=LABEL[k],epoch=ep,groups=cost['queries'],rollouts=len(rewards),
                tied=ties,tied_pct=100*ties/cost['queries'],reward=average(rewards),
                request_pairs=len(dist),mean_abs_distance_pct=average(dist),
                frame_pairs=len(frames),mean_jaccard_distance_pct=average(frames))


def position_row(k,kind,round_num,values):
    a=np.asarray(values,dtype=float)
    check(np.isfinite(a).all(),'non-finite normalized positions')
    raw=len(a)
    early,late=int(sum(a<0)),int(sum(a>1))
    if kind=='frames':check(not early+late,'invalid source PTS')
    a=a[(a>=0)&(a<=1)]
    bins,_=np.histogram(a,bins=np.arange(11)/10)
    check(sum(bins)==len(a),'positions')
    return dict(method=k,label=LABEL[k],source=kind,round=round_num,n=len(a),total=raw,before_start=early,after_end=late,
                first10=int(sum(a<.1)),first20=int(sum(a<.2)),mean_position_pct=average(a*100),
                **{f'bin_{10*i}_{10*(i+1)}':int(v) for i,v in enumerate(bins)})


def obs_stats(g,k,ids,pts,loc,frame_rows):
    initial=g['initial_input']
    n0=len(initial['frame_ids'])
    D=g['duration']
    b=budget(D)
    check(len(ids)==len(pts)==b['Nadd'] and n0==b['N0'] and
          len(set(ids+initial['frame_ids']))==len(ids)+n0,(g['sample_key'],k,'frame budget or reuse'))
    a,z=g['gt']
    loc[k,'frames',0].extend(t/D for t in pts)
    frame_rows.append(dict(method=k,label=LABEL[k],sample_key=g['sample_key'],video_id=g['video_id'],
                    duration_s=D,source_fps=g['source_fps'],initial_frames=n0,added_frames=len(ids),
                    height_px=initial['hw'][0],width_px=initial['hw'][1],
                    initial_visual_tokens=initial['visual_tokens'],total_visual_tokens=g['uniform_input']['visual_tokens'],
                    added_in_gt=sum(a<=t<=z for t in pts),initial_fps=n0/D,total_fps=(n0+len(ids))/D,
                    added_ratio_pct=100*len(ids)/n0))


def test_data(manifest,fetch,tables,selected):
    by_key=defaultdict(dict)
    loc=defaultdict(list)
    stages=defaultdict(list)
    verify=defaultdict(Counter)
    samples=[s['sample_key'] for s in manifest['test']]
    for k in POLICIES:
        cost=runtime('test',k,selected[k]['epoch'])
        reps=defaultdict(Counter)
        for g in fetch('test',k):
            account(cost,g)
            key=g['sample_key']
            r=g['rollouts'][0]
            item=by_key[key]
            for b,field in [('A','initial'),('B','uniform')]:
                p=g[field]
                scored(p,g['gt'])
                if b in item:
                    check(p['interval']==item[b]['interval'] and p['iou']==item[b]['iou'],'inconsistent baseline '+key)
                item[b]=p
            item[k]=r['final']
            check(r['merged_input']['visual_tokens']==g['uniform_input']['visual_tokens'],'unequal visual budget')
            check(r['merged_input']['hw']==g['uniform_input']['hw'],'unequal resolution')
            if k!='C':
                item[k+'0']=r['images_only']
                scored(r['images_only'],g['gt'])
                repetitions(r['rounds'],reps)
            if k=='E':verdicts(g,r,verify)
            if k=='C':
                u=g['uniform_input']
                added=[j for j in range(len(u['frame_ids'])) if u['added'][j//2]]
                obs_stats(g,'B',*[ [u[f][j] for j in added] for f in ('frame_ids','source_pts')],loc,tables['frames'])
            ids,pts=[],[]
            for step,rr in enumerate(r['rounds'],1):
                obs=rr['observation']
                expected_pairs=budget(g['duration'])['K']
                check(len(obs['frame_ids'])==2*(expected_pairs//3+(step<=expected_pairs%3)),(key,'round budget'))
                ids+=obs['frame_ids']
                pts+=obs['source_pts']
                loc[k,'frames',step].extend(t/g['duration'] for t in obs['source_pts'])
                if rr.get('requested') is not None:
                    for j in [step,0]:loc[k,'requested',j].append(rr['requested']/g['duration'])
                tables['observations'].append(dict(method=k,label=LABEL[k],sample_key=key,video_id=g['video_id'],
                    round=step,duration_s=g['duration'],requested_s=rr['requested'],relative_pct=100*rr['requested']/g['duration'],
                    in_range=0<=rr['requested']<=g['duration'],added_frames=len(obs['frame_ids']),
                    first_pts_s=min(obs['source_pts']),last_pts_s=max(obs['source_pts']),
                    format_retries=sum(a['turn']==step and a['field']=='retry' for a in r.get('actions',[])),
                    policy_tokens=token_count(rr['policy_tokens']),prediction_iou=rr['prediction']['iou']))
                pred=rr.get('prediction')
                if pred is not None:stages[k,step].append(scored(pred,g['gt']))
            obs_stats(g,k,ids,pts,loc,tables['frames'])
        tables['runtime'].append(cost)
        for field,c in reps.items():
            tables['repetition'].append(dict(method=k,label=LABEL[k],field=field,eligible=c['eligible'],repeated=c['repeat']))
    for tag in ('Supported','Contradicted','Unclear','Unparsed'):
        c=verify[tag]
        tables['verification'].append(dict(verdict=tag,n=c['n'],changed=c['changed'],improved=c['improved'],
                   worse=c['worse'],same_iou=c['n']-c['improved']-c['worse'],failures=c['failures'],
                   delta_miou=c['delta_sum']/c['n'] if c['n'] else None))
    scores={k:[] for k in METHODS}
    failed=Counter()
    for s in manifest['test']:
        key=s['sample_key']
        predictions=by_key[key]
        for k in METHODS:
            p=predictions[k]
            scores[k].append(p['iou'])
            failed[k]+=int(bool(p.get('failure')))
            start,end=p.get('interval') or (None,None)
            tables['test_queries'].append(dict(sample_key=key,video_id=s['video_id'],query=s['query'],method=k,
                label=LABEL[k],iou=p['iou'],start_s=start,end_s=end,failed=bool(p.get('failure')),failure=p.get('failure'),
                reader_tokens=len(p['ids']),reader_seconds=p.get('seconds'),**{m:int(p['iou']>=t) for m,t in zip(METRICS[1:],(.3,.5,.7))}))
    tables['test'],tables['paired']=comparisons(scores,failed)
    for row in tables['test']:
        failures=Counter(p['failure'] for p in tables['test_queries'] if p['method']==row['method'])
        for cause in ('truncated','parse','nonpositive'):row[cause]=failures[cause]
        check(row['failed']==sum(row[z] for z in ('truncated','parse','nonpositive')),'unknown failure')
    for k in POLICIES:
        for j,values in [(0,scores['A']),*((j,stages[k,j]) for j in range(1,4)),(4,scores[k])]:
            if values:
                check(len(values)==len(samples),'incomplete prediction step')
                tables['rounds'].append(dict(stage=j,**summary(k,values)))
    for k in 'BCDE':
        for kind in (('requested','frames') if k!='B' else ('frames',)):
            for step in ([0,1,2,3] if k!='B' else [0]):
                tables['positions'].append(position_row(k,kind,step,loc[k,kind,step]))
    return scores


def collect(run,records,selected,manifest,labels):
    tables=defaultdict(list)
    def fetch(scope,k,ep=None):
        return groups_for(manifest,labels,records,scope,k,ep)
    for k in POLICIES:
        for ep in range(1,4):
            cost=runtime('train',k,ep)
            tables['training'].append(train_epoch(k,ep,fetch('train',k,ep),cost))
            tables['runtime'].append(cost)
        info=read(run/'training'/k/'complete.json')
        check(info['tied']==sum(t['tied'] for t in tables['training'] if t['method']==k),'tied groups '+k)
        tables['training_totals'].append(dict(method=k,label=LABEL[k],**{f:info[f] for f in ('steps','seconds','tied','peak_gib')}))
        curve=[]
        for ep in range(4):
            cost=runtime('val',k,ep)
            values=[]
            for g in fetch('val',k,ep):
                account(cost,g)
                values.append(g['rollouts'][0]['final']['iou'])
            row=summary(k,values)
            tables['validation'].append(dict(epoch=ep,selected=ep==selected[k]['epoch'],**row))
            tables['runtime'].append(cost)
            curve.append(row['mIoU'])
        check(math.isclose(curve[selected[k]['epoch']],max(curve),abs_tol=1e-9) and
              math.isclose(100*selected[k]['miou'],max(curve),abs_tol=1e-9),'nonmaximal checkpoint '+k)
    scores=test_data(manifest,fetch,tables,selected)
    gt={s:labels['test'][s]['span'][0] for s in labels['test']}
    for p in tables['test_queries']:
        p['gt_start_s'],p['gt_end_s']=gt[p['sample_key']]
    return clean(dict(tables)),scores


def inputs():
    p=COM/'split_manifest.json'
    manifest=read(p)
    check(sha(p)==read(COM/'protocol.json')['split'],'fixed split digest')
    seen=set()
    labels={}
    for key,n in [('train',256),('val',96),('test',256)]:
        samples=manifest[key]
        path=COM/'ground_truth'/(key+'.json')
        check(sha(path)==manifest['label_sha256'][key],key+' GT digest')
        labels[key]=read(path)
        seen.update(s['video_id'] for s in samples)
        check(len(samples)==n==len({s['sample_key'] for s in samples}),key+' completeness')
    check(len(seen)==608,'overlap between splits')
    return manifest,labels
