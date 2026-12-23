CSV=dict(test="최종 성능",paired="영상별 성능 차이",validation="Val 성능",behavior="관측 동작",samples="샘플별 예측",cost="처리 시간",turns="회차별 관측",positions="선택 시각 분포",train="학습 기록")
from collections import Counter,defaultdict
import re,itertools,math
import numpy as np
from .core import RUN,OUT,META,VALID,ARMS,read,write,save,sha,digest,records
from confidence_analysis import save_csv,boot_weights
from confidence_text import table,ref,diagram,frac
from image_reasoning.statistics_report import matrix,normalize,METRICS
from image_reasoning.report_figures import chart,axes,legend,save as save_figure,FONT
NAMES={'A':'Post-observation','B':'Pre-observation'}
COLORS=['#146688','#b04d24']
VERDICTS=['Supported','Contradicted','Unclear','Unparsed']

def avg(x):return float(np.mean(x)) if len(x) else 0.
def summarize(groups,split,arm,ep,tables):
    values=[];first=[];positions=[];pts=[];lens=[];dist=[];diff=[];poses=[[],[],[]]
    n=Counter();tm=Counter();peak=elapsed=0.
    for g in groups:
        n['queries']+=1
        init=g['initial']['iou']
        first.append(init)
        elapsed+=g.get('wall_seconds',g['seconds'])
        peak=max(peak,g['peak_gib'])
        tm.update(g['timing'])
        n['initial_tokens']+=0 if g['initial_cached'] else len(g['initial']['ids'])
        n['vision_pairs']+=g['visual_cache']['encoded_pairs']
        n['lookups']+=g['visual_cache']['requests']
        if split=='train':
            n['tied']+=g['tied']
            for u,v in itertools.combinations(g['rollouts'],2):
                for p,q in zip(u['rounds'],v['rounds']):
                    dist.append(100*abs(p['requested']-q['requested'])/g['duration'])
                    diff.append(normalize(p['task'])!=normalize(q['task']))
        for r in g['rollouts']:
            n['paths']+=1
            f=r['final']; val=f['iou']; values.append(val)
            n['invalid']+=bool(f['failure']);n['final_tokens']+=len(f['ids'])
            n['corrected']+=init<.5<=val
            n['damaged']+=val<.5<=init
            seen=set();prev=None
            for j,h in enumerate(r['rounds']):
                m=h['observation'];ts=h['requested'];z=100*ts/g['duration']
                n['observations']+=1
                n['policy_tokens']+=h['policy_tokens'];n['reasoner_tokens']+=h['answer_tokens']
                n['policy_truncated']+=h['policy_truncated'];n['reasoner_truncated']+=h['answer_truncated']
                n['empty_task']+=not bool(h['task'].strip())
                n[h['verdict']]+=1
                positions.append(z);poses[j].append(z)
                if prev is not None:lens.append(abs(z-prev))
                prev=z
                task=normalize(h['task'])
                repeat=bool(task and task in seen)
                if j:n['repeated']+=repeat
                seen.add(task)
                pts.extend(100*t/g['duration'] for t in m['source_pts'])
                n['added']+=len(m['source_pts'])
                n['in_gt']+=sum(g['gt'][0]<=p<=g['gt'][1] for p in m['source_pts'])
                if split=='test':
                    tables['turns'].append(dict(method=NAMES[arm],key=g['sample_key'],video=g['video_id'],round=j+1,
                        duration_s=g['duration'],request_s=ts,relative_pct=z,pts_s=m['source_pts'],frames=len(m['frame_ids']),
                        task=h['task'],answer=h['answer'],verdict=h['verdict'],repeat=repeat,
                        policy_tokens=h['policy_tokens'],reasoner_tokens=h['answer_tokens'],
                        policy_truncated=h['policy_truncated'],reasoner_truncated=h['answer_truncated']))
            if split=='test':
                base=g['initial_input'];full=r['merged_input'];d=g['duration']
                tables['samples'].append(dict(method=NAMES[arm],key=g['sample_key'],video=g['video_id'],query=g['query'],
                    gt=g['gt'],first=g['initial']['interval'],prediction=f['interval'],first_iou=init,iou=val,
                    failure=f['failure'],duration_s=d,source_fps=g['source_fps'],initial_frames=base['frames'],
                    total_frames=full['frames'],input_fps=base['frames']/d,final_fps=full['frames']/d,
                    hw=full['hw'],visual_tokens=full['visual_tokens'],**{'R@'+str(t):int(val>=t) for t in (.3,.5,.7)}))
    tag=dict(split=split,method=NAMES[arm],epoch=ep)
    cost=dict(**tag,seconds=elapsed,peak_gib=peak,**{k:n[k] for k in ['queries','paths','observations','policy_tokens','reasoner_tokens','initial_tokens','final_tokens','policy_truncated','reasoner_truncated','vision_pairs','lookups']},**{k+'_s':v for k,v in tm.items()})
    tables['cost'].append(cost)
    stats=dict(**tag,**dict(zip(METRICS,matrix(values).mean(0))),queries=n['queries'],paths=n['paths'],invalid=n['invalid'],
         observations=len(positions),early10=sum(0<=p<10 for p in positions),early20=sum(0<=p<20 for p in positions),
         out_of_range=sum(p<0 or p>100 for p in positions),mean_shift_pct=avg(lens),
         mean_distance_pct=avg(dist) if dist else None,distinct_task_pct=100*avg(diff) if diff else None,comparisons=len(diff),
         repeated=n['repeated'],repeat_denominator=n['paths']*2,empty_task=n['empty_task'],
         **{k:n[k] for k in VERDICTS},**{'turn'+str(j+1)+'_pct':avg(v) for j,v in enumerate(poses)},
         extra_frames=n['added'],extra_in_gt=n['in_gt'],frame_first10=sum(p<10 for p in pts),frame_first20=sum(p<20 for p in pts))
    if split=='train':stats.update(tied=n['tied'],tied_pct=100*n['tied']/n['queries'])
    else:stats.update(corrected=n['corrected'],damaged=n['damaged'],misses=sum(t<.5 for t in first),hits=sum(t>=.5 for t in first))
    tables['behavior'].append(stats)
    for name,z in [('requested',positions),('frames',pts),*[(f'round{j+1}',p) for j,p in enumerate(poses)]]:
        counts,_=np.histogram(z,bins=np.arange(0,101,10))
        tables['positions'].append(dict(**tag,source=name,total=len(z),**{f'bin{i}':int(v) for i,v in enumerate(counts)}))
    return stats,np.asarray(values),np.asarray(first)

