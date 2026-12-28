"""Korean narrative and companion tables for the locked holdout."""
from __future__ import annotations

from collections import Counter
from urllib.parse import quote

from confidence_analysis import MEASURES,TITLES,finite
from confidence_text import (ci,cross,diagram,evidence,frac,group_effects,group_table,model_table,
                             num,pts,ref,relation,support,table,transition_table)

NAMES = {"confidence":"Top-30 confidence","c_int":"C_int"}
METHODS = {"V":"S+V","E":"S+E","S":"S","sft_B":"GT-SFT(B)","sft_U":"GT-SFT(U)"}


def _p(z,key):
    return next(r for r in z["tables"]["paired"] if r["name"]==key)


def _direction(row):
    if not finite(row["delta_lo"]):
        return "추정할 수 없다"
    if row["delta_lo"]<=0<=row["delta_hi"]:
        return "효과의 방향은 불확실하다"
    return "평균 점수가 올랐다" if row["delta_lo"]>0 else "평균 점수가 내렸다"


def _intro(z):
    u,s,v = [_p(z,k) for k in ("U_B","S_U","E_V")]
    m = z["conf"]["by"]["confidence"]["models"][2]
    return (f"**Test {z['n']}개 영상**에서 균등하게 더 본 효과(U − B)는 **{ci(u,'delta')}**점으로 {_direction(u)}. "
            f"초기 tIoU와 영상 길이를 통제한 confidence 75백분위와 25백분위의 개선량 차이는 "
            f"**{ci(m,'beta')}**점이었다. {relation(m)} "
            f"관찰 위치를 학습한 효과(S − U)는 **{ci(s,'delta')}**점으로 {_direction(s)}. "
            f"영상 대조 점수를 답 선택에 더한 효과(S+E − S+V)는 **{ci(v,'delta')}**점으로 {_direction(v)}. "
            "대괄호는 영상 단위 paired bootstrap 95% 구간이다.")


def _performance(z,details=False):
    if details:
        return table(["조건","유효 분모","기술 결측","R@0.5 % [95%]","R@0.7 % [95%]","parse 실패","EOS 미도달","무효 구간","전체 생성 실패"],[
            [r["label"],r["miou_n"],r["technical_missing"],ci(r,"r05",False),ci(r,"r07",False),
             frac(r["parse_failed"],r["miou_n"]),r["truncated"],r["nonpositive"],frac(r["failed"],r["miou_n"])]
            for r in z["tables"]["performance"] if r["method"]!="oracle"])
    return table(["조건","n","mIoU 점 [95%]","R@0.3 %","R@0.5 %","R@0.7 %","parse 실패 %","교정 / B 미달","훼손 / B 충족"],[
        [r["label"],r["miou_n"],ci(r,"miou",False),pts(r["r03"],False),pts(r["r05"],False),pts(r["r07"],False),
         pts(r["parse_rate"],False),frac(r["corrected"],r["misses"]),frac(r["harmed"],r["hits"])]
        for r in z["tables"]["performance"] if r["method"] not in ("Pa","E_shuffle","oracle")])


def _differences(z):
    rows = []
    for r in z["tables"]["paired"]:
        rows.append([r["label"],r["delta_n"],ci(r,"delta"),f"{r['gain']} / {r['loss']} / {r['tie']}",
                     ci(r,"r05_delta") if "r05_delta" in r else "—"])
    return table(["비교","공통 n","ΔmIoU 점 [95%]","개선 / 악화 / 동률","ΔR@0.5 %p [95%]"],rows)


def _decisions(z):
    return table(["답 선택","n","새 답 채택","B 기준 충족 유지","위험 중 보호","교정 기회 중 놓침"],[
        [r["label"],r["n"],frac(r["accepted"],r["n"]),frac(r["preserved"],r["initial_hits"]),
         frac(r["protected"],r["threatened"]),frac(r["missed"],r["opportunities"])]
        for r in z["tables"]["decisions"]])


