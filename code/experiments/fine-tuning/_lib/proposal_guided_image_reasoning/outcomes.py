"""Completed epochs only. Every comparison joins the same manifest keys and video GT."""
from .core import *
from .report import NAMES,table,csvout,avg,figout,link,chart,axes,FONT
from .pipeline import baseline
from collections import Counter
from confidence_analysis import ranks,boot_weights
import numpy as np
import re,math,itertools

def fmt(x):
    return '—' if x is None else f'{x:.2f}'
def rate(n,d):
    return f'{n}/{d} ({100*n/d:.1f}%)' if d else '—'
def scores(x):
    v=np.asarray(x)
    return np.stack([v,*[v>=t for t in (.3,.5,.7)]],1)*100
def vector(x):
    return [fmt(v) for v in scores(x).mean(0)]
M=['mIoU','R@0.3','R@0.5','R@0.7']
def collect(scope,arm,epoch,km=None):
    where=lambda k:group_path(scope,arm,epoch,k,km)
    seal=where('x').parent.parent/'complete.json'
    if not seal.exists():return []
    h=read(seal)
    assert h['queries']==len(keys(scope)) and h['epoch']==epoch and h['arm']==arm
    assert sha(checkpoint(arm,epoch))==h['weights_sha256']
    return [read(where(k)) for k in keys(scope)]

def summarize(rows,scope):
    values=[];first=[];times=[];frames=[];ce=[[],[],[]];positions=[];count=Counter()
    for g in rows:
        initial=g['initial']['iou']
        first.append(initial)
        ids=g['initial_input']['frame_ids']
        times.append(g['wall_seconds'])
        count['tied']+=g['tied']
        count['first_frames']+=len(ids)
        count['initial_tokens']+=len(g['initial']['ids'])
        for r in g['rollouts']:
            f=r['final'];v=f['iou'];values.append(v)
            count['tokens']+=len(f['ids']);count['cut_final']+=not f['eos']
            count['failed']+=bool(f['failure'])
            count['wrong']+=initial<.5
            count['corrected']+=initial<.5<=v
            count['damaged']+=v<.5<=initial
            count['gains']+=v>initial+1e-10
            count['losses']+=v<initial-1e-10
            seen=set();hit=set()
            if 'qa' in r:ce[r['qa']['turn']-1].append(r['qa']['reward'])
            for h in r['rounds']:
                t=h['requested']
                positions.append(t/g['duration'])
                count['tokens']+=h['policy_tokens']+h['answer_tokens']
                count['policy_tokens']+=h['policy_tokens'];count['answer_tokens']+=h['answer_tokens']
                count['cut_answer']+=h['answer_truncated']
                count['cut_policy']+=h['policy_truncated']
                q=re.sub(r'\W+',' ',h['task'].lower()).strip()
                count['repeat']+=bool(q and q in seen)
                seen.add(q)
                obs=h['observation']
                pts=obs['source_pts']
                frames.extend(z/g['duration'] for z in pts)
                count['gtframes']+=sum(g['gt'][0]<=z<=g['gt'][1] for z in pts)
            for a in r['actions']:count['cut_'+a['field']]+=a['truncated']
            n=len(r['merged_input']['frame_ids'])
            assert len(set(r['merged_input']['frame_ids']))==n
            count['fps']+=n/g['duration']
    n=len(values)
    return dict(scope=scope,method=NAMES[rows[0]['arm']],epoch=rows[0]['epoch'],k=rows[0]['k'] if scope!='train' else None,
        m=rows[0]['m'] if scope!='train' else None,queries=len(rows),paths=n,mean_tiou=avg(values),initial=avg(first),
        **dict(zip(M,scores(values).mean(0).tolist())),**{f'CE_gain_{j+1}':avg(group) if group else None for j,group in enumerate(ce)},
        ce_counts=[len(group) for group in ce],seconds=sum(times),seconds_per_query=avg(times),
        peak_gib=max(r['peak_gib'] for r in rows),new_frames=len(frames),first10_t=sum(z<.1 for z in positions),
        first20_t=sum(z<.2 for z in positions),first10_pts=sum(z<.1 for z in frames),first20_pts=sum(z<.2 for z in frames),
        new_per_path=len(frames)/n,fps_avg=count['fps']/n,**dict(count))

