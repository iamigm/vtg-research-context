"""Report figures and bounds checks for actual plot labels."""
from study import *
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt, font_manager, text as mpltext
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import PercentFormatter
from analysis import BASE,SAVED,FLIPS
font=E/'artifacts/common/ui/fonts/NotoSansKR.ttf'
font_manager.fontManager.addfont(str(font))
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=str(font)).get_name(),'font.size':12,
                     'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#aabcc9',
                     'axes.labelcolor':'#304457','text.color':'#19364d','axes.titleweight':'bold',
                     'xtick.color':'#355367','ytick.color':'#355367','figure.dpi':110,'axes.unicode_minus':False})
COL=['#1263a4','#c25a1b','#158375','#733d91','#526477']
def make(rows,rec,s,folder):
    folder.mkdir(exist_ok=True,parents=True);checks={}
    def save(fig,ax,name,legend,cols=2):
        ax.set_axisbelow(True)
        leg=fig.legend(handles=legend,loc='lower center',ncol=cols,frameon=False,fontsize=11,handlelength=2.1,
                       borderaxespad=1.2,columnspacing=1.5)
        fig.tight_layout(rect=(.02,.04+.055*math.ceil(len(legend)/cols),.98,.98),pad=1.15)
        fig.canvas.draw()
        renderer=fig.canvas.get_renderer()
        assert ax.get_xlabel() and ax.get_ylabel() and len(leg.texts)==len(legend)
        canvas=fig.bbox
        def box(t):return t.get_window_extent(renderer)
        assert not box(leg).overlaps(ax.get_tightbbox(renderer)),name
        for artist in [ax.title,ax._left_title,ax.xaxis.label,ax.yaxis.label,*ax.texts,*leg.texts,*ax.get_xticklabels(),*ax.get_yticklabels()]:
            if artist.get_visible() and artist.get_text().strip():
                b=box(artist)
                assert b.x0>=-1 and b.y0>=-1 and b.x1<=canvas.x1+1 and b.y1<=canvas.y1+1,(name,artist.get_text(),b,canvas)
        for ts in [ax.get_xticklabels(),ax.get_yticklabels(),leg.texts]:
            for i,t in enumerate(ts):
                for other in ts[:i]:assert not box(t).overlaps(box(other)),name
        fig.savefig(folder/(name+'.png'),dpi=155,facecolor='white')
        checks[name]=dict(x=ax.get_xlabel(),y=ax.get_ylabel(),legend=[x.get_text() for x in leg.texts],bounds=True)
        plt.close(fig)
    all_=s['groups']['all'];mm=all_['methods'];rr=all_['rules']
    a=mm[BASE]['mIoU']
    fig,ax=plt.subplots(figsize=(10,7.4))
    y=np.arange(len(LABELS))
    handles=[]
    for i,m in enumerate(['V','T','R1']):
        values=[mm[m+'+'+c]['mIoU'] if m!='R1' else rr[c]['mIoU'] for c in LABELS]
        handles.append(ax.barh(y+.23*(i-1),values,.21,color=COL[i],label=['V · 영상과 메모','T · 메모','R1 · 연속 구간 규칙'][i]))
    handles.append(ax.axvline(a,color=COL[3],ls='--',lw=1.8,label=f'A · 무메모 재실행  {a:.4f}'))
    ax.set_yticks(y,LABELS);ax.invert_yaxis();ax.set_xlim(0,1);ax.set_xlabel('GT와의 평균 시간 교집합 비율  ·  mIoU (0–1)');ax.set_ylabel('메모 조건 (종류)')
    ax.set_title('같은 메모를 모델과 규칙이 어떻게 구간으로 옮겼나',loc='left',pad=18);ax.grid(axis='x',color='#e1e9ee')
    save(fig,ax,'conditions',handles)
    fig,ax=plt.subplots(figsize=(10.4,7.4));handles=[]
    for i,m in enumerate(['V','T','R1']):
        line,=ax.plot(s['flip']['x_percent'],s['flip']['series'][m],color=COL[i],lw=2.5,marker='o',ms=6,
                      label=m+' · 지정 반전 확률')
        handles.append(line)
        for c,mark in [('own-single','D'),('own-B','^')]:
            ax.scatter(s['flip']['actual_error_pct'][c],rr[c]['mIoU'] if m=='R1' else mm[m+'+'+c]['mIoU'],
                        color=COL[i],marker=mark,edgecolor='white',linewidth=1.1,s=125,zorder=5)
    handles.append(ax.axhline(a,color=COL[3],ls='--',lw=1.8,label='A · 무메모 재실행'))
    handles.extend(Line2D([],[],linestyle='',marker=mark,color=COL[4],markersize=8,label=c+' · 실제 오류율') for c,mark in [('own-single','D'),('own-B','^')])
    ax.set_xticks([0,10,20,30,40]);ax.set_xlim(-1,41);ax.set_ylim(-.02,1.02);ax.set_yticks(np.arange(0,1.01,.2))
    ax.set_xlabel('라벨 반전 확률 또는 실제 오류율 (%)');ax.set_ylabel('GT 대비 mIoU (0–1)')
    ax.set_title('메모 오류가 늘어날 때의 성능',loc='left',pad=18);ax.grid(color='#e1e9ee')
    save(fig,ax,'flip_curve',handles,3)
    fig,ax=plt.subplots(figsize=(8.5,5.6));handles=[]
    for j,f in enumerate(['mIoU','iou_decoy']):
        bars=ax.bar(np.arange(2)+.31*(j-.5),[mm[m+'+decoy'][f] for m in ['V','T']],width=.296,color=COL[2 if not j else 3],
                    label=['모델과 GT','모델과 가짜 구간'][j])
        handles.append(bars);ax.bar_label(bars,fmt='%.3f',padding=4)
    ax.set_xticks([0,1],['V · 영상과 메모','T · 메모']);ax.set_xlabel('입력 방식 (종류)');ax.set_ylabel('평균 tIoU (0–1)')
    ax.set_ylim(0,1.1);ax.set_yticks(np.arange(0,1.01,.2));ax.grid(axis='y',color='#e1e9ee')
    ax.set_title('가짜 메모를 넣었을 때 어느 구간과 더 겹치나',loc='left',pad=18)
    save(fig,ax,'decoy',handles)
    for kind,k in s['examples'].items():
        i=next(i for i,q in enumerate(rows) if q['sample_key']==k);q=rows[i]
        c='decoy' if kind=='decoy' else 'own-single'
        def span(m):
            r=rec[m][i]
            return [r['start'],r['end']] if r['valid'] else None
        bars=[('GT',q['gt'],2),('A',span(BASE),4),('V+'+c,span('V+'+c),0),('T+'+c,span('T+'+c),1),('R1',q['rules'][c]['pair'],3)]
        if c=='decoy':bars.insert(1,('decoy',q['decoy'],3))
        fig,ax=plt.subplots(figsize=(10,6))
        handles=[]
        for j,(label,pair,color) in enumerate(bars):
            handles.append(Patch(color=COL[color],label=label))
            if pair:ax.barh(j,pair[1]-pair[0],left=pair[0],height=.48,color=COL[color])
            else:ax.text(.02*q['duration'],j,'구간 없음',va='center',color=COL[4])
        handles.append(ax.axvline(q['duration'],ls='--',color='#536577',lw=1.35,label='영상 끝'))
        ax.set_yticks(np.arange(len(bars)),[t for t,p,h in bars]);ax.invert_yaxis()
        ax.set_xlim(0,max([q['duration']]+[p[1] for t,p,h in bars if p])*1.04);ax.set_xlabel('영상 시작 이후 시각 (초)')
        ax.set_ylabel('참조 구간 및 방법 (종류)');ax.grid(axis='x',color='#e1e9ee')
        ax.set_title('개별 query  ·  '+k,loc='left',pad=18)
        ax.set_xticks([x for x in ax.get_xticks() if 0<=x<=ax.get_xlim()[1]])
        save(fig,ax,'timeline_'+kind,handles,3 if len(handles)==6 else 4)
    return checks

