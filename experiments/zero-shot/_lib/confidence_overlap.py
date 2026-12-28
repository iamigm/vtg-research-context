"""Confidence and overlap from immutable full and deterministic pilot traces."""
from pathlib import Path
import json, hashlib, os, math, re, sys
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from token_uncertainty_metrics import entropy_top30

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / 'artifacts/runs'
ART = RUNS / 'uncertainty/token_analysis'
RES = ROOT / 'results/uncertainty/token_analysis'
FULL, PILOT = 'full/9404', 'pilot/900'
DET = RUNS / 'rollout/deterministic/pilot/900'
NAME = 'confidence_error'
MODELS = {'qwen3':'Qwen3-VL-8B-Instruct','qwen25':'Qwen2.5-VL-7B-Instruct'}
KEY = ['model','sample_key']
MEASURES = ['confidence','mean_conf','start_conf','end_conf','first_start','incl_tenths']
SEED = 42
REPS = 1000
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def write(p, content):
    p.parent.mkdir(exist_ok=True, parents=True)
    if not p.exists() or p.read_text()!=content:
        tmp=p.with_suffix(p.suffix+'.tmp')
        tmp.write_text(content)
        tmp.replace(p)

def dump(p, x):
    write(p,json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+'\n')

def full_data():
    d=ART/FULL
    src=[d/'inputs/samples.json',d/'digit_correctness/metrics/per_step.csv',d/'digit_correctness/metrics/per_endpoint.csv',
         d/'top30_renormalized/metrics/per_query.csv',d/'top30_renormalized/metrics/per_step.csv.gz',
         d/'configs/qwen3_shard0.json',d/'configs/qwen25_shard0.json']
    samples=json.loads(src[0].read_text())
    meta=pd.DataFrame([dict(sample_key=x['sample_key'],dataset=x['dataset'],video=x['video_path'],duration=x['duration'],
                       gs=x['span'][0][0],ge=x['span'][0][1]) for x in samples]).set_index('sample_key')
    assert len(meta)==9404 and meta.index.is_unique
    ep=pd.read_csv(src[2]).set_index(KEY)
    ep_s,ep_e=(ep[ep.endpoint==side] for side in ('start','end'))
    q=ep_s[['joint_iou']].rename(columns={'joint_iou':'iou'}).join(meta,on='sample_key')
    q['s_raw']=ep_s.prediction
    q['e_raw']=ep_e.prediction
    q['s']=q.s_raw.round()
    q['e']=q.e_raw.round()
    assert q.index.is_unique and q.gs.eq(ep_s['gt']).all() and q['ge'].eq(ep_e['gt']).all()
    assert q.index.get_level_values(0).value_counts().to_dict()=={'qwen25':9404,'qwen3':9187}
    all_q=pd.read_csv(src[3]).set_index(KEY)
    assert len(all_q)==18808 and np.allclose(q.iou,all_q.loc[q.index,'iou'])
    cols=KEY+['endpoint','ar_step','numeric','role','entropy','previous_correct','first_error']
    s=pd.read_csv(src[1],usecols=cols)
    s=s.loc[s.numeric].sort_values(KEY+['ar_step'])
    assert set(s.role)=={'ones','tens','hundreds','tenths'}
    check=pd.read_csv(src[4],usecols=KEY+['step','mode','top30_entropy_nats'])
    ch=check[check['mode']=='raw'].set_index(KEY+['step'])
    np.testing.assert_allclose(ch.loc[s.set_index(KEY+['ar_step']).index,'top30_entropy_nats'],s.entropy,atol=1e-9)
    s['c']=1-s.entropy/math.log(30)
    q['incl_tenths']=s.groupby(KEY).c.min()
    s=s[s.role!='tenths'].copy()
    group=s.groupby(KEY).c
    q['confidence']=group.min()
    q['mean_conf']=group.mean()
    q['first_start']=s[s.endpoint=='start'].groupby(KEY).c.first()
    for side in ('start','end'):
        q[side+'_conf']=s[s.endpoint==side].groupby(KEY).c.min()
    assert len(s)==71074 and np.allclose(q.confidence,np.minimum(q.start_conf,q.end_conf))
    return q.reset_index(),s[s.previous_correct],{str(p.relative_to(ROOT)):sha(p) for p in src}