def _actions(z):
    return table(["선택 위치","건수 / 전체","S − U 점 [95%]","S − B 점 [95%]","S+E − S+V 점 [95%]"],[
        [r["action"],frac(r["count"],r["n"]),ci(r,"S_U"),ci(r,"S_B"),ci(r,"E_V")]
        for r in z["tables"]["actions"]])


def _costs(z):
    return table(["경로","n","새 화상 장","입력 token","생성 token","채점 token","forward","초","peak GiB"],[
        [r["label"],r["n"],*[num(r["mean_"+k]) for k in
          ("new_frames","input_tokens","output_tokens","teacher_tokens","forwards","seconds")],num(r["peak_gib"])]
        for r in z["tables"]["cost"]])


def _diagnostic(z):
    return table(["진단","분모","값 [95% 구간]","개선 / 악화 / 동률"],[
        [TITLES[r["effect"]],r["value_n"],ci(r,"value"),f"{r['positive']} / {r['negative']} / {r['tie']}"]
        for r in z["conf"]["overall"]])


def _examples(z):
    data = z["tables"]["wide"]
    rows = []
    for diff,ref_id,vs,label in (("E_V","V","E","S+E − S+V"),("S_U","U","S","S − U"),
              ("U_B","B","U","U − B"),("sft_B_B","B","sft_B","GT-SFT(B) − B")):
        for sign in (1,-1):
            pool = [r for r in data if finite(r[diff]) and r[diff]*sign>1e-10]
            if not pool:
                continue
            r = min(pool,key=lambda r:(-r[diff]*sign,r["sample_key"]))
            suffix = f"&ref={ref_id}&vs={vs.replace('sft_','GT-SFT-')}"
            link = f"[{r['video_id']}](../../../method-comparison/viewer.html#sample={quote(r['sample_key'],safe='')}{suffix})"
            def span(prefix):
                lo,hi = [r.get(prefix+"_"+edge) for edge in ("start","end")]
                return f"{num(lo,1)}–{num(hi,1)}" if finite(lo) and finite(hi) else "실패"
            rows.append([label,link,r["query"],span("gt"),span(ref_id),span(vs),pts(r[diff])])
    return table(["효과","영상","query","GT 초","비교 전","비교 후","Δ점"],rows) if rows else "비교 가능한 점수 변화가 없다."


def _policy_story(z):
    rows = [r for r in z["tables"]["wide"] if finite(r["E_V"])]
    flips = [r for r in rows if r["E_decision"]!=r["V_decision"]]
    plus = [r for r in flips if r["E_decision"]==r["action"]]
    minus = [r for r in flips if r["E_decision"]=="B"]
    r = _p(z,"E_V")
    extra = next(a for a in z["tables"]["cost"] if a["label"]=="S+E − S+V")
    return (f"두 검증기의 선택이 달라진 영상은 {frac(len(flips),len(rows))}였다. "
            f"E가 V의 초기 답을 새 답으로 바꾼 경우는 {len(plus)}개, 새 답을 초기 답으로 되돌린 경우는 {len(minus)}개였다. "
            f"점수 기준으로 {r['gain']}개가 개선되고 {r['loss']}개가 악화됐다. "
            f"대조 채점에 query당 평균 {num(extra['mean_forwards'])}회 forward와 {num(extra['mean_seconds'],3)}초가 추가됐다.")


def _split_text(ctx):
    split = ctx["split"]
    test = split["test"]
    count = Counter(s.get("exposure","unknown") for s in test)
    n = sum(s.get("independent",False) for s in test)
    old = sum(s.get("prior96",False) for s in split["val"])
    overlap = "별도로 독립성을 확인한 영상은 없다." if not n else f"독립성을 확인한 {n}개 영상의 보조 결과도 부록에 실었다."
    return (f"**Charades-TimeLens 자체 분할**에서 영상당 query 하나를 고정했다. Train {len(split['train'])}개, "
            f"Val {len(split['val'])}개, Test {len(test)}개로 video ID와 원본 파일 SHA-256의 분할 간 중복은 0개다. "
            f"기존 pilot 96 중 적격 {old}개가 Val에 포함됐다. Test의 이전 노출 이력은 미사용 확인 {count['unused']}개, "
            f"전체 집계만 {count['aggregate_only']}개, 이력 미확인 {count['unknown']}개, 과거 탐색 {count['exploratory']}개다. "
            f"{overlap} 이번 결과는 새 분할의 holdout에 한정된다. 공개 자료 일부를 학습에 사용했으므로 전체 벤치마크 공식 점수와 직접 비교할 수 없다.")


