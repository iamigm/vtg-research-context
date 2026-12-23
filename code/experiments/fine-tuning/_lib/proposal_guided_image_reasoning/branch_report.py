"""Read-only Phase 1 tables. Analyze exactly the atomic Train/Val rows present."""
import math
from statistics import fmean

from confidence_analysis import save_csv,ranks as confidence_ranks
from confidence_text import table,ref,diagram,frac
from image_reasoning.report_figures import chart,axes,legend,save,FONT
from .core import RUN,OUT,KM,KS

PAIRS=(*KM,(32,2))
BANDS=('0','0 초과 0.3 미만','0.3 이상 0.5 미만','0.5 이상 0.7 미만','0.7 이상')
FIELDS=('fp_tp','fn_tn','fp_tp_auc','fn_tn_auc','fp_tp_controlled','fn_tn_controlled')
def fmt(x,p=2,sign=False):
    return '—' if x is None else format(x,('+' if sign else '')+f'.{p}f')

def mean(items):
    items=[i for i in items if i is not None]
    return fmean(items) if items else None

def avg(rows,key):
    return mean(r[key] for r in rows)

def sample_link(r):
    key=r['sample_key']
    return f"[{r['video_id']}](../../viewer.html?view=pilot%2F256%2Fdetail.html#split={r['split']}&sample={key}&left=greedy&right=oracle&k=8&m=2)"

def export(scope,name,records):
    path=RUN/'metrics'/f'{scope}_{name}.csv'
    save_csv(path,records)
    return path

def performance(rows):
    out=[]
    for k in KS:
        a=[r['analysis'][str(k)] for r in rows]
        for mode in ['all']+[str(m) for b,m in PAIRS if b==k]:
            n=len(a)
            qty=[x['branches'] if mode=='all' else min(int(mode),len(r['conditions'][str(k)]['proposals'])) for x,r in zip(a,rows)]
            summary=dict(k=k,m=mode,n=n,requested=k if mode=='all' else int(mode),
                        count_mean=mean(qty),no_available=sum(v==0 for v in qty),
                        initial=100*avg(a,'initial_iou'),oracle=100*avg(a,'oracle_'+mode),
                        gain=100*avg(a,'gain_'+mode),pairwise=avg(a,'pairwise_'+mode),
                        pairwise_n=sum(x['pairwise_'+mode] is not None for x in a),
                        improved=sum(x['gain_'+mode]>1e-10 for x in a))
            for threshold in (.3,.5,.7):
                col=f'R@{threshold}'
                summary[col+'_n']=sum(v['recall_'+mode]>=threshold for v in a)
                summary[col]=100*summary[col+'_n']/n
            out.append(summary)
    return out

def strata(rows):
    quintiles=confidence_ranks([r['confidence'] if r.get('confidence') is not None else math.nan for r in rows])
    ranks={r['sample_key']:q for r,(_,q) in zip(rows,quintiles)}
    records=[]
    for r in rows:
        for k,a in r['analysis'].items():
            score=a['initial_iou']
            band=BANDS[0 if score==0 else 1 if score<.3 else 2 if score<.5 else 3 if score<.7 else 4]
            rec=dict(split=r['split'],sample_key=r['sample_key'],video_id=r['video_id'],k=int(k),
                     confidence=r['confidence'],quintile=ranks.get(r['sample_key']),iou_band=band,
                     supported=r['supported'],format_error=r['unsupported'],greedy_mass=r['greedy_mass'],
                     mass_error=r['mass_error'],provided=len(r['conditions'][k]['proposals']))
            rec.update({field:v for field,v in a.items() if not isinstance(v,dict)})
            for field in ('seconds','means','excluded'):
                rec.update({field+'_'+sub:v for sub,v in a[field].items()})
            records.append(rec)
    return records

