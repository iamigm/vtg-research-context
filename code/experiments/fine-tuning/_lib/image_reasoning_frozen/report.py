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
