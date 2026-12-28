"""Pointwise probe · print-ready report figures (PNG and PDF) in the chart style of the Fine-tuning reports.

Every figure has a question title, a one-line reading guide, axis titles with units and a legend below the plot.
`save` refuses to write a figure with a missing axis title, a missing legend or text that leaves the canvas.
"""
import os
from pathlib import Path
import numpy as np
import matplotlib as mpl
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.text import Text
from matplotlib import patheffects
from pointwise_probe_core import ROOT, CONDITIONS, RULES, SUBSETS

FONT_FILE = ROOT.parent / 'artifacts/common/ui/fonts/NotoSansKR.ttf'
INK, MUTED, RULE = '#152F44', '#506579', '#DCE5EA'
COLOR = {'A': '#687789', 'C-single': '#1558a0', 'C-grid': '#097970', 'B': '#ad521c', 'upper': '#8b98a5'}
MARKER = {'C-single': 'o', 'C-grid': 's', 'B': 'D'}
METRIC_COLOR = ['#19496d', '#178476', '#d5792f', '#7861a5']
UP, DOWN = '#178476', '#af423c'
FONT = FontProperties(fname=str(FONT_FILE), size=10)
SMALL = FontProperties(fname=str(FONT_FILE), size=8.6)


def txt(fig, x, y, s, size=10, color=INK, align='left', bold=False):
    face = FontProperties(fname=str(FONT_FILE), size=size)
    stroke = patheffects.withStroke(linewidth=size * (.047 if bold else .021), foreground=color)
    fig.text(x, y, s, fontproperties=face, ha=align, va='center', color=color, path_effects=[stroke])


def canvas(height, title, sub, n, unit='query'):
    fig = Figure(figsize=(11.8, height), facecolor='white')
    FigureCanvasAgg(fig)
    txt(fig, .036, .93, title, 17.5, bold=True)
    txt(fig, .964, .93, f'Zero-shot   /   pilot 900 query   /   n = {n} {unit}', 10, MUTED, 'right')
    txt(fig, .036, .862, sub, 10.2, MUTED)
    fig.add_artist(Line2D((.036, .964), (.81, .81), lw=.8, color=RULE, transform=fig.transFigure))
    return fig


def axes(fig, box, xlabel, ylabel, grid='y'):
    ax = fig.add_axes(box)
    ax.spines[:].set_visible(False)
    ax.set_xlabel(xlabel, fontproperties=FONT, color=INK, labelpad=9)
    ax.set_ylabel(ylabel, fontproperties=FONT, color=INK, labelpad=9)
    ax.tick_params(length=0, pad=6, colors=MUTED, labelsize=9)
    ax.set_axisbelow(True)
    ax.grid(axis=grid, color=RULE, linewidth=.65)
    return ax


def legend(fig, ax, n, handles=None, y=.031):
    found, labels = ax.get_legend_handles_labels()
    if handles is not None:
        found, labels = handles, [h.get_label() for h in handles]
    fig.legend(found, labels, frameon=False, loc='lower center', ncol=n, prop=FONT, bbox_to_anchor=(.5, y), columnspacing=1.6, handlelength=1.7)


def save(dest, fig, name):
    """Fail before publication for any cropped text, missing axis title or missing legend."""
    hidden = set()
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            lo, hi = sorted(axis.get_view_interval())
            for pos, tick in zip(axis.get_majorticklocs(), axis.get_major_ticks()):
                if pos < lo - 1e-10 or pos > hi + 1e-10:
                    hidden.update((tick.label1, tick.label2))
    fig.canvas.draw()
    if not fig.legends or any(not ax.get_xlabel() or not ax.get_ylabel() for ax in fig.axes):
        raise ValueError('missing axis or legend ' + name)
    for artist in fig.findobj(Text):
        if artist in hidden or not artist.get_visible() or not artist.get_text():
            continue
        bb = artist.get_window_extent(fig.canvas.get_renderer())
        if bb.width > 0 and not (bb.x0 >= -1 and bb.x1 <= fig.bbox.width + 1 and bb.y0 >= -1 and bb.y1 <= fig.bbox.height + 1):
            raise ValueError((name, artist.get_text(), str(bb)))
    with mpl.rc_context({'pdf.fonttype': 42}):
        for ext in ('png', 'pdf'):
            dst = dest / f'{name}.{ext}'
            tmp = dst.with_name(f'.{dst.name}.{os.getpid()}.tmp')
            fig.savefig(tmp, format=ext, dpi=200, metadata={'CreationDate': None} if ext == 'pdf' else None)
            tmp.replace(dst)
    fig.clear()
    return name


