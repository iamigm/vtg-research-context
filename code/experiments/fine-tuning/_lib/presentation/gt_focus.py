"""Post-hoc GT location analysis of already frozen predictions and choices."""
import json, os
import numpy as np
from matplotlib.patches import Rectangle
from matplotlib.colors import to_rgb
from confidence_analysis import boot_weights, mean_ci, save_csv, check, DRAWS, SEED
from confidence_figures import canvas, txt, export, INK, MUTED, BLUE, TEAL, RUST, RULE
from provenance import write, save, sha
from cohort import load_plan

Q = ('L1','L2','L3','L4')
ACTIONS = ('U', *Q)
SCOPES = ('train','val','test')

def geometry(start,end,duration):
    check(0 <= start < end and start < duration and start+end <= 2*duration,'GT outside timeline')
    edges = np.arange(5)*duration/4
    q = int(np.searchsorted(edges[1:4],(start+end)/2,side='right'))
    overlap = np.maximum(0.,np.minimum(end,edges[1:])-np.maximum(start,edges[:-1]))
    check(np.isclose(overlap.sum(),min(end,duration)-start) and overlap[q]>0,'GT coverage')
    return q,overlap/overlap.sum()

def collect(run,split,scope):
    folder=run/'evaluation'/scope
    samples=split[scope]
    rows={}
    for r in map(json.loads,(folder/'responses.jsonl').read_text().splitlines()):
        if r['tag']=='Base' and r['condition'] in ('B',*ACTIONS):
            key=r['sample_key'],r['condition']
            check(key not in rows and r['scope']==scope,'duplicate or mixed input')
            rows[key]=r
    check(len(rows)==6*len(samples),'missing paired queries')
    result=[]
    for s in samples:
        key=s['sample_key']
        (span,)=s['span']
        start,end=span
        D=s['D']
        q,mass=geometry(start,end,D)
        plan=load_plan(s)
        scores={}
        for a in ('B',*ACTIONS):
            r=rows[key,a]
            cond=plan['conditions'][a]
            check(r['gt']==span and r['query']==s['query'] and r['video_id']==s['video_id']
                  and np.isclose(r['duration'],D) and r['frame_ids']==cond['frame_ids'],'inconsistent sample '+key)
            check(r['actual_added']==(0 if a=='B' else plan['Nadd']),'wrong budget')
            if a in Q:
                ids=np.array(cond['frame_ids'])[np.repeat(cond['added'],2)]
                check(len(ids)==plan['Nadd'] and all(4*plan['pts_units'][i]//plan['end_units']==Q.index(a) for i in ids),'wrong focus')
            scores[a]=float(r['iou'])
            check(0<=scores[a]<=1,'bad score')
        other=np.mean([scores[a] for a in Q if a!=Q[q]])
        result.append(dict(split=scope,sample_key=key,video_id=s['video_id'],duration_s=D,gt_start_s=start,
             gt_end_s=end,center_fraction=(start+end)/(2*D),center_quarter=Q[q],quarters_touched=int(sum(mass>0)),
             **{'gt_share_'+a:mass[i] for i,a in enumerate(Q)},
             **{'tiou_'+a:scores[a] for a in scores},tiou_center=scores[Q[q]],tiou_other_mean=other,
             added_frames=plan['Nadd']))
    return result

def summarize(rows):
    scope=rows[0]['split']
    n=len(rows)
    q=np.array([Q.index(r['center_quarter']) for r in rows])
    shares=np.array([[r['gt_share_'+a] for a in Q] for r in rows])
    scores=np.array([[r['tiou_'+a] for a in ('B',*ACTIONS)] for r in rows])*100
    uniform=scores[:,1]
    focused=scores[:,2:]
    on=focused[np.arange(n),q]
    off=np.array([r['tiou_other_mean'] for r in rows])*100
    counts=np.bincount(q,minlength=4)
    means=np.array([scores[q==i,1:].mean(0) for i in range(4)])
    delta=np.array([(focused[q==i]-uniform[q==i,None]).mean(0) for i in range(4)])
    check(np.allclose(counts@delta/n,focused.mean(0)-uniform.mean()),'weighted focus effects')
    check(np.isclose(counts@delta.diagonal()/n,(on-uniform).mean()),'weighted GT effects')
    matrix=[]
    effects=[]
    for i in range(4):
        mask=q==i
        for j,a in enumerate(ACTIONS):
            v=scores[mask,j+1]
            matrix.append(dict(split=scope,gt_center=Q[i],observation=a,queries=int(mask.sum()),
                gt_fraction_mean=shares[mask,j-1].mean() if j else None,
                miou_points=v.mean(),
                delta_uniform_points=(v-uniform[mask]).mean(),delta_initial_points=(v-scores[mask,0]).mean()))
    for label,mask in [('all',np.ones(n,bool)),('one_quarter',np.sum(shares>0,1)==1),
                       ('multiple_quarters',np.sum(shares>0,1)>1)]+[(a,q==i) for i,a in enumerate(Q)]:
        w=boot_weights(int(mask.sum()))
        for name,ref in [('other_three',off),('uniform',uniform),('initial',scores[:,0])]:
            count,avg,lo,hi,_=mean_ci((on-ref)[mask],w)
            effects.append(dict(split=scope,gt_group=label,reference=name,n=count,center_miou=on[mask].mean(),
                                reference_miou=ref[mask].mean(),delta_points=avg,lo95=lo,hi95=hi))
    dist=[dict(split=scope,quarter=a,center_n=counts[j],center_pct=100*counts[j]/n,
               mean_duration_pct=shares[:,j].mean()*100,overlap_n=sum(shares[:,j]>0)) for j,a in enumerate(Q)]
    return dict(rows=rows,n=n,counts=counts,mass=shares.mean(0)*100,means=means,delta=delta,
                matrix=matrix,effects=effects,dist=dist,uniform=uniform.mean(),fixed=focused.mean(0),
                over=sum(r['gt_end_s']>r['duration_s'] for r in rows))

def distribution(folder,d):
    fig=canvas(6.7,'영상별 GT와 사분구간별 분포',
               '왼쪽은 각 영상의 실제 GT와 중심점이다. 오른쪽은 GT 중심점의 분포와 각 사분구간에 걸친 GT 길이의 비중이다.',
               {'paired':d['n']},'Test')
    txt(fig,.038,.754,'영상별 GT  ·  중심점 순서',12,bold=True)
    txt(fig,.52,.754,'사분구간별 비중  (%)',12,bold=True)
    ax=fig.add_axes([.053,.175,.406,.50])
    ordered=sorted(d['rows'],key=lambda r:r['center_fraction'])
    for j in range(4):
        ax.axvspan(25*j,25*(j+1),color=('#f0f5fa' if j%2==0 else '#fafbfc'))
        txt(fig,.053+.406*(j+.5)/4,.699,Q[j],9.8,INK,'center',True)
    for x in (25,50,75):ax.axvline(x,color='#a4b6c6',lw=.7,ls='--')
    for i,r in enumerate(ordered):
        ax.plot([100*r[k]/r['duration_s'] for k in ('gt_start_s','gt_end_s')],[i,i],lw=.62,color='#7babc9',alpha=.8)
    ax.scatter([100*r['center_fraction'] for r in ordered],np.arange(d['n']),s=3.8,c=INK,linewidths=0,zorder=4)
    ax.set(xlim=(0,100),ylim=(d['n'],-1),xticks=[0,25,50,75,100],yticks=[0,d['n']-1],yticklabels=['1',str(d['n'])])
    ax.tick_params(length=0,labelsize=8.8,colors=MUTED,pad=5)
    ax.spines[:].set_visible(False)
    txt(fig,.256,.099,'영상 내 시간 위치  (%)',9.4,MUTED,'center')
    series=[100*d['counts']/d['n'],d['mass']]
    colors=[BLUE,TEAL]
    for x,c,label in zip((.52,.67),colors,('GT 중심점','GT 길이 비중')):
        fig.add_artist(Rectangle((x,.689),.011,.016,transform=fig.transFigure,fc=c))
        txt(fig,x+.016,.697,label,9.1,c)
    ax=fig.add_axes([.555,.175,.393,.49])
    ax.set(xlim=(0,41),ylim=(3.5,-.5),xticks=[0,10,20,30,40],yticks=range(4),yticklabels=Q)
    ax.set_axisbelow(True);ax.grid(axis='x',color=RULE,lw=.65)
    ax.tick_params(length=0,labelsize=9.3,colors=MUTED,pad=6)
    ax.spines[:].set_visible(False)
    for k,(v,c) in enumerate(zip(series,colors)):
        y=np.arange(4)+(k-.5)*.31
        ax.barh(y,v,color=c,height=.25)
        for b,h in zip(v,y):ax.text(b+1,h,f'{b:.1f}',ha='left',va='center',fontsize=8.8,color=c)
    txt(fig,.52,.099,'두 지표 모두 Test 256개 영상 기준',9.4,MUTED)
    txt(fig,.036,.039,'GT 중심점과 길이 비중은 Test 전체 기준이다. 길이 비중은 영상마다 GT 길이를 100%로 환산한 뒤 평균했다.',9.2,MUTED)
    export(folder,'gt_distribution',fig)

def matrices(folder,d):
    fig=canvas(6.1,'GT 위치별 구간 집중 관찰의 성능',
        '각 행은 같은 GT 중심점 구간에 속한 영상이다. 테두리는 GT 중심점과 집중 관찰 위치가 일치하는 칸이다.',
        {'paired':d['n']},'Test')
    for is_effect in (False,True):
        left,width=(.60,.36) if is_effect else (.109,.353)
        txt(fig,left-.073,.748,'집중 관찰 − 균등 추가 관찰  (mIoU 점)' if is_effect else '관찰 위치별 mIoU  (점)',11.8,bold=True)
        data=d['delta'] if is_effect else d['means']
        cols=Q if is_effect else ('균등',*Q)
        step=width/len(cols)
        for j,col in enumerate(cols):txt(fig,left+(j+.5)*step,.676,col,10.2,INK,'center',True)
        txt(fig,left-.04,.676,'GT 중심',9.7,MUTED,'center')
        for i,row in enumerate(data):
            y=.604-.125*i
            txt(fig,left-.04,y+.014,Q[i],10.7,INK,'center',True)
            txt(fig,left-.04,y-.023,f"n = {d['counts'][i]}",8.5,MUTED,'center')
            for j,v in enumerate(row):
                t=min(1.,abs(v)/max(abs(data).max(),.01) if is_effect else (v-data.min())/max(np.ptp(data),.01)*.85+.08)
                color=to_rgb((TEAL if v>=0 else RUST) if is_effect else BLUE)
                bg=np.array([.96,.975,.985])*(1-t)+np.array(color)*t
                match=Q[i]==cols[j]
                fig.add_artist(Rectangle((left+j*step+.002,y-.059),step-.004,.118,
                    transform=fig.transFigure,fc=bg,ec=INK if match else 'none',lw=1.45))
                fg='white' if t>.64 else INK
                x=left+step*(j+.5)
                txt(fig,x,y,f'{v:+.2f}' if is_effect else f'{v:.2f}',11.7,fg,'center',True)
    txt(fig,.036,.108,'왼쪽은 각 GT 집단에서 균등 추가 관찰 및 네 위치를 각각 평가한 점수다. 오른쪽은 같은 영상의 균등 추가 관찰 대비 차이다.',9.6,MUTED)
    txt(fig,.036,.054,'양수는 균등 추가 관찰보다 개선, 음수는 하락을 뜻한다. 두 조건의 추가 프레임 수는 영상마다 같다.',9.6,MUTED)
    export(folder,'gt_focus_effects',fig)

def generate(run,out,split):
    # The labels enter here only after the prediction ledger and split were verified.
    check(geometry(1,3,8)[0]==1 and geometry(0,2,8)[0]==0,'quarter boundaries')
    check(np.allclose(geometry(0,8,8)[1],.25),'full span')
    data={s:summarize(collect(run,split,s)) for s in SCOPES}
    check([data[s]['n'] for s in SCOPES]==[256,96,256],'split count')
    d=data['test']
    folder=run/'figures/test'
    distribution(folder,d)
    matrices(folder,d)
    metrics=run/'metrics'
    paths={}
    for key,stem in [('rows','gt_focus_queries'),('dist','gt_quarters'),('matrix','gt_focus_matrix'),('effects','gt_focus_contrasts')]:
        dst=metrics/(stem+'.csv')
        save_csv(dst,[row for s in SCOPES for row in data[s][key]])
        paths[key]=dst
    counts=d['counts']
    n=d['n']
    def link(label,path):
        return f'[{label}]({os.path.relpath(path,out)})'
    def picture(stem,label):
        return '!'+link(label,folder/(stem+'.png'))
    def contrast(group,ref):
        return next(r for r in d['effects'] if r['gt_group']==group and r['reference']==ref)
    def effect(row):
        return '{delta_points:+.2f} [{lo95:+.2f}, {hi95:+.2f}]'.format(**row)
    same=contrast('all','uniform')
    other=contrast('all','other_three')
    lines=[
        '## 6. 정답 장면이 있는 쪽에 화면을 더 넣으면 유리할까',
        '',
        "영상을 같은 길이로 네 구간으로 나누고, 한 번에 한 구간에만 새 프레임을 넣었다. 네 경우 모두 Zero-shot 모델에 전 구간 추가 방식과 같은 장수의 화면을 넣었다. 프레임을 넣을 위치만 달리해 각 영상에서 네 답을 얻었다.",'',
        f"**Test {n}개에서 정답 장면의 중간 시각이 첫 구간에 있는 영상은 {counts[0]}개, 두 번째는 {counts[1]}개, 세 번째는 {counts[2]}개, 마지막은 {counts[3]}개였다.** "
        "영상이 40초라면 첫 10초, 다음 10초 순서로 나눈 셈이다.",
        '',
        '영상 길이 D를 기준으로 L1은 처음 0–25%, L2는 25–50%, L3는 50–75%, L4는 마지막 75–100%다. '
        'GT 중심점은 (시작 시각 + 종료 시각) / 2이며 구간 경계에 걸리면 뒤쪽 구간으로 분류했다. '
        'GT 길이 비중은 각 영상에서 해당 사분구간과 GT가 겹친 길이를 영상 안의 전체 GT 길이로 나눈 뒤 영상별로 동일하게 가중한 평균이다.',
        '',
        '| 분할 · GT 중심점 | L1 | L2 | L3 | L4 |',
        '| --- | ---: | ---: | ---: | ---: |']
    for s in SCOPES:
        z=data[s]
        lines.append(f"| {s.title()} · {z['n']} query | "+' | '.join(f"{v} ({100*v/z['n']:.1f}%)" for v in z['counts'])+' |')
    lines.extend(['',
        picture('gt_distribution','Test 영상별 GT 시점과 구간별 분포'),'',
        "아래 그림의 행은 정답의 중간 시각이 있는 곳, 열은 프레임을 더한 곳이다. 오른쪽 그림에서 양수는 같은 영상에서 전 구간에 추가했을 때보다 평균 점수가 높았다는 뜻이다.",'',
        picture('gt_focus_effects' ,'GT 중심점별 집중 관찰 mIoU와 균등 추가 관찰 대비 차이'),'',
        f"정답의 중간 시각이 세 번째 구간인 {counts[2]}개 영상에서 그 구간에만 프레임을 더한 경우와 전 구간에 추가한 경우의 평균 점수 차이는 {effect(contrast('L3','uniform'))}점이었다. "
        f"마지막 구간인 {counts[3]}개 영상에서 같은 방식으로 구한 차이는 {effect(contrast('L4','uniform'))}점이었다. "
        '두 경우 모두 95% 구간에 0이 있어 이점이 있다고 단정하기 어렵다.',
        '',
        '### 실제로는 알 수 없는 정답 위치를 사용한 사후 분석','',
        f"영상마다 네 답 중 정답의 중간 시각이 있는 구간에만 새 프레임을 더했을 때의 답을 골랐다. 이렇게 고른 {n}개 답의 Test mIoU는 **{same['center_miou']:.2f}**다. "
        f"나머지 세 구간의 영상별 평균({other['reference_miou']:.2f})보다 **{effect(other)}점**, "
        f"전 구간에 추가한 조건({same['reference_miou']:.2f}점)보다 **{effect(same)}점** 높았다. 후자의 95% 구간에는 0이 포함됐다.",
        '',
        '| 정답 장면의 위치 | 영상 수 | 해당 구간에만 추가(점) | 전 구간 추가(점) | 차이(점) [95%] |',
        '| --- | ---: | ---: | ---: | ---: |'])
    for group,label in [('one_quarter','한 구간 안에 포함'),('multiple_quarters','여러 구간에 걸침'),('all','Test 전체')]:
        r=contrast(group,'uniform')
        lines.append(f"| {label} | {r['n']} | {r['center_miou']:.2f} | {r['reference_miou']:.2f} | {effect(r)} |")
    lines.extend(['',
        f'양의 길이로 겹치는 구간만 세었다. 차이는 각 영상의 tIoU 차이를 평균해 100을 곱했다. 대괄호는 영상 단위 paired bootstrap 95% 구간이다({DRAWS:,}회, seed {SEED}). '
        '이 비교에는 평가 후 GT를 사용했다. GT 중심점은 실제 추론 시 알 수 없고, 이 구간이 영상별 최고 점수를 보장하지도 않는다. 하위 집단은 사후에 나눴으며 다중 비교 보정은 하지 않았다. GT 길이와 초기 난이도가 달라질 수 있어 두 집단의 차이를 경계 통과의 효과로 해석하기 어렵다.',
        '',
        ' · '.join([link('GT 분포 PDF',folder/'gt_distribution.pdf'),link('집중 관찰 대조 PDF',folder/'gt_focus_effects.pdf'),
                   link('분포 CSV',paths['dist']),link('위치별 성능 CSV',paths['matrix']),link('대응 비교 CSV',paths['effects']),link('query별 CSV',paths['rows'])]),
        '',''])
    p=out/'REPORT.md'
    report=p.read_text()
    marker='## 7. 변화 폭이 가장 큰 실제 사례'
    check(report.count(marker)==1 and lines[0] not in report,'GT report insertion point')
    write(p,report.replace(marker,'\n'.join(lines)+marker))
    app=out/'APPENDIX.md'
    block=['','## 정답 장면과 추가 프레임의 위치를 어떻게 확인했나','',
        f"Train {data['train']['over']}개, Val {data['val']['over']}개, Test {d['over']}개에서 GT 종료가 영상 길이를 넘었다. "
        '길이 비중만 영상 안의 GT 길이를 기준으로 계산했다. 중심점과 tIoU에는 원래 GT를 사용했다. '
        '모든 분할에서 영상별 초기 프레임과 추가 프레임 수를 원본 계획과 대조하고, 실제 추가 프레임 시각이 지정한 사분구간 안에 있는지 확인했다.',
        '',
        '| 분할 | 구간 | GT 중심점 수 | GT 길이 비중 | 일부라도 겹친 영상 | 해당 구간에만 추가한 mIoU |',
        '| --- | --- | ---: | ---: | ---: | ---: |']
    for scope,z in data.items():
        for i,r in enumerate(z['dist']):
            block.append(f"| {scope.title()} | {Q[i]} | {r['center_n']} | {r['mean_duration_pct']:.2f}% | {r['overlap_n']} | {z['fixed'][i]:.2f} |")
    block.extend(['','마지막 열은 해당 분할의 모든 영상에서 표에 적힌 구간에만 프레임을 더한 평균 점수다. 예를 들어 Test 첫 행은 정답이 첫 구간에 있었던 영상만 골라내지 않고 Test 256개 전체를 사용했다. 겹친 영상 수는 한 영상이 여러 행에 포함될 수 있다. Train과 Val, Test는 각각 따로 집계했다.','',
                  'CSV의 B는 초기 관찰, U는 균등 추가 관찰, L1–L4는 시간 순서대로 네 구간에 대한 집중 관찰이다. query별 tIoU와 길이 비중은 0–1 척도이며 집계 mIoU와 차이는 100을 곱한 점수다. '
                  '프로젝트 루트에서 `python3 launch.py report`를 실행하면 고정 GT와 저장된 예측으로 재생성한다.',''])
    write(app,app.read_text().rstrip()+'\n'+'\n'.join(block))
    save(run/'validation/gt_focus.json',dict(queries={s:data[s]['n'] for s in SCOPES},
        complete=True,label_sha256={s:split['label_sha256'][s] for s in SCOPES},
        outputs={p.relative_to(run).as_posix():sha(p) for p in [*paths.values(),*folder.glob('gt_*.*')]}))
