"""GT-free first-divergence sampling, proposal selection and continuous-time evaluation."""
import hashlib
import itertools
import math
import random
from collections import defaultdict
from deterministic_rollout300_report import overlap


def seed(key,*identity):
    text='|'.join(map(str,(42,key,*identity)))
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8],'big') & ((1<<53)-1)


def choose(key,candidates,k):
    """Sample the tail once, retaining both design and individual masses."""
    assert k>=1
    fixed,tail=(candidates,[]) if len(candidates)<=k else (candidates[:k-1],candidates[k-1:])
    residual=math.fsum(r['probability'] for r in tail)
    selected=[dict(id=r['id'],probability=r['probability'],weight=r['probability'],residual=False) for r in fixed]
    s=seed(key,'tail',k)
    if tail:
        assert residual>0
        item=random.Random(s).choices(tail,[r['probability'] for r in tail],k=1)[0]
        selected.append(dict(id=item['id'],probability=item['probability'],weight=residual,residual=True))
    assert len(set(r['id'] for r in selected))==min(k,len(candidates))
    return dict(selected=selected,fixed_mass=math.fsum(r['probability'] for r in fixed),
                residual_mass=residual,residual_seed=s)


def continuous(greedy,valid,duration):
    """Endpoint partition of [0, duration]. No clipping of intervals for scoring."""
    if greedy is None:return []
    cuts={0.,duration}
    for a,b in [greedy]+[v for v,w in valid]:
        cuts.update(t for t in (a,b) if 0<t<duration)
    cuts=sorted(cuts)
    out=[]
    for a,b in zip(cuts,cuts[1:]):
        # All intervals are half-open. The value is constant across the segment.
        has=greedy[0]<=a<greedy[1]
        out.append([a,b,math.fsum(w for (s,e),w in valid if has!=(s<=a<e))])
    return out


def complete(choice,branches,greedy,duration):
    """Rank proposals with B, never with inverse-sampling correction."""
    by_span=defaultdict(list)
    invalid=[];valid=[]
    for sel in choice['selected']:
        b=branches[sel['id']]
        if b['failure']:
            invalid.append(sel['weight'])
        else:
            by_span[tuple(b['interval'])].append(sel)
            valid.append((b['interval'],sel['weight']))
    history=[greedy] if greedy is not None else []
    selection=[]
    for _ in range(2):
        ranking=[]
        for pair,items in by_span.items():
            interval=list(pair)
            if interval in history:continue
            mass=math.fsum(r['probability'] for r in items)
            sim=max((overlap(interval,old) for old in history),default=0.)
            score=mass*(1-sim)
            if score>0:
                ranking.append(dict(interval=interval,score=score,mass=mass,max_iou=sim,
                                    branch_ids=[r['id'] for r in items]))
        if not ranking:break
        ranking.sort(key=lambda r:(-r['score'],r['interval']))
        history.append(ranking[0]['interval'])
        selection.append(dict(**ranking[0],ranking=ranking))
    intervals=[list(pair) for pair in by_span]
    invalid_mass=math.fsum(invalid)
    residual=math.fsum(w for _,w in valid)+invalid_mass-choice['fixed_mass']-choice['residual_mass']
    assert abs(residual)<1e-10
    return dict(**choice,selection=selection,proposals=[s['interval'] for s in selection],
                disagreement=continuous(greedy,valid,duration),intervals=intervals,
                valid_count=len(valid),invalid_mass=invalid_mass,
                duplicate_rate=(len(valid)-len(intervals))/len(valid) if valid else None)


def distance_control(positive,negative):
    """Compare at exactly matched distances from the nearest predicted endpoint.

    Each interval is split at the closest-boundary switch. Its map to distance
    from that boundary has derivative ±1. Integrate pointwise conditional mean
    differences on the common distance support, weighted by matched duration.
    """
    edges=sorted({t for group in (positive,negative) for _,_,a,b in group for t in (a,b)})
    total=effect=0.
    for x,y in zip(edges,edges[1:]):
        p,n=([d for d,_,a,b in group if a<=x<b] for group in (positive,negative))
        if not p or not n:continue
        mass=min(len(p),len(n))*(y-x)
        total+=mass
        effect+=mass*(math.fsum(p)/len(p)-math.fsum(n)/len(n))
    return (effect/total if total else None),total


