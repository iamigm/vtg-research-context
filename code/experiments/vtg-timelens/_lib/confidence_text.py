"""Korean report and appendix for in-place confidence analysis outputs."""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np
from confidence_analysis import DRAWS,SEED,TITLES,LAYERS,MEASURES,finite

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
    return table(["모형","결과","n","Q75 − Q25 [95% 구간]","Q25 예측","Q75 예측","미식별 반복"],[
        [r["model"],TITLES[r["outcome"]],r["n"],ci(r,"beta"),pts(r["p25"]),pts(r["p75"]),r["beta_invalid"]]
        for r in rows])


def transition_table(data):
    labels = {"all":"전체","I0=0":"유효 I0 = 0","Q5_misses":"Q5 초기 오답"}
    return table(["B 기준","n","교정 / 초기 오답","훼손 / 초기 정답","정답 순증","ΔR@0.5 %p [95% 구간]"],[
        [labels.get(r["group"],r["group"]),r["n"],frac(r["corrected"],r["misses"]),
         frac(r["harmed"],r["hits"]),r["net"],ci(r,"r05_delta")] for r in data["transitions"]])


def support(data):
    text = (f"25개 조합 중 빈 칸은 {data['zero_cells']}개, 1–9개 표본의 희소 칸은 {data['sparse']}개다. "
            f"Q1과 Q5가 모두 있는 층은 {data['shared']}/5개, 두 분위가 각각 10개 이상인 층은 {data['shared10']}/5개다. ")
    if data["shared10"]<5:
        text += "양 끝 분위가 드문 층에서 보정값은 회귀식의 외삽에 의존할 수 있다."
    return text


def length_table(data):
    s = data["length_standardization"]
    counts = data["length_bins"]
    header = s[0]
    retained = header["reference_n"]
    labels = ["≤1","(1, 2]","(2, 4]","(4, 8]","(8, 16]",">16"]
    support_note = ("전체 길이 분포를 사용할 수 있었다." if header["full_support"] and retained else
                    "일부 분위에 관측값이 없는 길이층이 있어 전체 분포 표준화는 불가능하다. "
                    "모든 분위가 관찰된 길이층만 이용한 보조값을 구했다." if retained else
                    "공통 길이층이 없어 표준화한 값은 NA다.")
    return [
        f"{support_note} 공통 층은 양의 GT 길이가 있는 {header['reference_total']}개 중 {retained}개를 포함한다.",
        table(["GT 길이 초","n","Q1","Q2","Q3","Q4","Q5","공통"],[
            [labels[r["gt_bin"]],r["n"],*[r[f"Q{k}"] for k in range(1,6)],"예" if r["shared"] else "아니요"]
            for r in counts]),
        table(["B 분위","원자료 n","오답률 %","공통 n","표준화 오답률 % [95% 구간]","빈 층 반복"],[
            [f"Q{r['q']}",r["n_raw"],pts(r["raw"],False),r["n_retained"],ci(r,"adjusted",False),r["adjusted_invalid"]]
            for r in s])]


def scope_info(meta,rows):
    selected = meta.get("samples") or []
    dropped = meta.get("excluded") or []
    stats = meta.get("stats") or {}
    notes = []
    if stats.get("baseline96_eligible") is not None:
        notes.append(f"기존 96개 중 기술 조건을 충족한 영상은 {stats['baseline96_eligible']}개다. "
                     "출력이나 정답률에 따라 교체하지 않았다.")
    def summary(values):
        ok = np.array([v for v in values if finite(v)])
        if not len(ok):
            return NA
        return " / ".join(num(v) for v in np.quantile(ok,[0,.5,1]))
    if isinstance(dropped,list) and dropped:
        reasons = {}
        for x in dropped:
            reason = x.get("reason","기타")
            reasons[reason] = reasons.get(reason,0)+1
        notes.append("추론 전 기술적 부적격 사유는 "+" · ".join(f"{k} {v}개" for k,v in reasons.items())+"다. "
                     "사분구간마다 같은 수의 새 쌍을 확보할 수 있는 영상에 한정된 결과다.")
        notes.append(table(["영상 집합","n","D 초 · 최소/중앙/최대","원본 FPS · 최소/중앙/최대"],[
            [name,len(seq),summary([s.get("D") for s in seq]),summary([s.get("source_fps") for s in seq])]
            for name,seq in (("분석",selected),("기술 탈락",dropped)) if seq]))
    notes.append(table(["실제 입력량","최소 / 중앙 / 최대"],[
        [label,summary([r[key] for r in rows])] for key,label in (
            ("D","영상 길이 D (초)"),("n0","B 실프레임"),("nadd","추가 예산"),("initial_fps","N0 / D"),
            ("ratio","Nadd / N0"),("final_fps","(N0 + Nadd) / D"))]))
    return notes