def learning():
    lines=[];val=[];training=[];combos=[]
    for a in ARMS:
        for epoch in range(4):
            if epoch:
                folder=RUN/'training'/a
                path=folder/'steps'/f'{epoch*64:04d}.json'
                header=checkpoint(a,epoch).parent/'checkpoint.json'
                if header.is_file() and path.exists():
                    groups=list(records('train',a,epoch))
                    stat=summarize(groups,'train')
                    ledger=[read(folder/'steps'/f'{i:04d}.json') for i in range(epoch*64-63,epoch*64+1)]
                    assert all(set(s['groups'])==set(s['order']) for s in ledger)
                    stat.update(step_seconds=sum(s['seconds'] for s in ledger),mean_loss=avg(s['loss'] for s in ledger),
                                steps=len(ledger),optimizer_step=64*epoch)
                    training.append(stat)
            rows=collect('val',a,epoch)
            if rows:val.append(summarize(rows,'val'))
    if not val:return ''
    csvout('validation',val);csvout('training',training)
    lines.append('## 학습한 뒤 Val 96개에서 더 정확해졌나?')
    lines.append('한 영상에 한 질문이 있습니다. tIoU는 예측과 GT가 겹친 시간을 둘의 합집합 길이로 나눈 값입니다. 구간을 읽지 못한 답은 0점입니다. mIoU는 전체 tIoU의 평균에 100을 곱한 값입니다. R@τ는 반올림 전 tIoU가 τ 이상인 영상의 비율(%)입니다. 모두 높을수록 좋습니다.')
    lines.append(table(['방법','epoch',*M,'추론 (초)','최대 GiB'],[[r['method'],r['epoch'] or '학습 전',*[fmt(r[j]) for j in M],fmt(r['seconds']),fmt(r['peak_gib'])] for r in val]))
    lines.append('표에는 96개가 모두 끝난 시점만 넣었습니다. 평가 시간은 저장된 첫 예측과 후보를 읽은 뒤 세 번 관측하고 최종 답을 내는 비용입니다. Guided는 이 표에서 K=8, M=2를 사용합니다.')
    fig=chart(6.2,'학습 시점별 위치 예측 성능','각 점은 같은 Val 96개에서 얻은 평균입니다. 0은 학습 전입니다.',96,'Val')
    ax=axes(fig,[.105,.27,.85,.48],'누적 학습량 (epoch)','mIoU (점)')
    for i,a in enumerate(ARMS):
        subset=[r for r in val if r['method']==NAMES[a]]
        if not subset:continue
        ax.plot([r['epoch'] for r in subset],[r['mIoU'] for r in subset],marker=['o','s'][i],color=['#155a80','#ae4b20'][i],label=NAMES[a],lw=2)
        best=max(subset,key=lambda r:r['mIoU'])
        lines.append(f"{NAMES[a]}는 현재 {best['epoch']} epoch에서 {best['mIoU']:.2f}점으로 가장 높습니다. 학습 전과의 차이는 {best['mIoU']-subset[0]['mIoU']:+.2f}점입니다.")
    ax.set_xticks(range(4))
    ax.set_xlim(-.1,3.1)
    lines.append(figout(fig,ax,'validation_curve',2))
    if training:
        lines+=['### 질문에 답을 붙이면 GT 구간을 더 잘 예측했나?',
            '영상마다 세 번 중 한 회차만 골라 GT 숫자를 맞히기 어려운 정도인 CE를 측정합니다. 현재까지 본 화면과 시각을 고정하고 해당 질문과 답만 덧붙입니다. 표의 CE 감소량은 추가 전 CE에서 추가 후 CE를 뺀 값입니다. 양수일수록 GT의 정수부 숫자에 높은 확률을 준 것입니다. 세 열은 서로 다른 영상의 평균이며 같은 영상의 시간 변화로 해석할 수 없습니다.',
            table(['방법','epoch','학습 시간 (분)','최대 GiB','보상 동률 / 256','평균 보상','1회 CE 감소','2회','3회'],[[r['method'],r['epoch'],fmt(r['step_seconds']/60),fmt(r['peak_gib']),r['tied'],f"{r['mean_tiou']:.3f}",*[f"{r['CE_gain_'+str(j)]:+.4f}" for j in range(1,4)]] for r in training]),
            '각 epoch는 256개 query에서 네 경로씩 생성한 1,024개 응답입니다. 평균 보상은 학습 과정에서 얻은 최종 tIoU입니다. 각 영상의 경로 네 개에서 모집단 표준편차에 0.000001을 더해 표준화합니다. 보상이 모두 같아도 선택 회차의 질문 token에는 CE 감소량을 −1~1로 제한한 값의 절반이 더해집니다. 나머지 질문과 모든 시각에는 표준화한 경로 보상만 적용합니다.',
            table(['방법','epoch','반복 질문 / 후속 질문','생성 token','질문 제한 도달','시각 제한 도달','이미지 답변 제한 도달','최종 답 제한 도달'],[[r['method'],r['epoch'],rate(r['repeat'],2*r['paths']),r['tokens'],rate(r['cut_question'],3*r['paths']),rate(r['cut_timestamp'],3*r['paths']),rate(r['cut_answer'],3*r['paths']),rate(r['cut_final'],r['paths'])] for r in training]),
            '반복은 문장부호와 대소문자를 무시한 같은 질문이 해당 경로에서 다시 나오는 경우입니다. 생성 token은 정책과 이미지 답변, 최종 구간 응답의 합입니다. 길이 제한까지 종료 token이 없는 응답은 제한 도달로 셉니다.']
    done=RUN/'training/B/complete.json'
    if done.exists():
        epoch=max(read(done)['val'],key=lambda q:(q['miou'],-q['epoch']))['epoch']
        cost=read(META/'profile.json')['independent']
        for km in KM:
            rows=collect('val','B',epoch,km)
            if not rows:continue
            r=summarize(rows,'val')
            r['proposal_s']=cost[str(km[0])]['total']
            r['estimated_e2e_s']=r['proposal_s']+r['seconds_per_query']
            combos.append(r)
        csvout('validation_km',combos)
        lines+=['## Guided에 몇 개의 후보를 줄까?',
            f'Val에서 선택한 epoch {epoch}의 가중치를 고정했습니다. K는 분기 예산이고 M은 모델에 보여 주는 대안의 최대 개수입니다. 전체 시간은 분기 비용과 Val의 세 번 관측 및 최종 구간 예측 시간을 합친 query당 추정치입니다.',
            table(['K','M',*M,'후보 생성 (초)','전체 (초)'],[[r['k'],r['m'],*[fmt(r[j]) for j in M],f"{r['proposal_s']:.3f}",f"{r['estimated_e2e_s']:.3f}"] for r in combos])]
        fig=chart(6.2,'고정 가중치에서 후보 수의 영향','같은 Val 영상에서 K와 M만 바꿔 비교했습니다.',96,'Val')
        ax=axes(fig,[.10,.27,.86,.48],'추가 분기 K / 최대 제안 개수 M','mIoU (점)')
        ax.bar(range(len(combos)),[r['mIoU'] for r in combos],color='#1b7277',width=.55,label='Proposal-Guided Image Reasoning')
        ax.set_xticks(range(len(combos)),[f"{r['k']} / {r['m']}" for r in combos])
        ax.set_ylim(0,max([r['mIoU'] for r in combos]+[1])*1.19)
        lines.append(figout(fig,ax,'ablation',1))
        if (META/'selection.json').exists():
            win=read(META/'selection.json')['B']
            lines.append(f"최고점과 0.5%p 안에서 가장 빠른 K={win['k']}, M={win['m']}을 선택했습니다. Test를 열기 전에 이 조합을 고정했습니다.")
    return '\n\n'.join(lines)

