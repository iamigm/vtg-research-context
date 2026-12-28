"""CPU-only postprocessing of the fixed, jointly scored Charades-TimeLens VoI run."""
from __future__ import annotations

import argparse
import fcntl
import math
from pathlib import Path
from urllib.parse import quote

import numpy as np

import cohort
import publish as shared
from confidence_analysis import boot_weights, save_csv
from confidence_text import table, ref, diagram, frac
from provenance import ROOT, read, save, sha, stamp, write

SCOPE = Path('charades-timelens/entropy-rl-tiou-rl/pilot/256')
RUN = ROOT/'artifacts/runs'/SCOPE
OUT = ROOT/'results'/SCOPE
PRIMARY = ('initial','uniform','untrained','A','B')
from presentation.sampling_report import NAMES, VOI
METHOD_IDS={'B':'initial','U':'uniform','untrained':'untrained','GT-SFT-B':'sft','GT-SFT-U':'sft_uniform','entropy-rl':'A','tiou-rl':'B'}
LABEL={METHOD_IDS[k]:NAMES[k] for k in VOI}
METRICS = ('miou','r03','r05','r07')
EPOCHS = range(1,6)
POLICIES = ('A','B')
HMAX = math.log(30)


def require(ok, description):
    if not ok:
        raise ValueError('TimeLens VoI report · '+description)


def vector(rows,key):
    return np.asarray([r[key] for r in rows],dtype=np.float64)


def check_answer(r,s):
    shared._match(r,s)
    check=shared._iou(r,r['gt'])
    require(abs(check-r['iou'])<1e-7,'tIoU mismatch '+s['sample_key'])
    if not r.get('eos',True) or not r.get('interval'):
        require(r.get('failure') and check==0,'unmarked failure')


def check_evaluation(path,samples,plans,method):
    bykey={}
    for r in shared.lines(path):
        key=r['sample_key']
        require(key in plans and key not in bykey,'duplicate or wrong split '+key)
        bykey[key]=r
    require(len(bykey)==len(samples),'incomplete '+str(path))
    rows=[]
    for s in samples:
        key=s['sample_key']
        r=bykey[key]
        check_answer(r,s)
        h=r['H']
        require(-1e-7 <= h <= HMAX+1e-6 and (not r.get('failure') or abs(h-HMAX)<1e-6),'invalid entropy '+key)
        p=plans[key]
        ids=r['frame_ids']
        pairs=list(zip(ids[::2],ids[1::2]))
        base=p['conditions']['B']['frame_ids']
        count=p['K'] if method!='initial' else 0
        require(len(set(ids))==len(ids)==len(base)+2*count and min(ids)>=0 and max(ids)<len(p['pts']),'frame budget '+key)
        require(np.allclose([p['pts'][i] for i in ids],r['source_pts'],rtol=0,atol=1e-6),'PTS mismatch '+key)
        require(len(r['added'])==len(pairs) and sum(r['added'])==count and
                [j for a,pair in zip(r['added'],pairs) if not a for j in pair]==base,'changed initial pairs '+key)
        require(all(i<j for i,j in pairs) and pairs==sorted(pairs),'pair ordering '+key)
        if method in ('initial','uniform'):
            require(ids==p['conditions']['B' if method=='initial' else 'U']['frame_ids'],'baseline frames '+key)
        else:
            require(len(r['timestamps'])==count and all(0<=t<=s['D']+1e-8 and abs(10*t-round(10*t))<1e-5
                    for t in r['timestamps']),'timestamp grammar '+key)
        rows.append(r)
    return rows


def historical(samples,initial,meta,condition="B"):
    """Use the original GT-SFT evaluation in place. Do not interpret its full-vocabulary entropy as H."""
    old=cohort.RUN
    config=read(old/'metadata/run.json')
    path=old/'evaluation/test/responses.jsonl'
    require(meta['split_sha256']==config['split_sha256'] and meta.get('revision',config['revision'])==config['revision'],
            'GT-SFT was evaluated on another split or revision')
    require(sha(path)==read(old/'metadata/scored.json')['outputs']['evaluation/test/responses.jsonl'],'GT-SFT source changed')
    rows={r['sample_key']:r for r in shared.lines(path) if r['tag']=='epoch_5' and r['condition']==condition}
    require(len(rows)==len(samples),'GT-SFT size')
    ordered=[]
    for sample,base in zip(samples,initial):
        r=rows[sample['sample_key']]
        check_answer(r,sample)
        require(base['frame_ids']==r['frame_ids'],'GT-SFT initial frames')
        ordered.append(r)
    return path,ordered


def summarize(rows,method,epoch=None):
    t=vector(rows,'iou')
    result=dict(method=method,label=LABEL[method],n=len(t),**dict(zip(METRICS,shared._measure(t))),
                failed=sum(bool(r.get('failure')) for r in rows))
    if epoch is not None:
        result['epoch']=epoch
    if method.startswith('sft'):
        return result
    h=vector(rows,'H')
    dh=vector(rows,'initial_H')-h
    dt=t-vector(rows,'initial_iou')
    lowered=dh>0
    harmful=lowered & (dt<0)
    result.update(mean_h=h.mean(),mean_h_drop=dh.mean(),delta_initial=100*dt.mean(),
                  entropy_drop_n=int(lowered.sum()),entropy_drop_iou_loss_n=int(harmful.sum()),
                  entropy_drop_iou_loss_pct=float(100*harmful.mean()),seconds=sum(r['seconds'] for r in rows))
    return result


def pair_scores(scores):
    """A minus B is always first. The remaining contrasts are descriptive."""
    n=len(scores['A'])
    w=boot_weights(n,draws=2000)
    contrast=[]
    for method,ref_id in [('A','B')]+[(m,b) for b in scores for m in POLICIES if b not in POLICIES]:
        a,b=scores[method],scores[ref_id]
        d=(a-b)*100
        require(len(a)==len(b)==n and np.isfinite(d).all(),'incomplete paired sample')
        lo,hi=np.percentile(w@d/n,[2.5,97.5])
        row=dict(method=method,reference=ref_id,n=n,delta_miou=d.mean(),lo95=lo,hi95=hi,
                 improved=int((d>1e-8).sum()),worse=int((d< -1e-8).sum()),tied=int((np.abs(d)<=1e-8).sum()))
        for key,t in zip(METRICS[1:],(.3,.5,.7)):
            row['delta_'+key]=100*((a>=t).mean()-(b>=t).mean())
        contrast.append(row)
    return contrast