def _confidence_appendix(z,measure,out):
    rec = z["conf"]["by"][measure]
    f = z["figures"]
    title = z["scope"].title()+" · "+NAMES[measure]
    return [
        "### "+title,
        f"유효 B와 지표가 함께 있는 {rec['n']}개 중 B·U 공통 {rec['paired']}개가 주 회귀에 들어갔다. "
        f"유효한 B에서 이 지표만 결측인 경우는 {rec['missing']}개다. {support(rec)}",
        group_table(rec),group_effects(rec),transition_table(rec),
        "각 칸은 n / 실제 평균 I0(0–1) / 평균 ΔU(점) 순이다. †는 1–9개, NA는 관측값이 없는 칸이다.",
        cross(rec),model_table(rec["models"]),
        *[diagram(f,out,measure+"_"+key,title+" · "+name) for key,name in (
            ("quintiles","분위별 개선량"),("heatmap","초기 tIoU 층별 개선량"),("coefficients","통제 전후 계수"))]]


def _learning(ctx):
    tr = ctx["curves"]["sft"]
    rows = ctx["curves"]["curves"]
    return [
        table(["epoch","누적 update","노출","CE 평균","gradient norm","checkpointing","학습 초","peak GiB"],[
            [r["epoch"],r["step"],r["exposures"],num(r["mean_loss"],5),num(r["mean_grad_norm"],4),
             r["checkpointed"],num(r["seconds"],1),num(r["peak_gib"])] for r in tr]),
        table(["Val 조건","epoch","n","mIoU 점","R@0.5 %","R@0.7 %","생성 실패"],[
            [METHODS[r["module"]],r["epoch"],r["n"],pts(r["miou"],False),pts(r["r05"],False),pts(r["r07"],False),r["failed"]]
            for r in sorted(rows,key=lambda x:(x["epoch"],x["module"]))])]


