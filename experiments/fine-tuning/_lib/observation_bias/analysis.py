"""Video-level estimands. Random controls and stochastic repetitions are nested in videos."""
from .common import *
import csv,collections
import numpy as np
from voi.answers import tiou

LABEL={'real_1':'실제 영상 · 1개','real_3':'실제 영상 · 3개','real_5':'실제 영상 · 5개','real_15':'실제 영상 · 15개','real_K':'기본 설정',
       'blank_1':'빈 영상 · 1개','blank_K':'빈 영상 · 기본 개수','free_1':'형식 해제 · 1개','free_K':'형식 해제 · 기본 개수',
       'sample':'확률 표집 · 기본 개수','early_1':'초반 억제 · 1개','random_1':'무작위 억제 · 1개',
       'early_K':'초반 억제 · 기본 개수','random_K':'무작위 억제 · 기본 개수',
       'initial':'처음 2 FPS만','uniform':'전체에 고르게 추가'}
FINAL_NAME={'initial':'처음 2 FPS만','uniform':'전체에 고르게 추가','real_K':'모델이 선택','early_K':'모델 선택 · 초반 억제','random_K':'모델 선택 · 무작위 억제'}
LOC=list(LABEL)[:-2]
FINAL=['initial','uniform','real_K','early_K','random_K']
ATT=['real_1','early_1','random_1','real_K','early_K','random_K']
def variants(key):
    if key=='sample':return ['sample_'+str(i) for i in range(1,5)]
    if key.startswith('random_'):return ['random'+str(i)+'_'+key[-1] for i in range(1,4)]
    return [key]

def csvfile(name,rows):
    path=RUN/'metrics'/(name+'.csv')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader();w.writerows(rows)
    return path

def mean(xs):
    xs=[float(x) for x in xs if x is not None]
    return float(np.mean(xs)) if xs else None
def share(vals,threshold):
    return mean(x<threshold for x in vals)

def one(row,q):
    if q['error']:return {}
    m=q['mapping']; D=row['D']
    t=[z/D for z in m['seconds']]
    a=[p/D for pts in m['pair_pts'] for p in pts]
    y=dict(first=t[0],later=mean(t[1:]),avg=mean(t),p10=share(t,.1),p20=share(t,.2),
           first10=float(t[0]<.1),first20=float(t[0]<.2),later10=share(t[1:],.1),later20=share(t[1:],.2),
           pts10=share(a,.1),pts20=share(a,.2),pts_avg=mean(a),first_pts=mean(a[:2]),later_pts=mean(a[2:]),
           consecutive=mean(b-a==1 for a,b in zip(m['ticks'],m['ticks'][1:])),
           repeated=len(m['repeated'])/len(t),distance=mean(abs(x-y) for x,y in zip(m['centers'],m['seconds'])))
    if 'attention' in q:
        j=(q['region'] or 0)+1
        a=q['attention'];m=a['mass']; f=a['first_digit']
        y.update(early_share=a['visual_share'][0],token_fraction=row['regions']['fraction'],
                 first_attention=f[1][1]/f[0][1],pre=m[j][0],post=m[j][1],removed=m[j][0]-m[j][1],
                 visual_mass=m[0][1])
    return y