def pilot_data():
    path=DET/'metadata/source_records.json'
    ref=DET/'oracle_diversity/metrics/per_query.json'
    src=json.loads(path.read_text())
    orig=json.loads(ref.read_text())
    assert len(orig)==len(src)==900
    recs=[]
    traceref=hashlib.sha256()
    for info,old in zip(src,orig):
        k=old['sample_key']
        raw=DET/'rollouts'/f'{k}.json'
        assert raw.name==Path(info['path']).name and sha(raw)==info['sha256']==old['source_sha256']
        obj=json.loads(raw.read_text())
        sample=obj['sample']
        g=obj['result']['candidates'][0]
        idx=(DET/'token_traces'/k/'index.json').read_bytes()
        traceref.update(hashlib.sha256(idx).digest())
        t=json.loads(idx)
        assert t['validation']['passed'] and t['raw_record_sha256']==info['sha256']
        assert sample['sample_key']==k and g['index']==1 and not g['branch'] and g['stopped_on_eos'] and g['parsed']['positive']
        parts=[]
        for site in g['branch_sites']:
            role=site['roles'][0]
            if '10^' not in role:continue
            j=site['position']
            n=t['nodes'][t['candidates']['1']['nodes'][j]]
            assert n['prefix_ids']==g['ids'][:j] and len(n['top'])==30
            parts.append((j,role,1-entropy_top30({'top30':n['top']})/math.log(30)))
        ints=[x for x in sorted(parts) if '^-' not in x[1]]
        start=[v for j,r,v in ints if r.startswith('start.')]
        end=[v for j,r,v in ints if r.startswith('end.')]
        gs,ge=sample['span'][0]
        s,e=g['parsed']['start'],g['parsed']['end']
        recs.append(dict(sample_key=k,dataset=sample['dataset'],model='qwen3',video=sample['video_path'],duration=sample['duration'],
                         gs=gs,ge=ge,s=s,e=e,s_raw=s,e_raw=e,iou=old['budgets']['1']['greedy_iou'],
                         confidence=min(start+end),mean_conf=float(np.mean(start+end)),start_conf=min(start),end_conf=min(end),
                         first_start=start[0],incl_tenths=min(v for j,r,v in parts)))
    return pd.DataFrame(recs),None,{str(p.relative_to(ROOT)):sha(p) for p in (path,ref)}|{'trace_index_ordered_sha256':traceref.hexdigest()}

def iou(q,s,e):
    inter=(np.minimum(e,q['ge'])-np.maximum(s,q.gs)).clip(lower=0)
    return inter/(np.maximum(e,q['ge'])-np.minimum(s,q.gs))

def prepare(q):
    q=q.copy().reset_index(drop=True)
    assert q.sample_key.is_unique and (q[MEASURES].min().min()>=0) and (q[MEASURES].max().max()<=1)
    assert q[MEASURES].notna().all().all() and (q['ge']>q.gs).all() and (q.duration>0).all()
    np.testing.assert_allclose(q.iou,iou(q,q.s,q.e),atol=1e-10)
    q['length']=q['ge']-q.gs
    q['ratio']=q.length/q.duration
    q['invalid']=q.e<=q.s
    q['mae']=((q.s-q.gs).abs()+(q.e-q['ge']).abs())/2
    q['worst']=np.maximum((q.s-q.gs).abs(),(q.e-q['ge']).abs())
    q['miss']=q.iou<.5
    q['zero']=q.iou==0
    q['cat']=np.select([q.zero,q.iou<.3,q.iou<.5,q.iou<.7],[0,1,2,3],default=4)
    q['continuous']=iou(q,q.s_raw,q.e_raw)
    q['tol_fail']=q.miss & ((q.worst>1)|q.invalid)
    q['q']=pd.qcut(q.confidence,5,labels=False)
    assert (q.groupby('q').confidence.max().values[:-1]<q.groupby('q').confidence.min().values[1:]).all()
    return q

def stratum(q,scope):
    if scope==FULL:
        cuts=[1,2,4,8,16,32]
        g=np.searchsorted(cuts,q.length)
        g=np.where(q.dataset.str.startswith('charades'),np.minimum(g,5),g)
    else:
        cuts=[8]
        g=np.searchsorted(cuts,q.length)
    return q.dataset+'_'+pd.Series(g,index=q.index).astype(str)

