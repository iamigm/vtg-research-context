"""Plot confidence quintiles and temporal overlap for one model and cohort."""

from pathlib import Path

from matplotlib import patheffects
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle


_FONT = Path(__file__).with_name("entropy_viewer") / "NotoSansKR.ttf"
_INK, _MUTED, _GRID = "#152F44", "#506579", "#DCE5EA"
_BLUE = "#1558A0"
_BINS = (
    ("IoU = 0", "#AF423C", "white"),
    ("0 < IoU < 0.3", "#EC9167", _INK),
    ("0.3 ≤ IoU < 0.5", "#F7D996", _INK),
    ("0.5 ≤ IoU < 0.7", "#91D3CA", _INK),
    ("0.7 ≤ IoU", "#11776F", "white"),
)


def render(summary, path):
    """Save a PNG from the five raw and adjusted rows, ordered low to high."""
    adjusted, raw = summary["adjusted"], summary["raw"]
    if len(adjusted) != 5 or len(raw) != 5:
        raise ValueError("Expected five confidence quintiles for each comparison")
    model = {"qwen3": "Qwen3-VL", "qwen25": "Qwen2.5-VL"}[summary["model"]]
    scope, count = summary["scope"].split("/")
    fig = Figure(figsize=(15.5, 7.6), dpi=160, facecolor="white")
    FigureCanvasAgg(fig)

    def text(x, y, label, size=11, color=_INK, align="left", strong=False):
        # The bundled Noto Sans KR variable font defaults to its thin master.
        stroke = patheffects.withStroke(linewidth=size * (.047 if strong else .024),
                                        foreground=color)
        fig.text(x, y, label, color=color, va="center", ha=align,
                 fontproperties=FontProperties(fname=_FONT, size=size),
                 path_effects=[stroke])

    def rule(y):
        fig.add_artist(Line2D((.03, .97), (y, y), transform=fig.transFigure,
                              linewidth=.85, color=_GRID))

    text(.03, .936, "Confidence에 따른 예측 구간과 GT의 겹침", 21, strong=True)
    text(.97, .936, f"{model}   ·   {scope} {int(count):,} query   ·   분석 {summary['n']:,}개",
         12, _MUTED, "right", True)
    rule(.88)
    text(.03, .826, "A    보정 후 IoU 분포", 15, strong=True)
    text(.61, .826, "B    오답률 비교  (IoU < 0.5)", 15, strong=True)
    for x, (label, face, _) in zip((.03, .116, .23, .357, .485), _BINS):
        fig.add_artist(Rectangle((x, .753), .011, .022, transform=fig.transFigure,
                                 facecolor=face, edgecolor="none"))
        text(x + .016, .764, label, 10.4)
    text(.61, .764, "가로선은 보정 후 95% 신뢰구간", 10.5, _MUTED)
    for x, label, color, marker, face in (
        (.872, "보정 전", _MUTED, "o", "white"),
        (.947, "보정 후", _BLUE, "s", _BLUE),
    ):
        fig.add_artist(Line2D([x - .024], [.764], marker=marker, markersize=7,
                              markeredgecolor=color, markeredgewidth=1.5,
                              markerfacecolor=face, transform=fig.transFigure))
        text(x + .004, .764, label, 11, color, "center", True)

    bottom, height = .205, .516
    bars = fig.add_axes([.132, bottom, .431, height])
    errors = fig.add_axes([.61, bottom, .211, height])
    for ax in (bars, errors):
        ax.set(xlim=(0, 100), ylim=(4.5, -.5), yticks=[])
        ax.set_xticks(range(0, 101, 20), [f"{x}%" for x in range(0, 101, 20)])
        ax.tick_params(axis="x", length=0, labelsize=10, colors=_MUTED, pad=5)
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="x", color=_GRID, linewidth=.8)

    for i, (after, before) in enumerate(zip(adjusted, raw)):
        center = bottom + height * (4.5 - i) / 5
        order = ("1분위  낮음", "2분위", "3분위", "4분위", "5분위  높음")[i]
        text(.03, center + .028, order, 11.5, strong=True)
        text(.03, center, f"{before['low']:.3f} – {before['high']:.3f}", 10.5)
        text(.03, center - .027, f"n = {before['n']:,}", 9.5, _MUTED)
        left = 0
        for share, (_, face, ink) in zip(after["overlap"], _BINS, strict=True):
            width = 100 * share
            bars.barh(i, width, left=left, height=.65, color=face,
                      edgecolor="white", linewidth=.8)
            if width >= 2.6:
                bars.text(left + width / 2, i, f"{width:.1f}", color=ink,
                          fontsize=10.5 if width >= 5 else 9, rotation=90 if width < 4 else 0,
                          fontweight="medium", ha="center", va="center")
            left += width
        previous, current = 100 * before["error"], 100 * after["error"]
        errors.plot(previous, i - .14, "o", ms=7.2, mec=_MUTED, mfc="white", mew=1.5)
        if after["ci"] is not None:
            lo, hi = (100 * value for value in after["ci"])
            errors.hlines(i + .14, lo, hi, colors=_BLUE, linewidth=2)
            errors.vlines([lo, hi], i + .06, i + .22, colors=_BLUE, linewidth=1.4)
        errors.plot(current, i + .14, "s", ms=7, color=_BLUE)
        for x, value, color in ((.872, previous, _MUTED), (.947, current, _BLUE)):
            fig.text(x, center, f"{value:.1f}%", color=color, size=11.5, ha="center",
                     va="center", weight="bold" if color == _BLUE else "normal")
    rule(.13)
    text(.03, .083, "보정 후에는 각 분위의 dataset과 GT 구간 길이 구성비를 전체 분석 표본에 맞췄습니다. n은 보정 전 각 분위의 query 수입니다.",
         11, _MUTED)
    text(.03, .041, "분위별 범위는 관측한 confidence의 최솟값과 최댓값입니다. 막대 안의 숫자는 비율(%)이며 무효 응답은 IoU 0에 포함합니다.",
         11, _MUTED)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, format="png", facecolor="white")