def groups(records):
    summaries=[]
    for k in (4,8,16):
        base=[r for r in records if r['k']==k]
        for group,levels in [('quintile',range(1,6)),('iou_band',BANDS)]:
            for level in levels:
                rr=[r for r in base if r[group]==level]
                vals=[r['confidence'] for r in rr if r['confidence'] is not None]
                z=dict(k=k,group=group,level=level,n=len(rr),min_confidence=min(vals,default=None),
                    max_confidence=max(vals,default=None),miss_gt=sum(r['miss_gt'] for r in rr))
                for field in ('initial_iou','gain_all','gain_2','oracle_2',*FIELDS):
                    z[field]=avg(rr,field)
                    z[field+'_n']=sum(v[field] is not None for v in rr)
                summaries.append(z)
    return summaries

def plots(scope,n,perf,sub):
    dest=RUN/'figures'
    dest.mkdir(exist_ok=True,parents=True)
    palette=['#165989','#138075','#b44d25']
    figures={}
    f=chart(6.1,'더 많이 생성하면 어떤 구간을 찾을 수 있나?',
            '각 영상에서 첫 예측과 후보를 함께 놓고 정답과 가장 많이 겹친 답을 골랐을 때의 점수다.',n,scope.title())
    a=axes(f,[.103,.249,.86,.512],'추가로 생성한 경로의 예산 K (개)','정답을 알고 고른 경우의 mIoU (점)')
    for i,(m,label) in enumerate([('all','추가 경로 전체'),('2','선정한 후보 최대 2개'),('1','선정한 후보 최대 1개')]):
        series=[(KS.index(r['k']),r['oracle']) for r in perf if r['m']==m]
        x,y=zip(*series)
        a.plot(x,y,label=label,color=palette[i],marker='os^'[i],mfc='white',lw=2.1,ms=7,mew=1.8)
    a.axhline(perf[0]['initial'],color='#627482',lw=1.5,ls='--',label='첫 예측만 사용')
    a.set_xticks(list(range(len(KS))),[str(v) for v in KS])
    a.set_ylim(-2,103)
    legend(f,a,4)
    figures['oracle']=save(dest,f,scope+'_proposal_oracle')
    f=chart(6.3,'첫 답이 불확실한 영상에 더 좋은 후보가 있었나?',
            'K = 8에서 첫 답보다 나은 구간을 찾을 수 있었던 정도를 비교합니다. 가로축의 괄호는 각 그룹의 영상 수입니다.',n,scope.title())
    a=axes(f,[.102,.263,.86,.49],'첫 답의 confidence 순위 (Q1 낮음 → Q5 높음)','첫 예측 대비 가능한 mIoU 상승폭 (점)')
    bands=[z for z in sub if z['k']==8 and z['group']=='quintile']
    for i,(field,label) in enumerate([('gain_all','8개 경로 전체를 고려한 상승폭'),('gain_2','선정된 후보 최대 2개를 고려한 상승폭')]):
        vals=[100*z[field] if z[field] is not None else math.nan for z in bands]
        a.bar([j+(i-.5)*.35 for j in range(5)],vals,width=.33,color=palette[i],label=label)
    a.set_xticks(range(5),[f"Q{r['level']} ({r['n']})" for r in bands],fontproperties=FONT)
    a.set_ylim(0,max(1.,a.get_ylim()[1]*1.08))
    legend(f,a,2)
    figures['confidence']=save(dest,f,scope+'_proposal_confidence')
    return figures