def _accounting(ctx):
    g = ctx["greedy"]
    extra = ctx["test"]["tables"]["cost"][-1]
    s,v = ctx["study"]["selector_summary"],ctx["study"]["verifier_summary"]
    split = ctx["split"]
    stats = split.get("stats",{})
    history = stats.get("test_history",Counter(key for r in split["test"] for key in r.get("history",[])))
    blocks = [
       "## 표본과 학습",
       _split_text(ctx)]
    if stats:
        blocks.append(f"원본 query {stats.get('source_queries','NA')}개, 영상 {stats.get('source_videos','NA')}개에서 "
                      f"적격 그룹 {stats.get('eligible','NA')}개, 제외 {stats.get('excluded','NA')}개였다. "
                      f"기존 pilot 96 중 제외된 영상은 {stats.get('prior96_excluded','NA')}개다. "
                      f"이전 학습·개별 검토로 Test에 넣을 수 없는 영상과의 중복은 {stats.get('test_prohibited_overlap','NA')}개다.")
    if history:
        blocks.extend(["아래는 이전 기록별 중복 영상 수다. 한 영상이 여러 기록에 나타날 수 있다.",
                       table(["이전 기록","Test 중복"],[[k,x] for k,x in sorted(history.items())])])
    blocks.extend([
        f"S는 Train {s['complete_train']}개를 사용했고 보상 다섯 개가 모두 같은 {s['tied_rewards']}개도 유지했다. "
        f"전체 S의 update는 {s['updates']}회다. 검증기 학습 행동은 4개 fold에서 자기 영상을 빼고 학습한 S가 정했다. "
        f"V와 E의 공통 회귀 표본은 {v['eligible']}개다. 초기 답 대비 새 답이 개선된 경우 {v['improved']}개, "
        f"동률 {v['tied']}개, 악화 {v['harmed']}개다. 규칙으로 결정된 경우는 {v.get('deterministic','NA')}개, "
        f"공통 특징 결측은 {v.get('common_missing',0)}개다. 각 검증기는 {v['updates']}회 갱신했다.",
        "GT-SFT는 4개 query의 전체 응답과 EOS에 대한 평균 CE로 한 번 갱신했다. 표의 CE와 gradient norm은 update 평균, "
        "checkpointing은 메모리를 줄이기 위해 activation을 다시 계산한 update 수다. peak는 최대 할당 메모리다.",
        *_learning(ctx),
        "## 전체 생성 비용과 선택한 경로의 비용",
        f"Train 고정 6조건, Val 원본 7조건과 GT-SFT 6조건, Test 원본 7조건과 GT-SFT 2조건을 합쳐 "
        f"기본 greedy 응답 {ctx['total']:,}/{ctx['target']:,}개를 집계했다. Test의 지역 Pₐ 진단 생성 {extra['n']}개가 추가된다. "
        "U를 선택하면 P를 재사용한다. 각 캐시의 원래 생성 시점 비용을 한 번씩 합산했다. 재사용한 응답은 이번 실행에서 다시 계산할 필요가 없으므로 실제 경과 시간과 차이가 난다. 추가 고정 채점, 학습, smoke test, 재시도는 제외했다.",
        table(["분할","응답","입력 token","생성 token","forward","초","peak GiB"],[
            [r["label"],r["n"],int(r["input_tokens"]),int(r["output_tokens"]),int(r["forwards"]),num(r["seconds"]),num(r["peak_gib"])] for r in g]),
        "다음 경로별 값은 영상당 평균이고 peak만 최대 GiB다. B·U·P·L 및 GT-SFT는 해당 입력으로 한 번 생성한다. "
        "B → U는 B를 먼저 만든 다음 U로 다시 생성하는 비용이다. S는 B와 선택한 행동의 생성, S+V는 두 답 교차 채점, "
        "S+E는 Pₐ에서의 두 답 채점까지 누적한다. 차이 행은 해당 연산만 분리했고 peak는 차감하지 않았다. "
        "새 화상은 추가로 확보한 고유 원본 프레임 수다. P와 Pₐ의 복제는 0장이다.",
        "입력 token에는 시각·시간·prompt가 포함된다. 생성 token당 forward 한 번, 고정 후보 채점당 한 번으로 계산했다. "
        "채점 token은 teacher forcing에서 입력에 붙인 후보 prefix 길이의 합이다. 시간은 동기화한 모델 계산 구간의 wall time이며 "
        "영상 전처리와 정책 MLP 실행 등을 포함한 서비스 지연시간과 다를 수 있다."])
    if not v.get("trainable",True):
        blocks.insert(3,"학습 가능한 비교가 없어 V·E 회귀를 적합하지 못했다. Val의 반복 값은 고정 규칙만 반영한다.")
    return blocks


