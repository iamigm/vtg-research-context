"""Pointwise integration figures from the existing pilot scores."""
import matplotlib
import numpy as np

matplotlib.use('Agg')
from matplotlib import font_manager, patheffects, pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from study import E, LABELS
from analysis import BASE

font = E / 'artifacts/common/ui/fonts/NotoSansKR.ttf'
font_manager.fontManager.addfont(str(font))
plt.rcParams.update({
    'font.family': font_manager.FontProperties(fname=str(font)).get_name(),
    'font.size': 12, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.edgecolor': '#aabcc9', 'axes.labelcolor': '#304457', 'text.color': '#19364d',
    'axes.titleweight': 'bold', 'xtick.color': '#355367', 'ytick.color': '#355367',
    'figure.dpi': 155, 'axes.unicode_minus': False,
})

COLORS = {'V': '#1263a4', 'T': '#ba5319', 'R1': '#118175', 'A': '#743f91',
          'GT': '#45596d', 'decoy': '#c13861'}
MODES = {'V': 'V · 영상 + text', 'T': 'T · 영상 길이 + text', 'R1': 'R1 · temporal grouping'}
SOURCES = {
    'truth': 'GT label',
    'own-single': 'C-single label',
    'own-B': 'B label',
    'own-single-prob': 'C-single score · P(yes)',
    'decoy': 'decoy label',
    **{f'flip{n}': f'GT label 반전 {n}%' for n in (10, 20, 30, 40)},
}
BASE_NAME = 'A 재실행 · V+none'


def save(fig, ax, folder, name, handles, cols=2):
    """Check the axes, marks and legend at the same resolution as the saved PNG."""
    ax.set_axisbelow(True)
    legend = fig.legend(handles=handles, loc='lower center', ncol=cols, frameon=False,
                        fontsize=11.5, handlelength=2.1, borderaxespad=0.9, columnspacing=1.5)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()

    def box(artist):
        return artist.get_window_extent(renderer)

    bottom = box(legend).y1 / fig.bbox.height
    fig.tight_layout(rect=(.01, bottom + .01, .99, .99), pad=1.1)
    fig.canvas.draw()
    assert ax.get_xlabel() and ax.get_ylabel() and len(legend.texts) == len(handles)
    assert not box(legend).overlaps(ax.get_tightbbox(renderer)), name
    texts = [ax.title, ax._left_title, ax.xaxis.label, ax.yaxis.label, *ax.texts,
             *legend.texts, *ax.get_xticklabels(), *ax.get_yticklabels()]
    visible = [t for t in texts if t.get_visible() and t.get_text().strip()]
    # Noto Sans KR defaults to its lightest weight in the Agg backend.
    # Keep labels legible when a report scales the PNG to a phone screen.
    for t in visible:
        width = .65 if t is ax._left_title else .38
        t.set_path_effects([patheffects.withStroke(linewidth=width, foreground=t.get_color())])
    boxes = [box(t) for t in visible]
    for i, b in enumerate(boxes):
        assert b.x0 >= -1 and b.y0 >= -1 and b.x1 <= fig.bbox.x1+1 and b.y1 <= fig.bbox.y1+1, (
            name, visible[i].get_text(), b, fig.bbox)
        for j in range(i):
            assert not b.overlaps(boxes[j]), (name, visible[i].get_text(), visible[j].get_text())
    fig.savefig(folder / (name + '.png'), facecolor='white')
    plt.close(fig)
    return dict(x=ax.get_xlabel(), y=ax.get_ylabel(),
                legend=[x.get_text() for x in legend.texts], bounds=True)