def section(rows,scope):
    if not rows:return ''
    assert scope in ('train','val')
    rows=sorted(rows,key=lambda r:r['sample_key'])
    n=len(rows)
    total=256 if scope=='train' else 96
    assert n==len({r['sample_key'] for r in rows})==len({r['video_id'] for r in rows})
    assert n<=total and all(r['split']==scope and sorted(map(int,r['analysis']))==list(KS) for r in rows)
    perf=performance(rows)
    records=strata(rows)
    sub=groups(records)
    figures=plots(scope,n,perf,sub)
    links=[ref(export(scope,key,x),OUT,label+' CSV') for key,x,label in [
       ('proposal_performance',perf,'예산별 성능'),('proposal_samples',records,'영상별 분기와 시간 분석'),('proposal_strata',sub,'그룹별 통계')]]
    pair=next(r for r in perf if r['k']==8 and r['m']=='2')
    all8=next(r for r in perf if r['k']==8 and r['m']=='all')
    eight=[r for r in records if r['k']==8]
    top=max(rows,key=lambda r:r['analysis']['8']['gain_2'])
    def span(a):
        return '구간 해석 실패' if not a else f'{a[0]:.2f}–{a[1]:.2f}초'
    def case(r):
        c=r['conditions']['8']
        a=r['analysis']['8']
        return (f"{sample_link(r)} · {r['query']}  \n"
                f"정답은 {span(r['gt'])}, 첫 예측은 {span(r['initial']['interval'])}입니다. "
                f"선정한 후보는 {', '.join(map(span,c['proposals'])) or '없음'}입니다. "
                f"첫 답의 tIoU는 {fmt(a['initial_iou'],3)}, 8개 경로 전체와 첫 답 중 최고는 {fmt(a['oracle_all'],3)}, "
                f"선정한 후보와 첫 답 중 최고는 {fmt(a['oracle_2'],3)}입니다.")
    total4=next(r for r in perf if r['k']==4 and r['m']=='all')
    total32=next(r for r in perf if r['k']==32 and r['m']=='all')
    pair4=next(r for r in perf if r['k']==4 and r['m']=='2')
    pair32=next(r for r in perf if r['k']==32 and r['m']=='2')
    lines=[f"## {scope.title()}에서 첫 답보다 나은 구간을 찾았나?",
           f"**{scope.title()} {n}/{total}개 영상 · 영상당 질문 한 개**. "+('완료된 일부 영상의 중간 집계입니다. 표본이 늘면 순위와 수치가 바뀔 수 있습니다. ' if n<total else '')+
           f"모델이 2 FPS로 영상을 보고 처음 답한 구간의 mIoU는 {pair['initial']:.2f}점이었습니다. "
           f"같은 영상에서 시각을 다르게 써 본 8개 경로와 첫 답 중 정답에 가장 가까운 답을 고르면 {all8['oracle']:.2f}점입니다. "
           f"추가 후보를 둘까지 추린 뒤에도 {pair['oracle']:.2f}점이 가능했고, {pair['improved']}/{n}개 영상에서 첫 답보다 좋은 구간이 남았습니다.",
           "tIoU는 예측과 정답이 겹치는 시간 길이를 두 구간의 합집합 길이로 나눈 값입니다. 영상별 tIoU를 평균해 100을 곱한 점수가 mIoU입니다. 후보 점수는 **정답을 아는 사람이 고른 경우의 상한(Oracle)**입니다. 학습한 모델은 이 후보를 그대로 고를 필요가 없습니다. 실제 성능은 세 번 더 관찰한 뒤 모델이 직접 답한 구간으로 평가합니다.",
           ' · '.join(links),diagram(figures,OUT,'oracle','생성 예산에 따른 후보 성능 상한'),
           f"생성 예산을 4개에서 32개로 늘리자 모든 경로를 볼 때의 상한은 {total32['oracle']-total4['oracle']:+.2f}점, 두 후보로 추렸을 때의 상한은 {pair32['oracle']-pair4['oracle']:+.2f}점 변했습니다. "
           f"8개 경로를 최대 두 후보로 줄일 때 상한이 {all8['oracle']-pair['oracle']:.2f}점 낮아졌습니다. K는 첫 답 외에 추가로 생성하는 경로의 최대 수이고 M은 정책에 전달할 후보의 최대 수입니다. K = 32는 생성 성능과 비용만 확인합니다.",
           "### 추가 후보만으로 정답을 포함했나?",
           "상한은 첫 답도 포함합니다. 반면 아래 Recall은 **추가 구간만으로** 정답과의 tIoU가 기준 이상인 후보를 하나라도 찾은 영상 수를 전체 영상 수로 나눈 백분율입니다. 유효 후보가 없으면 실패로 셉니다. 구간 간 겹침은 첫 답까지 넣은 모든 구간 쌍의 평균 tIoU입니다. 작을수록 서로 다른 순간을 제안했습니다. 괄호는 비교할 구간이 둘 이상인 영상 수입니다.",
           table(['K','비교한 추가 구간','상한(점)','첫 답 대비(점)','R@0.3 (%)','R@0.5 (%)','R@0.7 (%)','구간 간 겹침 (n)'],
                [[x['k'],'전체' if x['m']=='all' else f"최대 {x['m']}개",fmt(x['oracle']),fmt(x['gain'],2,True),
                  *(fmt(x[f'R@{t}']) for t in (.3,.5,.7)),f"{fmt(x['pairwise'],3)} ({x['pairwise_n']})"] for x in perf]),
           "### 실제로 얼마나 다른 답을 생성했나?",
           "첫 답에서 시작·종료 시각의 정수부 숫자나 소수점 하나를 처음 다르게 쓰는 확률을 계산했습니다. 그전까지 같은 결정을 한 확률과 이번에 다른 문자를 고를 확률의 곱입니다. 소수부와 문장 양식은 곱에서 뺐습니다. 확률이 큰 경로부터 K−1개를 뽑고 나머지는 확률에 비례해 한 번 추출했습니다. 후보가 부족하면 같은 경로를 채워 넣지 않았습니다."]
    overview=[]
    for k in KS:
        a=[r for r in records if r['k']==k]
        overview.append([k,*(fmt(avg(a,f)) for f in ('branches','valid_count','unique_intervals')),
             *(fmt(100*avg(a,f)) if avg(a,f) is not None else '—' for f in ('duplicate_rate','fixed_mass','residual_mass','invalid_mass')),
             frac(sum(x['miss_gt'] for x in a),n)])
    lines.extend([table(['K','생성 수','유효 수','고유 구간 수','중복 (%)','확정 질량 (%)','잔여 질량 (%)','무효 질량 (%)','GT 미포함'],overview),
       "수와 질량은 영상별 평균입니다. 중복은 유효한 답에서 같은 구간을 하나만 남기면 사라지는 비율이며 유효 답이 없는 영상은 제외했습니다. GT 미포함은 추가한 모든 유효 구간이 정답과 전혀 겹치지 않은 영상입니다. 확정·잔여 질량의 합에서 첫 답 자체의 확률은 빠집니다. 잔여 경로가 무효이면 그 잔여 질량 전체를 무효로 셉니다.",
       "후보를 추릴 때는 같은 구간이 된 경로의 개별 확률을 더했습니다. 여기에 이미 고른 구간들과의 최대 tIoU를 1에서 뺀 값을 곱했습니다. 첫 답부터 시작해 가장 높은 점수를 하나씩 고르고 매번 다시 계산했습니다. 같은 K에서 M = 1은 M = 2의 첫 번째 구간입니다.",
       f"정상 형식을 확인한 영상은 {sum(r['supported'] for r in rows)}/{n}개입니다. 첫 답의 경로 질량과 모든 최초 이탈 질량 합이 1과 다른 최대 크기는 {max((abs(r['mass_error']) for r in rows if r['mass_error'] is not None),default=0.):.2g}입니다. "
       f"K = 8에서 첫 답까지 포함해도 정답과 겹치는 답이 전혀 없는 영상은 {frac(sum(x['miss_gt_including_greedy'] for x in eight),n)}였습니다.",
       '### 후보 구간들이 서로 달랐던 시각에 첫 답이 틀렸나?',
       "각 순간이 사건에 속하는지 첫 답과 추가 경로가 다르게 판단하면 그 경로의 확률을 더했습니다. 이 합을 불일치도라고 부릅니다. 무작위 경로는 잔여 확률 전체를 대표하며 해석하지 못한 답은 0으로 둡니다. 합을 다시 1로 맞추지 않습니다. 영상 재생 범위에서 모든 구간의 경계로 시간을 쪼갠 후 지속 시간만큼 가중해 영상별 평균을 냈습니다.",
       "첫 답 **안**에서는 잘못 넣은 시간(FP)과 제대로 넣은 시간(TP)을 비교합니다. 첫 답 **밖**에서는 놓친 사건 시간(FN)과 제대로 제외한 시간(TN)을 비교합니다. 차이는 앞쪽 평균에서 뒤쪽 평균을 뺀 값입니다. 양수이면 틀린 부분에서 불일치도가 더 높았고, 음수이면 정답 쪽에서 더 높았습니다. AUROC는 양쪽에서 시간을 하나씩 뽑았을 때 틀린 부분의 불일치도가 더 높을 확률로, 동점은 절반으로 셉니다. 0.5가 무작위 수준입니다."])
    time_table=[]; excluded=[]
    for k in (4,8,16):
        relevant=[a for a in records if a['k']==k]
        for field,side,left,right in [('fp_tp','첫 답 안','FP','TP'),('fn_tn','첫 답 밖','FN','TN')]:
            paired=[r for r in relevant if r[field] is not None]
            control=[r for r in paired if r[field+'_controlled'] is not None]
            time_table.append([k,side,len(paired),fmt(avg(paired,'means_'+left),3),fmt(avg(paired,'means_'+right),3),
                    fmt(avg(paired,field),3,True),fmt(avg(paired,field+'_auc'),3),fmt(avg(control,field+'_controlled'),3,True),len(control)])
            excluded.append([k,side,sum(not r['supported'] for r in relevant),sum(r['supported'] and not r['seconds_'+left] and r['seconds_'+right]>0 for r in relevant),
                sum(r['supported'] and not r['seconds_'+right] and r['seconds_'+left]>0 for r in relevant),
                sum(r['supported'] and not (r['seconds_'+left] or r['seconds_'+right]) for r in relevant),len(paired)-len(control)])
    explanation=[]
    for code,where in [('fp_tp','첫 답 안'),('fn_tn','첫 답 밖')]:
        a=[x for x in eight if x[code] is not None]
        b=[x for x in a if x[code+'_controlled'] is not None]
        if not a:continue
        detail=f"**{where}**에서는 비교 가능한 {len(a)}개 영상에서 오류 시간과 정답 시간의 차이가 {avg(a,code):+.3f}, AUROC가 {avg(a,code+'_auc'):.3f}였습니다."
        if b:
            detail+=f" 경계까지 거리를 맞출 수 있는 {len(b)}개로 한정하면 같은 영상의 차이가 통제 전 {avg(b,code):+.3f}, 통제 후 {avg(b,code+'_controlled'):+.3f}였습니다."
        explanation.append(detail)
    if explanation:
        lines.append("추가 경로를 8개 생성한 경우를 먼저 살펴봅니다. "+" ".join(explanation))
    lines.extend([table(['K','비교 위치' ,'영상 수','오류 평균','정답 평균','차이','AUROC','거리 통제 후 차이','통제 n'],time_table),
       "첫 예측의 시작이나 끝에 가까우면 후보가 조금만 달라져도 그 시각이 사건에 속하는지에 대한 판단이 바뀔 수 있습니다. 이를 통제하려고 가장 가까운 경계까지의 거리가 정확히 같은 시각끼리 비교했습니다. 양쪽 모두 있는 거리에서 각 평균을 빼고, 비교 가능한 짧은 쪽의 시간만큼 가중했습니다. 모든 표는 먼저 영상마다 계산하고 영상 간에는 같은 비중을 주었습니다. — 표시는 비교 가능한 영상이 없다는 뜻입니다.",
       table(['K','비교 위치','형식 미지원','오류 시간 없음','정답 시간 없음','둘 다 없음','거리 일치 없음'],excluded),
       "앞의 네 항목은 기본 비교에서 제외한 영상 수입니다. 마지막 항목은 거리 통제 단계에서 추가로 제외했습니다.",
       "### 첫 답을 확신했거나 심하게 틀렸을 때도 대안이 있었나?",
       "첫 답에서 시작·종료 시각 정수부의 각 숫자를 쓰기 직전, 제약을 걸기 전의 상위 30개 확률을 합이 1이 되도록 바꾼 뒤 entropy를 계산했습니다. 그중 가장 큰 값을 ln(30)으로 나눠 1에서 뺐습니다. 이 confidence가 높을수록 모델이 숫자를 고를 때 덜 망설였다는 뜻입니다.",
       diagram(figures,OUT,'confidence','첫 답의 confidence별 후보 개선 여지'),
       f"이 분할에서 confidence를 계산할 수 있는 {sum(r['confidence'] is not None for r in rows)}/{n}개 영상을 낮은 순서로 다섯 그룹에 나눴습니다. 기존 confidence 분석과 같이 동점은 평균 순위로 묶었습니다. 아래 표는 K = 8에서의 결과입니다. 각 불일치도 차이의 괄호는 실제 비교에 포함된 영상 수입니다."])
    bands=[v for v in sub if v['k']==8 and v['group']=='quintile']
    if bands[0]['n'] and bands[-1]['n']:
        lo,hi=bands[0],bands[-1]
        lines.append(f"선정한 두 후보로 가능한 상승폭은 confidence가 가장 낮은 Q1에서 {lo['gain_2']*100:.2f}점, 가장 높은 Q5에서 {hi['gain_2']*100:.2f}점입니다. "
                     f"두 그룹의 첫 예측 점수도 각각 {lo['initial_iou']*100:.2f}점과 {hi['initial_iou']*100:.2f}점이므로 이 차이만으로 confidence의 독립 효과를 판단할 수 없습니다.")
    def subgroup(z):
        return [f"Q{z['level']}" if z['group']=='quintile' else z['level'],z['n'],
          fmt(100*z['initial_iou']) if z['n'] else '—',fmt(100*z['gain_all']) if z['n'] else '—',
          fmt(100*z['gain_2']) if z['n'] else '—',
          *(f"{fmt(z[f],3,True)} ({z[f+'_n']})" for f in ('fp_tp','fn_tn')),frac(z['miss_gt'],z['n']) if z['n'] else '—']
    lines.append(table(['첫 답 그룹','n','첫 답 mIoU','전체 상승폭','두 후보 상승폭','첫 답 안 차이','첫 답 밖 차이','GT 미포함'],
          [subgroup(z) for z in sub if z['k']==8]))
    q5={x['sample_key'] for x in eight if x['quintile']==5}
    wrong=[r for r in rows if r['sample_key'] in q5 and r['analysis']['8']['initial_iou']==0]
    lines.append(f"위 표의 앞 다섯 행은 confidence 순위, 다음 다섯 행은 첫 답의 tIoU 범위입니다. mIoU와 상승폭은 100점 기준입니다. 확신이 가장 큰 Q5에서 첫 답이 GT와 전혀 겹치지 않은 경우는 {frac(len(wrong),len(q5)) if q5 else '집계 대기 중'}입니다. 이 중 추가한 두 후보 안에 정답과 겹치는 구간이 있는 영상은 {sum(r['analysis']['8']['recall_2']>0 for r in wrong)}개입니다. 그룹별 차이에는 첫 답이 이미 정확해 개선 여지가 적었던 영향도 포함됩니다.")
    lines.append("### 개별 영상에서 확인하기")
    cases=[('첫 답 대비 선정한 후보의 개선 여지가 가장 큰 영상',top)]
    lost=max(rows,key=lambda r:r['analysis']['8']['oracle_all']-r['analysis']['8']['oracle_2'])
    if lost['analysis']['8']['oracle_all']>lost['analysis']['8']['oracle_2']+1e-10:
        cases.append(('8개 경로 중 좋은 구간이 있었지만 후보를 두 개로 줄이며 놓친 예',lost))
    if wrong:cases.append(('가장 높은 confidence 그룹에서 GT를 놓친 예',max(wrong,key=lambda r:r['confidence'])))
    if scope=='val':
        for vid in ('1F706','FAO7J'):
            item=next((r for r in rows if r['video_id']==vid),None)
            if item is None:lines.append(f"{vid}는 아직 이 집계에 포함되지 않았습니다.")
            else:cases.append(('지정한 Val 사례',item))
    seen=set()
    for label,r in cases:
        if r['sample_key'] in seen:continue
        seen.add(r['sample_key'])
        lines.append(f"**{label} · confidence {fmt(r['confidence'],3)}**  \n"+case(r))
    return '\n\n'.join(lines)+'\n'
