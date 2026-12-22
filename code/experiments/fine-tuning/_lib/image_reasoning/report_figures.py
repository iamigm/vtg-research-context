"""Print-ready Image Reasoning figures using the shared Korean chart theme."""
import os
import numpy as np
import matplotlib as mpl
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
from matplotlib.text import Text

import confidence_figures as style
from .statistics_report import LABEL, POLICIES, METHODS, METRICS

COLORS = dict(zip('BCDE',('#687789','#1558a0','#ad521c','#097970')))
MARKERS = dict(zip('BCDE','^osD'))
SHORT = dict(LABEL,D0='Post · 이미지만',E0='Pre · 이미지만')
FONT = FontProperties(fname=style.FONT,size=10)


def chart(height,title,subtitle,n,scope='Test'):
    return style.canvas(height,title,subtitle,{'paired':n},scope)


def axes(fig,box,xlabel,ylabel,grid='y'):
    ax=fig.add_axes(box)
    ax.spines[:].set_visible(False)
    ax.set_xlabel(xlabel,fontproperties=FONT,color=style.INK,labelpad=9)
    ax.set_ylabel(ylabel,fontproperties=FONT,color=style.INK,labelpad=9)
    ax.tick_params(length=0,pad=6,colors=style.MUTED,labelsize=9)
    ax.set_axisbelow(True)
    ax.grid(axis=grid,color=style.RULE,linewidth=.65)
    return ax


def save(dest,fig,name):
    """Fail before publication for any cropped text, missing axis title or missing legend."""
    # Automatic locators also populate off-axis tick labels which are never
    # drawn. Check only on-axis artists, still catching long visible labels.
    hidden=set()
    for ax in fig.axes:
        for axis in (ax.xaxis,ax.yaxis):
            lo,hi=sorted(axis.get_view_interval())
            for pos,tick in zip(axis.get_majorticklocs(),axis.get_major_ticks()):
                if pos<lo-1e-10 or pos>hi+1e-10:
                    hidden.update((tick.label1,tick.label2))
    fig.canvas.draw()
    if not fig.legends or any(not ax.get_xlabel() or not ax.get_ylabel() for ax in fig.axes):
        raise ValueError('missing axis or legend '+name)
    for artist in fig.findobj(Text):
        if artist in hidden or not artist.get_visible() or not artist.get_text(): continue
        bb=artist.get_window_extent(fig.canvas.get_renderer())
        if bb.width>0 and not (bb.x0>=-1 and bb.x1<=fig.bbox.width+1 and bb.y0>=-1 and bb.y1<=fig.bbox.height+1):
            raise ValueError((name,artist.get_text(),str(bb)))
    result={}
    with mpl.rc_context({'pdf.fonttype':42}):
        for ext in ('png','pdf'):
            dst=dest/f'{name}.{ext}'
            tmp=dst.with_name(f'.{dst.name}.{os.getpid()}.tmp')
            fig.savefig(tmp,format=ext,dpi=200,metadata={'CreationDate':None} if ext=='pdf' else None)
            tmp.replace(dst)
            result[ext]=dst
    fig.clear()
    return result


def legend(fig,ax,n,**options):
    handles,labels=ax.get_legend_handles_labels()
    fig.legend(handles,labels,frameon=False,loc='lower center',ncol=n,prop=FONT,bbox_to_anchor=(.5,.031),**options)


def line(ax,k,x,y):
    ax.plot(x,y,marker=MARKERS[k],markersize=6,color=COLORS[k],mec=COLORS[k],
            label=LABEL[k],lw=1.8,markerfacecolor='white',markeredgewidth=1.6)