def training(run,keys):
    output=[]
    orders=[]
    for method in POLICIES:
        folder=run/'training'/method
        completion=read(folder/'complete.json')
        require(completion['arm']==method and completion['steps']==320 and completion['epochs']==5
                and sha(folder/'groups.jsonl')==completion['groups_sha256'],'training completion '+method)
        require(not completion['access']['denied'] and
                ((completion['access']['train_annotation_opens']==0)==(method=='A')),'annotation audit')
        require(sha(run/'adapters'/method/'epoch_5/adapter_model.safetensors')==completion['checkpoints']['5'],
                'fixed checkpoint '+method)
        groups=list(shared.lines(folder/'groups.jsonl'))
        updates=list(shared.lines(folder/'updates.jsonl'))
        require([u['step'] for u in updates]==list(range(1,321)),'optimizer updates '+method)
        require(len(groups)==5*len(keys),'training group count '+method)
        orders.append([(g['epoch'],g['step'],g['sample_key']) for g in groups])
        for epoch in EPOCHS:
            subset=[g for g in groups if g['epoch']==epoch]
            require(len(subset)==len(keys) and {g['sample_key'] for g in subset}==keys,'training sample identity')
            rewards=np.array([g['rewards'] for g in subset],float)
            adv=np.array([g['advantages'] for g in subset],float)
            tied=(np.ptp(rewards,axis=1)==0)
            centered=rewards-rewards.mean(axis=1,keepdims=True)
            expected=centered/(rewards.std(axis=1,ddof=0,keepdims=True)+1e-6)
            require(rewards.shape==adv.shape==(len(keys),4) and np.isfinite(rewards).all() and
                    np.allclose(expected,adv,atol=2e-5,rtol=2e-5),'advantage calculation')
            require(np.isfinite(vector(subset,'loss')).all(),'training loss')
            logs=[u for u in updates if u['epoch']==epoch]
            require(len(logs)==64 and sum(u['ties'] for u in logs)==int(tied.sum()),'update accounting')
            output.append(dict(method=method,label=LABEL[method],epoch=epoch,groups=len(subset),rollouts=rewards.size,
                          updates=len(logs),all_tied_updates=sum(u['ties']==4 for u in logs),
                          mean_grad_norm=vector(logs,'grad_norm').mean(),peak_gib=vector(logs,'peak_gib').max(),
                          update_seconds=vector(logs,'seconds').sum(),
                          tied_n=int(tied.sum()),tied_pct=tied.mean()*100,mean_reward=rewards.mean(),
                          mean_loss=vector(subset,'loss').mean(),group_seconds=vector(subset,'seconds').sum()))
    require(orders[0]==orders[1],'policy training order differs')
    return output


def query_table(test):
    rows=[]
    for i,r in enumerate(test['initial']):
        rec={k:r[k] for k in ('sample_key','video_id','query','duration')}
        rec.update(gt_start=r['gt'][0],gt_end=r['gt'][1])
        for method,group in test.items():
            o=group[i]
            rec[method+'_iou']=o['iou']
            rec[method+'_start'],rec[method+'_end']=o.get('interval') or [None,None]
            if not method.startswith('sft'):
                rec[method+'_H']=o['H']
                rec[method+'_H_drop']=r['H']-o['H']
                rec[method+'_H_drop_iou_loss']=o['H']<r['H'] and o['iou']<r['iou']
        rec['delta_A_B_points']=100*(rec['A_iou']-rec['B_iou'])
        rows.append(rec)
    return rows


def load(run):
    meta=read(run/'metadata/run.json')
    gate=read(run/'metadata/scored.json')
    require(gate['complete'] and gate['outputs'],'Test scoring gate not closed')
    for name,digest in gate['outputs'].items():
        path=(run/name).resolve()
        require(path.is_relative_to(run.resolve()) and sha(path)==digest,'changed output '+name)
    split=cohort.get_split()
    require(sha(cohort.MANIFEST)==meta['split_sha256'],'split digest')
    require([len(split[k]) for k in ('train','val','test')]==[256,96,256],'scope sizes')
    smoke=read(run/'validation/smoke.json')
    require(smoke['passed'] and len(smoke['checks'])==2 and all(x['equal_lists_frames_answers'] for x in smoke['checks'])
            and smoke['audit_A']['train_annotation_opens']==0,'smoke comparison')
    for i in range(4):
        require(read(run/'validation'/f'first_A_{i}.json')==read(run/'validation'/f'first_B_{i}.json'),'first rollout')
    train=training(run,{s['sample_key'] for s in split['train']})
    val=[]
    test={}
    paths={}
    for scope in ('val','test'):
        samples=cohort.annotated(split,scope)
        plans={s['sample_key']:cohort.load_plan(s) for s in samples}
        folder=run/'evaluation'/scope
        if scope=='val':
            for policy in POLICIES:
                for epoch in EPOCHS:
                    f=folder/policy/f'epoch_{epoch}.jsonl'
                    rows=check_evaluation(f,samples,plans,policy)
                    val.append(summarize(rows,policy,epoch))
        else:
            for method in PRIMARY:
                paths[method]=folder/(method+'.jsonl')
                rows=check_evaluation(paths[method],samples,plans,method)
                test[method]=rows
                for r,initial in zip(rows,test['initial']):
                    require(abs(r['initial_iou']-initial['iou'])<1e-7 and abs(r['initial_H']-initial['H'])<1e-6,
                            'different initial reference '+r['sample_key'])
            paths['sft'],test['sft']=historical(samples,test['initial'],meta)
            paths["sft_uniform"],test["sft_uniform"]=historical(samples,test["uniform"],meta,"U")
    test={k:test[k] for k in LABEL}
    paths={m:paths[m] for m in test}
    scores={m:vector(rows,'iou') for m,rows in test.items()}
    metrics=[summarize(rows,m) for m,rows in test.items()]
    contrasts=pair_scores(scores)
    queries=query_table(test)
    for name,rows in [('test',metrics),('paired',contrasts),('queries',queries),('val',val),('training',train)]:
        save_csv(run/'metrics'/(name+'.csv'),rows)
    return dict(run=run,meta=meta,gate=gate,smoke=smoke,train=train,val=val,paths=paths,test=test,samples=split['test'],
                scores=scores,metrics=metrics,contrasts=contrasts,queries=queries)