def ticks(ax, positions, labels, axis='x', font=FONT):
    (ax.set_xticks if axis == 'x' else ax.set_yticks)(positions, labels, fontproperties=font)


def draw(dest, result, cost, compare, present):
    """`compare` is the per-query comparison computed by the report (differences, counts, paired intervals)."""
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    index = {(r['stratum'], r['condition'], r['rule'], r['probes'], r.get('fill')): r for r in result['interval'] if r.get('queries')}
    top = index['전체', 'upper', 'R1', 64, 'zero']
    n = top['queries']
    made = []

    # 1. four metrics per method
    names = ['A greedy'] + present + ['규칙 상한']
    values = [[top['greedy_miou'] * 100, top['greedy_r03'], top['greedy_r05'], top['greedy_r07']]]
    for c in present + ['upper']:
        r = index['전체', c, 'R1', 64, 'zero']
        values.append([r['miou'] * 100, r['r03'], r['r05'], r['r07']])
    fig = canvas(6.6, '사건의 시작과 끝을 얼마나 잘 찾았나?', 'mIoU는 100점 만점의 평균 겹침 점수다. R@τ는 예측과 GT의 겹침(tIoU)이 τ 이상인 query의 비율이다.', n)
    ax = axes(fig, [.085, .262, .88, .5], '방식 (B와 C는 답 64개를 규칙 R1로 합친 구간, 구간 없음은 0점)', 'mIoU (점) 또는 R@τ (%)')
    for i, (label, color) in enumerate(zip(['mIoU (점)', 'R@0.3 (%)', 'R@0.5 (%)', 'R@0.7 (%)'], METRIC_COLOR)):
        xs = np.arange(len(names)) + (i - 1.5) * .204
        ax.bar(xs, [v[i] for v in values], width=.183, color=color, label=label)
        if i == 0:
            for x, v in zip(xs, values):
                ax.text(x, v[0] + 1.4, f'{v[0]:.1f}', ha='center', va='bottom', fontproperties=SMALL, color=INK)
    ticks(ax, range(len(names)), [f'{c}\n(구간을 직접 생성)' if c == 'A greedy' else f'{c}\n(정답 label에 R1)' if c == '규칙 상한' else c for c in names])
    ax.set_ylim(0, 108)
    legend(fig, ax, 4)
    made.append(save(dest, fig, 'performance'))

    # 2. paired differences
    pairs = compare['paired']
    fig = canvas(1.9 + .42 * len(pairs) + 1.5, '같은 query에서 방식을 바꾸면 mIoU가 얼마나 달라지나?', '각 행에서 앞의 방식이 더 정확하면 점이 0보다 오른쪽에 놓인다. 가로선이 0을 지나면 이 표본으로는 방향을 정하기 어렵다.', n)
    height = fig.get_figheight()
    ax = axes(fig, [.33, 1.42 / height, .63, (height - 1.42 - 1.45) / height], '두 방식의 mIoU 차이 (점)', '비교한 방식 − 기준', 'x')
    bounds = [0.]
    for j, p in enumerate(pairs):
        lo, hi, mid = p['lo'][0], p['hi'][0], p['delta'][0]
        bounds += [lo, hi]
        ax.plot([lo, hi], [j, j], color=COLOR['C-single'], lw=1.65, marker='|', ms=8, label='영상 단위 paired bootstrap 95% 신뢰구간' if not j else None)
        ax.scatter([mid], [j], s=42, color=COLOR['C-grid'], zorder=3, label='평균 차이' if not j else None)
    ax.axvline(0, c=MUTED, ls='--', lw=1.25, label='차이 없음')
    pad = max(.5, .06 * (max(bounds) - min(bounds)))
    ax.set(xlim=(min(bounds) - pad, max(bounds) + pad), ylim=(len(pairs) - .5, -.5))
    ticks(ax, range(len(pairs)), [p['label'] for p in pairs], 'y')
    legend(fig, ax, 3)
    made.append(save(dest, fig, 'paired'))

    # 3. per-query change against A
    fig = canvas(6.5, 'query마다 tIoU는 A greedy보다 얼마나 높거나 낮았나?', '가로축의 0은 A greedy와 같은 tIoU다. 오른쪽 막대는 예/아니오로 물은 쪽이 더 정확했던 query, 왼쪽 막대는 덜 정확했던 query다.', n)
    edges = np.linspace(-1, 1, 21)
    width = .88 / len(present)
    peak = 0
    panels = []
    for i, c in enumerate(present):
        d = np.array(compare['change'][c]['delta'])
        ax = axes(fig, [.07 + i * (width + .012), .25, width - .035, .46], f'{c}의 tIoU − A greedy의 tIoU', 'query 수')
        moved = d[np.abs(d) > 1e-10]
        ax.hist(moved[moved < 0], bins=edges, color=DOWN, label='A greedy보다 낮아진 query', rwidth=.9)
        ax.hist(moved[moved > 0], bins=edges, color=UP, label='A greedy보다 높아진 query', rwidth=.9)
        ax.axvline(0, color='#7a8090', linestyle='--', lw=1.2, label='차이 없음 (동률 query는 막대에서 제외)')
        k = compare['change'][c]
        ax.set_title(f'{c} · 상승 {k["up"]} / 하락 {k["down"]} / 동률 {k["same"]}', fontproperties=FONT, color=INK, pad=10)
        ax.set_xlim(-1, 1)
        ticks(ax, [-1, -.5, 0, .5, 1], ['−1.0', '−0.5', '0', '+0.5', '+1.0'])
        peak = max(peak, ax.get_ylim()[1])
        panels.append(ax)
    for ax in panels:
        ax.set_ylim(0, peak)
    legend(fig, panels[0], 3)
    made.append(save(dest, fig, 'samples'))

    # 4. rules
    fig = canvas(6.4, '답을 합치는 규칙을 바꾸면 mIoU가 달라지나?', '막대는 예/아니오 답 64개를 각 규칙으로 합친 구간의 mIoU다. 가로선은 구간을 직접 생성한 A greedy와 정답 label에 R1을 적용한 규칙 상한이다.', n)
    ax = axes(fig, [.085, .262, .88, .5], '답을 구간으로 합치는 규칙 (probe 64개, 구간 없음은 0점)', 'mIoU (점)')
    width = .8 / len(present)
    for j, c in enumerate(present):
        xs = [i + (j - (len(present) - 1) / 2) * width for i in range(len(RULES))]
        ys = [index['전체', c, rule, 64, 'zero']['miou'] * 100 for rule in RULES]
        ax.bar(xs, ys, width * .9, color=COLOR[c], label=c)
        for x, y in zip(xs, ys):
            ax.text(x, y + 1.2, f'{y:.1f}', ha='center', va='bottom', fontproperties=SMALL, color=INK)
    ax.axhline(top['greedy_miou'] * 100, color=COLOR['A'], ls='--', lw=1.4, label=f'A greedy {top["greedy_miou"] * 100:.2f}점')
    ax.axhline(top['miou'] * 100, color=COLOR['upper'], ls=':', lw=1.6, label=f'규칙 상한 {top["miou"] * 100:.2f}점')
    ticks(ax, range(len(RULES)), ['R1 (주 규칙)\nyes +1, no −1', 'R2\nlog p(yes) − log p(no)', 'R3\nR2에서 query 중앙값을 뺌', 'R0 (참고용)\n첫 yes부터 마지막 yes'])
    ax.set_ylim(0, 100)
    legend(fig, ax, len(present) + 2)
    made.append(save(dest, fig, 'rules'))

    # 5. probe count
    counts = sorted(SUBSETS)
    fig = canvas(6.2, 'probe 수를 줄이면 mIoU가 얼마나 내려가나?', '같은 답에서 하나 걸러(32개), 셋 걸러(16개) 고른 뒤 규칙 R1을 적용했다. 추가 추론은 없다.', n)
    ax = axes(fig, [.085, .245, .88, .5], 'query당 probe 수 (log 눈금)', 'mIoU (점)')
    for c in present:
        ys = [index['전체', c, 'R1', k, 'zero']['miou'] * 100 for k in counts]
        ax.plot(counts, ys, marker=MARKER[c], markersize=7, color=COLOR[c], mec=COLOR[c], markerfacecolor='white', markeredgewidth=1.6, lw=1.8, label=f'{c} · R1')
    ys = [index['전체', 'upper', 'R1', k, 'zero']['miou'] * 100 for k in counts]
    ax.plot(counts, ys, marker='^', markersize=6, color=COLOR['upper'], ls=':', lw=1.6, label='규칙 상한 (정답 label에 R1)')
    ax.axhline(top['greedy_miou'] * 100, color=COLOR['A'], ls='--', lw=1.4, label='A greedy (probe를 쓰지 않음)')
    ax.set_xscale('log', base=2)
    ticks(ax, counts, [str(k) for k in counts])
    ax.xaxis.set_minor_locator(mpl.ticker.NullLocator())
    ax.set(ylim=(0, 100), xlim=(counts[0] / 1.15, counts[-1] * 1.15))
    legend(fig, ax, len(present) + 2)
    made.append(save(dest, fig, 'probe_count'))

    # 6. yes rate by position relative to GT
    keys = [f'before:{j}' for j in range(5, -1, -1)] + [f'inside:{j}' for j in range(4)] + [f'after:{j}' for j in range(6)]
    cells = ['16칸 이상', '8–16칸', '4–8칸', '2–4칸', '1–2칸', '0–1칸']
    labels = [f'{x}\n앞' for x in cells] + [f'{q}/4\n구간' for q in range(1, 5)] + [f'{x}\n뒤' for x in reversed(cells)]
    fig = canvas(6.6, 'GT에서 멀어질수록 yes라는 답이 줄어드나?', '회색 띠는 GT 안이다. 띠 안에서 높고 밖에서 낮을수록 시각을 잘 구별한 것이다. 한 칸은 probe 간격(영상 길이 ÷ 64)이다.', n * 64, 'probe')
    ax = axes(fig, [.085, .275, .88, .47], 'probe의 위치 (GT 시작 전 거리 · GT 안을 4등분한 구간 · GT 끝난 뒤 거리)', 'yes라고 답한 probe의 비율 (%)')
    ax.axvspan(5.5, 9.5, color='#eef1f4', label='GT 안')
    for c in present:
        prof = result['position'].get(c, {})
        ys = [100 * prof[k][0] / prof[k][1] if k in prof and prof[k][1] else np.nan for k in keys]
        ax.plot(range(len(keys)), ys, marker=MARKER[c], markersize=7, color=COLOR[c], mec=COLOR[c], markerfacecolor='white', markeredgewidth=1.6, lw=1.8, label=c)
    ticks(ax, range(len(keys)), labels, font=SMALL)
    ax.set(ylim=(0, 100), xlim=(-.5, len(keys) - .5))
    legend(fig, ax, len(present) + 1)
    made.append(save(dest, fig, 'yes_by_position'))

    # 7. answer changes per query
    fig = canvas(6.2, '한 query 안에서 답이 몇 번 뒤집혔나?', '시간순으로 놓은 답 64개에서 yes와 no가 바뀐 횟수다. 사건이 한 번 나오고 답이 모두 맞으면 0–2회다.', n)
    ax = axes(fig, [.085, .245, .88, .5], '한 query에서 yes와 no가 뒤집힌 횟수', 'query의 비율 (%)')
    width = .8 / len(present)
    bins = []
    for j, c in enumerate(present):
        seq = result['sequence'][c]
        bins = [b['bin'] for b in seq['flips_bins']]
        ax.bar([i + (j - (len(present) - 1) / 2) * width for i in range(len(bins))], [100 * b['queries'] / seq['queries'] for b in seq['flips_bins']], width * .9, color=COLOR[c],
               label=f'{c} (중앙값 {seq["flips_median"]:g}회)')
    ticks(ax, range(len(bins)), [f'{b}회' for b in bins])
    legend(fig, ax, len(present))
    made.append(save(dest, fig, 'answer_changes'))

    # 8. time per query by stage
    groups = [('CPU 작업자: 프레임 디코딩과 이미지 만들기', ('decode_seconds', 'compose_seconds'), '#b9c2cb'), ('입력 읽기와 전처리 (별도 thread)', ('load_seconds', 'preprocess_seconds'), '#7861a5'),
              ('vision encoder', ('vision_seconds',), '#d5792f'), ('언어 모델 순전파', ('language_seconds',), '#19496d'), ('저장', ('save_seconds',), '#178476')]
    have = [c for c in present if cost['conditions'].get(c, {}).get('stage_seconds')]
    if have:
        fig = canvas(5.6, 'query 하나를 처리하는 시간은 어디에 들었나?', 'query 하나(호출 64개)에 든 단계별 평균 시간이다. 여러 작업자와 thread가 동시에 한 일을 더한 값이어서 막대 전체는 실제 경과 시간보다 길다.', n)
        ax = axes(fig, [.085, .34, .88, .38], 'query당 평균 시간 (초, 단계별 합)', '조건', 'x')
        left = np.zeros(len(have))
        for label, parts, color in groups:
            v = np.array([sum(cost['conditions'][c]['stage_seconds'][p] for p in parts) / cost['conditions'][c]['cost_rows'] for c in have])
            ax.barh(range(len(have)), v, left=left, color=color, edgecolor='white', linewidth=1.2, height=.58, label=label)
            left += v
        ticks(ax, range(len(have)), have, 'y')
        ax.set(ylim=(len(have) - .5, -.5), xlim=(0, max(left) * 1.04))
        legend(fig, ax, 3, y=.02)
        made.append(save(dest, fig, 'stages'))
    return made