def selected_examples(wide):
    cases = []
    for title,key,sign,subset in (
            ("균등 추가 개선","du",1,lambda r:r["du"]>0),
            ("균등 추가 악화","du",-1,lambda r:r["du"]<0),
            ("Q5 오답 교정","du",1,lambda r:r["confidence_q"]==5 and r["I0"]<.5<=r["IU"]),
            ("기존 정답 훼손","du",-1,lambda r:r["I0"]>=.5>r["IU"]),
            ("지역 간 최대 차이","local_range",1,lambda r:r["local_range"]>0),
            ("지역 최선 우위","local_best_u",1,lambda r:r["local_best_u"]>0)):
        pool = [r for r in wide if finite(r[key]) and r["confidence_q"] and subset(r)]
        if pool:
            v=sorted(pool,key=lambda r:(-sign*r[key],r["sample_key"]))[0]
            cases.append([title,v["video_id"],v["query"],"Q"+str(v["confidence_q"]),
                          *[num(v[k],3) for k in ("I0","IU","IP","I1","I2","I3","I4")]])
    return table(["선정 사유","영상","query","분위","B","U","P","L1","L2","L3","L4"],cases) if cases else "해당 사례가 없다."


def documents(run:Path,out:Path,metadata:dict,res:dict,figures:dict):
    counts = res["counts"]
    n = counts["target"]
    a,b = res["by"]["confidence"],res["by"]["c_int"]
    unadjusted,mid,primary,extra = a["models"][:4]
    raw = {r["effect"]:r for r in res["overall"]}
    du,up,spread,oracle = [raw[k] for k in ("du","u_p","local_range","local_best_u")]
    t,zero,high = a["transitions"][:3]
    all_t = res["transitions"]
    cmp = a["contrast"]
    directional = ("두 검산의 계수는 모두 주 분석과 같은 방향이다." if all(finite(v["beta"]) and primary["beta"]*v["beta"]>0 for v in (extra,b["models"][2])) else "주 분석과 두 검산에서 방향이 모두 일치하지는 않는다.")
    main = [
        f"# VTG · 초기 confidence와 추가 관찰 · Charades-TimeLens pilot {n} query",
        f"**평균 효과**는 B와 U가 모두 실행된 {du['value_n']}개 영상에서 {ci(du,'value')}점이었다. "
        f"{evidence(du,'value')} **초기 tIoU와 영상 길이를 통제한 뒤** confidence 순위가 25백분위에서 "
        f"75백분위로 오를 때 개선량 차이는 {ci(primary,'beta')}점이었다. {relation(primary)} "
        f"**같은 장수로 위치만 바꾼 경우** 네 지역의 영상별 최고와 최저 점수 차이는 평균 "
        f"{ci(spread,'value')}점이었다. 지역 최선은 정답을 보고 고른 사후 결과다.",
        "점수는 tIoU에 100을 곱한 값이며 차이의 부호를 유지했다. 대괄호는 영상 단위 paired bootstrap 95% 구간이다. "
        "정답률 차이는 %p로 표시한다. 보고서의 모든 confidence 그룹은 B에서 고정했다.",
        "## 초기 confidence가 낮을수록 개선량이 큰가",
        f"가장 낮은 Q1의 평균 ΔU는 {pts(a['quintiles'][0]['du'])}점, 가장 높은 Q5는 "
        f"{pts(a['quintiles'][-1]['du'])}점이다. Q5 − Q1 차이는 {pts(cmp['delta'])}점 "
        f"[{pts(cmp['lo'])}, {pts(cmp['hi'])}]이다. 연속 순위로 추정한 통제 전 차이는 "
        f"{ci(unadjusted,'beta')}점이다. {relation(unadjusted)}",
        "B는 초기 2 FPS 관찰, U는 같은 B에 초기 장수의 약 50%를 시간축 전체에 분산해 추가한 조건이다. "
        "ΔU = IU − I0이며 I0와 IU는 두 조건의 연속 시간 tIoU다. tIoU는 예측과 GT의 교집합 길이를 "
        "합집합 길이로 나눈 값이다. 원 구간에 반올림과 clipping을 적용하지 않았다.",
        group_table(a),
        "B·U 점수와 ΔU는 두 생성이 모두 있는 쌍의 평균이다. D와 장수는 해당 분위의 전체 평균이다. "
        "B 점수가 높은 그룹은 최대 개선 여지 1 − I0가 작아질 수 있다.",
        diagram(figures,out,"confidence_quintiles","분위별 B·U와 순변화"),
        "## 초기 tIoU와 영상 길이를 맞춰도 차이가 남는가",
        f"초기 tIoU만 통제한 M1은 {ci(mid,'beta')}점, 영상 길이까지 통제한 주 분석 M2는 "
        f"{ci(primary,'beta')}점이다. {relation(primary)}",
        model_table(a["models"][:3]),
        "M0는 순위만, M1은 초기 tIoU의 구간별 기울기와 두 끝점, M2는 여기에 log(D)를 포함한다. "
        "Q25와 Q75는 각 영상의 다른 변수를 그대로 두고 순위만 바꾼 뒤 예측 ΔU를 평균한 값이다. "
        "계수가 음수이면 낮은 confidence에서 개선량이 큰 방향이다. 이 값은 confidence의 인과효과나 "
        "정답 확률의 calibration을 입증하지 않는다.",
        diagram(figures,out,"confidence_coefficients","통제 전후의 순위 효과"),
        support(a),
        diagram(figures,out,"confidence_heatmap","초기 tIoU 층과 고정 confidence 분위"),
        "## 높은 confidence의 오답도 교정되는가",
        f"Q5의 초기 오답 중 U가 tIoU 0.5 이상으로 교정한 비율은 **{frac(high['corrected'],high['misses'])}**다. "
        f"유효하게 생성했지만 초기 tIoU가 정확히 0인 경우의 교정률은 {frac(zero['corrected'],zero['misses'])}다. "
        "분모가 0이면 NA로 표시한다. 작은 분모의 결과는 사례 수와 함께 읽어야 한다.",
        "## 위치에 따라 점수는 얼마나 달라지는가",
        f"같은 영상에서 L1–L4의 tIoU가 모두 있는 {spread['value_n']}개 중 "
        f"{spread['positive']}개에서 위치에 따라 점수가 달라졌다. "
        f"균등하게 한 지역을 임의 선택했을 때 U 대비 기대 차이는 {ci(raw['local_mean_u'],'value')}점이다.",
        table(["전체 영상 · 비교","n","평균 차이 [95% 구간]","개선 / 동률 / 악화"],[
            [TITLES[k],r["value_n"],ci(r,"value"),f"{r['positive']} / {r['tie']} / {r['negative']}"] for k,r in raw.items()]),
        "Li는 같은 추가 예산을 i번째 시간 사분구간에만 배치한 조건이다. 지역 평균은 영상별로 네 tIoU를 평균한 값이다. "
        "지역 최선은 L1–L4에서만 영상별 최댓값을 취한다. 네 조건 중 하나라도 기술 결측이면 지역 집계에서 제외한다. "
        "평균에는 관측 단위로 영상 한 개가 한 번만 들어간다.",
        "P는 U의 추가 시각에 가장 가까운 기존 B 쌍의 화상을 복제한다. "
        f"U − P는 {ci(up,'value')}점이다. 복제 영상과 시간 표기가 어긋날 수 있어 새 내용의 순수 효과로 단정하기 어렵다.",
        "## 균등 추가와 지역 최선의 격차가 선택기 학습을 뒷받침하는가",
        f"지역 최선이 U를 이긴 경우는 {frac(oracle['positive'],oracle['value_n'])}다. "
        f"사후 최선 − U는 평균 {ci(oracle,'value')}점이다. {evidence(oracle,'value')} "
        "네 번의 예측을 GT로 선별한 격차에는 우연히 맞은 결과도 포함된다. 한 번의 관찰 전에 어떤 지역이 유리한지 "
        "예측할 수 있는지는 이 실험으로 알 수 없다.",
        ("향후 선택기를 검토할 근거는 있지만, 별도 영상에서 GT 없이 고른 한 지역이 U보다 나은지 확인해야 한다."
         if finite(oracle["value_lo"]) and oracle["value_lo"]>0 else
         "이 표본만으로는 선택기 학습에 앞서 일관된 지역 우위가 있는지부터 확인할 필요가 있다.")+
        " 이 분석에서 관찰 선택기나 검증기를 학습하지 않았다.",
        "## 추가 관찰로 기존 정답이 얼마나 훼손되는가",
        f"주 confidence 분석에서 B 정답 중 {frac(t['harmed'],t['hits'])}가 U에서 기준 아래로 내려갔다. "
        f"반대로 초기 오답 중 {frac(t['corrected'],t['misses'])}를 교정했다. "
        f"초기 생성 실패까지 포함한 전체 실행 쌍의 정답률 변화는 {ci(all_t,'r05_delta')}%p다.",
        transition_table(a),
        "교정은 I0 < 0.5에서 IU ≥ 0.5로 바뀐 경우, 훼손은 반대 경우다. 모든 분위에서 "
        "(교정 수 − 훼손 수) ÷ 쌍의 수가 R@0.5 변화와 같은지 검사했다. R@0.5는 tIoU가 0.5 이상인 비율이다. "
        "유효 I0 = 0과 Q5 초기 오답은 전체의 부분집합이다.",
        "## 분석 표본과 검산",
        f"영상 {n}개에 query 한 개씩을 고정했다. 계획한 {n*7:,}회 중 실제 기록은 {counts['generations']:,}회이며 "
        f"기술 결측은 {counts['technical_missing']}회다. 유효한 B는 {counts['valid_B']}개이고 "
        f"주 confidence가 없는 유효 응답은 {a['missing']}개다. "
        f"주 분석은 B confidence {a['n']}개, U까지 있는 쌍은 {a['paired']}개다. "
        f"유효한 초기 tIoU 0은 전체 {counts['i0_zero']}개이며 이들을 점수로 선별해 제외하지 않았다. "
        f"GT 종료가 영상 길이를 넘는 경우는 {counts['gt_over']}개다.",
        table(["조건","실행","기술 결측","생성 실패 / 실행","평균 tIoU × 100","R@0.5 %"],[
            [r["condition"],r["n"],r["technical_missing"],frac(r["failed"],r["n"]),pts(r["miou"],False),pts(r["r05"],False)]
            for r in res["performance"]]),
        "전체 성능에는 B 실패도 포함한다. EOS 미도달, 파싱 오류, 비유한 숫자와 길이 0 이하의 출력은 0점이다. "
        "confidence 분석에서는 유효한 B가 필요하며 이후 조건의 생성 실패는 0점으로 유지한다. "
        "실행 자체의 기술 결측은 각 비교에 필요한 조건에서만 제외한다.",
        "주 confidence는 `zero-shot/_lib/confidence_overlap.py`와 `token_uncertainty_metrics.py`에서 사용한 "
        "정수부 token 기준이다. B의 시작·종료 숫자마다 raw 상위 30개 확률을 합이 1이 되게 다시 나누고 "
        "H₃₀ = −Σ p ln p를 계산한다. 전체 점수는 정수부 token의 최솟값 min(1 − H₃₀ / ln 30)이다. "
        "전 어휘 entropy의 대체 검산 지표 C_int와 섞지 않는다.",
        f"전 어휘 기반 C_int로 모든 분석을 다시 수행했다. M2는 {ci(b['models'][2],'beta')}점, "
        f"주 지표에 정수부 자릿수와 상대 GT 길이를 더 통제한 M2+는 {ci(extra,'beta')}점이다. {directional} "
        f"원본 순위와 분위는 고정하고 seed {SEED}로 영상 단위 {DRAWS:,}회 복원 추출했다.",
        "[부록의 층별 수치·C_int·실제 사례](APPENDIX.md) · [입력 검증·비용·재현 명령](SPECIFICATION.md)"]
    appendix = [
        f"# 부록 · 초기 confidence와 추가 관찰 · pilot {n} query",
        "[핵심 보고서](REPORT.md) · [실험 명세서](SPECIFICATION.md)",
        "## 표본과 관찰 예산",
        *scope_info(metadata,res["wide"]),
        "실제 PTS에 맞춰 B의 원본 쌍과 추가 위치를 구성한다. B의 두 화상은 약 0.5초 간격이지만 추가 쌍은 "
        "원본 한 frame 간격이다. P는 추가 슬롯에 기존 화상을 복제하므로 추가 슬롯 수와 새 화상 수가 다르다. "
        "지역 관찰은 시간축 일부에 집중하므로 평균 FPS만으로 입력을 재현할 수 없다.",
        "## Confidence 산식과 분모",
        "기존 9,404개 중 Qwen3의 9,187개를 쓴 분석은 정수 초 또는 소수 한 자리로 판정되는 형식만 남겨 "
        "clock 등을 포함한 217개를 제외했다. 이번에는 동일한 confidence 산식과 해당 형식 검사를 B에 적용하고, "
        "tIoU에는 연속 초를 사용했다. 과거 분위 경계와 보정값은 사용하지 않았다.",
        "C_int는 각 정수부 token 생성 직전 전 어휘 logits에서 FP32 log_softmax로 Hₜ = −Σ p ln p를 계산한다. "
        "확률 0의 항은 0이다. 시작과 종료 각각의 평균 entropy를 다시 같은 비중으로 평균한 H에 대해 "
        "C_int = 1 / (H + 10⁻⁸)이다. 소수점·소수부·구분자·서식·EOS는 제외한다. "
        "여러 자리 숫자의 같은 token은 한 번만 센다. 분리가 불가능한 혼합 token은 해당 점수를 계산하지 않는다.",
        "유효한 B에서 각 지표를 따로 오름차순 정렬하고 동률에 평균 순위 r을 주었다. p = (r − 0.5) / n, "
        "Q = 1 + floor(5p)로 계산한다. 분위별 범위는 실제 최솟값과 최댓값이며 동률을 쪼개지 않는다. "
        "후속 결과와 GT는 순위와 분위 결정에 사용하지 않았다.",
        "## 회귀와 불확실성",
        "x = (p − 0.5) / 0.5이다. M0는 상수항과 x, M1은 여기에 I0, max(I0 − k, 0) 세 열(k = 0.3, 0.5, 0.7), "
        "1[I0=0], 1[I0=1]을 별도 열로 추가했다. M2는 M1에 log(D)를 더했다. M2+에서는 시작·종료의 정수부 자릿수와 "
        f"log(GT 구간 길이 / D)도 통제했다. 양수가 아닌 GT 길이는 원표본에 {counts['nonpositive_gt']}개이고 "
        "M2+와 길이 표준화에서 제외했다. M2+와 ΔU 이외의 결과변수는 탐색적 점검이다.",
        "표본 내 상수인 설명변수를 제외하고, 다른 설명변수로 x를 정확히 나타낼 수 있으면 계수는 NA로 둔다. "
        "각 영상의 통제변수에 x = −0.5와 +0.5를 각각 대입한 예측의 평균이 Q25와 Q75다. "
        "두 예측의 차이가 x 계수와 일치하는지 검사했다. 관찰된 tIoU 차이는 [−1,1]이지만 회귀 예측에는 이 한계를 강요하지 않는다.",
        f"모든 조건을 한 영상 단위로 묶어 원표본 크기만큼 복원 추출했다. seed {SEED}의 같은 {DRAWS:,}회 추출을 사용했다. "
        "회귀는 매번 다시 적합하고 추정 가능한 반복의 2.5·97.5 백분위수를 제시한다. 원래 순위와 분위는 고정했다. "
        "분모가 0이거나 식별되지 않은 반복 수는 각 CSV의 _invalid 열에 기록했다. "
        "유효 반복이 적은 값과 희소 셀은 불안정하며 다중 비교에 대한 보정은 하지 않았다.",
        "## 개별 query 사례",
        "아래는 각 선정 사유에서 차이의 절댓값이 가장 큰 영상이다. 동률은 sample ID 순이다. 한 영상이 여러 조건에 "
        "해당할 수 있으며 극단 사례다. 이 표의 수치만 원래 tIoU 범위 0–1로 표기했다.",
        selected_examples(res["wide"])]
    for measure,d in res["by"].items():
        title = "주 분석 · Top-30" if measure=="confidence" else "검산 · C_int"
        appendix.extend([f"## {title}",
            f"B confidence가 유효한 영상은 {d['n']}개이며 B와 U의 공통 분모는 {d['paired']}개다. "
            f"유효한 B 중 해당 산식을 계산할 수 없는 경우는 {d['missing']}개다. "
            "점수 차이와 95% 구간은 원래 tIoU 차이에 100을 곱한 값이다. 괄호 안에는 해당 비교의 영상 수를 표시한다.",
            group_table(d),group_effects(d),
            "### 초기 성능 층과 confidence 분위",
            "셀 표기는 n / 실제 평균 I0 / 평균 ΔU × 100이다. NA는 빈 셀, †는 10개 미만이다.",
            cross(d),support(d),
            "### 회귀 추정치",
            model_table(d["models"]),
            "M0~M2는 공통 B·U 쌍을 사용했다. 각 열을 통제하기에 필요한 관측값이 없는 경우 해당 보조 모형에서 제외했다. "
            "주 M2에서 표본 내 상수로 제외한 열은 "+(d["models"][2]["omitted"] or "없음")+"이다.",
            "### 교정과 훼손",transition_table(d),
            table(["분석 집합","교정률 % [95% 구간]","빈 분모 반복","훼손률 % [95% 구간]","빈 분모 반복"],[
                [r["group"],ci(r,"correction",False),r["correction_invalid"],ci(r,"harm",False),r["harm_invalid"]]
                for r in d["transitions"]]),
            "### 기존 Charades 길이층을 이용한 보조 점검",
            "B 오답률은 I0 < 0.5인 비율이다. 각 분위에서 양의 GT 길이층별 오답률을 계산하고, "
            "현재 pilot의 공통 층별 비율로 직접 표준화했다. 이 비율을 bootstrap에서도 고정했다. "
            "길이층 내 빈 분모가 생긴 반복은 해당 분위의 표준화에서 제외했다. 이 점검은 ΔU의 회귀 분석과 구분한다.",
            *length_table(d)])
        if measure=="c_int":
            appendix.extend([diagram(figures,out,"c_int_"+k,"C_int · "+name) for k,name in (
                ("quintiles","분위별 성능"),("heatmap","초기 tIoU 층 비교"),("coefficients","회귀 계수"))])
    appendix += ["## 재현 자료",
        f"Run ID `{metadata.get('run_id','기록 참조')}`. "
        "CSV의 tIoU와 정답률은 0–1, 관측 차이는 −1–1이다. 결측은 빈 값으로 남겼다.",
        " · ".join(ref(run/"metrics"/(k+".csv"),out,title) for k,title in (
          ("wide","영상별 원자료"),("performance","전체 성능"),("overall","전체 효과"),("conditional_effects","분모별 효과"),
          ("quintiles","분위별 비교"),("quintile_contrast","Q5 − Q1"),("cells","층별 비교"),("models","회귀"),
          ("transitions","교정·훼손"),("length_standardization","길이 표준화"),("length_bins","길이층 분모")))]
    if metadata.get("command"):
        main.append("```bash\n"+str(metadata["command"])+"\n```")
    if metadata.get("time_validation"):
        note = metadata["time_validation"]
        main.append("입력 시각 검증 기록은 다음과 같다.\n\n"+(note if isinstance(note,str) else
                    "```json\n"+json.dumps(note,ensure_ascii=False,indent=2)+"\n```"))
    return "\n\n".join(main)+"\n","\n\n".join(appendix)+"\n"