def draw(dest,t,n,v,m):
    dest.mkdir(parents=True,exist_ok=True)
    output={}
    test={x['method']:x for x in t['test']}
    fig=chart(6.6,'행동의 시작과 끝을 얼마나 잘 찾았나?',
              '평균 겹침 점수는 100점 만점이다. 성공률은 예측과 정답의 겹침이 각 기준 이상인 영상의 비율이다.',n)
    ax=axes(fig,[.095,.248,.87,.51],'추가 관찰 및 최종 입력 방식','mIoU (점) 또는 성공률 (%)')
    for i,(field,c) in enumerate(zip(METRICS,['#19496d','#178476','#d5792f','#7861a5'])):
        ax.bar(np.arange(7)+(i-1.5)*.204,[test[k][field] for k in METHODS],width=.183,
               color=c,label=field+(' (점)' if i==0 else ' (%)'))
    ax.set_xticks(range(7),[SHORT[k].replace(' · ','\n') for k in METHODS],fontproperties=FONT)
    ax.set_ylim(0,102)
    legend(fig,ax,4)
    output['performance']=save(dest,fig,'performance')

    diffs={(r['method'],r['reference']):r for r in t['paired']}
    pairs=[('B','A')]+[(k,b) for k in POLICIES for b in 'AB']+[('D','D0'),('E','E0')]
    fig=chart(7.2,'같은 영상에서 방법을 바꾸면 얼마나 달라지나?',
              '각 행에서 앞의 방법이 더 정확하면 점이 0보다 오른쪽에 놓인다. 마지막 두 행은 실제 프레임을 고정한 비교다.',n)
    ax=axes(fig,[.337,.218,.61,.532],'두 방법의 mIoU 차이 (점)','비교한 방법과 기준','x')
    bounds=[0.]
    for j,p in enumerate(pairs):
        r=diffs[p]
        lo,hi=r['mIoU_lo95'],r['mIoU_hi95']
        bounds.extend([lo,hi])
        ax.plot([lo,hi],[j,j],color=style.BLUE,lw=1.65,marker='|',ms=8,label='영상 단위 95% 신뢰구간' if not j else None)
        ax.scatter([r['mIoU']],[j],s=42,color=style.TEAL,zorder=3,label='평균 차이' if not j else None)
    ax.axvline(0,c=style.MUTED,ls='--',lw=1.25,label='차이 없음')
    pad=max(.5,.06*(max(bounds)-min(bounds)))
    ax.set(xlim=(min(bounds)-pad,max(bounds)+pad),ylim=(len(pairs)-.5,-.5))
    ax.set_yticks(range(len(pairs)),[SHORT[k]+' − '+SHORT[b] for k,b in pairs],fontproperties=FONT)
    legend(fig,ax,3)
    output['paired']=save(dest,fig,'paired')

    fig=chart(6.3,'세 번 더 본 뒤에 예측은 어떻게 바뀌었나?',
        '왼쪽의 1~3회는 관찰 정책의 중간 답이다. 처음과 최종은 원본 모델의 답이다. 오른쪽에서 0은 학습 전이다.',
        str(n)+' / '+str(v),'Test / Val')
    for i,(dataset,field,xlabel,ylabel,ticks) in enumerate([
        ('rounds','stage','답을 생성한 시점','Test mIoU (점)',['처음','1회','2회','3회','최종']),
        ('validation','epoch','학습 횟수 (epoch)','Val mIoU (점)',['0','1','2','3'])]):
        ax=axes(fig,[.093+.475*i,.247,.36,.504],xlabel,ylabel)
        for k in POLICIES:
            rows=[r for r in t[dataset] if r['method']==k]
            line(ax,k,[r[field] for r in rows],[r['mIoU'] for r in rows])
        ax.set_xticks(range(len(ticks)),ticks,fontproperties=FONT)
        ax.margins(y=.16,x=.09)
    legend(fig,ax,3)
    output['stages']=save(dest,fig,'stages')

    fig=chart(6.5,'영상의 어느 부분을 더 보았나?',
              '각 점은 영상 길이의 10%에 해당하는 한 구간의 비율이다. 왼쪽은 영상 범위 안의 시각, 오른쪽은 추가한 프레임을 센다.',n)
    for i,(src,series,ylabel) in enumerate([('requested','CDE','선택한 시각의 비율 (%)'),('frames','BCDE','추가한 프레임의 비율 (%)')]):
        ax=axes(fig,[.087+.48*i,.245,.378,.495],'영상 내 상대 위치 (영상 길이의 %)',ylabel)
        for k in series:
            row=next(r for r in t['positions'] if r['round']==0 and r['method']==k and r['source']==src)
            values=[100*row[f'bin_{j}_{j+10}']/row['n'] if row['n'] else np.nan for j in range(0,100,10)]
            line(ax,k,range(5,100,10),values)
        ax.set(xticks=range(0,101,10),xlim=(0,100))
        top=max(1.,ax.get_ylim()[1]*1.05)
        ax.set_ylim(-.035*top,top)
        ax.set_title('모델이 선택한 시각' if not i else '원본에서 가져온 프레임',fontproperties=FONT,color=style.INK,pad=10)
    legend(fig,ax,4)
    output['locations']=save(dest,fig,'locations')

    fig=chart(6.2,'학습에서 네 번의 시도가 얼마나 달랐나?',
              '왼쪽은 같은 질문과 같은 회차에서 선택한 두 시각의 평균 거리다. 오른쪽은 네 시도의 보상이 모두 같았던 질문의 비율이다.',m,'Train')
    for i,(field,ylab) in enumerate([('mean_abs_distance_pct','시각의 평균 거리 (영상 길이의 %)'),('tied_pct','보상이 모두 같았던 질문 (%)')]):
        ax=axes(fig,[.093+.48*i,.24,.365,.503],'학습 횟수 (epoch)',ylab)
        for k in POLICIES:
            line(ax,k,range(1,4),[r[field] for r in t['training'] if r['method']==k])
        ax.set_xticks(range(1,4))
        top=max(1.,ax.get_ylim()[1]*1.05)
        ax.set_ylim(-.035*top,top)
        ax.margins(x=.09)
    legend(fig,ax,3)
    output['training']=save(dest,fig,'training')
    return output
