"""Interim figures use completed Val and Train epochs only. No Test data or model calls."""
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator

import confidence_figures as style
from image_reasoning.report_figures import FONT, axes, chart, legend, save

POST, PRE = 'Post-observation', 'Pre-observation'
COLORS = {POST: '#146688', PRE: '#b04d24'}
NAMES = {POST: 'Post', PRE: 'Pre'}
MARK = {POST: 'o', PRE: 'D'}
SMALL = FontProperties(fname=style.FONT, size=9.4)


def _rows(rows):
    return sorted(rows, key=lambda v: (list(NAMES).index(v['method']), v['epoch']))


def _name(r):
    return NAMES[r['method']]+' · '+('학습 전' if r['epoch']==0 else str(r['epoch']))


def _values(ax, bars, labels):
    for b, text in zip(bars, labels, strict=True):
        ax.annotate(text, (b.get_x()+b.get_width()/2, b.get_height()), xytext=(0, 5),
                    textcoords='offset points', ha='center', va='bottom',
                    color=style.INK, fontproperties=FONT)


def _learning(rows, initial):
    n = rows[0]['queries']
    fig = chart(6.3, '학습에 따라 예측 구간의 정확도가 달라졌나?',
                '같은 영상에서 정답과 예측 구간이 얼마나 겹치는지 비교했다. 0은 학습 전이며 점수가 높을수록 정확하다.',
                n, 'Val')
    ax = axes(fig,[.112,.235,.85,.51], '학습을 마친 epoch 수 (회)', '평균 구간 겹침 점수 · mIoU (점)')
    base = initial['mIoU']
    ax.axhline(base, color=style.MUTED, ls=(0,(5,3)), lw=1.7, label=f'Zero-shot · 2 FPS 첫 예측 ({base:.2f}점)')
    for method, label in [(POST,'질문 생성'),(PRE,'가설 검증')]:
        subset = [x for x in rows if x['method']==method]
        if not subset:
            continue
        color = COLORS[method]
        xx, yy = [x['epoch'] for x in subset], [x['mIoU'] for x in subset]
        ax.plot(xx, yy, color=color, marker=MARK[method], markersize=7, lw=2.35,
                linestyle='-' if len(xx)>1 else 'None', label=method+' · '+label)
        for x,y in zip(xx,yy):
            ax.annotate(f'{y:.2f}',(x,y),xytext=(0, 10 if method==PRE else -12),
                        textcoords='offset points', ha='center',va='bottom' if method==PRE else 'top',
                        color=color, fontproperties=FONT)
    ticks = sorted({v['epoch'] for v in rows})
    ax.set_xticks(ticks)
    ax.set_xlim(ticks[0]-.19,ticks[-1]+.19)
    scores = [base]+[r['mIoU'] for r in rows]
    ax.set_ylim(max(0, np.floor(min(scores)-3.3)), min(100, np.ceil(max(scores)+1.65)))
    ax.yaxis.set_major_locator(MaxNLocator(nbins=7,integer=True))
    legend(fig,ax,3)
    return fig


def _corrections(rows):
    hits, misses = rows[0]['hits'], rows[0]['misses']
    assert all((v['hits'],v['misses'])==(hits,misses) for v in rows)
    fig = chart(6.4,'추가로 본 뒤 몇 개를 고치고 몇 개를 놓쳤나?',
                f'첫 예측에서 {misses}개를 틀렸고 {hits}개를 맞혔다. 정답 기준은 예측과 정답 구간의 겹침(tIoU)이 0.5 이상인 경우다.',
                hits+misses, 'Val')
    ax = axes(fig,[.10,.25,.86,.50], '관측 방법과 학습을 마친 epoch 수 (회)', '정답 여부가 바뀐 영상 수 (개)')
    x = np.arange(len(rows))
    for offset, key, color, label in [
            (-.19, 'corrected', style.TEAL, f'교정 · 처음 틀린 {misses}개 중 맞힌 영상'),
            (.19, 'damaged', style.RUST, f'훼손 · 처음 맞힌 {hits}개 중 틀린 영상')]:
        y = [r[key] for r in rows]
        bars = ax.bar(x+offset, y, width=.35, color=color, label=label)
        _values(ax,bars,[str(z) for z in y])
    ax.set_xticks(x,[_name(r) for r in rows],fontproperties=FONT)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=6,integer=True))
    ax.set_ylim(0,max(max(v['damaged'],v['corrected']) for v in rows)*1.24+1)
    legend(fig,ax,2)
    return fig