def make(rows, rec, s, folder):
    folder.mkdir(exist_ok=True, parents=True)
    checks = {}
    overall = s['groups']['all']
    methods, rules = overall['methods'], overall['rules']
    reference = methods[BASE]['mIoU']

    def miou(mode, source):
        return (rules[source] if mode == 'R1' else methods[mode+'+'+source])['mIoU']

    ref_line = dict(color=COLORS['A'], ls='--', lw=1.8, label=f'{BASE_NAME} ({reference:.4f})')
    fig, ax = plt.subplots(figsize=(9.1, 7.5))
    y = np.arange(len(LABELS))
    handles = []
    for i, (mode, label) in enumerate(MODES.items()):
        values = [miou(mode, c) for c in LABELS]
        handles.append(ax.barh(y+.24*(i-1), values, .22, color=COLORS[mode], label=label))
    handles.append(ax.axvline(reference, **ref_line))
    ax.set_yticks(y, [SOURCES[c] for c in LABELS])
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xlabel('예측 span과 GT의 mIoU (0–1)')
    ax.set_ylabel('frame-level label 또는 score의 출처')
    ax.set_title('64개 timestamp의 label 또는 score에 따른 span 예측 성능', loc='left', pad=16)
    ax.grid(axis='x', color='#e1e9ee')
    checks['conditions'] = save(fig, ax, folder, 'conditions', handles)

    fig, ax = plt.subplots(figsize=(8.9, 6.6))
    handles = []
    markers = {'own-single': 'D', 'own-B': '^'}
    for mode, label in MODES.items():
        line, = ax.plot(s['flip']['x_percent'], s['flip']['series'][mode], color=COLORS[mode],
                        lw=2.5, marker='o', ms=6, label=label)
        handles.append(line)
        for c, mark in markers.items():
            ax.scatter(s['flip']['actual_error_pct'][c], miou(mode, c), color=COLORS[mode],
                       marker=mark, edgecolor='white', linewidth=1.1, s=125, zorder=5)
    handles.append(ax.axhline(reference, **ref_line))
    handles.extend(Line2D([], [], linestyle='', marker=mark, color=COLORS['GT'], markersize=8,
                          label=SOURCES[c]+' 실제 오류율') for c, mark in markers.items())
    ax.set_xticks([0, 10, 20, 30, 40])
    ax.set_xlim(-1, 41)
    ax.set_ylim(-.02, 1.02)
    ax.set_yticks(np.arange(0, 1.01, .2))
    ax.set_xlabel('GT label 반전 확률 (선) 또는 실제 label 오류율 (기호) · %')
    ax.set_ylabel('예측 span과 GT의 mIoU (0–1)')
    ax.set_title('frame-level label 오류에 따른 성능 변화', loc='left', pad=16)
    ax.grid(color='#e1e9ee')
    checks['flip_curve'] = save(fig, ax, folder, 'flip_curve', handles)

    fig, ax = plt.subplots(figsize=(7.6, 5.2))
    handles = []
    for j, (field, target) in enumerate([('mIoU', 'GT'), ('iou_decoy', 'decoy')]):
        bars = ax.bar(np.arange(2)+.31*(j-.5), [methods[m+'+decoy'][field] for m in ('V', 'T')],
                      width=.296, color=COLORS[target], label='예측 span과 '+target+'의 평균 tIoU')
        handles.append(bars)
        ax.bar_label(bars, fmt='%.3f', padding=4)
    ax.set_xticks([0, 1], [MODES['V'], MODES['T']])
    ax.set_xlabel('decoy label을 prompt에 넣은 조건')
    ax.set_ylabel('평균 tIoU (0–1)')
    ax.set_ylim(0, 1.1)
    ax.set_yticks(np.arange(0, 1.01, .2))
    ax.grid(axis='y', color='#e1e9ee')
    ax.set_title('예측 span은 GT와 decoy 중 어디에 더 가까운가?', loc='left', pad=16)
    checks['decoy'] = save(fig, ax, folder, 'decoy', handles)

    for kind, key in s['examples'].items():
        i = next(i for i, q in enumerate(rows) if q['sample_key'] == key)
        q = rows[i]
        source = 'decoy' if kind == 'decoy' else 'own-single'

        def span(method):
            r = rec[method][i]
            return [r['start'], r['end']] if r['valid'] else None

        bars = [('GT', q['gt'], 'GT · 정답 span')]
        if source == 'decoy':
            bars.append(('decoy', q['decoy'], 'decoy · 가짜 span'))
        bars.extend([('A', span(BASE), BASE_NAME),
                     ('V', span('V+'+source), MODES['V']),
                     ('T', span('T+'+source), MODES['T']),
                     ('R1', q['rules'][source]['pair'], MODES['R1'])])
        fig, ax = plt.subplots(figsize=(8.8, 5.8))
        handles = []
        for j, (mode, pair, label) in enumerate(bars):
            handles.append(Patch(color=COLORS[mode], label=label))
            if pair:
                ax.barh(j, pair[1]-pair[0], left=pair[0], height=.48, color=COLORS[mode])
            else:
                ax.text(.02*q['duration'], j, 'span 없음', va='center', color=COLORS['GT'])
        handles.append(ax.axvline(q['duration'], ls='--', color=COLORS['GT'], lw=1.35, label='영상 끝'))
        ax.set_yticks(np.arange(len(bars)), [m for m, _, _ in bars])
        ax.invert_yaxis()
        ax.set_xlim(0, max([q['duration']]+[p[1] for _, p, _ in bars if p])*1.04)
        ax.set_xlabel('영상 시작 이후 시각 (초)')
        ax.set_ylabel('참조 span과 예측 방법')
        ax.grid(axis='x', color='#e1e9ee')
        ax.set_title(f'{SOURCES[source]}을 사용한 V, T, R1  ·  {key}', loc='left', pad=16)
        ax.set_xticks([x for x in ax.get_xticks() if 0 <= x <= ax.get_xlim()[1]])
        name = 'timeline_'+kind
        checks[name] = save(fig, ax, folder, name, handles, 3)
    return checks