def figures(data):
    import confidence_figures as plot
    from matplotlib.ticker import MaxNLocator

    result={}
    dest=data['run']/'figures'
    rows=data['contrasts']
    fig=plot.canvas(7.9,'프레임 선택 정책의 Test mIoU 차이',
                    '점은 왼쪽 방법에서 오른쪽 방법을 뺀 평균 차이다. 가로선은 영상 단위 paired bootstrap 95% 구간이다.',
                    {'paired':len(data['queries'])},'Test')
    bottom,height=.146,.615
    ax=fig.add_axes([.375,bottom,.325,height])
    lo=min(0.,min(r['lo95'] for r in rows))
    hi=max(0.,max(r['hi95'] for r in rows))
    pad=max(.5,(hi-lo)*.08)
    plot.style(ax,len(rows),(lo-pad,hi+pad))
    for i,r in enumerate(rows):
        y=bottom+height*(len(rows)-i-.5)/len(rows)
        label=LABEL[r['method']]+' − '+LABEL[r['reference']]
        color=plot.TEAL if not i else plot.BLUE if r['method']=='A' else '#8E5315'
        plot.txt(fig,.039,y,label,10.2,color,bold=not i)
        plot.txt(fig,.964,y,ci(r),10.25,plot.INK,'right',bold=not i)
        v=r['delta_miou']
        ax.plot([r['lo95'],r['hi95']],[i,i],lw=1.8,c=color,marker='|',ms=7)
        ax.plot(v,i,marker='s' if not i else 'o',ms=6,mew=1.6,mfc='white' if i else color,mec=color)
    plot.txt(fig,.038,.044,'첫 행이 사전에 지정한 주 비교다. GT-SFT와 Zero-shot은 uniform 2 FPS와 uniform 추가(평균 약 3 FPS)을 각각 비교했다.',9.6,plot.MUTED)
    result['paired']=plot.export(dest,'paired',fig)

    fig=plot.canvas(5.9,'Val 성능과 학습 보상 동률',
                    'Val은 각 epoch의 경과만 확인했다. Test에는 두 방법 모두 마지막 epoch 가중치를 사용했다.',
                    {'paired':96},'Val')
    for j,(label,source,field) in enumerate([('Val mIoU  (점)','val','miou'),('Train 보상 동률 그룹  (%)','train','tied_pct')]):
        x=.095+j*.482
        plot.txt(fig,x-.052,.74,label,11.8,bold=True)
        ax=fig.add_axes([x,.22,.351,.44])
        ax.set(xlim=(.8,5.2),xticks=range(1,6),xlabel='Epoch')
        ax.spines[:].set_visible(False)
        ax.grid(axis='y',lw=.7,color=plot.RULE)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
        ax.tick_params(length=0,labelsize=9.3,pad=5,colors=plot.MUTED)
        if j:
            upper=max(2,min(104,max(row[field] for row in data[source])*1.12))
            ax.set_ylim(-upper*.035,upper)
        for m,marker,ls,color in [('A','o','-',plot.BLUE),('B','s','--','#9F560E')]:
            values=[row[field] for row in data[source] if row['method']==m]
            ax.plot(range(1,6),values,marker=marker,ls=ls,lw=1.7,ms=5.8,mew=1.7,mfc='white',color=color,label=LABEL[m])
        ax.legend(frameon=False,ncol=2,loc='upper center',bbox_to_anchor=(.5,-.25),fontsize=9.2)
    result['training']=plot.export(dest,'training',fig)

    fig=plot.canvas(6.4,'불확실성 감소와 위치 정확도의 관계',
                    '가로축은 초기 H − 최종 H (nat), 세로축은 최종 tIoU − 초기 tIoU (점)다. 붉은 점은 H와 정확도가 모두 낮아진 영상이다.',
                    {'paired':len(data['queries'])},'Test')
    xbound=max(.05,max(abs(q[m+'_H_drop']) for m in POLICIES for q in data['queries']))*1.07
    for j,m in enumerate(POLICIES):
        x=.098+j*.48
        plot.txt(fig,x-.048,.75,LABEL[m],11.8,bold=True)
        ax=fig.add_axes([x,.16,.355,.514])
        a=vector(data['queries'],m+'_H_drop')
        b=(data['scores'][m]-data['scores']['initial'])*100
        flag=(a>0)&(b<0)
        ax.set(xlim=(-xbound,xbound),ylim=(-105,105),yticks=[-100,-50,0,50,100])
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(color=plot.RULE,lw=.58)
        ax.tick_params(length=0,labelsize=9.3,pad=5,colors=plot.MUTED)
        ax.axvline(0,color=plot.MUTED,lw=.8)
        ax.axhline(0,color=plot.MUTED,lw=.8)
        for mask,c in [(~flag,plot.BLUE),(flag,plot.RUST)]:
            ax.scatter(a[mask],b[mask],c=c,alpha=.66,s=16,edgecolor='none')
        plot.txt(fig,x+.355,.75,frac(int(flag.sum()),len(a)),10.7,plot.RUST,'right')
    plot.txt(fig,.039,.044,'영상당 점 한 개이며 같은 값은 겹쳐 보일 수 있다. 우측 하단은 답에 대한 확신이 커지면서 GT와의 겹침이 줄어든 경우다.',9.5,plot.MUTED)
    result['entropy']=plot.export(dest,'entropy',fig)
    return result


def ci(r):
    return f"{r['delta_miou']:+.2f} [{r['lo95']:+.2f}, {r['hi95']:+.2f}]"


def span(r):
    if r.get('failure') or not r.get('interval'):
        return '실패'
    a,b=r['interval']
    return f'{a:.2f}–{b:.2f}'


def sampling_data(run,out):
    """Reuse the common sampling definitions and figures, without injecting a second introduction."""
    from presentation import sampling_report as sampling
    records=[z for z in sampling.collect('test') if z['method'] in VOI]
    records.sort(key=lambda z:VOI.index(z['method']))
    totals={k:sampling.summary(records,k) for k in VOI}
    sampling.save(run/'metrics/sampling_queries.csv',records)
    sampling.save(run/'metrics/sampling_summary.csv',list(totals.values()))
    pictures=sampling.figures(run,out,totals)
    return {METHOD_IDS[k]:z for k,z in totals.items()},[x for x in records if x['method']=='U'],pictures