def groups(q,scope):
    q['stratum']=stratum(q,scope)
    return pd.crosstab(q.stratum,q.q)

def auc(c,err):
    y=np.asarray(err,bool)
    n=int(y.sum())
    if n==0 or n==len(y):return None
    return float((rankdata(-np.asarray(c))[y].sum()-n*(n+1)/2)/(n*(len(y)-n)))

def direct_weights(q,keys):
    # Each quintile is weighted to the same distribution of reference cells.
    w=q.groupby(keys,observed=True).q.transform('size')/len(q)/q.groupby(keys+['q'],observed=True).q.transform('size')
    np.testing.assert_allclose(w.groupby(q.q).sum().values,np.ones(5))
    return w

def rates(x, w):
    w=np.asarray(w,float)
    w=w/w.sum()
    mean=lambda a:float(w@np.asarray(a,float))
    shares=np.bincount(x.cat,weights=w,minlength=5)
    assert np.isclose(shares[:3].sum(),mean(x.miss)) and np.isclose(shares.sum(),1)
    return dict(n=len(x),low=float(x.confidence.min()),high=float(x.confidence.max()),
                overlap=shares.tolist(),error=mean(x.miss),ci=None,mae=mean(x.mae),miou=mean(x.iou),invalid=mean(x.invalid),
                tol_error=mean(x.tol_fail),cont_error=mean(x.continuous<.5),gt_seconds=mean(x.length),
                mae2=mean(x.worst>2),short=mean(x.length<=2))

def by_q(q,adj=True):
    return [rates(g,g.w if adj else np.ones(len(g))) for i,g in q.groupby('q')]

def bootstrap(q,adjusted):
    # Positive multiplier weights preserve sparse cells. Bins and target mix stay fixed.
    v,video=pd.factorize(q.video)
    s,strata=pd.factorize(q.stratum)
    mix=np.bincount(s)/len(q)
    group=s*5+q.q.to_numpy()
    rng=np.random.default_rng(SEED)
    draws=np.empty((REPS,5,2))
    for r in range(REPS):
        w=rng.exponential(size=len(video))[v]
        den=np.bincount(group,weights=w)
        for j,score in enumerate((q.miss,q.zero)):
            rate=np.bincount(group,weights=w*score.to_numpy())/den
            draws[r,:,j]=mix@rate.reshape(-1,5)
    ci=lambda z:np.quantile(z,[.025,.975],axis=0).tolist()
    for j,item in enumerate(adjusted):
        item['ci']=ci(draws[:,j,0])
        item['zero_ci']=ci(draws[:,j,1])
    return [ci(draws[:,4,j]-draws[:,0,j]) for j in range(2)]

def token_stats(steps):
    if steps is None:return None
    out={}
    for side,x in [('all',steps),('start',steps[steps.endpoint=='start']),('end',steps[steps.endpoint=='end'])]:
        b=pd.cut(x.c,[-np.inf,.6,.7,.8,.9,np.inf],right=False,labels=False)
        out[side]=dict(n=len(x),errors=int(x.first_error.sum()),auc=auc(x.c,x.first_error),
                       bins=[[len(y),int(y.first_error.sum())] for _,y in x.groupby(b)])
        assert len(out[side]['bins'])==5
    return out

def analyze(q,scope,model,steps):
    counts=groups(q,scope)
    assert counts.min().min()>0
    q['w']=direct_weights(q,['stratum'])
    tab=pd.crosstab(q.stratum,q.q,values=q.w,aggfunc='sum')
    np.testing.assert_allclose(tab.to_numpy(),np.repeat((counts.sum(axis=1)/len(q)).to_numpy()[:,None],5,axis=1))
    adj=by_q(q)
    raw=by_q(q,False)
    diff_ci=bootstrap(q,adj)
    exact=q[q.groupby(['dataset','length']).q.transform('nunique')==5].copy()
    exact['w']=direct_weights(exact,['dataset','length'])
    strict=by_q(exact)
    np.testing.assert_allclose([x['gt_seconds'] for x in strict],exact.length.mean())
    # Stratified metrics, absolute error and zero IoU are tested separately.
    metrics={col:[auc(q[col],q.miss),auc(q[col],q.zero)] for col in MEASURES}
    tok=token_stats(steps)
    if tok:
        n,e,a={'qwen3':(29814,11516,.74193449),'qwen25':(29334,13626,.67570225)}[model]
        assert tok['all']['n']==n and tok['all']['errors']==e and abs(tok['all']['auc']-a)<1e-7
    stratified={}
    for field in ['dataset','stratum']:
        stratified[field]={key:by_q(sub) for key,sub in q.groupby(field)}
    return dict(scope=scope,model=model,n=len(q),videos=int(q.video.nunique()),invalid=int(q.invalid.sum()),raw=raw,
                adjusted=adj,delta_ci=diff_ci,counts={k:[int(v) for v in row] for k,row in counts.iterrows()},
                strict=strict,strict_n=len(exact),signals=metrics,tokens=tok,**stratified)