def collect(rows,labels):
    point=[]; request=[]; video=[]; diversity=[]; scores=[]; full=[]; answers=[]
    track=collections.defaultdict(list);positions=collections.defaultdict(lambda:collections.defaultdict(list))
    for r in rows:
        key=r['sample_key'];D=r['D'];gt=labels[key];r['gt']=gt
        cs=r['conditions']; s=dict(sample_key=key,video_id=r['video_id'],duration=D,K=r['K'])
        sets=[set(sum(cs[n]['mapping']['requested_pairs'],[])) for n in variants('sample')]
        jac=[len(a&b)/len(a|b) for a,b in itertools.combinations(sets,2)]
        diversity.append(dict(s,unique_sets=len(set(map(frozenset,sets))),jaccard=mean(jac),**{'pair_'+str(i):v for i,v in enumerate(jac)}))
        for name in LOC:
            reps=[]
            for sub in variants(name):
                q=cs[sub];m=q['mapping'];values=one(r,q)
                point.append(dict(s,condition=sub,requests=q['k'],raw=q['text'],error=q['error'],**values))
                if not m:continue
                reps.append(values)
                order=m['chronological_request_indices']
                for j,(tick,pair,pts,c) in enumerate(zip(m['ticks'],m['requested_pairs'],m['pair_pts'],m['centers'])):
                    request.append(dict(s,condition=sub,ordinal=j+1,first=int(j==0),tick=tick,seconds=tick/10,relative=tick/10/D,
                        repeated=int(j in m['repeated']),chronological_rank=order.index(j)+1,id1=pair[0],id2=pair[1],
                        pts1=pts[0],pts2=pts[1],center=c,abs_error=abs(tick/10-c)))
                    positions[name][j+1].append(tick/10/D)
                track[name].append((np.array(m['seconds'])/D,np.array(m['pair_pts']).ravel()/D))
            video.append(dict(s,condition=name,valid=int(bool(reps)),**{k:mean(z[k] for z in reps) for k in reps[0]} if reps else {}))
        for name in FINAL:
            group=[]
            for sub in variants(name):
                out=r['initial'] if sub=='initial' else r['finals'][sub]['answer']
                val=tiou(out,gt)
                assert 0<=val<=1
                group.append(val)
                a=dict(s,condition=sub,gt_start=gt[0],gt_end=gt[1],answer=out['answer'],failure=out['failure'],tiou=val)
                if sub!='initial':
                    obs=r['finals'][sub]
                    extra=[t for j,t in enumerate(obs['source_pts']) if obs['added'][j//2]]
                    assert len(extra)==2*r['K']
                    a.update(added=len(extra),in_gt=sum(gt[0]<=t<=gt[1] for t in extra),pts10=share([x/D for x in extra],.1),
                             pts20=share([x/D for x in extra],.2),fps=len(obs['frame_ids'])/D)
                    obs['iou']=val
                else:r['initial']['iou']=val
                answers.append(a)
            scores.append(dict(s,condition=name,miou=mean(group),**{'r0'+str(t):mean(x>=t/10 for x in group) for t in [3,5,7]}))
    bins=np.linspace(0,1,11)
    summary={};series={}; totals=[]
    for name in LOC:
        valid=[z for z in video if z['condition']==name and z['valid']]
        a=dict(condition=name,label=LABEL[name],valid=len(valid),invalid=len(rows)-len(valid))
        a.update({k:mean(z[k] for z in valid) for k in list(valid[0])[6:]} if valid else {})
        if valid:
            for i,prefix in enumerate(['req','pts']):
                raw=np.concatenate([v[i] for v in track[name]])
                hist=np.histogram(raw,bins)[0]
                a.update({prefix+'_count':len(raw),prefix+'_pooled10':share(raw,.1),prefix+'_pooled20':share(raw,.2)})
                for j,num in enumerate(hist):totals.append(dict(condition=name,type=prefix,start_pct=10*j,count=int(num),pct=float(num/len(raw)*100)))
            series[name]=[dict(condition=name,ordinal=j,n=len(x),td=mean(x)) for j,x in sorted(positions[name].items())]
        summary[name]=a
    final={n:dict(condition=n,label=FINAL_NAME[n],**{k:mean(v[k] for v in scores if v['condition']==n) for k in ['miou','r03','r05','r07']}) for n in FINAL}
    diffs=[]; contrasts={}
    def pair(a,b,keys,source):
        d={x['sample_key']:x for x in source if x['condition']==b}
        for k in keys:
            v=np.array([x[k]-d[x['sample_key']][k] for x in source if x['condition']==a and x.get(k)!=None and d[x['sample_key']].get(k)!=None])
            if not len(v):continue
            ix=np.random.default_rng(42).integers(len(v),size=(2000,len(v)))
            lo,hi=np.percentile(v[ix].mean(1),[2.5,97.5])
            z=dict(left=a,right=b,metric=k,n=len(v),diff=float(v.mean()),lo=float(lo),hi=float(hi),
                   up=int((v>1e-10).sum()),down=int((v< -1e-10).sum()),tie=int((abs(v)<=1e-10).sum()))
            diffs.append(z);contrasts[a+'-'+b+'-'+k]=z
    for a,b in [('early_K','random_K'),('early_1','random_1'),('early_K','real_K'),('random_K','real_K'),('early_1','real_1'),('random_1','real_1'),
                ('real_K','real_1'),('blank_1','real_1'),('blank_K','real_K'),('free_1','real_1'),('free_K','real_K'),('sample','real_K')]:
        pair(a,b,['p10','p20','first','first20','pts10','pts20','avg','early_share','removed'],video)
    for a,b in [('early_K','random_K'),('early_K','real_K'),('random_K','real_K'),('real_K','uniform'),('early_K','uniform'),('uniform','initial')]:
        pair(a,b,['miou','r03','r05','r07'],scores)
    metrics=dict(summary=summary,final=final,contrasts=contrasts,unique=mean(x['unique_sets'] for x in diversity),jaccard=mean(x['jaccard'] for x in diversity))
    return metrics,dict(conditions=list(summary.values()),per_video=video,raw_lists=point,requests=request,diversity=diversity,
        grounding=answers,scores=scores,performance=list(final.values()),contrasts=diffs,distribution=totals,ordinal=sum(series.values(),[]))