def _positions(rows, positions):
    data = {(v['method'],v['epoch'],v['source']):v for v in positions if v['split']=='val'}
    fig = chart(9.3,'모델이 고른 시각과 실제로 본 화면은 어디에 몰렸나?',
                '영상 길이를 열 구간으로 나눴다. 각 칸은 한 행의 전체 선택 횟수 또는 추가 프레임 수에서 해당 구간이 차지하는 비율이다.',
                rows[0]['queries'],'Val')
    cmap = LinearSegmentedColormap.from_list('time_share',['#f5f8fb','#a1d4de','#12627f','#07344e'])
    blocks = []
    for source, field in [('requested', 'observations'), ('frames', 'extra_frames')]:
        values = [data[v['method'],v['epoch'],source] for v in rows]
        assert all(x['total']==v[field] for x,v in zip(values,rows))
        z = np.asarray([[x[f'bin{i}']*100./x['total'] for i in range(10)] for x in values])
        size = {x['total'] for x in values}
        assert len(size)==1
        blocks.append((z,size.pop()))
    vmax = max(10,10*np.ceil(max(z.max() for z,_ in blocks)/10))
    for (z,den),bottom,title,unit in zip(blocks,[.555,.205],
            ['모델이 고른 시각', '추가로 본 프레임의 실제 시각(PTS)'],['회','장']):
        style.txt(fig,.164,bottom+.218, f'{title}   ·   각 행의 분모 {den:,}{unit}',11.4,bold=True)
        ax = axes(fig,[.164,bottom,.797,.19], '영상 시작부터의 상대 위치 (%)', '관측 방법 · epoch (회)')
        ax.grid(False)
        ax.imshow(z, aspect='auto', cmap=cmap, vmin=0, vmax=vmax,interpolation='nearest')
        ax.set_xticks(np.arange(10), [f'{i}–{i+10}' for i in range(0,100,10)],fontproperties=SMALL)
        ax.set_yticks(np.arange(len(rows)),[_name(r) for r in rows],fontproperties=SMALL)
        ax.set_xticks(np.arange(.5,9.6),minor=True)
        ax.set_yticks(np.arange(.5,len(rows)-.5),minor=True)
        ax.tick_params(which='minor', length=0)
        ax.set_axisbelow(False)
        ax.grid(which='minor',color='white',lw=1.35)
        for (i,j),v in np.ndenumerate(z):
            ax.text(j,i,f'{v:.1f}',ha='center',va='center',fontproperties=FONT,
                    color='white' if v/vmax>.51 else style.INK)
    # A single continuous key applies to both panels. The swatches sample the same scale.
    keys = np.linspace(0,vmax,6)
    handles = [Patch(facecolor=cmap(float(k/vmax)),edgecolor=style.RULE,lw=.6,label=f'{k:g}%') for k in keys]
    fig.legend(handles=handles,loc='lower center',ncol=len(keys),frameon=False,
               title='두 그림의 공통 범례 · 색이 진할수록 해당 구간의 비율이 높음 (%)',
               title_fontproperties=FONT,prop=FONT,bbox_to_anchor=(.55,.016))
    return fig


def _ties(rows):
    n = rows[0]['queries']
    fig = chart(6.2,'네 경로의 보상이 모두 같았던 질문은 얼마나 되나?',
                f'각 epoch에서 같은 Train 질문 {n}개를 사용했다. 한 질문의 네 경로가 모두 같은 점수를 받으면 그 질문의 학습 기여는 0이다.',
                n, 'Train')
    ax = axes(fig,[.11,.235,.85,.50], '학습 epoch (회)', '네 경로가 모두 동률인 질문 비율 (%)')
    methods = [m for m in NAMES if any(r['method']==m for r in rows)]
    multi = len(methods)>1
    for i,m in enumerate(methods):
        subset = [r for r in rows if r['method']==m]
        x = np.array([r['epoch'] for r in subset])+((i-.5)*.38 if multi else 0)
        y = [r['tied_pct'] for r in subset]
        bars = ax.bar(x,y,width=.34 if multi else .51,color=COLORS[m],label=f'{m} · 네 경로의 최종 tIoU가 모두 같은 질문')
        _values(ax,bars,[f"{v['tied_pct']:.1f}% ({v['tied']}개)" for v in subset])
    ax.set_xticks(sorted({r['epoch'] for r in rows}))
    ax.set_ylim(0, max(v['tied_pct'] for v in rows)*1.26+1)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=6,integer=True))
    legend(fig,ax,len(methods))
    return fig


def figures(dest,t):
    """Render only metrics available at publication time; inputs come from report.summarize."""
    dest.mkdir(parents=True,exist_ok=True)
    val,train = _rows(t['validation']),_rows(t['train'])
    out = {}
    for key,f in [('learning',lambda:_learning(val,t['initial'][0])),
                  ('corrections',lambda:_corrections(val)),
                  ('positions',lambda:_positions(val,t['positions'])),
                  ('ties',lambda:_ties(train))]:
        out[key]=save(dest,f(),key)
    return out
