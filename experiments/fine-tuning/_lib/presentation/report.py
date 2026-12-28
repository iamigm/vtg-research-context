"""Publication-only wording for the frozen holdout analysis. Keep numerical and URL fields intact."""
from contextlib import contextmanager
import re
from . import LABELS
from provenance import write

# Tables use explicit pipeline names. In adjacent columns the shared prefix
# can be dropped from each side of a contrast.
ALIASES={k:LABELS[k] for k in ('B','U','P','L1','L2','L3','L4')}
ALIASES.update({'GT-SFT(B)':LABELS['GT-SFT-B'],'GT-SFT(U)':LABELS['GT-SFT-U']})
SHORT={**ALIASES,'B':'초기 관찰','U':'균등 추가 관찰','P':'초기 화면 복제',
       'GT-SFT(B)':'GT-SFT 초기 관찰','GT-SFT(U)':'GT-SFT 균등 추가 관찰',
       **{f'L{i}':f'{i}사분구간 관찰' for i in range(1,5)}}
PHRASES={
 'B 분위':'초기 confidence 분위','B 기준':'초기 관찰 기준','B·U 쌍':'공통 영상','ΔU [95% 구간]':'균등 추가 관찰 효과 [95% 구간]',
 '교정 / B 미달':'교정 / 초기 미달','교정 / B 오답':'교정 / 초기 미달','훼손 / B 충족':'훼손 / 초기 충족','B 기준 충족 유지':'초기 기준 충족 유지',
 'B → U':'초기 관찰 → 균등 추가 관찰',
 'U − B':'균등 추가 관찰 − 초기 관찰','U − P':'균등 추가 관찰 − 초기 화면 복제',
 'P − B':'초기 화면 복제 − 초기 관찰',
 'B < 0.5':'초기 tIoU < 0.5','B 오답과 B 충족':'초기 오답과 초기 충족',
 'B가 유효한':'초기 예측이 유효한','B·U 공통':'초기 관찰과 균등 추가 관찰에 공통인',
 'B에서 시작':'초기 예측에서 시작','L1–L4가 모두 있는':'네 사분구간의 결과가 모두 있는',
 'U는 전체, L1~L4는 각 사분구간에':'균등 추가 관찰은 전체에, 구간 집중 관찰은 해당 사분구간에',
 '유효 B와':'유효한 초기 예측과','유효한 B에서':'유효한 초기 예측에서',
 'GT-SFT(U)':'GT-SFT 균등 추가 관찰','GT-SFT(B)':'GT-SFT 초기 관찰',
 'ΔU=IU−I0':'균등 추가 관찰 효과는 추가 관찰 후 tIoU에서 초기 tIoU를 뺀 값이고',
 'ΔU = 균등 추가 관찰 − 초기 관찰을':'균등 추가 관찰과 초기 관찰의 점수 차이를',
 'ΔU':'균등 추가 관찰 효과',
}
def words(text):
    if text in ALIASES:return ALIASES[text]
    if ' − ' in text and '|' not in text and len(text)<40:
        parts=text.split(' − ')
        if all(x in SHORT or x.startswith(('지역 ','두 답 ')) for x in parts):
            return ' − '.join(SHORT.get(x,x) for x in parts)
    for before,after in PHRASES.items():
        text=text.replace(before,after)
    return text

def describe(out):
    for name in ('REPORT.md','APPENDIX.md','SPECIFICATION.md'):
        dest=out/name
        buf=[]
        for line in dest.read_text().splitlines():
            if line.startswith('|'):
                cells=line.split('|')
                for i,cell in enumerate(cells):
                    field=cell.strip()
                    if not field or '](' in cell or ('detail.html#' in line and i!=1):continue
                    cells[i]=cell.replace(field,words(field))
                line='|'.join(cells)
            elif not line.startswith(('!','[','`','"$','> ')):
                line=words(line)
            buf.append(line)
        write(dest,'\n'.join(buf)+'\n')

CHART={
 'GT-SFT(B) − B':'GT-SFT − Zero-shot (초기 관찰)',
 'GT-SFT(U) − GT-SFT(B)':'GT-SFT의 균등 추가 관찰 효과',
 'B   ΔU = U − B  ·  mIoU 점수':'균등 추가 관찰 효과  ·  mIoU 점수',
 'A   평균 tIoU × 100':'평균 tIoU × 100',
 '초기 B':'초기 관찰','균등 추가 U':'균등 추가',
 'A   Val mIoU × 100':'Val mIoU × 100','B   GT-SFT 평균 CE':'GT-SFT 평균 CE',
}
@contextmanager
def chart_labels():
    """Set display text at export, preserving the frozen analysis and plot coordinates."""
    import confidence_figures as charts
    from matplotlib.font_manager import FontProperties
    original=charts.export
    def export(folder,key,fig):
        for item in fig.texts:
            s=item.get_text()
            if s in CHART:new=CHART[s]
            elif s.startswith('상호작용은 '):new='상호작용은 GT-SFT와 원본의 균등 추가 관찰 효과 차이다. 비교별 공통 표본 수는 보고서에 표시했다.'
            elif s.startswith('같은 영상에서 초기 B'):new='같은 영상에서 초기 관찰과 균등 추가 관찰을 비교했다. 가로선은 영상 단위 paired bootstrap 95% 구간이다.'
            elif s.startswith('Q1은 낮은'):new='Q1은 낮은 confidence, Q5는 높은 confidence다. 양수이면 균등 추가 관찰 후 평균 tIoU가 높다.'
            else:new=words(s)
            item.set_text(new)
        for ax in fig.axes:
            for t in ax.texts:
                if t.get_text().startswith('B '):t.set_text('I0 '+t.get_text()[2:])
            legend=ax.get_legend()
            if legend and len(legend.texts)>1:
                for line in ax.lines:line.set_label(SHORT.get(line.get_label(),line.get_label()))
                ax.legend(frameon=False,ncol=2,loc='upper center',bbox_to_anchor=(.5,-.23),
                          prop=FontProperties(fname=str(charts.FONT),size=9.1),handlelength=1.5,columnspacing=1.1)
        return original(folder,key,fig)
    charts.export=export
    try:yield
    finally:charts.export=original