def summarize_time(greedy,gt,trace):
    groups={k:[] for k in ('TP','FP','FN','TN')}
    if greedy is not None:
        def distance(t):return min(abs(t-q) for q in greedy)
        for a,b,d in trace:
            edges=sorted({a,b}|{t for t in (*gt,*greedy,sum(greedy)/2) if a<t<b})
            for left,right in zip(edges,edges[1:]):
                hit=greedy[0]<=left<greedy[1]
                truth=gt[0]<=left<gt[1]
                region=('T' if hit==truth else 'F')+('P' if hit else 'N')
                x,y=sorted([distance(left),distance(right)])
                groups[region].append((d,right-left,x,y))
    seconds={k:math.fsum(w for d,w,*_ in group) for k,group in groups.items()}
    means={k:math.fsum(d*w for d,w,*_ in v)/seconds[k] if v else None for k,v in groups.items()}
    excluded={}
    result=dict(seconds=seconds,means=means,excluded=excluded)
    for code,pos,neg in [('fp_tp','FP','TP'),('fn_tn','FN','TN')]:
        p,n=groups[pos],groups[neg]
        if not (p and n):
            reason='missing_'+('_'.join(k for k in (pos,neg) if not groups[k])) if greedy is not None else 'invalid_greedy'
            for suffix in ('','_auc','_controlled'):
                result[code+suffix]=None
                excluded[code+suffix]=reason
            result[code+'_matched_seconds']=0.
            continue
        result[code]=means[pos]-means[neg]
        result[code+'_auc']=math.fsum(pw*nw*(1 if pv>nv else .5 if pv==nv else 0)
            for pv,pw,*_ in p for nv,nw,*_ in n)/(seconds[pos]*seconds[neg])
        effect,w=distance_control(p,n)
        result[code+'_controlled']=effect
        result[code+'_matched_seconds']=w
        if not w:excluded[code+'_controlled']='disjoint_distance_support'
    return result


def analyze(row,gt):
    """Only point of annotation access. Every result is per-query, never pooled over seconds."""
    out={}
    greedy=None if row['initial']['failure'] else row['initial']['interval']
    initial_iou=overlap(greedy,gt) if greedy is not None else 0.
    for k,c in row['conditions'].items():
        z=dict(initial_iou=initial_iou,unique_intervals=len(c['intervals']),branches=len(c['selected']),
               **{a:c[a] for a in ('fixed_mass','residual_mass','invalid_mass','valid_count','duplicate_rate')})
        for tag,iv in [('all',c['intervals']),('1',c['proposals'][:1]),('2',c['proposals'][:2])]:
            best=max((overlap(s,gt) for s in iv),default=0.)
            z['recall_'+tag]=best
            z['oracle_'+tag]=max(best,initial_iou)
            z['gain_'+tag]=max(0.,best-initial_iou)
            spans=([greedy] if greedy else [])+iv
            pw=[overlap(a,b) for a,b in itertools.combinations(spans,2)]
            z['pairwise_'+tag]=math.fsum(pw)/len(pw) if pw else None
        z['miss_gt']=z['recall_all']==0
        z['miss_gt_including_greedy']=z['oracle_all']==0
        z.update(summarize_time(greedy if row.get('supported',True) else None,gt,c['disagreement']))
        out[k]=z
    return out


def self_test():
    # Residual mass differs from the sampled branch's B and must not change ranking.
    fixed=[dict(id=str(i),probability=p,weight=p,residual=False) for i,p in enumerate([.35,.15,.08,.04])]
    choice=dict(fixed_mass=.62,residual_mass=.28,selected=fixed+[dict(id='4',probability=.08,weight=.28,residual=True)])
    intervals=[[1.,3.],[6.,9.],[6.,9.],None,[3.,4.]]
    branches={str(i):dict(interval=z,failure=None if z else 'parse') for i,z in enumerate(intervals)}
    c=complete(choice,branches,[1.,3.],8.)
    assert c['proposals']==[[6.,9.],[3.,4.]] and abs(c['selection'][0]['mass']-.23)<1e-10
    assert c['invalid_mass']==.04 and c['duplicate_rate']==.25
    assert c['disagreement'][-1][:2]==[6.,8.] and abs(c['disagreement'][1][2]-.51)<1e-10
    scan=summarize_time([1.,3.],[2.,4.],[[0.,1.,.1],[1.,2.,.8],[2.,3.,.2],[3.,4.,.9],[4.,5.,.1]])
    assert scan['fp_tp_auc']==scan['fn_tn_auc']==1 and abs(scan['fp_tp_controlled']-.6)<1e-10
    assert abs(scan['fn_tn_controlled']-.8)<1e-10
    return dict(duplicate_mass=True,residual_weight=True,invalid_weight=True,endpoint_partition=True,distance_match=True)