def summarize_all(fetch,selection):
    tables=defaultdict(list);scores={};initial=None
    for a in ARMS:
        for split,epochs in [('train',range(1,4)),('val',range(4)),('test',[None])]:
            for ep in epochs:
                stat,v,b=summarize(fetch(split,a,ep),split,a,selection[a]['epoch'] if ep is None else ep,tables)
                if split=='train':tables['train'].append(stat)
                if split=='val':tables['validation'].append(dict(stat,selected=selection[a]['epoch']==ep))
                if split=='test':
                    scores[a]=v
                    if initial is None:initial=b
                    else:assert np.array_equal(initial,b)
    n=len(initial)
    w=boot_weights(n,draws=2000)/n
    for a,m in [('A',matrix(scores['A'])),('B',matrix(scores['B'])),('diff',matrix(scores['B'])-matrix(scores['A']))]:
        lo,hi=np.percentile(w@m,[2.5,97.5],axis=0)
        r=dict(method=NAMES.get(a,'Pre − Post'),videos=n)
        for j,k in enumerate(METRICS):r.update({k:float(m[:,j].mean()),k+'_lo':float(lo[j]),k+'_hi':float(hi[j])})
        tables['test' if a!='diff' else 'paired'].append(r)
    return tables,scores

def figures(dest,t):
    dest.mkdir(exist_ok=True,parents=True);files={}
    def begin(name,title,sub,xlabel,ylabel,scope='Test',source=None):
        num=next(v['queries'] for v in t['behavior'] if v['split']==scope.lower())
        fig=chart(6.7,title,sub,num,scope)
        ax=axes(fig,[.125,.25,.815,.49],xlabel,ylabel)
        return fig,ax
    def finish(name,fig,ax,cols=2):
        legend(fig,ax,cols)
        files[name]=save_figure(dest,fig,name)
    fig,ax=begin('test','질문과 가설 중 어떤 방식이 더 정확했나?','점은 전체 평균, 세로선은 같은 영상을 다시 뽑아 계산한 95% 신뢰구간이다.','평가 지표','평균 겹침 점수(점) 또는 성공률(%)')
    for i,v in enumerate(t['test']):
        x=np.arange(4)+(i-.5)*.18
        y=[v[m] for m in METRICS]
        ax.errorbar(x,y,yerr=[[max(0.,v[m]-v[m+'_lo']) for m in METRICS],[max(0.,v[m+'_hi']-v[m]) for m in METRICS]],fmt=['o','s'][i],color=COLORS[i],capsize=5,lw=2,label=v['method']+' · 평균과 95% 신뢰구간')
    ax.set_xticks(range(4),METRICS);ax.set_xlim(-.5,3.5);ax.set_ylim(-2,102)
    finish('performance',fig,ax)
    for name,title,sub,scope,xlab,ylab,field in [
        ('learning','학습한 뒤 더 정확해졌나?','0은 두 정책이 학습을 시작하기 전이다. 각 방법은 검증 영상 전체의 평균 점수로 선택했다.','Val','학습한 epoch 수','mIoU (점)','mIoU'),
        ('ties','학습 신호가 없었던 질문이 얼마나 많았나?','질문마다 네 경로의 최종 점수가 모두 같으면 해당 질문의 학습 기여는 0이다.','Train','학습 epoch','보상이 모두 같은 질문 비율 (%)','tied_pct'),
        ('turns','확인하는 시각은 회차마다 어떻게 달라졌나?','각 영상 길이를 100으로 놓았을 때 모델이 고른 시각의 평균이다.','Test','관측 회차','영상 시작부터의 상대 위치 (%)',None)]:
        fig,ax=begin(name,title,sub,xlab,ylab,scope)
        for i,label in enumerate(NAMES.values()):
            rows=[v for v in t['behavior'] if v['split']==scope.lower() and v['method']==label]
            x=[v['epoch'] for v in rows] if field else [1,2,3]
            y=[v[field] for v in rows] if field else [rows[0][f'turn{j}_pct'] for j in x]
            ax.plot(x,y,marker=['o','s'][i],color=COLORS[i],lw=2,label=label)
        ax.set_xticks(x);ax.margins(x=.09,y=.2)
        if not field:ax.set_ylim(min(0,ax.get_ylim()[0]),max(100,ax.get_ylim()[1]))
        finish(name,fig,ax)
    for source,title in [('requested','모델은 어느 시각을 골랐나?'),('frames','실제로 어느 부분의 화면을 더 보았나?')]:
        fig,ax=begin(source,title,'각 막대는 해당 구간에 든 개수를 같은 방식의 전체 개수로 나눈 비율이다.','영상 내 상대 위치 (시작 0%, 끝 100%)','선택한 시각 비율 (%)' if source=='requested' else '추가 프레임 비율 (%)')
        for i,label in enumerate(NAMES.values()):
            v=next(v for v in t['positions'] if v['method']==label and v['split']=='test' and v['source']==source)
            ax.bar(np.arange(10)*10+3+i*4,[v[f'bin{j}']*100/v['total'] for j in range(10)],width=3.9,color=COLORS[i],label=label)
        ax.set_xticks(np.arange(11)*10);ax.set_xlim(0,100);ax.set_ylim(0,max(10,ax.get_ylim()[1]))
        finish(source,fig,ax)
    return files