def compute():
    for scope,loader in [(FULL,full_data),(PILOT,pilot_data)]:
        src,steps,files=loader()
        out=ART/scope/NAME
        saved={}
        rows=[]
        for model in ('qwen3','qwen25'):
            subset=src[src.model==model]
            if not len(subset):continue
            q=prepare(subset)
            r=analyze(q,scope,model,None if steps is None else steps[steps.model==model])
            print(scope,model,r['strict_n'],min(min(h) for h in r['counts'].values()),r['signals'],flush=True)
            for a,b in zip(r['adjusted'],r['raw']):
                print([round(i*100,2) for i in a['overlap']], 'error',round(a['error']*100,2), 'raw',round(b['error']*100,2),'mae',round(a['mae'],2),'tol',round(a['tol_error'],4),flush=True)
            print('CI',r['delta_ci'],'exact', [round(i['error'],4) for i in r['strict']],flush=True)
            saved[model]=r
            rows.append(q[KEY+['dataset','length','stratum','q','w','cat','iou','mae','invalid','worst','duration','ratio','continuous']+MEASURES])
        dump(out/'metrics/summary.json',saved)
        frame=pd.concat(rows,ignore_index=True)
        frame['q']+=1
        write(out/'metrics/per_query.csv',frame.to_csv(index=False,float_format='%.15g'))
        dump(out/'metadata/sources.json',dict(scope=scope,sha256=files,confidence='1 - max(raw H30 over integer digits) / ln(30)',
             confidence_bins='global quintiles within each scope and model',seed=SEED,replicates=REPS,
             resampling='Exp(1) multiplier per video, fixed confidence cuts and stratum proportions',
             score='original rounded' if scope==FULL else 'original continuous',python=sys.version.split()[0],numpy=np.__version__,pandas=pd.__version__))
def pct(x):
    return f'{100*x:.1f}%'
def pp(x):
    return f'{100*x:+.1f}pp'
def bounds(a):
    return '–'.join(pct(x) for x in a)
def table(header,rows):
    rows=list(rows)
    assert all(len(r)==len(header) for r in rows)
    return ['| '+' | '.join(map(str,r))+' |' for r in [header,['---']+['---:']*(len(header)-1),*rows]]+['']

def performance(x):
    return [x.iou.mean(),*(x.iou.ge(y).mean() for y in (.3,.5,.7))]

def appendix_strata(x):
    def count(d):
        n=len(d)
        return str(n)+('†' if 0<n<20 else '')
    def value(d,j):
        return (pct(performance(d)[j])+' ('+count(d)+')') if len(d) else '— (0)'
    def slice_rows(d):
        return [count(d),*map(pct,performance(d))] if len(d) else ['0']+['—']*4
    def slices(field,cutoffs):
        b=pd.cut(x[field],[0,*cutoffs,np.inf],right=False,labels=False)
        assert b.notna().all()
        return [x[b==i] for i in range(len(cutoffs)+1)]
    vl=['<30','30–60','60–120','120–180','≥180']
    rl=['<5%','5–10%','10–20%','20–40%','≥40%']
    a=slices('duration',[30,60,120,180])
    b=slices('ratio',[.05,.1,.2,.4])
    names=['mIoU','R@.3','R@.5','R@.7']
    out=['### 영상 길이와 GT 비율별 원래 성능','',
         '길이 단위는 초다. GT 비율은 GT 길이 ÷ 영상 길이다. 각 범위는 하한을 포함하고 상한을 제외한다. 괄호 안은 query 수이며 †는 20개 미만, —는 빈 칸이다. 아래 표는 보정 전이다.','']
    for title,nms,sets in [('영상 길이',vl,a),('GT 비율',rl,b)]:
        out+=table([title,'n',*names],[[name,*slice_rows(d)] for name,d in zip(nms,sets)])
    cells=[[u.loc[u.index.intersection(v.index)] for v in b] for u in a]
    assert sum(len(c) for row in cells for c in row)==len(x)
    for i,nm in enumerate(names):
        out+=['#### '+nm+' · 영상 길이 × GT 비율','']
        out+=table(['초 / 비율',*rl],[[label,*[value(d,i) for d in row]] for label,row in zip(vl,cells)])
    return out