def documents(ctx):
    run,out = ctx["run"],ctx["out"]
    v,t = ctx["val"],ctx["test"]
    c = t["conf"]["by"]["confidence"]
    cv = v["conf"]["by"]["confidence"]
    inter = _p(t,"interaction")
    raw = t["conf"]["counts"]
    alt = t["conf"]["by"]["c_int"]["models"][2]
    diff = _p(t,"E_E_shuffle")
    dup = _p(t,"S_Pa")
    body = [
        f"# TimeLens 추가 관찰 · pilot {t['n']} query",
        _intro(t),
        _split_text(ctx),
        "## Test · 조건별 성능",
        "B는 초기 2 FPS, U는 균등 추가, P는 U의 추가 위치에 B 화상 복제, L1–L4는 시간순 사분구간별 추가다. "
        "GT-SFT는 독립 LoRA의 5 epoch 결과다. S는 동결한 원본에서 U 또는 L1–L4 한 곳을 고르고 새 답을 쓴다. "
        "S+V와 S+E는 같은 두 답 중 하나를 고른다. E는 복제 입력의 대조 점수까지 사용한다.",
        _performance(t),
        "mIoU는 초 단위 교집합 길이를 합집합 길이로 나눈 tIoU의 평균 × 100이다. R@τ는 tIoU ≥ τ인 비율(%)이다. "
        "교정은 B < 0.5에서 최종 ≥ 0.5, 훼손은 반대이며 각각 공통 표본의 B에서 기준에 미달한 영상 수와 기준을 충족한 영상 수를 분모로 쓴다. "
        "parse 실패는 파서가 구간을 얻지 못한 비율이다. EOS 미도달, parse 실패, 무효 구간은 0점이다. 기술 결측은 비교에서 제외한다.",
        "## 같은 영상에서 비교한 효과",
        diagram(t["figures"],out,"paired_effects","Test 조건별 점수 차이"),
        _differences(t),
        f"추가 관찰과 GT-SFT의 상호작용은 [GT-SFT(U) − GT-SFT(B)] − [U − B]로 **{ci(inter,'delta')}**점이다. "
        f"양수일수록 GT-SFT 뒤 추가 관찰의 효과가 커진다. {evidence(inter,'delta')} "
        "교정 수에서 훼손 수를 뺀 뒤 공통 n으로 나눈 값이 R@0.5 차이와 같은지 검산했다. "
        "두 답 사후 최선은 GT로 max(B, S)를 택한 진단치다.",
        "## 초기 confidence와 추가 관찰",
        f"Test에서 B가 유효한 {raw['valid_B']}개 중 Top-30 confidence를 얻은 {c['n']}개를 순위화했다. "
        f"그중 B·U 공통 {c['paired']}개로 회귀했다. 유효한 I0 = 0과 후속 생성 실패도 남겼다.",
        group_table(c),
        diagram(t["figures"],out,"confidence_quintiles","Test 분위별 점수 차이"),
        model_table(c["models"][:3]),
        f"Q1에서 Q5로 갈수록 confidence가 높다. M0는 통제 전, M1은 초기 점수 I0를 구간별 선형 함수로 통제하고 "
        f"M2는 영상 길이의 자연로그까지 통제했다. 대체 지표 C_int의 M2 추정은 {ci(alt,'beta')}점이다. {support(c)} "
        "시작점이 좋은 영상에는 개선 여지가 작고, 초기 오차가 ΔU에도 들어가므로 단순 분위 차이를 원인으로 해석할 수 없다.",
        diagram(t["figures"],out,"confidence_heatmap","Test 초기 tIoU와 confidence 교차표"),
        diagram(t["figures"],out,"confidence_coefficients","Test 회귀 계수"),
        "## 관찰 위치와 답 선택",
        _actions(t),
        "조건별로 선택되는 영상 구성이 다르다. 행동별 평균 차이는 같은 영상을 무작위로 각 위치에 배정한 효과로 해석할 수 없다.",
        _decisions(t),
        "B가 맞고 S가 틀렸을 때 최종 예측이 기준을 충족하면 위험 중 보호, B가 틀리고 S가 맞았는데 최종 오답이면 놓친 교정이다. "
        "새 답 채택률은 B·S·최종 점수가 모두 있는 영상 중 선택한 행동의 답을 쓴 비율이다.",
        _policy_story(t),
        f"같은 E의 대조 점수 v만 영상 간 순열화한 조건과의 차이는 {ci(diff,'delta')}점이고, "
        f"선택 위치의 실화상과 복제 화상에서 각각 생성한 답의 차이(S − Pₐ)는 {ci(dup,'delta')}점이다. "
        "복제 화상에는 표시 시각과 장면 시각이 어긋나는 부작용이 있다. U − P나 S − Pₐ만으로 모델의 영상 근거 사용을 확정할 수 없다.",
        "## Test · 변화가 큰 query",
        "각 비교에서 개선과 악화 폭이 가장 큰 사례를 하나씩 골랐다. 동률은 sample key 순으로 풀었다. "
        "구간은 초 단위 예측이며 링크에서 같은 영상과 두 답을 확인할 수 있다. 사례의 빈도는 위 전체 분포로 판단해야 한다.",
        _examples(t),
        f"## Val · pilot {v['n']} query",
        f"Val은 구현과 학습 경과를 보는 예비 표본이다. 균등 추가 효과는 {ci(_p(v,'U_B'),'delta')}점, "
        f"M2의 confidence 계수는 {ci(cv['models'][2],'beta')}점이다. Val과 Test의 순위·점수를 따로 계산했다. "
        "Val 성능에 관계없이 5 epoch를 사용했다.",
        _performance(v),
        diagram(v["figures"],out,"learning_curve","Val 성능과 Train 손실"),
        "## 해석 범위와 재현",
        "각 분할에서 영상 하나에 속한 모든 조건을 함께 복원추출했다. seed 42로 2,000회 반복한 percentile 95% 구간이며 "
        "분위와 순위는 고정하고 회귀만 매번 다시 적합했다. 한 학습 seed에서의 영상 간 불확실성을 나타낸다. "
        "반복 학습 변동이나 다중 비교를 반영하지 않았다. 두 프레임의 쌍 내부 간격도 B와 추가 관찰에서 다르다.",
        "[부록 · 비용, 실패, 학습, 민감도 분석](APPENDIX.md) · [설정·실행·재현 명령](SPECIFICATION.md) · "
        +ref(run/"metrics/test/wide.csv",out,"Test query별 CSV")+" · "+ref(run/"metrics/val/wide.csv",out,"Val query별 CSV"),
    ]
    appendix = [
        f"# TimeLens 추가 관찰 · pilot {t['n']} query 부록",
        "[주 보고서](REPORT.md) · [실행 명세](SPECIFICATION.md)",
        *_accounting(ctx),
    ]
    for z in (v,t):
        appendix.extend(["### "+z["scope"].title()+" · 경로별 연산량",_costs(z)])
    appendix.extend([
       "## 지표와 공통 분모",
       "원자료의 tIoU는 0–1이며 반올림하거나 영상 끝으로 잘라내지 않았다. mIoU와 차이는 100배 한 점수로, "
       "정확도 차이는 %p로 썼다. 개별 차이는 −1–1이고 두 차이의 차이인 상호작용은 −2–2다. "
       "개선·악화는 원자료 차이가 ±10⁻¹⁰을 넘을 때로 집계했다. 분모가 0이면 NA다. "
       "생성 실패는 0점으로 남기고 복구 불가능한 파일·메모리 오류 또는 공통 채점에 필요한 특징 결측은 해당 비교에서 제외한다.",
       "B에서 시작·종료 정수부의 각 token에 대해 raw top-30 logits을 다시 정규화해 자연로그 entropy H₃₀을 구한다. "
       "주 지표는 이 token 전체에 대한 min(1 − H₃₀ / ln 30)이다. C_int는 전 어휘 FP32 entropy를 경계별로 평균한 Hs와 He에서 "
       "1 / ((Hs + He)/2 + 10⁻⁸)로 구한다. 정수부 밖의 token을 제외하고 다자리 token은 한 번만 센다. "
       "각 지표를 독립적으로 순위화한다. 동률의 평균순위 r로 p = (r − 0.5)/n, Q = 1 + floor(5p), x = 2p − 1을 계산한다.",
       "M0는 ΔU = U − B를 상수와 x로 설명한다. M1은 I0, max(I0 − k, 0) 세 열(k = 0.3, 0.5, 0.7), "
       "I0가 정확히 0 또는 1인 두 지시변수를 더한다. M2는 log(D)를, M2+는 양쪽 정수부 자릿수와 log(GT 길이 / D)를 더한다. "
       "Q25·Q75 예측은 다른 공변량을 실제 값에 두고 p만 0.25·0.75로 바꾼 예측의 평균이다. "
       "두 예측의 차이가 x 계수다. 음수이면 낮은 confidence에서 개선량이 크다. 상수열은 제거하고 x가 식별되지 않는 반복은 구간에서 제외한다.",
       "지역 평균·최선·범위는 L1–L4가 모두 있는 영상에서 계산한다. 지역 최선은 GT를 보고 고른 진단치다. "
       "네 점수 중 최댓값과 최솟값의 차이는 위치 민감도다. 분위별 보조 비교의 괄호는 공통 n이다. "
       "표의 각 95% 구간은 영상 단위 paired bootstrap 2,000회에서 얻었다.",
       "V와 E는 같은 선택, 고정 후보 token과 입력을 사용한다. m(X)는 새 답과 초기 답의 정수부 평균 log-probability 차이다. "
       "시작과 끝을 같은 비중으로 합친다. v = m(Xa) − m(Pₐ)가 양수이면 복제 조건에 비해 실제 화상이 새 답을 더 지지한다. "
       "E는 Train에서 표준화한 v를 사용하고 V는 그 자리에 0을 넣는다. 두 모델은 각각 예측한 ΔtIoU가 양수인 경우에만 새 답을 쓴다. "
       "한 답만 유효하면 그 답을 쓰고 두 구간이 같으면 초기 답을 유지한다. 둘 다 실패하면 0점이다."])
    for z in (v,t):
        stats = z["conf"]["counts"]
        diag = [r for r in z["tables"]["performance"] if r["method"] in ("Pa","oracle","E_shuffle")]
        appendix.extend([
            f"## {z['scope'].title()} · pilot {z['n']} query",
            f"원본 7조건 응답 {stats['generations']}개, 기술 결측 {stats['technical_missing']}개다. "
            f"주석이 영상 끝을 넘은 query는 {stats['gt_over']}개이며 원래 경계를 유지했다. "
            f"유효한 B {stats['valid_B']}개 중 초기 점수가 0인 경우는 {stats['i0_zero']}개다.",
            _performance(z,True),
            "답 선택 사유별 영상 수는 다음과 같다. unavailable은 두 후보를 공통으로 채점할 수 없는 경우다. "
            "같은 구간이나 한쪽 또는 양쪽 생성 실패로 결정한 경우는 분모에 유지했다.",
            table(["답 선택 사유","영상 수"],[[k,n] for k,n in sorted(z["info"]["reasons"].items())]),
            _diagnostic(z),
            table(["정책 외 진단","n","mIoU 점 [95%]","R@0.3 %","R@0.5 %","R@0.7 %"],[
                [r["label"],r["miou_n"],ci(r,"miou",False),pts(r["r03"],False),pts(r["r05"],False),pts(r["r07"],False)] for r in diag]),
            "Val의 지역 Pₐ 답과 순열화는 설계상 별도 생성·평가하지 않았다. 답 선택 전 Pₐ 고정 채점은 수행했다." if z is v else
            "Test의 Pₐ는 행동과 답을 저장한 뒤 진단에만 사용했다. E의 v 셔플은 seed 42로 후보와 가중치를 유지하고 영상 간 v만 교환했다."])
        if z is v:
            appendix.extend([_differences(z),diagram(z["figures"],out,"paired_effects","Val 조건별 점수 차이"),_actions(z),_decisions(z)])
        if "independent_paired" in z["tables"]:
            appendix.extend(["### 이전 사용 이력이 없는 영상",_differences(dict(tables=dict(paired=z["tables"]["independent_paired"])))])
        for m in MEASURES:
            appendix.extend(_confidence_appendix(z,m,out))
        md = run/"metrics"/z["scope"]
        appendix.append(" · ".join(ref(md/(name+".csv"),out,title) for name,title in (
            ("performance","전체 지표"),("paired","대응 차이"),("actions","행동"),("cost","비용"),("wide","query별 결과"),
            ("confidence/models","회귀"),("confidence/cells","5×5 셀"))))
    return "\n\n".join(body)+"\n","\n\n".join(appendix)+"\n"