def documents(run,out,t,scores,figs,sel,training):
    def ci(row,key,signed=False):
        # matrix() already reports points and percentages, including bounds.
        f='+.2f' if signed else '.2f'
        return f"{row[key]:{f}} [{row[key+'_lo']:{f}}, {row[key+'_hi']:{f}}]"
    def image(k,label):return diagram(figs,out,k,label)
    def subset(split):return [v for v in t['behavior'] if v['split']==split]
    test=subset('test')
    n=len(scores['A'])
    d=scores['B']-scores['A']
    diff=t['paired'][0]
    ci_note=('신뢰구간에 0이 들어가므로 이 표본으로 두 방법의 우열을 확정하기 어렵다.' if diff['mIoU_lo']<=0<=diff['mIoU_hi'] else
             '이 영상들을 다시 뽑아 비교한 신뢰구간은 0을 포함하지 않는다. 학습을 다시 했을 때의 변동은 포함하지 않는다.')
    report=[f'# Image Reasoning · Frozen | Charades-TimeLens pilot {n} query',
        f"같은 Test 영상 {n}개에서 모델이 **질문을 만들어 답을 얻은 경우**(Post-observation)의 mIoU는 **{t['test'][0]['mIoU']:.2f}점**, "
        f"**가설을 세워 확인한 경우**(Pre-observation)는 **{t['test'][1]['mIoU']:.2f}점**이었다. 가설 방식에서 질문 방식을 뺀 차이는 **{diff['mIoU']:+.2f}점**이고 95% 신뢰구간은 {diff['mIoU_lo']:+.2f}~{diff['mIoU_hi']:+.2f}점이다. "+ci_note,
        f"가설 방식의 예측 구간이 GT와 더 많이 겹친 영상은 {int((d>0).sum())}개, 더 적게 겹친 영상은 {int((d<0).sum())}개, 같은 영상은 {int((d==0).sum())}개였다.",
        '## 무엇을 학습했나',
        '각 영상에서 원래 질문에 맞는 사건의 시작과 끝을 찾는다. 처음에는 초당 약 두 장을 보고 구간을 예측한다. 이후 모델이 무엇을 확인할지와 몇 초를 더 볼지 세 번 고른다. 매번 새로 본 화면과 하위 문제만 받는 모델이 답한다. 마지막에는 처음과 추가로 본 모든 화면을 시간순으로 합쳐 원래 질문과 세 차례의 시각·문답을 제공한다.',
        '하위 문제와 시각을 고르는 부분만 학습했다. 이미지를 해석하고 최종 구간을 찾는 가중치는 고정했다. Train 256개로 학습하고 Val 96개로 방법별 가중치를 정했다. Test에서는 영상당 한 경로만 사용했다. 각 분할은 영상 한 개당 질문 하나다.',
        '## 최종 구간은 얼마나 정확했나',
        'tIoU는 예측 구간과 GT 구간이 겹치는 시간의 길이를 두 구간의 합집합 길이로 나눈 값이다. mIoU는 전체 tIoU 평균을 100점으로 환산한다. R@τ는 반올림 전 tIoU가 τ 이상인 영상의 비율(%)이다. 모두 높을수록 좋다. 대괄호는 영상 단위 95% 신뢰구간이다.',
        table(['방식',*METRICS],[[v['method'],*[ci(v,m,v is diff) for m in METRICS]] for v in [*t['test'],diff]]),
        '마지막 행은 같은 영상에서 가설 방식과 질문 방식의 차이를 계산한 값이다. mIoU 차이는 점, R 차이는 %p다. 영상 번호를 복원추출해 두 방식에 같은 목록을 적용하고 2,000번 반복한 결과의 2.5·97.5 백분위수를 사용했다.',
        image('performance','Test 성능과 95% 신뢰구간'),
        '## 실제로 학습하면서 바뀌었나',
        '학습 전과 학습 후의 변화는 같은 Val 영상에서 확인한다. 선택한 epoch의 성능에는 선택 효과가 들어가므로 마지막 epoch의 값도 함께 본다.']
    for a,name in NAMES.items():
        v=[r for r in t['validation'] if r['method']==name]
        e=sel[a]['epoch']
        report.append(f"**{name}**의 Val mIoU는 학습 전 {v[0]['mIoU']:.2f}점에서 3 epoch 후 {v[3]['mIoU']:.2f}점으로 {v[3]['mIoU']-v[0]['mIoU']:+.2f}점 변했다. "
                      f"Test에는 epoch {e}({v[e]['mIoU']:.2f}점)를 사용했다. "+('학습한 가중치가 학습 전 점수를 넘지 못했다.' if not e else ''))
        first,last=v[0],v[3]
        train=[x for x in t['train'] if x['method']==name]
        early=lambda x:100*x['early10']/x['observations']
        repeat=lambda x:100*x['repeated']/x['repeat_denominator']
        report.append(f"같은 Val 영상에서 {name}이 첫 10%를 선택한 비율은 학습 전 {early(first):.1f}%에서 마지막 epoch에 {early(last):.1f}%로 바뀌었다. "
                      f"두 번째와 세 번째에 이전 하위 문제를 반복한 비율은 {repeat(first):.1f}%에서 {repeat(last):.1f}%로 바뀌었다. "
                      f"Train에서 네 경로의 보상이 모두 같았던 비율은 첫 epoch {train[0]['tied_pct']:.1f}%, 마지막 epoch {train[-1]['tied_pct']:.1f}%였다. "
                      '경로의 보상이 달라도 어떤 질문이나 시각이 변화의 원인이었는지는 이 실험만으로 알 수 없다.')
    report.extend([image('learning','Val mIoU 변화'),
        table(['방식','epoch',*METRICS,'첫 10% 선택','하위 문제 반복'],[
            [r['method'],str(r['epoch'])+(' ✓' if r['selected'] else ''),*[f'{r[m]:.2f}' for m in METRICS],frac(r['early10'],r['observations']),frac(r['repeated'],r['repeat_denominator'])] for r in t['validation']]),
        '✓는 Test에 사용한 가중치다. 첫 10% 선택은 영상 길이의 첫 10% 안에 모델이 지정한 시각의 비율이다. 반복은 2·3회차에 앞서 냈던 하위 문제와 같은 문장을 다시 낸 비율이다.',
        '## 추가로 확인한 뒤 어떤 예측이 달라졌나',
        '같은 영상의 첫 예측과 마지막 예측을 tIoU 0.5 기준으로 나눴다. 교정률의 분모는 처음에 틀린 영상 수, 훼손율의 분모는 처음에 맞힌 영상 수다. 추가 이미지와 문답을 함께 제공한 결과이므로 두 요소의 효과를 분리할 수 없다.',
        table(['방식','미달 → 충족','충족 → 미달','기준 충족 순변화','최종 답 형식 오류'],[
            [r['method'],frac(r['corrected'],r['misses']),frac(r['damaged'],r['hits']),r['corrected']-r['damaged'],frac(r['invalid'],n)] for r in test]),
        '### 직접 비교할 영상',
        '두 방식의 점수 차이가 가장 큰 방향별 사례와 두 방식 모두에 어려웠던 사례다. 영상 링크에서 세 번의 선택과 실제 화면을 확인할 수 있다.'])
    samples=[r for r in t['samples'] if r['method']==NAMES['A']]
    cases=[]
    for title,j in [('가설 방식 우세',np.argmax(d)),('질문 방식 우세',np.argmin(d)),('두 방식 중 높은 점수가 가장 낮은 영상',np.argmin(np.maximum(scores['A'],scores['B'])))]:
        if (title=='가설 방식 우세' and d[j]<=0) or (title=='질문 방식 우세' and d[j]>=0):continue
        r=samples[j]
        cases.append([title,f"[{r['video']}](detail.html#sample={r['key']})",r['query'],f"{r['first_iou']:.3f}",f"{scores['A'][j]:.3f}",f"{scores['B'][j]:.3f}"])
    report.extend([table(['선정 이유','영상','원래 질문','첫 tIoU','질문 방식','가설 방식'],cases),
        '## 모델이 고른 시각과 실제로 더 본 화면',
        f"두 방법 모두 Test 영상 {n}개에서 세 번씩 총 {3*n}번 시각을 골랐다. 30초 영상이라면 3초 미만을 첫 10%로 센다. 같은 시각을 반복해서 골라도 이미 본 화면은 빼고 가장 가까운 미관측 프레임을 가져온다. 그래서 모델이 고른 시각과 실제 프레임 시각(PTS)의 분포가 달라질 수 있다.",
        table(['방식','선택 시각 중 첫 10%','첫 20%','영상 범위 밖','2·3회차 하위 문제 반복'],[
            [r['method'],*[frac(r[k],r['observations']) for k in ['early10','early20','out_of_range']],frac(r['repeated'],r['repeat_denominator'])] for r in test]),
        image('requested','모델이 고른 시각의 분포'),
        '가로축은 각 영상을 길이로 나눈 상대 위치다. 앞의 두 막대 묶음은 첫 20%에 해당한다. 영상 밖을 지정한 선택도 분모에 포함하되 막대에는 넣지 않았다.',
        table(['방식','추가 프레임 중 첫 10%','첫 20%','GT 구간 안','영상당 평균 추가 장수'],[
            [r['method'],*[frac(r[k],r['extra_frames']) for k in ['frame_first10','frame_first20','extra_in_gt']],f"{r['extra_frames']/n:.1f}"] for r in test]),
        image('frames','실제로 추가된 프레임 시각의 분포'),
        '이 그림은 추가한 개별 프레임을 한 장씩 센다. 긴 영상에 더 많은 프레임이 배정되므로 긴 영상의 영향이 더 크다. GT 구간 안에 들어간 비율은 실제 PTS가 GT의 시작과 끝 사이에 있는 장수로 계산했다.',
        image('turns','회차별 평균 선택 위치'),
        table(['방식','1회 (%)','2회 (%)','3회 (%)','연속 선택 간 평균 이동폭 (%p)'],[[r['method'],*[f'{r[k]:.2f}' for k in ['turn1_pct','turn2_pct','turn3_pct','mean_shift_pct']]] for r in test]),
        '회차별 평균이 같아도 영상별로 이동할 수 있다. 이동폭은 한 영상에서 연속 두 시각의 차이를 절댓값으로 바꾸고 영상 길이로 나눈 뒤 100을 곱해 평균했다.',
        '### 가설을 확인한 결과',
        '가설 방식의 이미지 답변을 검증 표현에 따라 집계했다. Supported는 화면이 뒷받침함, Contradicted는 화면과 어긋남, Unclear는 판단하기 어려움이다. 답변에서 처음 찾은 검증 표현을 쓰고 표현이 없으면 분류 불가로 남겼다. 이 판단의 정확도를 별도로 채점하지 않았다.',
        table(['판정','전체 가설 답변 중 비율'],[[v if v!='Unparsed' else '분류 불가',frac(test[1][v],test[1]['observations'])] for v in VERDICTS]),
        '## 학습 신호와 탐색',
        'Train의 각 질문에서 독립적으로 네 경로를 생성했다. 마지막 tIoU가 모두 같으면 그 질문에서 정책을 개선할 방향을 얻지 못한다. 네 경로에서 같은 회차끼리 여섯 쌍을 만들고 세 회차에 걸쳐 시각의 절대 차이와 하위 문제 문장이 서로 다른 비율을 계산했다.',
        image('ties','네 경로가 모두 같은 보상을 받은 Train 질문 비율'),
        table(['방식','epoch','동률 질문','평균 시각 차이 (%p)','다른 하위 문제 (%)','비교 쌍 수'],[
          [v['method'],v['epoch'],frac(v['tied'],v['queries']),f"{v['mean_distance_pct']:.2f}",f"{v['distinct_task_pct']:.2f}",v['comparisons']] for v in t['train']]),
        '위치 차이는 두 선택의 시간 차이를 영상 길이로 나누고 100을 곱한 값이다. 문장은 대소문자·공백·끝 문장부호 등을 정리한 뒤 비교했다. 다르게 표현한 같은 뜻의 문장도 서로 다르게 셀 수 있다.',
        '## 해석 범위와 원자료',
        '두 방식은 하위 문제 형식과 이미지 답변 방식이 함께 달라진다. 차이를 가설 생성만의 효과로 단정할 수 없다. 이전 연구와 같은 Test 영상을 재사용했고 학습 seed는 하나다. 모델이 생성한 하위 문제 자체에 원래 질문의 단서가 포함될 수도 있다.',
        '[실행 시간·메모리·생성 길이·재현 명령](APPENDIX.md) · [영상별 전체 경로](detail.html)',
        ' · '.join(ref(run/'metrics'/f'{k}.csv',out,v+' CSV') for k,v in CSV.items())])
    for r in reversed(test):
        i=report.index('## 모델이 고른 시각과 실제로 더 본 화면')+2
        report.insert(i,f"**{r['method']}**에서 모델이 처음 10% 안의 시각을 고른 비율은 {frac(r['early10'],r['observations'])}였다. "
                        f"실제로 추가한 화면 중 처음 10% 안에 들어간 비율은 {frac(r['frame_first10'],r['extra_frames'])}였다.")
    write(out/'REPORT.md','\n\n'.join(report)+'\n')
    appendix=['# Image Reasoning · Frozen | 실행과 측정 방법',
       '[본문으로 이동](REPORT.md)',
       '## 실험 조건',
       'Charades-TimeLens pilot의 Train 256, Val 96, Test 256개를 고정했다. Qwen3-VL-8B-Instruct 한 개를 H200 한 장에서 BF16과 FlashAttention 2로 실행했다. seed는 42다. 두 방법은 동일한 초기 가중치에서 각각 시작했다.',
       '모델은 Video → Query 순서로 읽는다. 2 FPS로 고르게 뽑은 프레임 수의 약 50%를 세 번에 나눠 추가한다. 기존 시간축 두 장 묶음을 유지한다. 최종 입력은 실제 PTS 순서로 정렬하고 영상마다 같은 프레임을 중복해서 넣지 않는다.',
       '### Test 영상 입력',
       '아래 값은 영상별 평균과 최솟값~최댓값이다. 원본 FPS는 파일의 프레임 속도다. 입력 FPS는 실제 입력 장수를 영상 길이(초)로 나눴다. 추가 후에는 불균일하게 추출한 영상 전체의 평균이다. 두 방식은 같은 영상별 예산을 사용한다.',
       table(['측정값','평균','범위'],[[title,f'{avg(x):.2f}',f'{min(x):.2f}~{max(x):.2f}'] for k,title in [('source_fps','원본 FPS'),('duration_s','영상 길이 (초)'),('initial_frames','처음 본 장수'),('total_frames','합친 장수'),('input_fps','처음 입력 FPS'),('final_fps','최종 입력 FPS'),('visual_tokens','최종 visual token 수')] for x in [[r[k] for r in samples]]]),
       '모델 입력 높이×너비(픽셀)별 영상 수는 '+', '.join(f'{h}×{w} {count}개' for (h,w),count in Counter(tuple(r['hw']) for r in samples).most_common())+'다.',
       '## 학습 및 추론 시간',
       'Train은 세 epoch의 optimizer update 처리 시간 합계로 계산했다. Val은 학습 전과 각 epoch 종료 후 총 네 번, Test는 한 번이다. 평가 시간은 질문별 준비·추론·채점을 합산했다. 모델 시작, 별도 검증, 보고서 생성과 중단 시간은 제외한다. 처리량은 처리한 질문 수를 초로 나눈 값이다. Peak는 PyTorch 최대 할당 메모리다. 캐시가 따뜻해진 뒤에는 초기 예측과 영상 특징을 재사용하므로 실행 순서도 시간에 영향을 줄 수 있다.']
    times=[];tokens=[]
    for a,name in NAMES.items():
        for scope in ('train','val','test'):
            rows=[v for v in t['cost'] if v['method']==name and v['split']==scope]
            def total(k):return sum(v[k] for v in rows)
            info=training.get(a,{}) if scope=='train' else {}
            seconds=info.get('seconds',total('seconds'))
            peak=info.get('peak_gib',max(v['peak_gib'] for v in rows))
            q=total('queries');count=total('observations')
            times.append([name,scope.title(),q,total('paths'),f'{seconds:.1f}',f'{q/seconds:.3f}',f'{peak:.2f}'])
            tokens.append([name,scope.title(),count,total('policy_tokens'),frac(total('policy_truncated'),count),total('reasoner_tokens'),frac(total('reasoner_truncated'),count),total('initial_tokens')+total('final_tokens')])
    appendix.extend([table(['방식','분할','누적 질문 수','경로 수','시간 (초)','질문/초','Peak (GiB)'],times),
       '## 실제 생성량',
       '각 행은 해당 분할의 모든 회차를 합산한다. 정책은 회차당 하위 문제 36 token과 시각 12 token을 배정했다. 둘 중 하나라도 종료 기호 없이 한도에 닿으면 그 회차를 잘림으로 센다. 이미지 답변은 회차당 48 token이다. 초기·최종 구간 답변은 각각 최대 64 token이며 캐시에서 읽은 초기 답변은 생성량에서 제외한다.',
       table(['방식','분할','관측 수','정책 token','정책 잘림','답변 token','답변 잘림','구간 예측 token'],tokens),
       '## 무엇을 보상했나',
       '한 질문에서 네 경로를 현재 정책으로 새로 뽑는다. 각 경로의 최종 tIoU에서 네 값의 평균을 빼고 모집단 표준편차에 0.000001을 더한 값으로 나눈다. 네 값이 모두 같으면 기여는 0이다. 같은 경로의 모든 하위 문제와 시각 생성 token에 이 값을 적용한다. 강제 형식, 프롬프트, 영상, 이미지 답변, 구간 예측은 제외한다.',
       'decoder q_proj와 v_proj에만 LoRA(rank 8, alpha 16, dropout 0)를 적용했다. GRPO의 clip은 0.2, KL 계수는 0이다. AdamW 학습률은 0.00001로 고정했다. 네 질문 단위로 업데이트하고 3 epoch 동안 방법별 192회 수행했다. Val mIoU가 가장 높은 epoch를 0~3에서 골랐다. 동률이면 먼저 나온 것을 쓴다.',
       '시각의 첫 token은 숫자 중 모델이 직접 고른다. 이후 자유 생성한 문자열 앞부분의 십진수를 초로 해석한다. 별도의 후보 목록은 없다. 범위를 벗어나도 생성 원문을 보존하고 아직 보지 않은 가장 가까운 프레임부터 사용한다.',
       '## 재현과 검증',
       '프로젝트 루트에서 python3 _lib/image_reasoning_frozen/launch.py 로 시작하거나 재개한다. --smoke-only 옵션은 최초 검증, --report-only 옵션은 완료된 채점 자료로 보고서와 화면을 재생성한다. 같은 경로에서 완료된 평가를 다시 추론하지 않는다.',
       ' · '.join(ref(run/k,out,title) for k,title in [('metadata/protocol.md','실험 명세'),('metadata/run.json','설정과 소스 해시'),('metadata/environment.json','실행 환경'),('metadata/selection.json','선택 기록'),('validation/smoke.json','두 영상 검증'),('validation/trajectory_audit.json','경로 검산'),('logs/campaign.log','실행 로그')])])
    write(out/'APPENDIX.md','\n\n'.join(appendix)+'\n')

