from .analysis import *
import confidence_figures as plot
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from matplotlib.font_manager import FontProperties
import matplotlib as mpl

def draw(folder,rows,m,tables):
    folder.mkdir(exist_ok=True,parents=True)
    n=len(rows); font=FontProperties(fname=str(plot.FONT),size=10)
    fg=plot.INK;sub=plot.MUTED;colors=['#12609a','#bc4e2a','#138478','#7655a4','#55677b']
    def new(h,title,subtitle):
        return plot.canvas(h,title,subtitle,{'paired':n},'Val')
    def style(ax,x,y):
        ax.spines[:].set_visible(False)
        ax.set_xlabel(x,fontproperties=font,color=fg,labelpad=7)
        ax.set_ylabel(y,fontproperties=font,color=fg,labelpad=7)
        ax.tick_params(length=0,pad=5,colors=sub,labelsize=9)
        ax.set_axisbelow(True);ax.grid(axis='y',color='#dde5ed',lw=.65)
    def savefig(fig,name):
        fig.canvas.draw()
        for artist in fig.findobj(mpl.text.Text):
            if not artist.get_visible() or not artist.get_text():continue
            bb=artist.get_window_extent(fig.canvas.get_renderer())
            if bb.width>0 and not (bb.x0>=-1 and bb.x1<=fig.bbox.width+1 and bb.y0>=-1 and bb.y1<=fig.bbox.height+1):
                raise ValueError((name,artist.get_text(),str(bb)))
        with mpl.rc_context({'pdf.fonttype':42}):
            for ext in ['png','pdf']:
                fig.savefig(folder/(name+'.'+ext),dpi=180,metadata={'CreationDate':None} if ext=='pdf' else None)
        fig.clear()
    r=rows[0]
    plan=r['conditions']['real_K']['mapping']
    seconds=plan['seconds']
    pts=list(itertools.chain.from_iterable(plan['pair_pts']))
    edge=r['D']/10
    fig=plot.canvas(5.15,'시각 하나를 고르면 프레임 두 장을 더 본다',
        f"예시 영상 {r['video_id']}  ·  전체 {r['D']:.2f}초 중 앞부분 확대  ·  마지막 선택과 그에 따라 뽑힌 두 장을 선으로 연결했다.",{'paired':1},'Val')
    ax=fig.add_axes([.177,.288,.769,.436])
    style(ax,'영상 시작부터 흐른 시간 (초)','선택 단계')
    ax.grid(False)
    ax.set_xlim(0,4.5)
    ax.set_ylim(-.51,1.57)
    ax.set_yticks([1,0],[f'모델이 쓴 시각 {len(seconds)}개',f'새로 뽑은 프레임 {len(pts)}장'],fontproperties=font)
    ax.axvspan(0,edge,color='#e7f1fa')
    ax.axvline(edge,c=fg,ls='--',lw=1)
    ax.scatter(seconds,[1]*len(seconds),s=40,color=colors[0],zorder=4)
    ax.scatter(pts,[0]*len(pts),s=93,marker='|',lw=2.2,color=colors[2],zorder=4)
    for t in pts[-2:]:
        ax.plot([seconds[-1],t],[1,0],c=colors[1],lw=1.3,zorder=2)
    for x,y,label,c in [(edge/2,.49,f'영상 첫 10%  ·  {edge:.2f}초 전까지',fg),
                         (seconds[-1]-.12,1.25,f'{seconds[-1]:.1f}초',colors[0]),
                         (pts[-1]-.1,-.27,f'{pts[-2]:.2f}초, {pts[-1]:.2f}초',colors[2])]:
        ax.text(x,y,label,va='center',ha='center',color=c,fontproperties=font)
    fig.legend(handles=[Line2D([],[],c=colors[0],marker='o',ls='',label='모델이 쓴 시각'),
        Line2D([],[],c=colors[2],marker='|',ms=10,ls='',label='프레임 시각'),
        Patch(fc='#e7f1fa',label='첫 10% 구간'),Line2D([],[],c=fg,ls='--',label='첫 10% 경계'),
        Line2D([],[],c=colors[1],label='마지막 선택과 두 프레임')],loc='lower center',ncol=5,prop=font,frameon=False,bbox_to_anchor=(.5,.02))
    savefig(fig,'mapping_example')
    fig=new(9,'모델이 쓴 시각과 새 프레임은 어디에 몰렸나','각 행은 해당 조건에서 모든 영상을 합쳐 계산했다. 형식 제한을 풀었을 때 유효한 목록이 하나도 없으면 빈칸이다.')
    for i,typ in enumerate(['req','pts']):
        ax=fig.add_axes([.195+i*.396,.238,.37,.515])
        a=np.full((len(LOC),10),np.nan)
        for r in tables['distribution']:
            if r['type']==typ:a[LOC.index(r['condition']),r['start_pct']//10]=r['pct']
        im=ax.imshow(a,aspect='auto',vmin=0,vmax=100,cmap=mpl.colors.LinearSegmentedColormap.from_list('ocean',['#eef3f6','#77bbb2','#146c70','#003c48']))
        for j,vector in enumerate(a):
            for l,x in enumerate(vector):
                if np.isfinite(x):ax.text(l,j,f'{x:.0f}' if x>=1 or x==0 else '<1',ha='center',va='center',fontsize=8.4,color='white' if x>51 else fg)
        ax.set_title(['모델이 쓴 시각','새로 뽑은 프레임의 시각'][i],fontproperties=font,pad=10)
        ax.set_xticks(np.arange(11)-.5,range(0,101,10))
        ax.set_yticks(range(len(LOC)),[LABEL[x] if not i else '' for x in LOC],fontproperties=font)
        style(ax,'영상 내 상대 시각 (%)','생성 조건' if not i else '');ax.grid(False)
    cb=fig.colorbar(im,cax=fig.add_axes([.303,.119,.526,.018]),orientation='horizontal')
    cb.set_label('색과 숫자 · 해당 시간대의 시각 또는 프레임 수 / 조건별 전체 수 (%)',fontproperties=font)
    cb.outline.set_visible(False)
    savefig(fig,'time_distribution')
    fig=new(6.3,'시각을 여러 개 고르면 어디서 시작할까?','왼쪽은 영상당 첫 선택, 오른쪽은 기본 설정에서 순번별 평균이다. 위치 0%는 영상 시작, 100%는 끝이다.')
    keys=LOC[:5]
    ax=fig.add_axes([.091,.264,.355,.485])
    vv=[100*m['summary'][k]['first'] for k in keys]
    ax.bar(range(5),vv,color=colors[0],width=.62,label='처음 적은 시각의 상대 위치')
    ax.set_xticks(range(5),['1','3','5','15','기본 개수'],fontproperties=font)
    for j,v in enumerate(vv):ax.text(j,v+1,f'{v:.1f}',ha='center',fontsize=9)
    ax.set_ylim(0,max(vv)*1.2+5);style(ax,'목록 길이 (개)','첫 시각 / 영상 길이 (%)')
    ax.legend(prop=font,frameon=False,loc='upper center',bbox_to_anchor=(.5,-.19))
    ax=fig.add_axes([.552,.264,.398,.485])
    d=[r for r in tables['ordinal'] if r['condition']=='real_K']
    ax.plot([r['ordinal'] for r in d],[100*r['td'] for r in d],label='기본 설정에서 순번별 평균',color=colors[2],marker='o',markersize=4,lw=2)
    ax.set_xticks([1]+list(range(5,len(d)+1,5)))
    ax.set_ylim(bottom=0)
    style(ax,'모델이 시각을 적은 순서 (번째)','선택한 시각 / 영상 길이 (%)')
    ax.legend(prop=font,loc='upper center',frameon=False,bbox_to_anchor=(.5,-.19))
    savefig(fig,'order')
    fig=new(5.8,'가중치를 낮춰도 앞부분을 계속 골랐다','영상 길이에 맞춰 여러 시각을 고른 조건이다. 표시는 각 영상에서 먼저 구한 비율을 96개 영상에 대해 평균한 값이다.')
    ax=fig.add_axes([.22,.28,.68,.475])
    names=['real_K','early_K','random_K']
    for j,(key,label) in enumerate([('early_share','영상 가중치 중 첫 10%에 준 몫'),('p10','고른 시각 중 첫 10%에 든 비율'),('p20','고른 시각 중 첫 20%에 든 비율')]):
        x=np.array([m['summary'][name][key]*100 for name in names])
        y=np.arange(3)+(j-1)*.238
        ax.barh(y,x,height=.202,label=label,color=colors[j])
        for pos,v in zip(y,x):
            ax.text(v+1,pos,f'{v:.1f}',ha='left',va='center',fontsize=9,color=fg)
    ax.set_xlim(0,108)
    ax.set_yticks(range(3),['기본 설정','앞부분 억제','무작위 구간 억제'],fontproperties=font)
    ax.invert_yaxis()
    style(ax,'영상별 비율의 평균 (%)','가중치를 낮춘 구간')
    ax.grid(False)
    ax.grid(axis='x',color=plot.RULE)
    fig.legend(loc='lower center',ncol=3,prop=font,frameon=False,bbox_to_anchor=(.5,.046))
    savefig(fig,'intervention')
    fig=new(6.5,'GT 구간 예측 성능','처음 2 FPS만 본 경우를 제외한 네 방법은 영상마다 같은 장수를 더 봤다. 마지막 세 방법은 점수가 반올림하면 같다.')
    ax=fig.add_axes([.09,.245,.862,.51])
    for j,(k,l) in enumerate(zip(['miou','r03','r05','r07'],['mIoU (점)','R@0.3 (%)','R@0.5 (%)','R@0.7 (%)'])):
        a=[100*m['final'][name][k] for name in FINAL]
        x=np.arange(5)+(j-1.5)*.202
        ax.bar(x,a,width=.187,color=colors[j],label=l)
        for pos,y in zip(x,a):ax.text(pos,y+.9,f'{y:.1f}',ha='center',fontsize=8)
    ax.set_xticks(range(5),[FINAL_NAME[k] for k in FINAL],fontproperties=font)
    ax.set_ylim(0,105);style(ax,'프레임을 고른 방식','평균 점수 (점) 또는 성공률 (%)')
    fig.legend(loc='lower center',ncol=4,prop=font,frameon=False,bbox_to_anchor=(.5,.035))
    savefig(fig,'grounding')