def len_label(scope,key):
    ds,i=key.rsplit('_',1)
    if scope==PILOT:return ['≤8','>8'][int(i)]
    if ds.startswith('charades') and i=='5':return '>16'
    return ['1','2','3–4','5–8','9–16','17–32','>32'][int(i)]

def appendix_model(scope,r,x):
    lines=['## '+MODELS[r['model']],'',
           '### 보정과 동일 초 길이 비교','',
           'Q1부터 Q5까지 confidence 순서로 나눴다. GT 길이와 dataset을 동시에 보정한 결과와 두 조건을 더 엄격하게 맞춘 결과를 비교한다. 보정 전후 분위 경계는 동일하다.','',
           f'동일 초 비교는 모든 분위에 관측이 있는 dataset × 정확한 GT 길이만 남겨 이 부분집합의 구성비로 다시 보정한다. 분석 대상은 {r["strict_n"]:,}/{r["n"]:,}개다. 표본 구성이 달라질 수 있다. '
           '1초 허용은 유효한 예측의 두 경계가 각각 GT에서 1초 이내면 IoU가 낮아도 성공으로 처리한다. 허용 폭은 민감도 분석용이다. '
           '연속 시간은 반올림 전 시각을 사용한다. MAE는 query마다 (시작 절대오차 + 종료 절대오차) ÷ 2를 계산한 초 단위 평균이다.','']
    lines+=table(['분위','원래 오답률','보정 오답률','동일 초 보정','1초 허용 보정','연속 시간 보정','보정 MAE (초)'],
         [[i,pct(b['error']),pct(a['error']),pct(c['error']),pct(a['tol_error']),pct(a['cont_error']),f"{a['mae']:.2f}"]
          for i,(b,a,c) in enumerate(zip(r['raw'],r['adjusted'],r['strict']),1)])
    lines+=['### GT 길이별 오답률과 1초 허용 효과','',
            '아래 비교는 각 길이 범위 안에서 전체 표본의 dataset × 길이 층 구성비를 다시 적용했다. 각 칸은 보정 오답률 / 양쪽 1초 허용 시 보정 오답률이다. Q1–Q5는 모든 길이를 합쳐 정한 원래 분위다.','']
    bands=[('1–2초',x.length<=2),('3–8초',x.length.between(3,8))] if scope==FULL else [('8초 이하',x.length<=8)]
    bands.append(('8초 초과',x.length>8))
    rows=[]
    for nm,mask in bands:
        vals=[]
        for i,g in x[mask].groupby('q'):
            err=np.average(g.iou<.5,weights=g.w)
            grace=np.average((g.iou<.5)&((g.worst>1)|g.invalid),weights=g.w)
            vals.append(f'{pct(err)} / {pct(grace)}')
        rows.append([nm,int(mask.sum()),*vals])
    lines+=table(['GT 길이','n','Q1','Q2','Q3','Q4','Q5'],rows)
    lines+=['### Confidence별 실제 관측 수와 보정 성능','',
            '처음 다섯 수치 열은 원래 query 수다. mIoU는 query별 IoU 평균이며 R@τ는 IoU ≥ τ인 비율이다. 성능이 높을수록 좋다. Δ는 Q5에서 Q1을 뺀 차이다.','']
    lines+=table(['분위','0','(0, .3)','[.3, .5)','[.5, .7)','[.7, 1]','무효 (0에 포함)'],
        [[i,*np.bincount(d.cat,minlength=5),int(d.invalid.sum())] for i,d in x.groupby('q')])
    perf=[[a['miou'],sum(a['overlap'][2:]),1-a['error'],a['overlap'][4]] for a in r['adjusted']]
    lines+=table(['보정','mIoU','R@.3','R@.5','R@.7'],[[i,*map(pct,l)] for i,l in enumerate(perf,1)]+[['Δ Q5−Q1',*map(pp,np.array(perf[-1])-perf[0])]])
    lines+=['### 길이가 같은 조건에서의 오답률','',
            '각 칸은 IoU < 0.5 비율과 원래 query 수다. †는 20개 미만이다. 각 dataset 합계 행에서는 해당 dataset 내 GT 길이 분포를 고정했다.','']
    hdr=['GT 길이 (초)','Q1','Q2','Q3','Q4','Q5']
    for ds,totals in r['dataset'].items():
        lines+=['#### '+ds,'']
        rows=[]
        for key,items in r['stratum'].items():
            if key.rsplit('_',1)[0]!=ds:continue
            rows.append([len_label(scope,key),*[f"{pct(t['error'])} ({t['n']})"+('†' if t['n']<20 else '') for t in items]])
        lines+=table(hdr,rows+[['보정 합계',*[pct(t['error']) for t in totals]]])
    lines+=['### Confidence 정의에 따른 오류 구분력','',
            'AUROC는 오답이 정답보다 더 낮은 confidence를 가질 확률에 동률의 절반을 더한 값이다. 0.5는 무작위 순위 수준이다. 두 열은 각각 IoU < 0.5와 IoU = 0을 양성으로 둔 보정 전 결과다. 같은 표본의 사후 비교이므로 다른 표본에서의 성능을 보장하지 않는다.','']
    labels=['정수부 최솟값 (주 분석)','정수부 평균','start 정수부 최솟값','end 정수부 최솟값','start 첫 숫자','소수 포함 최솟값']
    lines+=table(['사용한 token confidence','IoU < 0.5','IoU = 0'],[[k,*[f'{v:.3f}' for v in r['signals'][s]]] for k,s in zip(labels,MEASURES)])
    if r['tokens']:
        lines+=['### 정수부 숫자의 최초 오류율','',
                '정답 시각으로 완성할 수 있는 prefix의 정수부 숫자만 센다. 각 endpoint에서 선택 직후 처음으로 정답 가능성이 사라지면 오류다. 소수부·서식·이미 틀린 이후는 제외한다. 각 칸은 최초 오류 수 / 해당 step 수와 그 비율이다. start와 end는 독립적으로 판정한다. end의 시작 prefix에는 틀린 start가 들어갈 수도 있다. 이 표는 구간별 오답률과 별도다.','']
        rows=[]
        for i,nm in enumerate(['<0.6','[0.6, 0.7)','[0.7, 0.8)','[0.8, 0.9)','≥0.9']):
            row=[nm]
            for side in ['all','start','end']:
                n,e=r['tokens'][side]['bins'][i]
                row.append(f'{e:,}/{n:,} ({pct(e/n)})')
            rows.append(row)
        rows.append(['AUROC',*[f"{r['tokens'][key]['auc']:.3f}" for key in ('all','start','end')]])
        lines+=table(['Token confidence','정수부 전체','start','end'],rows)
    return lines+appendix_strata(x)

