"""Korean report and appendix for in-place confidence analysis outputs."""
from __future__ import annotations

import os
from confidence_analysis import TITLES,LAYERS,finite

NA = "NA"


def num(v,k=2,signed=False):
    return format(v,("+" if signed else "")+f".{k}f") if finite(v) else NA


def pts(v,signed=True):
    return num(v*100,2,signed) if finite(v) else NA


def frac(a,b):
    return f"{a}/{b} ({100*a/b:.1f}%)" if b else NA


def ci(row,key,signed=True):
    if not finite(row[key]):
        return NA
    low,high = row[key+"_lo"],row[key+"_hi"]
    return f"{pts(row[key],signed)} [{pts(low,signed)}, {pts(high,signed)}]"


def evidence(row,key):
    if not finite(row[key]) or not finite(row[key+"_lo"]):
        return "이 표본으로 추정할 수 없다."
    if row[key+"_lo"]<=0<=row[key+"_hi"]:
        return "95% 구간이 0을 포함해 방향을 확정하기 어렵다."
    return "95% 구간이 0보다 높다." if row[key]>0 else "95% 구간이 0보다 낮다."


def relation(row):
    if not finite(row["beta"]):
        return "순위 효과를 다른 변수와 분리해 추정할 수 없다."
    if not finite(row["beta_lo"]) or row["beta_lo"]<=0<=row["beta_hi"]:
        return "낮은 confidence일수록 더 개선된다고 결론 내리기 어렵다."
    return ("낮은 confidence에서 개선량이 더 컸다." if row["beta"]<0 else
            "높은 confidence에서 개선량이 더 컸다.")


def table(headers,values):
    def row(cells):
        if len(cells)!=len(headers):
            raise ValueError("report table width mismatch")
        return "| "+" | ".join(str(v).replace("|","∣").replace("\n"," ") for v in cells)+" |"
    return "\n".join([row(headers),row(["---"]+["---:"]*(len(headers)-1)),*map(row,values)])


def ref(path,out,title,image=False):
    return ("!" if image else "")+f"[{title}]({os.path.relpath(path,out)})"


def diagram(figures,out,key,title):
    files = figures[key]
    return ref(files["png"],out,title,True)+"\n\n"+ref(files["pdf"],out,"인쇄용 PDF · "+title)


def group_table(data):
    return table(["B 분위","n","B·U 쌍","confidence 범위","평균 D 초","평균 추가 장수","B","U","ΔU [95% 구간]"],[
        [f"Q{r['q']}",r["n"],r["n_paired"],f"{num(r['low'],5)} – {num(r['high'],5)}" if r["n"] else NA,
         num(r["mean_D"]),num(r["mean_nadd"]),pts(r["I0"],False),pts(r["IU"],False),ci(r,"du")]
        for r in data["quintiles"]])


def group_effects(data):
    keys = ("u_p","p_b","local_mean_b","local_best_b","local_best_u","local_range")
    return table(["B 분위",*[TITLES[k] for k in keys]],[
        [f"Q{r['q']}",*[f"{pts(r[k])} ({r[k+'_n']})" if r[k+"_n"] else NA for k in keys]]
        for r in data["quintiles"]])


def cross(data):
    rows = []
    for si,label in enumerate(LAYERS):
        values = [label]
        for c in [r for r in data["cells"] if r["stratum"]==si]:
            values.append((str(c["n"])+("†" if c["sparse"] else "")+
                           f" / {num(c['I0'],3)} / {pts(c['du'])}") if c["n"] else NA)
        rows.append(values)
    return table(["초기 tIoU","Q1","Q2","Q3","Q4","Q5"],rows)


def model_table(rows):
    return table(["모형","결과","n","Q75 − Q25 [95% 구간]","Q25 예측 [95% 구간]","Q75 예측 [95% 구간]","미식별 반복"],[
        [r["model"],TITLES[r["outcome"]],r["n"],ci(r,"beta"),ci(r,"p25"),ci(r,"p75"),r["beta_invalid"]]
        for r in rows])


def transition_table(data):
    labels = {"all":"전체","I0=0":"유효 I0 = 0","Q5_misses":"Q5 초기 오답"}
    return table(["B 기준","n","교정 / 초기 미달","훼손 / 초기 충족","기준 충족 순증","ΔR@0.5 %p [95% 구간]"],[
        [labels.get(r["group"],r["group"]),r["n"],frac(r["corrected"],r["misses"]),
         frac(r["harmed"],r["hits"]),r["net"],ci(r,"r05_delta")] for r in data["transitions"]])


def support(data):
    text = (f"25개 조합 중 빈 칸은 {data['zero_cells']}개, 1–9개 표본의 희소 칸은 {data['sparse']}개다. "
            f"Q1과 Q5가 모두 있는 층은 {data['shared']}/5개, 두 분위가 각각 10개 이상인 층은 {data['shared10']}/5개다. ")
    if data["shared10"]<5:
        text += "양 끝 분위가 드문 층에서 보정값은 회귀식의 외삽에 의존할 수 있다."
    return text