def final_test():
    chosen=read(META/'selection.json')
    actual={a:collect('test',a,chosen[a]['epoch']) for a in ARMS}
    rows=[read(branch_path('test',key)) for key in keys('test')]
    assert len(set(r['video_id'] for r in rows))==256
    old=baseline('test')
    methods=['Zero-shot 2 FPS','Uniform Sampling 3 FPS',*NAMES.values()]
    values=[]
    for cond in ('B','U'):
        cached=[old[r['sample_key'],cond] for r in rows]
        assert all((r['video_id'],r['gt'],r['query'])==(t['video_id'],t['gt'],t['query']) for r,t in zip(rows,cached))
        values.append([c['iou'] for c in cached])
    for a in ARMS:
        assert all((r['sample_key'],r['gt'])==(t['sample_key'],t['gt']) for r,t in zip(rows,actual[a],strict=True))
        values.append([g['rollouts'][0]['final']['iou'] for g in actual[a]])
    vals=np.asarray(values)
    means=np.array([scores(v) for v in vals])
    # Match the fixed video resampling matrix of the comparison board.
    weights=boot_weights(256,draws=5000)/256
    estimates=means.mean(axis=1)
    stats=[];effects=[]
    for i,m in enumerate(methods):
        ci=np.percentile(weights@means[i],[2.5,97.5],axis=0)
        row=dict(method=m,queries=256)
        for j,field in enumerate(M):
            row[field]=estimates[i,j];row[field+'_lo']=ci[0,j];row[field+'_hi']=ci[1,j]
        stats.append(row)
        for ref in range(i):
            diffs=means[i]-means[ref]
            bounds=np.percentile(weights@diffs,[2.5,97.5],axis=0)
            for j,field in enumerate(M):
                effects.append(dict(method=m,reference=methods[ref],metric=field,delta=diffs[:,j].mean(),
                         lo=bounds[0,j],hi=bounds[1,j],improved=int((diffs[:,j]>1e-8).sum()),
                         worse=int((diffs[:,j]<-1e-8).sum()),same=int((abs(diffs[:,j])<=1e-8).sum())))
    csvout('test_scores',stats);csvout('test_paired',effects)
    main=[r for r in effects if r['metric']=='mIoU']
    diff=main[-1]
    text='구간이 0을 포함해 개선 방향은 확실하지 않습니다.' if diff['lo']<=0<=diff['hi'] else '구간 전체가 0보다 높습니다.' if diff['lo']>0 else '구간 전체가 0보다 낮습니다.'
    lines=['## 두 방법 중 어느 쪽이 GT 구간을 더 잘 찾았나?',
       f"같은 Test 영상 256개에서 Free는 {estimates[2,0]:.2f}점, Guided는 {estimates[3,0]:.2f}점입니다. Guided에서 Free를 뺀 차이는 {diff['delta']:+.2f}점이고 영상별 paired bootstrap 95% 신뢰구간은 [{diff['lo']:+.2f}, {diff['hi']:+.2f}]입니다. {text}",
       table(['방법',*M],[[r['method'],*[f"{r[m]:.2f} [{r[m+'_lo']:.2f}, {r[m+'_hi']:.2f}]" for m in M]] for r in stats]),
       '대괄호는 동일한 영상 번호를 네 방법에 함께 적용해 복원 추출을 5,000번 반복한 2.5 및 97.5 백분위입니다. 앞의 두 행은 같은 고정 분할에서 이미 평가한 예측을 재사용했습니다. 서로 다른 seed로 학습했을 때의 변동은 이 신뢰구간에 포함되지 않습니다.',
       table(['방법','비교 기준','mIoU 차이','95% 신뢰구간','상승','하락','동률'],[[r['method'],r['reference'],f"{r['delta']:+.2f}",f"[{r['lo']:+.2f}, {r['hi']:+.2f}]",r['improved'],r['worse'],r['same']] for r in main])]
    fig=chart(6.5,'같은 영상에서 비교한 최종 성능','표시는 평균이고 오차 막대는 5,000회 영상별 bootstrap 95% 신뢰구간입니다.',256,'Test')
    ax=axes(fig,[.105,.28,.85,.47],'평가 지표','mIoU (점) 또는 성공률 (%)')
    for i,r in enumerate(stats):
        xx=np.arange(4)+(i-1.5)*.17
        ax.errorbar(xx,estimates[i],yerr=[[max(0,r[j]-r[j+'_lo']) for j in M],[max(0,r[j+'_hi']-r[j]) for j in M]],
            marker=['o','s','D','^'][i],ls='none',color=['#647487','#785a9b','#155a80','#ae4b20'][i],capsize=4,label=methods[i]+' · 95% CI')
    ax.set_xticks(range(4),M);ax.set_ylim(0,102)
    lines.append(figout(fig,ax,'test_intervals',2))
    profile=[];samples=[];per_method=[];hits=[]
    k,m=chosen['B']['k'],chosen['B']['m']
    conf=ranks([r['confidence'] if r.get('confidence') is not None else math.nan for r in rows])
    for i,r in enumerate(rows):
        c=r['conditions'][str(k)]
        props=actual['B'][i]['proposals']
        assert sorted(props)==sorted(c['proposals'][:m])
        best=r['analysis'][str(k)]['recall_'+str(m)]
        start=r['initial']['iou']
        tier='0' if start==0 else '<0.3' if start<.3 else '0.3–0.5' if start<.5 else '0.5–0.7' if start<.7 else '≥0.7'
        rec=dict(key=r['sample_key'],video=r['video_id'],confidence=r['confidence'],quintile=conf[i][1],initial_iou=start,
            iou_group=tier,proposal_recall_iou=best,proposal_hit=best>=.5,gt=r['gt'],duration_s=r['duration'],source_fps=r['source_fps'],
            zero_shot=vals[0,i],uniform=vals[1,i],free=vals[2,i],guided=vals[3,i],guided_minus_free=vals[3,i]-vals[2,i])
        for a in ARMS:
            g=actual[a][i];t=g['rollouts'][0]
            obs=t['rounds']
            pts=[pt for h in obs for pt in h['observation']['source_pts']]
            reqs=[h['requested'] for h in obs]
            inside=lambda z:any(l<=z<e for l,e in props)
            disagree=lambda z:any(l<=z<e and v>0 for l,e,v in c['disagreement'])
            span_hits=sum(any(l<=z<e for z in pts) for l,e in props)
            rec.update({a+'_prediction':t['final']['interval'],a+'_requests':reqs,a+'_pts':pts})
            hits.append(dict(method=NAMES[a],key=r['sample_key'],frames=len(pts),req_in=sum(map(inside,reqs)),
                frames_in=sum(map(inside,pts)),requests=3,unique=span_hits,available=len(props),
                req_disagree=sum(map(disagree,reqs)),pts_disagree=sum(map(disagree,pts))))
        samples.append(rec)
    csvout('test_samples',samples);csvout('test_observation',hits)
    for a in ARMS:
        stat=summarize(actual[a],'test')
        profile.append(stat)
        hit=Counter()
        for x in hits:
            if x['method']==NAMES[a]:hit.update({f:z for f,z in x.items() if isinstance(z,int)})
        per_method.append([NAMES[a],rate(hit['req_in'],768),rate(768-hit['req_in'],768),rate(hit['frames_in'],hit['frames']),
           rate(hit['req_disagree'],768),rate(hit['pts_disagree'],hit['frames']),f"{hit['unique']/256:.2f} / {hit['available']/256:.2f}"])
    csvout('test_behavior',profile)
    lines+=['## 추가 관측은 어디에서 이루어졌나?',
      table(['방법','요청 안','요청 밖','추가 프레임 안','의견 차이 영역의 요청','해당 영역의 프레임','확인 / 제공 후보 수'],per_method),
      '요청은 모델이 직접 쓴 시각입니다. 추가 프레임은 그 주변에서 실제로 읽어 온 이미지입니다. 안과 밖은 Guided가 받은 후보 중 어느 하나에 포함되는지를 뜻합니다. Free에도 비교용으로 같은 구간을 나중에 대조했습니다. 의견 차이 영역은 첫 답과 유효 분기가 다른 판단을 해 D(t)가 0보다 큰 시간입니다. 후보 안에 실제 프레임이 하나라도 있으면 그 후보를 한 번 확인한 것으로 세고 영상별 평균을 냈습니다.',
      table(['방법','오답 교정','기존 성공 훼손','첫 10% 요청','첫 20% 요청','첫 10% 프레임','첫 20% 프레임','GT 안의 프레임'],[[r['method'],rate(r['corrected'],r['wrong']),rate(r['damaged'],256-r['wrong']),rate(r['first10_t'],768),rate(r['first20_t'],768),rate(r['first10_pts'],r['new_frames']),rate(r['first20_pts'],r['new_frames']),rate(r['gtframes'],r['new_frames'])] for r in profile]),
      f"교정과 훼손은 첫 예측과 마지막 예측이 tIoU 0.5를 기준으로 반대편으로 이동한 비율입니다. 시간은 각 영상 길이로 나눴습니다. 원본 평균은 {avg(r['source_fps'] for r in rows):.2f} FPS, 처음 균등하게 추출한 실제 입력은 평균 {avg(len(r['initial_input']['frame_ids'])/r['duration'] for r in rows):.2f} FPS입니다. 각 방식은 평균 {profile[0]['new_per_path']:.1f}장을 추가해 전체 영상 기준 {profile[0]['fps_avg']:.2f} FPS가 됐습니다. 실제 입력 FPS는 프레임 수를 영상 길이로 나눈 값입니다. 추가 관측은 비균일하며 한 경로 안에 중복 프레임은 없습니다."]
    strata=[]
    for key in ('quintile','iou_group','proposal_hit'):
        for group in sorted(set(s[key] for s in samples),key=str):
            part=[s for s in samples if s[key]==group]
            a,b,init=[100*avg(s[c] for s in part) for c in ('free','guided','initial_iou')]
            strata.append(dict(group=key,level=group,n=len(part),initial=init,free=a,guided=b,free_change=a-init,guided_change=b-init,difference=b-a,
              success=100*avg(int(s['guided']>=.5) for s in part)))
    csvout('test_strata',strata)
    label={'quintile':'confidence Q','iou_group':'초기 tIoU ','proposal_hit':'후보 적중 '}
    lines+=['### 어떤 영상에서 결과가 달라졌나?',
       table(['그룹','영상 수','첫 답','Free','Guided','Free 변화','Guided 변화','Guided R@0.5'],[[label[r['group']]+str(r['level']).replace('True','성공').replace('False','실패'),r['n'],*[fmt(r[j]) for j in ('initial','free','guided','free_change','guided_change','success')]] for r in strata]),
       'Q1은 confidence가 가장 낮은 그룹입니다. 초기 tIoU 구간은 0을 따로 분리하고 경계값은 더 높은 그룹에 배정합니다. 후보 적중은 추가로 보여 준 후보 중 tIoU가 0.5 이상인 것이 있는지 뜻합니다. 영상 난이도가 서로 다를 수 있어 그룹 차이만으로 후보의 인과 효과를 판단할 수 없습니다.']
    for i in dict.fromkeys([int(np.argmax(vals[3]-vals[2])),int(np.argmin(vals[3]-vals[2]))]):
        a,b=[actual[k][i]['rollouts'][0] for k in ARMS]
        lines.append(f"{link(rows[i],'test')}에서 GT는 {rows[i]['gt']}초입니다. Free는 {a['final']['interval']}초(tIoU {vals[2,i]:.3f}), Guided는 {b['final']['interval']}초(tIoU {vals[3,i]:.3f})를 답했습니다. Guided가 첫 회차에 확인한 질문은 “{b['rounds'][0]['task']}”였습니다.")
    cost=[]
    for i,r in enumerate(profile):
        prep=avg(t['timing']['preparation']+t['timing']['prefill']+t['timing']['greedy'] for t in rows)
        extra=avg(t['timing']['branch']+t['timing']['selection'] for t in rows) if i else 0
        cost.append(dict(method=r['method'],initial_s=prep,proposal_s=extra,qa_grounding_s=r['seconds_per_query'],
             e2e_s=prep+extra+r['seconds_per_query'],initial_tokens=r['initial_tokens'],
             branch_tokens=sum(t['branch_tokens'] for t in rows) if i else 0,downstream_tokens=r['tokens'],
             max_gib=max(r['peak_gib'],max(t['peak_gib'] for t in rows)) if i else r['peak_gib']))
    csvout('test_latency',cost)
    lines+=['## 실제 추론 비용',
       table(['방법','첫 답 (초)','분기와 선정 (초)','세 번의 관측과 최종 예측 (초)','전체 (초)','최대 GiB'],[[r['method'],*[f"{r[c]:.3f}" for c in ('initial_s','proposal_s','qa_grounding_s','e2e_s','max_gib')]] for r in cost]),
       '같은 첫 답을 두 방식에서 재사용했습니다. 각 방법을 별도로 실행할 때의 비용을 보여 주기 위해 첫 답 계산 시간을 양쪽에 포함했습니다. Guided에만 추가 분기 생성과 선정 비용을 더했습니다. 시간은 Test 전체에서 측정한 query당 평균으로, 동시에 처리한 batch 시간은 query 수로 나눴습니다. 최대 메모리는 Free의 경우 세 번의 관측 및 최종 답 구간을 측정했습니다.',
       table(['방법','초기 token','분기 token','관측 및 최종 token','반복 질문','질문 제한','시각 제한','이미지 답변 제한','최종 답 제한'],[[r['method'],r['initial_tokens'],r['branch_tokens'],r['downstream_tokens'],rate(s['repeat'],512),rate(s['cut_question'],768),rate(s['cut_timestamp'],768),rate(s['cut_answer'],768),rate(s['cut_final'],256)] for r,s in zip(cost,profile)])]
    return '\n\n'.join(lines)

def section(final):
    return '\n\n'.join(filter(None,[final_test() if final else '',learning()]))

