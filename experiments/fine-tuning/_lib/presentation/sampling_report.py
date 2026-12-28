"""Frame and query statistics derived exclusively from frozen prediction records."""
import csv,json
from pathlib import Path
from collections import defaultdict
import numpy as np
from provenance import ROOT,COM,read,write
from confidence_text import ref,diagram,table
from . import LABELS, display_order
BASE=ROOT/'artifacts/runs/charades-timelens'
H=BASE/'zero-shot-gt-sft/pilot/256'
V=BASE/'entropy-rl-tiou-rl/pilot/256'
REGISTERED=read(COM/'fine_tuning_methods.json')['methods']
NAMES={**LABELS,**{m['id']:m['label'] for m in REGISTERED}}
VOI=display_order(['B','U','GT-SFT-B','GT-SFT-U',*[m['id'] for m in REGISTERED if m['id'] in ('entropy-rl','tiou-rl','untrained')]])
KEYS=display_order([*VOI,'P','L1','L2','L3','L4'])
def rows(p):
    with p.open() as stream:
        for line in stream:yield json.loads(line)
def collect(scope):
    groups=defaultdict(dict)
    for r in rows(H/'evaluation'/scope/'responses.jsonl'):
        c=r['condition']
        k=c if r['tag']=='Base' else ('GT-SFT' if r['tag']=='epoch_5' else r['tag'])+'-'+c
        assert k not in groups[r['sample_key']]
        groups[r['sample_key']][k]=r
    n=256 if scope=='test' else 96
    assert len(groups)==n
    for policy,k in [('A','entropy-rl'),('B','tiou-rl'),('untrained','untrained')]:
        if scope=='val' and policy=='untrained':continue
        path=V/'evaluation'/scope/(policy+'.jsonl' if scope=='test' else policy+'/epoch_5.jsonl')
        for r in rows(path):
            assert r['sample_key'] in groups and k not in groups[r['sample_key']]
            groups[r['sample_key']][k]=r
    for key,g in groups.items():
        b=g['B']
        D=b['duration']
        gt=b['gt']
        inputs={k:read(COM/'inputs'/key/(k+'.json')) for k in ['B','U','P','L1','L2','L3','L4']}
        source=inputs['B']['source_fps']
        base=set(b['frame_ids'])
        for k,r in g.items():
            assert all(b[f]==r[f] for f in ('gt','duration','query','video_id','sample_key'))
            m=inputs[r['condition']] if 'condition' in r else r
            assert m['frame_ids']==r['frame_ids'] and m['input_hash']==r['input_hash']
            ids=m.get('rgb_ids',m['frame_ids'])
            pts=m.get('rgb_pts',m['source_pts'])
            flags=m['added']
            assert len(ids)==len(pts)==len(flags)*2 and base.issubset(ids)
            extra=[p for j,(i,p) in enumerate(zip(ids,pts)) if flags[j//2] and i not in base]
            slots=sum(flags)*2
            assert len(extra)==len(set(ids)-base)==(0 if k=='P' else slots)
            assert slots==0 or slots==2*((int(D)+1)//2)
            counts=np.histogram(np.clip(np.array(extra)/D,0,1),bins=np.linspace(0,1,11))[0]
            gt_n=sum(gt[0]<=p<=gt[1] for p in extra)
            times=r.get('timestamps',[])
            offsets=[abs(t-np.mean([pts[ids.index(j)] for j in pair])) for t,pair in zip(times,r.get('requested_pairs',[]))]
            assert len(times)==len(offsets)
            yield dict(split=scope,method=k,label=NAMES[k],sample_key=key,video_id=b['video_id'],duration_s=D,
                source_fps=source,input_fps=len(ids)/D,base_frames=len(base),input_frames=len(ids),extra_slots=slots,
                reused_frames=slots-len(extra),new_frames=len(extra),in_gt=gt_n,gt_hit=int(gt_n>0),
                gt_fraction=gt_n/len(extra) if extra else '',requests=len(times),repeated_requests=len(times)-len(set(times)),
                mean_abs_offset_s=np.mean(offsets) if offsets else '',tiou=r['iou'],delta=r['iou']-b['iou'],
                corrected=int(r['iou']>=.5>b['iou']),damaged=int(b['iou']>=.5>r['iou']),
                **{'bin_'+str(i):int(x) for i,x in enumerate(counts)})
def summary(records,k):
    data=[z for z in records if z['method']==k]
    assert len(data)==len(set(z['sample_key'] for z in records))
    def a(col):return np.array([x[col] for x in data],float)
    def total(col):return int(a(col).sum())
    s=a('tiou');d=a('delta');f=a('input_fps');new=a('new_frames')
    return dict(split=data[0]['split'],method=k,label=NAMES[k],n=len(data),miou=s.mean()*100,
        r03=100*np.mean(s>=.3),r05=100*np.mean(s>=.5),r07=100*np.mean(s>=.7),
        gain=sum(d>0),tie=sum(d==0),loss=sum(d<0),corrected=total('corrected'),damaged=total('damaged'),
        fps=f.mean(),fps_min=f.min(),fps_max=f.max(),frames=total('input_frames'),added=total('extra_slots'),
        new=total('new_frames'),reused=total('reused_frames'),in_gt=total('in_gt'),hit=total('gt_hit'),
        per_video_pct=100*a('gt_fraction').mean() if new.sum() else '',requests=total('requests'),repeated=total('repeated_requests'),
        offset_s=np.average(a('mean_abs_offset_s'),weights=a('requests')) if total('requests') else '',
        **{'bin_'+str(i):total('bin_'+str(i)) for i in range(10)})
def save(path,data):
    with path.open('w',encoding='utf-8-sig',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=list(data[0]));w.writeheader();w.writerows(data)

def figures(run,out,stats):
    import confidence_figures as plot
    from matplotlib.patches import Patch
    from matplotlib.font_manager import FontProperties
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib import rc_context
    folder=run/'figures'
    font=FontProperties(fname=str(plot.FONT),size=10)
    pictures=[]
    def finish(fig,key,title):
        paths={}
        with rc_context({'pdf.fonttype':42}):
            for ext in ['png','pdf']:
                paths[ext]=folder/(key+'.'+ext)
                fig.savefig(paths[ext],dpi=175,metadata={'CreationDate':None} if ext=='pdf' else None)
        pictures.append(diagram({key:paths},out,key,title))
        fig.clear()
    keys=list(stats)[1:]
    n=len(keys)
    fig=plot.canvas(3.4+.42*n,'같은 영상에서 예측이 어떻게 바뀌었나','Zero-shot uniform 2 FPS와 비교한 tIoU 변화입니다. 한 행이 Test 영상 256개 전체입니다.',{'paired':256},'Test')
    ax=fig.add_axes([.29,.205,.66,.58])
    left=np.zeros(n)
    colors=['#11766c','#dce4ec','#bd5536']
    handles=[]
    for f,color,label in zip(['gain','tie','loss'],colors,['개선','동률','악화']):
        v=np.array([stats[k][f] for k in keys])
        ax.barh(range(n),v,left=left,height=.69,color=color)
        handles.append(Patch(facecolor=color,label=label))
        for i,x in enumerate(v):
            if x:ax.text(left[i]+x/2,i,str(x),ha='center',va='center',fontsize=10,color=plot.INK if f=='tie' else 'white')
        left+=v
    assert (left==256).all()
    ax.set(ylim=(n-.5,-.5),xlim=(0,256),xticks=[0,64,128,192,256])
    ax.set_yticks(range(n),[NAMES[k] for k in keys],fontproperties=font)
    ax.set_xlabel('영상 수 (개)',fontproperties=font)
    ax.set_ylabel('방법과 sampling 조건',fontproperties=font,labelpad=12)
    ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=6,colors=plot.INK)
    fig.legend(handles=handles,ncol=3,loc='lower center',frameon=False,prop=font,bbox_to_anchor=(.6,.005))
    finish(fig,'sample_changes','Zero-shot uniform 2 FPS 대비 영상별 tIoU 변화')
    keys=[k for k in KEYS if k in ('U','untrained','L1','L2','L3','L4','entropy-rl','tiou-rl') and k in stats]
    fig=plot.canvas(4.2+.39*len(keys),'추가 프레임은 영상의 어디에 놓였나','원본 프레임의 실제 시각을 영상 길이로 나눴습니다. 각 행은 새로 추출한 프레임 전체를 100%로 둡니다.',{'paired':256},'Test')
    ax=fig.add_axes([.27,.29,.69,.48])
    x=np.array([[100*stats[k]['bin_'+str(i)]/stats[k]['new'] for i in range(10)] for k in keys])
    im=ax.imshow(x,aspect='auto',cmap=LinearSegmentedColormap.from_list('teal',['#eef4f5','#77c4b5','#137669','#084642']),vmin=0,vmax=100)
    for j,row in enumerate(x):
        for i,v in enumerate(row):
            ax.text(i,j,'<0.1' if 0<v<.05 else f'{v:.1f}',ha='center',va='center',fontsize=9.7,color='white' if v>=53 else plot.INK)
    ax.set_xticks(np.arange(11)-.5,[str(i*10) for i in range(11)])
    ax.set_yticks(range(len(keys)),[NAMES[k] for k in keys],fontproperties=font)
    ax.set_xlabel('영상 내 상대 시각 (% of duration)',fontproperties=font)
    ax.set_ylabel('추가 프레임 sampling 방식',fontproperties=font,labelpad=12)
    ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=6,colors=plot.INK)
    cb=fig.colorbar(im,cax=fig.add_axes([.36,.115,.51,.027]),orientation='horizontal')
    cb.set_label('색과 숫자 · 각 시간대에 배치된 추가 프레임 비율 (%)',fontproperties=font)
    cb.outline.set_visible(False)
    finish(fig,'sampling_positions','영상 길이의 10% 구간별 추가 프레임 비율')
    keys=[k for k in VOI if k in ('U','untrained','entropy-rl','tiou-rl')]
    fig=plot.canvas(5.1,'GT 안에 들어간 프레임과 GT를 포착한 영상',
        '같은 7,340장을 더해도 일부 영상에만 집중되면 GT를 포착한 영상의 비율은 낮아집니다.',{'paired':256},'Test')
    ax=fig.add_axes([.265,.26,.68,.52])
    handles=[]
    for dy,color,label,field,denominator in [(-.18,plot.BLUE,'GT 안에 들어간 추가 프레임 / 전체 추가 프레임','in_gt','new'),
                                            (.18,plot.TEAL,'GT 안에 추가 프레임이 있는 영상 / 전체 영상','hit','n')]:
        v=[100*stats[k][field]/stats[k][denominator] for k in keys]
        ax.barh(np.arange(len(keys))+dy,v,height=.32,color=color)
        for j,x in enumerate(v):ax.text(x+1,j+dy,f'{x:.1f}%',va='center',fontsize=10,color=plot.INK)
        handles.append(Patch(facecolor=color,label=label))
    ax.set_yticks(range(len(keys)),[NAMES[k] for k in keys],fontproperties=font)
    ax.set(xlim=(0,103),ylim=(len(keys)-.48,-.52),xticks=range(0,101,20))
    ax.set_xlabel('각 분모에서 차지하는 비율 (%)',fontproperties=font)
    ax.set_ylabel('추가 프레임 sampling 방식',fontproperties=font,labelpad=12)
    ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=6,colors=plot.INK)
    fig.legend(handles=handles,ncol=2,loc='lower center',frameon=False,prop=font,bbox_to_anchor=(.51,.014))
    finish(fig,'sampling_coverage','GT 내부 프레임 비율과 GT 포착 영상 비율')
    return pictures