def report(scope):
    from confidence_overlap_plot import render
    folder=ART/scope/NAME
    dest=RES/scope/NAME
    summaries=json.loads((folder/'metrics/summary.json').read_text())
    frame=pd.read_csv(folder/'metrics/per_query.csv',float_precision='round_trip')
    def link(p):
        return os.path.relpath(p,dest)
    n=9404 if scope==FULL else 900
    title=f"{scope.split('/')[0]} · {n:,} queries"
    intro=('TimeLens 세 dataset의 기존 greedy 9,404 query에 두 모델이 응답했다. Qwen3는 초 단위 정수 또는 소수 한 자리로 판정할 수 있는 9,187개를 사용하고 clock 등 217개를 제외했다. Qwen2.5는 9,404개 모두 사용했다. 응답 18,808개 중 18,591개가 분석 대상이다. 원 평가대로 Python round로 두 시각을 초 단위 반올림했다. .5 동률은 짝수 쪽으로 간다. 원 실행 seed는 42, repetition penalty는 각각 1.0과 1.05다.' if scope==FULL else
           '고정 pilot 900 query에서 기존 Qwen3 deterministic rollout의 첫 greedy 응답만 한 번씩 사용했다. 세 dataset에서 300개씩 뽑은 층화 표본이다. 2 FPS, spatial target 100,352 pixels, video_query 조건이다. clock 표기도 초로 환산해 포함하고 원 평가대로 반올림이나 clipping을 하지 않았다. 후속 분기와 다른 pilot 단계는 합산하지 않았다.')
    text=['# Confidence와 시간 구간 오류 · '+title,'',intro,'',
          '## 측정 기준','',
          '- 각 숫자의 raw top-30 확률을 합이 1이 되도록 재정규화한 뒤 H = −Σ pᵢ ln pᵢ를 구한다. token confidence는 1 − H / ln(30)이다. **구간 confidence는 start와 end의 정수부 숫자 중 가장 낮은 confidence**다. 소수부와 구분자는 제외한다. 이는 가장 불확실한 숫자에 초점을 맞춘 순위 점수다. 0.8이 정답률 80%를 의미하지 않는다.',
          '- 각 모델에서 전체 query를 confidence 순으로 5등분한다. Q1은 하위 20%, Q5는 상위 20%다. 이때 GT를 사용하지 않는다. GT와 예측의 IoU는 교집합 길이 ÷ 합집합 길이다. IoU < 0.5를 오답으로 둔다. IoU = 0에는 비겹침, 끝점만 닿은 경우, 길이가 0 이하인 무효 예측이 들어간다.',
          '- **길이 보정**은 각 분위에서 dataset × GT 길이별로 비율을 구한 뒤, 분석에 포함된 전체 query에서 해당 조합이 차지하는 비중으로 가중 평균한다. 보정 비율 = Σ (전체 층 비중 × 해당 분위의 층별 비율). 각 분위의 실제 n은 바뀌지 않는다. 모든 분위에 관측된 층만 사용했고 주 분석에서 누락된 층은 없다.',
          ('- GT 길이는 1, 2, 3–4, 5–8, 9–16, 17–32, 33초 이상으로 구분한다. Charades는 33초 이상이 드물어 17초 이상을 묶었다.' if scope==FULL else '- 작은 표본의 빈 칸을 피하기 위해 GT 길이는 8초 이하와 초과로 구분했다. 동일 초 길이로 맞춘 결과도 별도 제시한다.'),
          '- 95% 구간은 분위 경계와 층 비중을 고정한 video cluster multiplier bootstrap으로 계산했다. 영상별로 독립적인 Exp(1) 가중치를 주고 같은 영상의 모든 query에 공유했다. seed 42에서 1,000회 반복해 2.5·97.5 백분위수를 취했다.','']
    extra=['# Confidence와 오류의 세부 비교 · '+title,'','[측정 기준과 주요 결과](REPORT.md) · [집계 JSON]('+link(folder/'metrics/summary.json')+') · [query별 지표]('+link(folder/'metrics/per_query.csv')+')','']
    for model,r in summaries.items():
        x=frame[frame.model==model]
        path=folder/'figures'/f'{model}_confidence_overlap.png'
        path.parent.mkdir(parents=True,exist_ok=True)
        render(r,path)
        a=r['adjusted']
        lo,hi=a[0],a[-1]
        gap=hi['error']-lo['error']
        ci,zc=r['delta_ci']
        text+=['## '+MODELS[model],'',
               f"분석 {r['n']:,} query · 고유 영상 {r['videos']:,}개 · 무효 예측 {r['invalid']}개. **보정 오답률은 Q1 {pct(lo['error'])}에서 Q5 {pct(hi['error'])}로 변했다.** 차이는 {pp(gap)}이며 95% 구간은 [{pp(ci[0])}, {pp(ci[1])}]다. IoU = 0 비율은 {pct(lo['overlap'][0])}에서 {pct(hi['overlap'][0])}로 변했다. 이 차이의 95% 구간은 [{pp(zc[0])}, {pp(zc[1])}]다.",'',
               f"![{model}의 confidence 5분위별 보정 IoU 분포와 보정 전후 오답률]({link(path)})",'',
               '각 행의 다섯 IoU 구간은 해당 분위 전체를 분모로 하며 반올림 전 합이 100%다. 왼쪽 세 구간이 오답이다.','']
        text+=table(['분위','confidence 범위','n','IoU = 0','0 < IoU < .3','.3 ≤ IoU < .5','.5 ≤ IoU < .7','IoU ≥ .7','오답률 [95% 구간]'],
            [[f'Q{i}',f"{t['low']:.4f}–{t['high']:.4f}",f"{t['n']:,}",*map(pct,t['overlap']),f"{pct(t['error'])} [{bounds(t['ci'])}]"] for i,t in enumerate(a,1)])
        text+=[f"보정 후 Q5 오답의 {pct(sum(hi['overlap'][1:3])/hi['error'])}는 GT와 일부 겹쳤다. 양쪽 경계의 평균 절대오차는 Q1 {lo['mae']:.2f}초, Q5 {hi['mae']:.2f}초였다. 모든 분위에 관측된 동일 dataset·동일 초 길이 {r['strict_n']:,}개만 다시 맞추면 오답률은 Q1 {pct(r['strict'][0]['error'])}, Q5 {pct(r['strict'][-1]['error'])}다.",'']
        extra+=appendix_model(scope,r,x)
    text+=['## 해석 범위','',
       '짧은 GT에서 같은 1초 오차가 IoU에 더 크게 반영된다. 구성비 보정은 짧은 GT가 한 분위에 더 많이 들어가는 영향을 줄인다. 개별 IoU의 길이 민감도는 남으므로 두 경계에 각각 1초 오차를 허용한 분석과 실제 초 단위 오차를 함께 제시했다. 겹침만으로 같은 사건인지 판정할 수 없다. full과 pilot은 입력과 평가 방식이 달라 결과를 합산하지 않는다.','',
       '[길이별 오류율·1초 허용·AUROC·추가 성능표](APPENDIX.md) · [기존 sample viewer](../report.html) · [원자료와 설정]('+link(folder/'metadata/sources.json')+')','',
       '재생성은 zero-shot 디렉터리에서 `.venv/bin/python -B _lib/confidence_overlap.py`를 실행한다. 저장된 응답과 분포만 읽는다.','']
    for fn,lines in [('REPORT.md',text),('APPENDIX.md',extra)]:
        write(dest/fn,'\n'.join(lines))
    verify(scope,frame,summaries)