def documents(d,out):
    run=d['run']
    gate=d['gate']
    primary=d['contrasts'][0]
    n=len(d['queries'])
    stats={r['method']:r for r in d['metrics']}
    a,uniform,(changes,locations,coverage)=sampling_data(run,out)
    require(list(a)==list(stats) and all(z['n']==n and abs(z['miou']-stats[k]['miou'])<1e-8
            for k,z in a.items()),'sampling and evaluation populations')
    b,u,raw,s,e,t=[a[k] for k in ('initial','uniform','untrained','sft','A','B')]
    D=vector(uniform,'duration_s')
    added=vector(uniform,'new_frames')
    fps=vector(uniform,'source_fps')
    training={}
    for m in POLICIES:
        rows=[r for r in d['train'] if r['method']==m]
        training[m]={k:sum(r[k] for r in rows) for k in ('tied_n','groups','rollouts','all_tied_updates','updates')}
    def picture(key,label):return diagram(d['figures'],out,key,label)
    def contrast(key,reference):return next(r for r in d['contrasts'] if r['method']==key and r['reference']==reference)
    def rate(z):return f"{z['fps']:.2f} FPS ({z['fps_min']:.2f}–{z['fps_max']:.2f})"
    def count_equal(key):
        return sum(x[key]==y[key] for x,y in zip(d['test']['A'],d['test']['B']))
    def sample_link(q,reference='B',candidate='A'):
        return f"[{q['video_id']}](detail.html#sample={quote(q['sample_key'])}&ref={reference}&vs={candidate})"
    def gt(q):return f"{q['gt_start']:.2f}–{q['gt_end']:.2f}"
    def case(i):
        q=d['queries'][i]
        return (f"{sample_link(q)} · {q['query']}\n\n"
                f"GT는 {gt(q)}초다. 처음에는 {span(d['test']['initial'][i])}초로 예측했다. "
                f"Entropy RL은 {span(d['test']['A'][i])}초, tIoU RL은 {span(d['test']['B'][i])}초로 답했다. "
                f"두 예측의 점수 차이는 {q['delta_A_B_points']:+.2f}점이다.")
    def uniform_case(sign):
        row=max(uniform,key=lambda z:sign*z['delta'])
        i=next(i for i,q in enumerate(d['queries']) if q['sample_key']==row['sample_key'])
        q=d['queries'][i]
        return (f"[{row['video_id']} · {row['delta']*100:+.1f}점](detail.html#ref=initial&vs=uniform&sample={row['sample_key']})"
                f" · {q['query']}\n\nGT는 {gt(q)}초다. 프레임을 더하자 예측이 "
                f"{span(d['test']['initial'][i])}초에서 {span(d['test']['uniform'][i])}초로 바뀌었다.")
    best,worst=[max(range(n),key=lambda i:sign*d['queries'][i]['delta_A_B_points']) for sign in (1,-1)]
    example=d['queries'][best]
    require(example['video_id']=='T9N9R' and primary['lo95']<0<primary['hi95'] and e['miou']<u['miou'] and t['miou']<u['miou'],
            'review narrative and example against changed experiment')
    before=d['test']['initial'][best]
    after=d['test']['A'][best]
    def uncertainty(m):
        z=stats[m]
        return (f"{LABEL[m]}에서는 {n}개 중 {z['entropy_drop_n']}개 영상에서 불확실성이 줄었다. "
                f"그중 {z['entropy_drop_iou_loss_n']}개({100*z['entropy_drop_iou_loss_n']/z['entropy_drop_n']:.1f}%)는 오히려 GT와 덜 겹쳤다.")
    metrics=table(['방법과 입력 영상','mIoU 점','R@0.3 %','R@0.5 %','R@0.7 %','무효 답 수'],[
        [r['label'],*[f'{r[k]:.2f}' for k in METRICS],r['failed']] for r in d['metrics']])
    entropy=table(['방법','최종 H (nat)','처음 H − 최종 H (nat)','H 감소 영상 수','동시 하락 / 전체','동시 하락 / H 감소'],[
        [r['label'],f"{r['mean_h']:.4f}",f"{r['mean_h_drop']:+.4f}",r['entropy_drop_n'],
         frac(r['entropy_drop_iou_loss_n'],n),frac(r['entropy_drop_iou_loss_n'],r['entropy_drop_n']) if r['entropy_drop_n'] else '—']
        for r in d['metrics'] if not r['method'].startswith('sft')])
    timing=table(['방법','후보 4개가 동점인 질문 / 전체','학습 시간 (초)','최대 할당 (GiB)'],[
        [LABEL[m],frac(training[m]['tied_n'],training[m]['groups']),f"{gate['gpu_seconds'][m]:,.1f}",f"{gate['peak_gib'][m]:.2f}"]
        for m in POLICIES])
    body=[
        f'# Charades-TimeLens · Entropy RL과 tIoU RL의 프레임 선택 비교 · Test pilot {n} query',
        '영상에서 “사람이 시계를 보는 장면”의 시작과 끝을 찾는다고 하자. 모델은 먼저 영상 전체에서 초당 약 두 장씩 뽑은 이미지(프레임)를 보고 답한다. '
        '그다음 몇 장을 더 볼 수 있다. **어느 시각을 다시 볼지 가르칠 때, GT를 알려 주는 대신 모델 스스로 더 확신한 선택에 보상을 줘도 될까?**',
        f'Charades-TimeLens의 같은 Test 영상 {n}개에서 두 방법을 비교했다. 영상마다 찾을 장면을 설명한 질문이 하나씩 있다. '
        '두 강화학습(RL) 방법은 같은 수의 프레임을 추가하고 같은 모델로 최종 답을 냈다. 학습할 때 어떤 선택을 잘했다고 평가할지 정하는 **보상**만 달랐다.',
        '- **Entropy RL**은 모델이 시작·종료 시각을 답할 때 여러 숫자에 예측 확률이 얼마나 분산됐는지 측정했다. 프레임을 더 본 뒤 불확실성이 줄어든 만큼 보상을 줬다. 학습에 GT 시각이 필요 없다.\n'
        '- **tIoU RL**은 사람이 표시한 GT 구간과 모델이 예측한 구간이 얼마나 겹치는지 측정했다. 프레임을 더 본 뒤 겹치는 정도가 개선된 만큼 보상을 줬다.',
        f"**이 실험에서는 고르게 더 보는 편이 나았다.** 예측과 GT의 겹침을 100점 만점으로 평균한 점수(mIoU)는 영상 전체에 고르게 더했을 때 **{u['miou']:.2f}점**, "
        f"Entropy RL이 고른 위치에 더했을 때 **{e['miou']:.2f}점**, tIoU RL이 고른 위치에 더했을 때 **{t['miou']:.2f}점**이었다. "
        f"세 방법 모두 처음 본 {b['frames']:,}장에 각자 {u['new']:,}장씩 더했다. 장수는 Test 영상 {n}개를 합친 값이다.",
        f"**두 보상 중 어느 쪽이 더 나은지는 불확실했다.** 같은 영상에서 Entropy RL의 점수가 더 높은 경우가 {primary['improved']}개, tIoU RL이 더 높은 경우가 {primary['worse']}개, "
        f"동점이 {primary['tied']}개였다. 평균 차이는 Entropy RL 쪽으로 {primary['delta_miou']:+.2f}점이었지만, "
        f"95% 신뢰구간은 {primary['lo95']:+.2f}점에서 {primary['hi95']:+.2f}점까지였다. 이 범위에는 두 방법의 순위가 뒤집히는 경우도 포함된다. 두 방법의 성능이 같다고 결론 내릴 수도 없다.",
        '## 1. 실제 영상 한 편으로 보는 실험 순서',
        f"아래는 {sample_link(example)} 한 편의 기록이다. 두 학습 방법의 차이가 가장 컸던 사례를 골랐다. 전체 영상의 평균은 다음 절에서 비교한다.",
        f"1. **첫 답을 낸다.** {example['duration']:.2f}초 영상에서 사람이 웃으며 전화하는 장면을 찾는다. 학습 전 Qwen3-VL이 영상 전체에서 일정 간격으로 뽑은 {len(before['frame_ids'])}장을 보고 {span(before)}초라고 답했다. 사람이 표시한 구간은 {gt(example)}초다.\n"
        f"2. **다시 볼 시각을 고른다.** 모델이 첫 답과 질문, 처음 본 영상, 영상 길이를 바탕으로 시각 {len(after['timestamps'])}개를 적는다. 이 목록의 각 항목이 ‘요청 시각’이다. 이 사례에서 Entropy RL은 처음 세 시각으로 "+', '.join(f'{x:.1f}초' for x in after['timestamps'][:3])+'를 골랐다.\n'
        f"3. **원본에서 이미지를 가져온다.** 각 시각에 가장 가까운 미사용 프레임 두 장을 고른다. 이렇게 실제로 꺼낸 이미지가 ‘추가 프레임’이다. 이 영상에서는 {len(after['timestamps'])}개 시각에 대해 {len(after['frame_ids'])-len(before['frame_ids'])}장을 더했다.\n"
        f"4. **처음부터 다시 답한다.** 기존 이미지와 추가 이미지를 시간순으로 합친 {len(after['frame_ids'])}장을 학습 전 모델에 넣었다. Entropy RL이 고른 입력에서는 {span(after)}초, tIoU RL이 고른 입력에서는 {span(d['test']['B'][best])}초라고 답했다.",
        '강화학습으로 바꾼 부분은 2단계다. 첫 답과 최종 답은 모두 같은 학습 전 Qwen3-VL-8B-Instruct가 생성했다. 학습할 때는 한 질문에 시각 목록을 네 개 만들어 비교하고, 각 목록 전체에 보상 하나를 줬다. Test에서는 방법마다 목록을 한 개씩 생성했다.',
        '## 2. 같은 영상에 같은 장수를 더하면 어떤 방식이 유리한가',
        '표의 **Zero-shot**은 추가 학습 없이 원본 모델을 쓴 경우다. **GT-SFT**는 사람이 표시한 GT 시각을 출력하도록 학습용 영상 전체를 다섯 번 반복해 학습한 모델이다. GT-SFT는 답을 쓰는 방법을, 두 RL 방법은 다시 볼 시각을 고르는 방법을 학습했다.',
        '표에서 **uniform 2 FPS**는 영상 전체를 초당 두 장씩 고르게 뽑는 조건이다. **uniform 추가**는 먼저 뽑은 프레임을 유지하면서 영상 전체에 일정한 간격으로 시각을 정해 더 뽑는 조건이다. '
        '모델이 직접 시각을 고르는 세 조건도 uniform 추가와 장수가 같다. 이때 약 3 FPS는 프레임 수를 영상 길이(초)로 나눈 평균이며 짧은 구간에 여러 장이 몰릴 수 있다.',
        '채점할 때는 예측 구간과 GT 구간이 겹친 길이를 두 구간의 합집합 길이로 나눠 **tIoU**를 구했다. 완전히 겹치면 1, 전혀 겹치지 않으면 0이다. '
        f"**mIoU**는 {n}개 영상의 평균 tIoU에 100을 곱한 점수다. **R@0.5**는 tIoU가 0.5 이상인 영상 수를 {n}으로 나눈 백분율이다. R@0.3과 R@0.7도 기준만 다르다. 네 지표 모두 높을수록 좋다.",
        metrics,
        f"**추가 위치를 고르는 효과**를 보려면 Zero-shot의 uniform 추가 행과 두 RL 행을 비교한다. 같은 장수로 Entropy RL은 {contrast('A','uniform')['improved']}개 영상에서 더 정확했고 {contrast('A','uniform')['worse']}개에서 덜 정확했다. "
        f"tIoU RL은 각각 {contrast('B','uniform')['improved']}개와 {contrast('B','uniform')['worse']}개였다. 평균 점수 차이는 Entropy RL {ci(contrast('A','uniform'))}점, tIoU RL {ci(contrast('B','uniform'))}점이다.",
        f"**시각을 고르는 모델을 학습한 효과**는 학습 전 모델이 직접 고른 경우({raw['miou']:.2f}점)와 비교한다. "
        f"Entropy RL은 {ci(contrast('A','untrained'))}점, tIoU RL은 {ci(contrast('B','untrained'))}점 차이다. 두 구간 모두 0을 포함해, 학습이 정확도를 높였다는 근거가 부족하다.",
        '그림에서 한 행은 두 방법의 비교다. 왼쪽에 적힌 방법의 점수에서 오른쪽 방법의 점수를 뺐다. 점이 0보다 왼쪽이면 앞 방법의 평균이 더 낮다. 가로선과 본문의 대괄호는 모두 95% 신뢰구간을 나타낸다.',
        picture('paired','같은 Test 영상에서 두 방법의 mIoU 차이'),
        '## 3. 두 정책은 실제로 어느 시각을 더 봤나',
        f"두 RL 방법은 {n}개 중 {count_equal('timestamps')}개 영상에서 시각 목록이 똑같았다. "
        f"실제로 입력한 프레임이 같은 영상은 {count_equal('frame_ids')}개, 최종 예측 구간이 같은 영상은 {count_equal('interval')}개, tIoU가 같은 영상은 {primary['tied']}개였다. 시각을 다르게 적어도 가장 가까운 미사용 프레임은 같을 수 있다. 예측이 달라도 GT와 겹치는 비율이 같을 수 있다.",
        '아래 그림은 각 영상을 길이에 따라 10등분한 뒤, 새로 뽑은 이미지가 어느 구간에 속하는지 센 결과다. 예를 들어 30초 영상의 첫 10%는 시작부터 3초 직전까지다. '
        f"한 행의 분모는 해당 방법이 Test 전체에서 새로 뽑은 {u['new']:,}장이다. 처음부터 있던 {b['frames']:,}장은 세지 않았다.",
        locations,
        f"영상의 **첫 10%**에서 뽑은 이미지는 uniform 추가가 {u['bin_0']:,}장({100*u['bin_0']/u['new']:.1f}%), 학습 전 모델이 시각을 고르면 {raw['bin_0']:,}장({100*raw['bin_0']/raw['new']:.1f}%), "
        f"Entropy RL이 {e['bin_0']:,}장({100*e['bin_0']/e['new']:.1f}%), tIoU RL이 {t['bin_0']:,}장({100*t['bin_0']/t['new']:.1f}%)이었다. 학습 전부터 초반에 몰렸고, 두 보상으로 학습한 뒤에도 이 경향이 남았다.",
        '### GT 구간을 한 번이라도 더 본 영상은 몇 개인가',
        f"Entropy RL이 추가한 이미지 가운데 GT 구간에 들어간 것은 {e['in_gt']:,}장이다. uniform 추가의 {u['in_gt']:,}장보다 많다. "
        f"하지만 한 장이라도 GT 구간 안에 들어간 **영상 수**는 Entropy RL이 {e['hit']}개, tIoU RL이 {t['hit']}개, uniform 추가가 {u['hit']}개였다. 차이가 난 이유는 일부 영상의 GT 구간을 여러 번 본 데 있다.",
        coverage,
        f"파란 막대는 **{u['new']:,}장 중 GT 구간에 들어간 이미지의 비율**, 초록 막대는 **{n}개 영상 중 이런 이미지가 한 장 이상 있는 영상의 비율**이다. "
        f"한 장 이상 들어간 영상만 보면 GT 구간에서 새로 뽑은 이미지가 영상당 평균 uniform 추가 {u['in_gt']/u['hit']:.1f}장, Entropy RL {e['in_gt']/e['hit']:.1f}장, tIoU RL {t['in_gt']/t['hit']:.1f}장이었다.",
        '아래 표는 두 가지 방식으로 프레임 비율을 계산했다. ‘전체 기준’은 긴 영상일수록 뽑은 장수가 많아 더 큰 비중을 갖는다. ‘영상별 평균’은 영상마다 비율을 구한 뒤 각 영상에 같은 비중을 준다. GT 포함 여부는 원본 이미지가 표시되는 시각(PTS)이 GT의 시작과 끝 사이에 있는지로 판단했다.',
        table(['방법','추가 장수','GT 구간 안의 장수 (전체 기준)','영상별 평균 %',f'한 장 이상인 영상 / {n}','mIoU 점'],[
            [z['label'],f"{z['new']:,}",f"{z['in_gt']:,} ({100*z['in_gt']/z['new']:.1f}%)",f"{z['per_video_pct']:.1f}",z['hit'],f"{z['miou']:.2f}"] for z in a.values() if z['added']]),
        'Zero-shot과 GT-SFT의 uniform 추가는 같은 이미지를 썼다. 두 행의 장수를 합산하지 않는다. GT 구간 안의 이미지가 있는지와 그 장면의 시작·끝을 정확히 예측했는지는 별개다. 초반에 몰린 현상만으로 성능 차이의 원인을 확정할 수 없다.',
        ' · '.join(ref(run/'metrics'/('sampling_'+name+'.csv'),out,label) for name,label in [('summary','조건별 통계 CSV'),('queries','영상별 프레임 수·위치·점수 CSV')]),
        '## 4. 모델이 더 확신하면 GT에도 가까워질까',
        '시작과 끝을 초 단위 숫자로 답할 때 모델이 특정 숫자에 얼마나 높은 확률을 주는지 봤다. 후보 사이에서 확률이 많이 갈릴수록 불확실성 지표인 entropy(H)가 크다. '
        'H가 낮아지면 모델이 더 확신한다고 해석했다. 이 지표 자체는 답이 맞을 확률을 뜻하지 않는다.',
        uncertainty('A')+' '+uncertainty('B'),
        '그림의 점 하나는 영상 하나다. 오른쪽일수록 프레임을 더 본 뒤 불확실성이 줄었고, 위쪽일수록 GT와 더 많이 겹쳤다. 오른쪽 아래 붉은 점에서는 Entropy RL의 보상 기준과 정확도가 반대 방향으로 움직였다.',
        picture('entropy','프레임을 더 보기 전과 후의 불확실성 및 정확도 변화'),
        '각 행의 비교 기준은 같은 영상의 Zero-shot uniform 2 FPS 답이다. H의 단위는 nat이며 ‘처음 H − 최종 H’가 양수이면 불확실성이 줄었다. ‘동시 하락’은 H와 tIoU가 함께 낮아진 경우다. 마지막 두 열은 같은 영상 수를 각각 전체 영상 수와 H가 줄어든 영상 수로 나눴다. GT-SFT는 같은 방식으로 H를 계산하지 않아 이 표에서 뺐다.',
        entropy,
        f"Entropy RL의 전체 평균 H는 처음 {stats['initial']['mean_h']:.4f}에서 {stats['A']['mean_h']:.4f}로 오히려 커졌다. 일부 영상에서 보상이 원하는 방향으로 바뀌어도 Test 전체에서 불확실성이나 위치 오차가 줄어든다고 보기 어렵다.",
        '## 5. 평균 점수에 가려진 차이',
        '아래 그림은 모두 **Zero-shot uniform 2 FPS**를 기준으로 비교한다. 막대 한 줄이 Test 전체다. 한 영상에서 tIoU가 조금 올라도, 크게 올라도 개선 1건으로 센다. 점수 차이의 크기는 앞의 mIoU 표에서 확인할 수 있다.',
        changes,
        f"초당 두 장을 넣었을 때 GT-SFT는 Zero-shot보다 {s['gain']}개 영상에서 개선되고 {s['loss']}개에서 악화됐다. tIoU 0.5 이상을 성공으로 보면 실패에서 성공으로 바뀐 영상이 {s['corrected']}개, 반대가 {s['damaged']}개다.",
        f"학습 전 모델에 프레임만 고르게 더했을 때는 {u['gain']}개 개선, {u['tie']}개 동점, {u['loss']}개 악화였다. 0.5 기준으로 실패에서 성공으로 바뀐 영상은 {u['corrected']}개, 반대는 {u['damaged']}개다. 아래 두 영상은 각각 개선 폭과 하락 폭이 가장 큰 사례다.",
        uniform_case(1),uniform_case(-1),
        '### 각각의 RL 방법이 가장 크게 앞선 사례',
        '이번에는 같은 영상에서 Entropy RL의 tIoU에서 tIoU RL의 tIoU를 빼고 100을 곱했다. 양수는 Entropy RL 쪽이 더 정확하다는 뜻이다. 영상 ID를 누르면 두 예측 구간과 입력 시각을 직접 볼 수 있다.',
        f"첫 절의 {sample_link(example)}에서는 Entropy RL이 {example['delta_A_B_points']:+.2f}점 앞섰다. 검증 대상 문장은 ‘{example['query']}’였다.",case(worst),
        f"첫 사례 하나가 Test 전체 평균 차이에 기여한 값은 {example['delta_A_B_points']:.2f}점을 {n}개 영상으로 나눈 {example['delta_A_B_points']/n:+.2f}점이다. 몇몇 큰 변화가 승패 횟수와 평균 점수의 방향을 다르게 만들 수 있다.",
        '### 모델은 더 확신했지만 예측이 크게 빗나간 사례']
    harms={}
    for m in POLICIES:
        indexes=[i for i,q in enumerate(d['queries']) if q[m+'_H_drop_iou_loss']]
        if indexes:
            i=min(indexes,key=lambda i:(d['queries'][i][m+'_iou']-d['queries'][i]['initial_iou'],d['queries'][i]['sample_key']))
            harms.setdefault(i,[]).append(m)
    for i,ms in harms.items():
        q=d['queries'][i]
        body += [' · '.join(LABEL[m] for m in ms)+'에서 H가 줄어든 영상 중 첫 답에 비해 tIoU가 가장 많이 떨어진 사례다.',
                 case(i),' '.join(f"{LABEL[m]}의 H는 {q['initial_H']:.3f}에서 {q[m+'_H']:.3f}로 내려갔고, tIoU도 {q['initial_iou']:.3f}에서 {q[m+'_iou']:.3f}로 낮아졌다." for m in ms)]
    body += [
        '## 6. 학습할 때 보상은 후보를 얼마나 자주 구별했나',
        '학습 중에는 한 질문마다 다시 볼 시각을 고른 목록 네 개를 비교했다. 네 목록의 보상이 모두 같으면 그 질문에서는 어떤 목록을 더 선호해야 할지 배울 수 없다. 표는 이런 동점이 얼마나 자주 나왔는지 보여 준다.',
        timing,
        f"방법마다 Train 256개 질문을 다섯 번 반복해 총 {training['A']['groups']:,}번 비교했고, 시각 목록을 {training['A']['rollouts']:,}개씩 생성했다. Entropy RL은 후보를 더 자주 구별했지만 Test 성능에서 뚜렷한 우위로 이어지지 않았다.",
        '그림 왼쪽은 학습을 한 바퀴 마칠 때마다 같은 Val 96개 영상에서 측정한 mIoU다. 오른쪽은 각 바퀴에서 Train 256개 질문 중 후보가 모두 동점인 비율이다. 두 방법 모두 사전에 정한 5 epoch 가중치로 Test를 평가했다.',
        picture('training','학습 경과에 따른 Val 성능과 Train 보상 동점 비율'),
        '## 7. 어디까지 해석할 수 있나',
        f"Charades-TimeLens에서 고정한 Train 256개, Val 96개, Test {n}개의 분할을 사용했다. 영상마다 질문이 하나다. 같은 Test를 이전 실험에도 썼으므로 새 영상에서도 같은 차이가 날지는 따로 확인해야 한다.",
        '두 보상의 차이를 주 비교로 정했다. 나머지는 어떤 현상이 함께 나타났는지 살펴본 비교다. 같은 영상을 두 방법에 묶어 신뢰구간을 구했다. 이 구간은 평가 영상 표본에 따른 차이만 반영한다. 학습을 여러 번 반복했을 때의 변동은 알 수 없다.',
        '[학습 조건·프레임 수·Val 전체 지표·재현 명령](APPENDIX.md) · '+
        ' · '.join(ref(run/'metrics'/(k+'.csv'),out,title) for k,title in
            [('test','Test 전체 지표'),('paired','방법별 차이'),('queries','질문별 CSV'),('val','Val CSV'),('training','학습 CSV')])]
    appendix=[
        f'# Charades-TimeLens · Entropy RL과 tIoU RL의 프레임 선택 비교 부록 · Test pilot {n} query',
        '[주 보고서로 돌아가기](REPORT.md)',
        '이 부록은 추가로 볼 시각을 고르는 두 모델을 같은 조건에서 학습하고 평가한 절차를 설명한다. **Entropy RL**은 모델이 시작·종료 시각을 답할 때 불확실성이 얼마나 줄었는지, **tIoU RL**은 예측이 GT 구간에 얼마나 가까워졌는지를 보상으로 사용했다.',
        '## 1. Test 영상 한 편에 이미지를 몇 장씩 넣었나',
        f"Test {n}개 영상의 길이는 중앙값 {np.median(D):.1f}초, 범위 {D.min():.1f}–{D.max():.1f}초였다. 원본 영상은 {fps.min():.2f}–{fps.max():.2f} FPS다. FPS는 초당 이미지 수다.",
        f"**처음 볼 때**는 영상 전체에서 초당 두 장을 목표로 뽑았다. Test 전체에서 {b['frames']:,}장이다. 각 영상의 입력 장수를 영상 길이(초)로 나눈 뒤 평균하면 {rate(b)}다. 괄호는 영상별 최솟값과 최댓값이다. 정수 초를 기준으로 장수를 정해서 목표와 조금 다르다.",
        f"**추가로 볼 때**는 방법마다 {u['new']:,}장을 더해 총 {u['frames']:,}장을 썼다. 영상당 평균 {added.mean():.1f}장, 중앙값 {np.median(added):.0f}장, 범위 {int(added.min())}–{int(added.max())}장을 추가했다. 추가 후 영상별 평균은 {rate(u)}다. 모델이 시각을 고르면 간격이 달라지므로 특정 구간의 밀도는 이 평균과 다를 수 있다.",
        '처음 뽑은 이미지가 N장이면 다시 볼 시각은 K = floor(N/4 + 0.5)개다. floor는 소수점 아래를 버린다. 시각 하나마다 두 장을 더한다. 예를 들어 처음에 60장을 봤다면 15개 시각을 골라 30장을 더 본다. uniform 추가는 영상 전체에 고르게 시각을 배치하고, 모델 선택 조건은 시각을 직접 생성한다.',
        '### 모델이 적은 시각과 실제 이미지가 다른 이유',
        '모델은 영상의 길이, 질문, 처음 본 이미지와 첫 답을 바탕으로 시각 목록을 만든다. 영상 길이가 D초이면 0부터 floor(10D)까지의 정수를 허용한다. 단위는 0.1초다. 예를 들어 30초 영상에서 099는 9.9초다.',
        '이 숫자를 초로 바꾼 값이 요청 시각이다. 원본에서 요청에 가장 가까운 미사용 인접 이미지 두 장을 골라 처음 뽑은 이미지와 시간순으로 합친다. 같은 시각을 여러 번 적어도 한 번 쓴 이미지는 다시 뽑지 않는다. Qwen3-VL은 인접한 두 장을 시간축에서 병합해 하나의 시각을 표시한다. 표의 장수는 병합 전 개별 이미지를 센다.',
        table(['시각을 고른 방법','적은 시각 수','중복 시각 수','추가 장수','평균 거리 (초)'],[
            [z['label'],f"{z['requests']:,}",z['repeated'],f"{z['new']:,}",f"{z['offset_s']:.3f}"] for z in (raw,e,t)]),
        '중복은 한 영상에서 앞서 적은 시각을 다시 적은 횟수다. 평균 거리는 각 요청 시각과 거기에 연결된 두 이미지의 실제 표시 시각(PTS) 평균이 몇 초 떨어졌는지 계산한 뒤 모든 요청에 걸쳐 평균한 값이다.',
        '## 2. 성능과 불확실성을 어떻게 계산했나',
        'tIoU는 예측과 GT가 공통으로 포함한 시간의 길이를 둘 중 하나라도 포함한 시간의 길이로 나눈 값이다. 0에서 1 사이이고 높을수록 좋다. mIoU는 영상별 tIoU 평균에 100을 곱한 점수다. R@τ는 tIoU가 τ 이상인 영상의 백분율이다. τ는 0.3, 0.5, 0.7을 썼다.',
        '모델이 출력한 시각을 반올림하거나 영상 범위에 맞춰 자르기 전에 채점했다. 시각을 읽지 못했거나 답이 끝나지 않았거나 구간이 무효이면 0점으로 분모에 포함했다.',
        f"방법 간 차이는 같은 Test 영상 {n}개에서 구했다. 영상 한 편에 대한 두 점수를 묶고, 이 묶음을 중복을 허용해 {n}개씩 다시 뽑았다. 이 과정을 2,000회 반복해 평균 차이의 2.5백분위와 97.5백분위를 95% 신뢰구간으로 썼다(영상 단위 paired bootstrap, seed 42).",
        '불확실성 H는 모델이 실제로 생성한 답에서 시작·종료 시각의 정수부 숫자를 쓸 때 측정한다. 각 숫자를 쓰기 직전까지 생성한 내용을 고정하고, 다음 token 후보 중 점수(logit)가 높은 30개의 확률을 FP32 softmax로 다시 계산한다. 이 30개 확률 p에 대해 entropy = −Σ p ln p를 구한다.',
        '시작 시각에 속한 숫자들의 entropy와 종료 시각에 속한 숫자들의 entropy를 각각 평균한 뒤 두 평균에 절반씩 가중치를 준다. 단위는 nat이다. 값이 낮을수록 모델이 소수의 후보에 높은 확률을 줬다는 뜻이다. 실패한 답에는 최댓값 ln(30)을 부여했다.',
        '## 3. 추가로 볼 시각을 어떻게 학습했나',
        'Qwen3-VL-8B-Instruct와 H200 한 장을 사용했다. 가중치 정밀도는 BF16, seed는 42다. 기존 TimeLens 전처리와 입력 크기, 원본 표시 시각, 질문과 답을 해석하는 코드를 유지했다.',
        '처음과 마지막 답은 원본 모델이 각 단계의 영상과 질문을 보고 생성한다. 매 단계에서 가장 확률이 높은 token을 고르는 greedy 방식을 썼다. 첫 답은 다시 볼 시각을 고를 때 제공했고, 최종 답은 독립적으로 생성했다. 학습한 소형 가중치(LoRA)는 시각 목록을 만들 때만 켰다.',
        '- **Entropy RL**의 보상은 처음 H에서 나중 H를 뺀 값이다. GT 파일을 학습 중 열지 않았다.\n'
        '- **tIoU RL**의 보상은 나중 tIoU에서 처음 tIoU를 뺀 값이다. 이 값을 계산할 때 GT 구간을 썼다.',
        '한 질문에 대해 온도 1로 시각 목록 네 개를 독립적으로 뽑았다. 목록마다 최종 답을 한 번씩 생성한다. 각 목록의 보상이 네 개의 평균보다 높으면 비슷한 목록을 더 자주 생성하도록, 낮으면 덜 자주 생성하도록 학습했다.',
        '### 구현과 최적화 설정',
        '두 방법은 같은 초기 LoRA 가중치와 같은 데이터 순서로 각각 학습했다. decoder의 q/v projection에 rank 8, alpha 16, dropout 0을 적용했다. AdamW의 학습률은 5×10⁻⁶으로 고정했다. weight decay와 warm-up은 0이고 gradient norm은 1로 제한했다.',
        '네 보상의 평균을 μ, 모표준편차를 σ라고 하면 advantage = (보상 − μ) / (σ + 10⁻⁶)다. 손실은 −mean(advantage × 목록의 log probability)다. 시각 형식과 허용 범위를 적용한 분포에서 각 token의 log probability를 더해 목록의 값을 구했다. 보상은 미분하지 않았다.',
        '실효 batch size는 질문 4개다. 한 번에 4개 질문 × 질문당 목록 4개를 반영했다. Train 256개 질문을 한 바퀴 돌 때마다 64번씩, 5 epoch 동안 총 320번 가중치를 갱신했다.',
        '## 4. 두 방법의 출발점이 같았는지 확인한 방법',
        '학습 전 길이가 다른 Train 영상 두 개로 검증했다. 두 실험의 난수를 맞췄을 때 같은 순번의 목록과 프레임, 첫 답과 최종 답이 일치했다. 실제 학습 첫 batch의 질문 4개도 두 실험의 생성 기록 식별자가 일치했다. Entropy RL에서 학습용 GT 파일을 연 기록은 0회였다.',
        '한 행은 영상 한 편이다. 오른쪽 두 열의 숫자 네 개는 같은 질문에 대해 뽑은 목록 네 개를 순서대로 채점한 값이다. 첫 영상에서는 불확실성이 줄었는데 정확도도 떨어졌다. 두 보상이 같은 답을 다르게 평가한 예다.',
        table(['영상','길이 (초)','목록당 시각 수','목록·이미지·답','Entropy RL 보상 (nat)','tIoU RL 보상'],[
            [z['video_id'],f"{z['D']:.2f}",z['K'],'일치',*[' / '.join(f'{x:+.4f}' for x in z[m]) for m in POLICIES]]
            for z in d['smoke']['checks']]),
        '보상이 네 개 모두 같으면 그 질문의 advantage와 손실 기여가 모두 0이다. 한 batch의 모든 질문이 동점이어도 gradient를 0으로 두고 AdamW의 갱신 횟수와 누적 상태를 업데이트했다. 이 처리를 추가한 뒤 같은 검증을 반복했다.',
        '## 5. Val 96개 질문에서 본 학습 경과 · pilot',
        '각 행은 같은 Val 영상 96개를 한 번씩 평가한 결과다. epoch은 Train 질문 256개를 모두 한 번씩 학습한 횟수다. 두 방법 모두 5 epoch 가중치를 Test에 썼다. Val은 학습 경과를 확인하는 데 사용했다.',
        table(['방법','epoch','mIoU 점','R@0.3 %','R@0.5 %','R@0.7 %','무효 답 수'],[
            [r['label'],r['epoch'],*[f'{r[k]:.2f}' for k in METRICS],r['failed']] for r in d['val']]),
        '## 6. Train 256개 질문에서 받은 보상과 학습 시간 · pilot',
        '한 행에서 평균 보상은 256개 질문 × 목록 4개의 보상을 평균한 값이다. Entropy RL은 nat, tIoU RL은 tIoU 단위라 숫자의 크기를 직접 비교할 수 없다. 평균 손실은 질문별 정책 손실을 평균한 학습 점검용 지표다. 마지막 열은 네 목록이 모두 동점이었던 질문의 비율이다.',
        table(['방법','epoch','평균 보상','평균 손실','동점 질문 / 전체'],[
            [r['label'],r['epoch'],f"{r['mean_reward']:+.5f}",f"{r['mean_loss']:+.5f}",frac(r['tied_n'],r['groups'])] for r in d['train']]),
        '아래에서 ‘모두 동점’은 한 번의 갱신에 사용한 질문 4개가 각각 동점이었던 경우다. 평균 gradient norm은 크기를 제한하기 전 갱신별 L2 norm을 평균했다. 경과 시간은 해당 epoch의 갱신 시간 합계, 메모리는 해당 epoch 종료까지 PyTorch가 최대로 할당한 양이다.',
        table(['방법','epoch','모두 동점 / 갱신 수','평균 gradient norm','경과 (초)','최대 메모리 (GiB)'],[
            [r['label'],r['epoch'],f"{r['all_tied_updates']} / {r['updates']}",f"{r['mean_grad_norm']:.4f}",f"{r['update_seconds']:.2f}",f"{r['peak_gib']:.2f}"] for r in d['train']]),
        f"실행 로그에 기록된 전체 경과 시간은 {gate['elapsed_seconds']:,.1f}초다. 주 보고서의 방법별 학습 시간은 H200의 계산이 끝날 때까지 기다려 측정한 갱신 시간의 합이다. CPU 입력 준비도 포함한다. 먼저 실행한 Entropy RL이 GT 없이 생성한 첫 답을 저장했고 tIoU RL이 재사용했다.",
        'tIoU RL 학습 중 같은 H200에서 이미 저장한 가중치의 Val 평가도 진행했다. 학습 시간에는 GPU를 함께 사용한 영향이 포함된다. 최대 메모리는 각 학습 프로세스의 할당량만 집계했다. 따라서 두 학습 시간의 차이를 순수한 GPU 연산량 차이로 해석하기 어렵다.',
        'Val 예측을 모두 검증한 뒤 Test를 시작했다. 평가 프로세스가 질문을 나눠 맡았으며 각 조건과 질문에 대해 greedy 방식으로 목록 하나만 생성했다. 저장된 예측은 재사용했다.',
        '## 7. 재현과 재개',
        '첫 실행과 중단 후 재개에는 아래 명령을 쓴다.',
        '```bash\ncd /home/irteam/experiments/fine-tuning\npython3 _lib/voi/launch.py\n```',
        '채점이 끝난 기존 결과에서 보고서와 그림만 다시 만들려면 다음 명령을 쓴다.',
        '```bash\ncd /home/irteam/experiments/fine-tuning\nsource env.sh\nCUDA_VISIBLE_DEVICES="" "$PY" -B -m voi.report --run artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256\n```',
        '학습과 Val 예측을 병행하려면 두 정책이 첫 갱신을 마치고 가중치가 저장된 뒤 별도 터미널에서 아래 명령을 실행한다. 학습이 끝나면 메인 실행이 남은 Val과 Test 평가를 자동으로 진행한다.',
        '```bash\ncd /home/irteam/experiments/fine-tuning\nsource env.sh\n"$PY" -B -m voi.evaluate prefetch >> artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/logs/validation.log 2>&1\n```',
        ' · '.join(ref(run/'metadata'/p,out,name) for p,name in [('TimeLens_VoI.md','실험 명세 원문'),('run.json','환경과 분할'),('scored.json','채점 검산 기록')]),
        ' · '.join(ref(p,out,LABEL[m]+' 원자료') for m,p in d['paths'].items()),
        '원자료에서 A는 Entropy RL, B는 tIoU RL이다. GT-SFT는 기존 결과 파일에서 epoch_5의 uniform 2 FPS와 uniform 추가 응답을 각각 가져왔다. 같은 Test를 여러 실험에서 사용했으므로 후속 실험을 선택하는 과정에서 생긴 편향이 남을 수 있다.']
    write(out/'REPORT.md','\n\n'.join(body)+'\n')
    write(out/'APPENDIX.md','\n\n'.join(appendix)+'\n')


def generate(run=RUN):
    from voi import view
    run=Path(run).resolve()
    require(run==RUN.resolve(),'unexpected run path')
    with (run/'metadata/report.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        data=load(run)
        data['figures']=figures(data)
        documents(data,OUT)
        checked=view.publish(data,OUT)
        files=[*OUT.glob('*.md'),*OUT.glob('*.html'),*OUT.glob('*.png'),*(run/'web').glob('*'),
               *(run/'metrics').glob('*.csv'),*(run/'figures').glob('*')]
        result=dict(complete=True,at=stamp(),scored_sha256=sha(run/'metadata/scored.json'),
                    primary=data['contrasts'][0],queries=len(data['queries']),**checked,
                    outputs={p.relative_to(ROOT).as_posix():sha(p) for p in files if p.is_file()})
        save(run/'validation/complete.json',result)
        print('TimeLens VoI report complete',result['primary'],result['viewer'],flush=True)
        return result


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--run',type=Path,default=RUN)
    generate(p.parse_args().run)