def generate(run,out):
    voi=run==V
    records=[];totals=[]
    for scope in (['test'] if voi else ['test','val']):
        keys=VOI if voi else KEYS if scope=='test' else display_order([k for k in KEYS if k!='untrained']+[f'epoch_{i}-B' for i in range(1,5)])
        data=[x for x in collect(scope) if x['method'] in keys]
        data.sort(key=lambda r:keys.index(r["method"]))
        records.extend(data);totals.extend(summary(data,k) for k in keys)
    a={x['method']:x for x in totals if x['split']=='test'}
    for name,values in [('queries',records),('summary',totals)]:save(run/'metrics'/('sampling_'+name+'.csv'),values)
    changes,locations,coverage=figures(run,out,a)
    b,u,e,t,s=[a[k] for k in ('B','U','entropy-rl','tiou-rl','GT-SFT-B')]
    p=[x for x in records if x['split']=='test' and x['method']=='U']
    def vec(field):return np.array([x[field] for x in p])
    added=vec('new_frames');fps=vec('source_fps');D=vec('duration_s')
    def first(k):return 100*k['bin_0']/k['new']
    def pct(k):return 100*k["in_gt"]/k["new"]
    def rate(k):return f"{k['fps']:.2f} FPS ({k['fps_min']:.2f}–{k['fps_max']:.2f})"
    def example(k,method,tag):
        q=max((z for z in records if z['method']==k and z['split']=='test'),key=lambda x:tag*x['delta'])
        refid='initial' if voi else 'B'
        return f"[{q['video_id']} · {q['delta']*100:+.1f}점](../../../method-comparison/viewer.html#ref={refid}&vs={method}&sample={q['sample_key']})"
    overview=['## Test 256개 영상에서 무엇이 달라졌나',
        "tIoU는 예측과 GT 구간이 겹치는 길이를 두 구간의 합집합 길이로 나눈 값이다. 1에 가까울수록 정확하다. mIoU는 전체 tIoU 평균에 100을 곱한 점수이고, R@τ는 반올림 전 tIoU가 τ 이상인 영상의 비율(%)이다.",
        f"영상 길이의 중앙값은 {np.median(D):.1f}초이고 범위는 {D.min():.1f}–{D.max():.1f}초다. 한 영상에 query 하나를 고정했다. 아래 모든 행은 같은 256개 영상에서 나온 결과다. "
        "막대의 길이는 변화한 영상 수를 보여 준다. 변화 폭이 큰 몇 건이 평균을 움직일 수 있어 평균 점수도 함께 확인해야 한다.",
        changes,
        f"uniform 2 FPS에서 GT-SFT는 Zero-shot보다 {s['gain']}건에서 개선되고 {s['loss']}건에서 악화됐다. tIoU 0.5를 기준으로 보면 기준을 새로 충족한 영상은 **{s['corrected']}개**, 오답으로 바뀐 영상은 **{s['damaged']}개**다. "
        f"Zero-shot에서 uniform 추가를 적용했을 때는 {u['gain']}건 개선, {u['tie']}건 동률, {u['loss']}건 악화였다. 같은 기준에서 교정 {u['corrected']}건과 훼손 {u['damaged']}건이 동시에 발생했다.",
        "같은 모델에서 프레임을 더한 효과가 가장 크게 엇갈린 두 영상이다. 링크에서 GT와 예측 경계를 재생하고 입력 이미지를 직접 확인할 수 있다. "
        +" · ".join(example('U','uniform' if voi else 'U',tag) for tag in (1,-1)),
        '## 프레임 수와 실제 FPS',
        f"원본 영상은 {fps.min():.2f}–{fps.max():.2f} FPS다. 모델에는 초당 2장을 목표로 일정한 간격으로 추출한 **{b['frames']:,}장**을 넣었다. 영상별 실제 입력은 평균 {rate(b)}였다. 초 단위로 프레임 수를 정하므로 목표와 소폭 다르다.",
        f"프레임을 늘린 각 조건은 이 입력에 **{u['added']:,}장**을 더해 총 **{u['frames']:,}장**을 사용했다. 영상당 추가량은 평균 {added.mean():.1f}장, 중앙값 {np.median(added):.0f}장, 범위 {added.min()}–{added.max()}장이다. 실제 입력은 평균 {rate(u)}였다. FPS는 영상마다 입력 장수를 길이(초)로 나눈 뒤 평균했다.",
        "uniform 추가 방식은 영상 전체에 목표 시각을 일정 간격으로 배치하고, 각 시각 근처에서 아직 쓰지 않은 인접 프레임 두 장을 고른다. Zero-shot의 모델 선택 조건에서는 추가 학습 없이 원본 Qwen이 질의, 초기 영상과 첫 답을 보고 시각을 고른다. Entropy RL과 tIoU RL은 시각을 선택하는 단계만 학습했다. 세 방법 모두 영상 어디든 선택할 수 있다. 두 방식 모두 시간 간격이 달라질 수 있어 약 3 FPS는 영상 전체의 평균이다. Qwen3-VL은 두 장을 시간축으로 병합해 timestamp 하나를 표시한다. 아래 통계는 개별 프레임을 센다.",
        '## 추가 프레임이 GT를 포착한 영상은 몇 개인가',locations,
        f"영상의 **첫 10%**에 놓인 추가 프레임의 비중은 uniform 추가 {first(u):.1f}%, Entropy RL {first(e):.1f}%, tIoU RL {first(t):.1f}%였다. GT 안에서 한 장 이상 새로 추출한 영상은 각각 **{u['hit']}개, {e['hit']}개, {t['hit']}개**였다. 두 정책은 영상 초반을 반복해서 자세히 보는 경향이 강했다.",
        coverage,
        f"파란 막대는 프레임을, 초록 막대는 영상을 센다. GT를 포착한 영상만 놓고 보면 GT 안에서 새로 뽑은 프레임은 uniform 추가가 영상당 평균 {u['in_gt']/u['hit']:.1f}장, Entropy RL이 {e['in_gt']/e['hit']:.1f}장, tIoU RL이 {t['in_gt']/t['hit']:.1f}장이다. 두 정책에서 GT 내부 프레임이 소수의 영상에 몰려서, 전체 장수는 비슷해도 포착한 영상 수에는 큰 차이가 났다. 이 분포만으로 성능 하락의 원인을 확정할 수는 없다.",
        table(['방식','새 프레임 수','GT 내부 장수 (%)','영상별 평균 %','GT 포착 영상 / 256','mIoU 점'],[
            [z['label'],f"{z['new']:,}",f"{z['in_gt']:,} ({pct(z):.1f}%)" if z['new'] else '—',f"{z['per_video_pct']:.1f}" if z['new'] else '—',z['hit'] if z['new'] else '—',f"{z['miou']:.2f}"] for z in a.values() if z['added']]),
        "GT 내부 비율은 원본 프레임 표시 시각(PTS)이 GT 시작과 끝 사이에 있는 새 프레임 수를 전체 새 프레임 수로 나눈 값이다. 영상별 평균은 각 영상에서 계산한 비율에 같은 가중치를 준다. GT 포착 영상 수는 한 장 이상 들어간 영상만 한 번씩 센다. GT를 포착해도 GT 경계를 정확히 예측한다는 보장은 없다.",
        f"Entropy RL과 tIoU RL은 각각 {e['requests']:,}개 시각을 요청했다. 같은 영상에서 반복한 요청은 각각 {e['repeated']}회와 {t['repeated']}회였다. 요청 시각과 실제 선택된 두 프레임의 평균 PTS 사이의 절대 차이는 평균 {e['offset_s']:.3f}초와 {t['offset_s']:.3f}초였다. 같은 시각을 재요청해도 이미 사용한 프레임은 다시 추출하지 않았다."]
    if not voi:
        overview.append(f"Zero-shot과 GT-SFT의 uniform 추가 입력은 동일하므로 장수를 합산하지 않는다. 사분구간 실험은 영상의 한 구간에만 프레임을 더한 Zero-shot 대조군이다. 재사용 조건은 uniform 추가와 같은 위치에 기존 이미지를 {a['P']['reused']:,}장 다시 넣어서 새 원본 프레임은 0장이다. 이 조건의 GT 비율은 정의되지 않는다.")
        overview.extend(['### 동일 split의 최종 성능과 변화',
        table(['방법','mIoU 점','R@0.3 %','R@0.5 %','R@0.7 %','개선 / 동률 / 악화'],[[z['label'],*[f"{z[f]:.2f}" for f in ('miou','r03','r05','r07')],f"{z['gain']} / {z['tie']} / {z['loss']}" if z!=b else '기준'] for z in a.values()]),
        '모든 수치는 고정 예측에서 계산했다. 모델이 추가 시각을 선택한 조건도 평균 약 3 FPS다. 아래에서는 Zero-shot과 GT-SFT의 입력 조건별 차이와 불확실성을 자세히 본다.'])
    overview.append(' · '.join(ref(run/'metrics'/('sampling_'+name+'.csv'),out,label) for name,label in [('summary','조건별 통계 CSV'),('queries','영상별 프레임 수·위치·점수 CSV')]))
    path=out/'REPORT.md'
    start,tail=path.read_text().split('\n## ',1)
    write(path,start.rstrip()+'\n\n'+'\n\n'.join(overview)+'\n\n## '+tail)
    from .wording import clean
    for path in out.glob('*.md'):write(path,clean(path.read_text()))