def main():
    cfg=read(META/'run.json')
    sealed=read(META/'scored.json')
    sel=read(META/'selection.json')
    assert sealed['complete'] and sealed['config_sha256']==digest(cfg)
    assert sealed['selection_sha256']==sha(META/'selection.json')
    training={a:read(RUN/'training'/a/'complete.json') for a in ARMS}
    t,s=summarize_all(records,sel)
    assert set(t)==set(CSV)
    assert len(t['samples'])==512 and len(t['turns'])==1536 and len(t['behavior'])==16
    for a,name in NAMES.items():
        test=sealed['tests'][a]
        assert len(s[a])==test['queries']==256
        assert math.isclose(avg(s[a]),test['miou'],abs_tol=1e-12)
        for q in (.3,.5,.7):assert np.mean(s[a]>=q)==test['recall'][str(q)]
        assert sum(v['tied'] for v in t['train'] if v['method']==name)==training[a]['tied']
        for v in [v for v in t['validation'] if v['method']==name]:
            assert math.isclose(v['mIoU'],100*training[a]['val'][v['epoch']]['miou'],abs_tol=1e-9)
    for x,y in zip(t['samples'][:256],t['samples'][256:]):
        assert all(x[k]==y[k] for k in ['video','key','query','gt','first','first_iou','source_fps','initial_frames','total_frames','hw'])
    for k,rows in t.items():save_csv(RUN/'metrics'/f'{k}.csv',rows)
    figs=figures(RUN/'figures',t)
    documents(RUN,OUT,t,s,figs,sel,training)
    save(VALID/'statistics.json',dict(passed=True,paired_videos=256,draws=2000,seed=42,
         csv={k:sha(RUN/'metrics'/f'{k}.csv') for k in t},figures={k:{fmt:sha(p) for fmt,p in row.items()} for k,row in figs.items()}))
if __name__=='__main__':main()