def verify(scope,frame,summaries):
    folder=ART/scope/NAME
    dest=RES/scope/NAME
    for model,r in summaries.items():
        sub=frame[frame.model==model]
        assert not sub.sample_key.duplicated().any() and len(sub)==r['n']
        for i,g in sub.groupby('q'):
            entry=r['adjusted'][i-1]
            # Independent direct standardization from cell means on the saved CSV.
            ref=sub.stratum.value_counts(normalize=True)
            rates=g.groupby('stratum').iou.apply(lambda z:(z<.5).mean())
            np.testing.assert_allclose((ref*rates).sum(),entry['error'],atol=1e-10)
            bins=np.bincount(g.cat,weights=g.w,minlength=5)
            np.testing.assert_allclose(bins,entry['overlap'],atol=1e-10)
            assert len(g)==entry['n'] and abs((g.iou<.5).mean()-r['raw'][i-1]['error'])<1e-10
    for doc in dest.glob('*.md'):
        columns=None
        for row in doc.read_text().splitlines():
            if row.startswith('|'):
                if columns is None:columns=row.count('|')
                assert columns==row.count('|'),row
            else: columns=None
            for h in re.findall(r'\]\(([^)]+)\)',row):
                assert (doc.parent/h).is_file(),(doc,h)
    paths=[Path(__file__),Path(__file__).with_name('confidence_overlap_plot.py'),*dest.glob('*.md'),*folder.glob('metrics/*'),*folder.glob('figures/*'),folder/'metadata/sources.json']
    dump(folder/'validation/checks.json',dict(passed=True,scope=scope,queries=int(frame.sample_key.nunique()),responses=len(frame),
         checks=['source IoU and entropy','risk set counts and AUROC' if scope==FULL else 'input and trace hashes',
                 'positive cell support','matched stratum proportions','overlap distribution and error rate from CSV','table widths and links'],
         sha256={str(p.resolve().relative_to(ROOT)):sha(p) for p in paths}))

if __name__=='__main__':
    if '--reports-only' not in sys.argv:
        compute()
    for scope in [FULL,PILOT]:
        report(scope)
        print(scope,'reports and checks complete',flush=True)

