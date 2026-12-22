"""Analyze frozen ablation decisions without loading models, future actions or GT-based alternatives."""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np

from confidence_analysis import (DRAWS,SEED,NAN,MEASURES,array,boot_weights,check,clean,describe,finite,
                                 number,ranks,regress,save_csv,save_text,stratum,transition)
from confidence_text import ci,frac,num,pts,table,ref,evidence

METHODS = ("B","U","S","V","E")
LABEL = {"B":"B","U":"U","S":"S","V":"S+V","E":"S+E","E_shuffle":"S+E (v 셔플)",
         "Pa":"Pa","oracle":"사후 최선"}
ACTIONS = ("U","L1","L2","L3","L4")
GATES = ("V","E","E_shuffle")
PAIRS = (("E","V"),("V","S"),("S","U"),("E","E_shuffle"),("S","Pa"),
         ("oracle","S"),("oracle","E"),("U","B"),("S","B"),("V","B"),("E","B"))
COSTS = ("seconds","forwards","input_tokens","output_tokens","teacher_tokens")
PRIMARY = ("E_V","V_S","S_U")


def load_rows(path):
    with path.open(encoding="utf-8") as fp:
        return [json.loads(s) for s in fp if s.strip()]


def verify(record):
    k = record["sample_key"]
    action = record["action"]
    check(action in ACTIONS,f"invalid action {k}")
    ids = [record["candidate_sha256"][name] for name in ("S","V","E")]
    check(all(ids) and len(set(ids))==1,f"changed selected frame, input or candidate tokens {k}")
    check(action==record["decision"].get("action",action),f"selection changed for {k}")
    if finite(record.get("v")) and finite(record.get("mp")):
        check(math.isclose(record["v"],record["ma"]-record["mp"],abs_tol=1e-8),f"v mismatch {k}")
    score,failure = record["scores"],record["failures"]
    for key in (*METHODS,"Pa","E_shuffle"):
        v = score.get(key)
        if v is not None:
            check(finite(v) and 0<=v<=1,f"invalid score {k}/{key}")
            check(key in failure and (not failure[key] or v==0.),f"failed output must score zero {k}/{key}")
    if action=="U" and all(finite(score.get(m)) for m in ("U","S")):
        check(score["U"]==score["S"] and failure["U"]==failure["S"],f"U and selected U differ for {k}")
    for g in GATES:
        if not finite(score.get(g)):
            continue
        choice = record["decision"][g]
        check(choice in ("B",action),f"choice outside fixed pair {k}/{g}")
        ref_key = "B" if choice=="B" else "S"
        check(score.get(ref_key)==score[g] and failure[ref_key]==failure[g],f"wrong final candidate {k}/{g}")
        if failure.get("B") and not failure.get("S") and finite(score.get("S")):
            check(choice==action, f"failed B chosen despite valid action {k}/{g}")
        if failure.get("S") and not failure.get("B") and finite(score.get("B")):
            check(choice=="B",f"failed action chosen despite valid B {k}/{g}")


def assemble(decisions,split):
    cohort = split["test"]
    meta = {x["sample_key"]:x for x in cohort}
    check(len(meta)==len(cohort)==len({x["video_id"] for x in cohort}),"test must be one query per video")
    saved = {r["sample_key"]:r for r in decisions}
    check(len(saved)==len(decisions) and saved.keys()<=meta.keys(),"duplicate or out-of-split decision")
    data = []
    for key,s in meta.items():
        r = saved.get(key)
        if r is None:
            continue
        verify(r)
        check(s["video_id"]==r["video_id"] and s["query"]==r["query"] and
              r["gt"]==s["span"][0],"evaluation split changed for "+key)
        gt = r["gt"]
        a = dict(sample_key=key,video_id=r["video_id"],query=r["query"],gt_start=gt[0],gt_end=gt[1],
                 D=r["duration"],gt_length=gt[1]-gt[0],n0=r["n0"],nadd=r["nadd"],action=r["action"],
                 start_digits=number(r.get("start_digits")),end_digits=number(r.get("end_digits")),
                 m0=number(r.get("m0")),ma=number(r.get("ma")),mp=number(r.get("mp")),v=number(r.get("v")),
                 reason=r.get("decision",{}).get("reason"))
        for method in (*METHODS,"E_shuffle","Pa"):
            a[method] = number(r["scores"].get(method))
            a[method+"_failure"] = r["failures"].get(method)
        for m in GATES:
            a[m+"_decision"] = r["decision"].get(m)
        a["oracle"] = max(a["B"],a["S"]) if finite(a["B"]) and finite(a["S"]) else NAN
        a["I0"] = a["B"]
        a["stratum"] = stratum(a["B"]) if not a["B_failure"] else None
        for k in MEASURES:
            a[k] = number(r.get(k)) if a["stratum"] is not None else NAN
        for left,right in PAIRS:
            a[left+"_"+right]=a[left]-a[right]
        data.append(a)
    check(data,"no pilot decisions available")
    for k in MEASURES:
        for a,(p,q) in zip(data,ranks([v[k] for v in data])):
            a[k+"_p"],a[k+"_q"] = p,q
    return data,saved,[k for k in meta if k not in saved]


def compare(data,w):
    effects = []
    for a,b in PAIRS:
        name = a+"_"+b
        y = array(data,name)
        row = dict(name=name,label=f"{LABEL[a]} − {LABEL[b]}",
                   gain=int(np.sum(y>1e-10)),loss=int(np.sum(y< -1e-10)),tie=int(np.sum(np.abs(y)<=1e-10)))
        describe(row,"delta",y,w)
        check(row["delta_n"]==sum(row[k] for k in ("gain","loss","tie")),"paired difference denominator")
        effects.append(row)
    return effects


def method_metrics(data,w,n):
    out = []
    for k in (*METHODS,"E_shuffle","Pa","oracle"):
        score = array(data,k)
        valid = np.isfinite(score)
        entry = dict(method=k,label=LABEL[k],technical_missing=int(n-valid.sum()))
        describe(entry,"miou",score,w)
        for t in (.5,.7):
            describe(entry,"r0"+str(int(10*t)),np.where(valid,score>=t,NAN),w)
        if k!="oracle":
            failures = [v[k+"_failure"] for v in data if finite(v[k])]
            entry.update(parse_failed=failures.count("parse"),failed=sum(bool(f) for f in failures),
                         truncated=failures.count("truncated"),nonpositive=failures.count("nonpositive"))
        entry.update(transition(array(data,"B"),score,w))
        out.append(entry)
    return out


def decisions_metrics(data):
    summary = []
    for key in GATES:
        keep = [r for r in data if all(finite(r[c]) for c in ("B","S",key))]
        good = [r for r in keep if r["B"]>=.5]
        threatening = [r for r in good if r["S"]<.5]
        opportunity = [r for r in keep if r["B"]<.5<=r["S"]]
        summary.append(dict(method=key,label=LABEL[key],n=len(keep),
             accepted=sum(r[key+"_decision"]==r["action"] for r in keep),
             initial_hits=len(good),preserved=sum(r[key]>=.5 for r in good),
             kept_initial=sum(r[key+"_decision"]=="B" for r in good),
             threatened=len(threatening),protected=sum(r[key]>=.5 for r in threatening),
             opportunities=len(opportunity),missed=sum(r[key]<.5 for r in opportunity)))
    return summary


def costs(data,saved):
    by = {}
    rows = []
    for m in (*METHODS,"Pa"):
        by[m] = {}
        for r in data:
            item = saved[r["sample_key"]]["cost"].get(m)
            if item is None or not finite(r[m]):
                continue
            check(all(finite(item.get(k)) and item[k]>=0 for k in ("seconds","peak_gib","input_tokens","output_tokens","forwards")),
                  f"invalid compute record for {r['sample_key']}/{m}")
            cost = {k:item.get(k,0) for k in (*COSTS,"peak_gib")}
            cost["new_frames"] = 0 if m in ("B","Pa") else r["nadd"]
            by[m][r["sample_key"]] = cost
        items = list(by[m].values())
        n = len(items)
        row = dict(method=m,label=LABEL[m],n=n,peak_gib=max((x["peak_gib"] for x in items),default=NAN))
        for attr in (*COSTS,"new_frames"):
            row[attr] = sum(x[attr] for x in items) if n else NAN
            row["mean_"+attr] = row[attr]/n if n else NAN
        rows.append(row)
    both = sorted(by["E"].keys() & by["V"].keys())
    extra = dict(method="E_minus_V",label="S+E − S+V",n=len(both),peak_gib=NAN)
    for k in (*COSTS,"new_frames"):
        extra[k] = math.fsum(by["E"][s][k]-by["V"][s][k] for s in both) if both else NAN
        extra["mean_"+k] = extra[k]/len(both) if both else NAN
    rows.append(extra)
    return rows


def conditional(data,w):
    groups,by_stratum,models = [],[],[]
    for key in MEASURES:
        q = array(data,key+"_q")
        initial = array(data,"I0")
        buckets = array(data,"stratum")
        for j in range(1,6):
            use = q==j
            a = array(data,key)[use]
            row = dict(measure=key,q=j,n=int(use.sum()),low=float(min(a,default=NAN)),high=float(max(a,default=NAN)))
            for k in (*METHODS,*PRIMARY):
                describe(row,k,np.where(use,array(data,k),NAN),w)
            groups.append(row)
            for h in range(5):
                mask = use & (buckets==h)
                z = dict(measure=key,q=j,stratum=h,n=int(mask.sum()),sparse=bool(0<mask.sum()<10))
                describe(z,"B",np.where(mask,initial,NAN),w)
                for k in PRIMARY:
                    describe(z,k,np.where(mask,array(data,k),NAN),w)
                by_stratum.append(z)
        specs = [(model,outcome) for outcome in PRIMARY for model in ("M0","M1","M2","M2+")]
        models.extend(regress(data,key,w,specs))
    return groups,by_stratum,models


def development(dev,split):
    val = {r["sample_key"] for r in split["val"]}
    index = set()
    choices = {}
    for r in dev:
        key = (r["module"],r["epoch"],r["sample_key"])
        check(key not in index and key[2] in val and key[0] in ("S","V","E") and key[1] in range(1,6),
              f"unexpected Dev row {key}")
        index.add(key)
        check(0<=r["iou"]<=1 and (not r["failure"] or r["iou"]==0.),f"bad Dev score {key}")
        if r["module"]!="S":
            check(choices.setdefault(r["sample_key"],r["action"])==r["action"],"V/E Dev actions differ")
    table_rows = []
    for module in ("S","V","E"):
        for epoch in range(1,6):
            subset = [r for r in dev if r["module"]==module and r["epoch"]==epoch]
            n = len(subset)
            table_rows.append(dict(module=module,epoch=epoch,n=n,missing=len(val)-n,
                 miou=float(np.mean([r["iou"] for r in subset])) if n else NAN,
                 recalled05=sum(r["iou"]>=.5 for r in subset),recalled07=sum(r["iou"]>=.7 for r in subset),
                 failed=sum(bool(r["failure"]) for r in subset),
                 **{k:sum(r["action"]==k for r in subset) for k in ACTIONS}))
    return table_rows


def report_plot(run,effects):
    from confidence_figures import canvas,style,txt,interval,xlim,INK,MUTED,TEAL,BLUE
    import matplotlib as mpl
    show = [effects[i] for i in (0,1,2,3,4,5)]
    fig = canvas(6.4,"관찰 위치와 답 선택에 따른 점수 차이",
                 "각 점은 같은 영상의 tIoU 차이 평균 × 100이다. 가로선은 영상 단위 paired bootstrap 95% 구간이다.",
                 {"paired":show[0]["delta_n"]},"주 비교")
    bottom,h = .16,.61
    ax = fig.add_axes([.312,bottom,.355,h])
    style(ax,len(show),xlim(show,"delta"))
    for i,r in enumerate(show):
        y = bottom+h*(len(show)-i-.5)/len(show)
        col = TEAL if i==0 else BLUE
        txt(fig,.04,y,r["label"],11,col,bold=(i==0))
        interval(ax,r,"delta",i,col,"s" if i==0 else "o",hollow=i!=0)
        txt(fig,.963,y,ci(r,"delta"),10.7,INK,"right",i==0)
    txt(fig,.035,.048,"양수일 때 앞의 조건이 더 높다. Pa는 선택 위치의 복제 대조이며 사후 최선은 B와 S 중 GT로 고른 결과다.",9.3,MUTED)
    base = run/"figures"
    base.mkdir(exist_ok=True,parents=True)
    with mpl.rc_context({"pdf.fonttype":42}):
        for ext in ("png","pdf"):
            dst = base/f"paired_effects.{ext}"
            tmp = dst.with_name(f".{dst.name}.{os.getpid()}.tmp")
            fig.savefig(tmp,format=ext,dpi=190,metadata={"CreationDate":None} if ext=="pdf" else None)
            tmp.replace(dst)
    fig.clear()


def split_check(split):
    seen_ids,seen_hashes,seen_keys = set(),set(),set()
    for role in ("train","val","test"):
        for s in split[role]:
            key,video = s["sample_key"],s["video_id"]
            check(video not in seen_ids and key not in seen_keys,f"duplicate split ID {role}/{video}")
            seen_ids.add(video)
            seen_keys.add(key)
            if s.get("source_sha256"):
                check(s["source_sha256"] not in seen_hashes,f"duplicate split media {role}/{video}")
                seen_hashes.add(s["source_sha256"])
    return len(seen_hashes)


def wide_example(data):
    rows = []
    for name,sign in (("개선",1),("악화",-1)):
        pool = [r for r in data if finite(r["E_V"]) and r["E_V"]*sign>1e-10]
        for r in sorted(pool,key=lambda a:(-sign*a["E_V"],a["sample_key"]))[:3]:
            rows.append([name,r["video_id"],r["query"],r["action"],num(r["v"],4,True),
                         r["V_decision"],r["E_decision"],num(r["B"],3),num(r["S"],3),pts(r["E_V"])])
    return table(["방향","영상","query","행동","v","V 선택","E 선택","B tIoU","S tIoU","Δ점"],rows) if rows else "두 조건의 점수가 달라진 사례가 없다."


def draft(run,out,split,study,data,missing,tables):
    n = len(split["test"])
    sel,ver = study["selector_summary"],study["verifier_summary"]
    metrics,paired,cost,decision = (tables[k] for k in ("performance","paired","cost","decisions"))
    p = {r["name"]:r for r in paired}
    m = {r["method"]:r for r in metrics}
    primary = p["E_V"]
    extra = cost[-1]
    trained = ver.get("trainable",True)
    m2 = next(r for r in tables["models"] if r["measure"]=="confidence" and r["model"]=="M2" and r["outcome"]=="E_V")
    diff_choices = [r for r in data if finite(r["E_V"]) and r["E_decision"]!=r["V_decision"]]
    heading = (f"**주 비교 S+E − S+V는 {ci(primary,'delta')}점**이었다. {evidence(primary,'delta')} "
        f"같은 {primary['delta_n']}개 영상 중 두 방법이 다른 답을 고른 경우는 {len(diff_choices)}개다. "
        f"점수가 오른 영상은 {primary['gain']}개, 낮아진 영상은 {primary['loss']}개였다."
        if trained else "검증기를 학습할 수 있는 Train 쌍이 없었다. 아래 V와 E는 결정 규칙 또는 기본값만 적용한 결과다.")
    pilot = [
        f"# VTG · 관찰 위치 선택과 답 검증 · Charades-TimeLens pilot {n} query",
        heading,
        f"관찰 위치를 학습한 효과 S − U는 {ci(p['S_U'],'delta')}점, "
        f"기존 답을 유지할 선택권과 비교기를 함께 도입한 S+V − S는 {ci(p['V_S'],'delta')}점이다. "
        "점수는 tIoU × 100이며 대괄호는 같은 영상 쌍의 95% 구간이다. 정답률 변화는 %p로 표시한다.",
        "B는 초기 2 FPS 답, U는 전역에 균등하게 추가한 뒤의 답, S는 학습한 선택기가 고른 전역 또는 한 사분구간을 "
        "추가 관찰한 뒤의 답이다. V와 E는 같은 B와 S의 답 중 하나만 고른다. V는 후보와 모델의 상대적 선호를, "
        "E는 여기에 같은 시각에서 신규 화상과 복제 화상 사이의 선호 차이 v를 추가한다.",
        "## 고정 평가 표본",
        table(["조건","실행 / 계획","mIoU","R@0.5 %","R@0.7 %","파싱 실패","전체 실패","교정 / B 오답","훼손 / B 정답"],[
            [x["label"],f"{x['miou_n']}/{n}",pts(x["miou"],False),pts(x["r05"],False),pts(x["r07"],False),
             frac(x["parse_failed"],x["miou_n"]),frac(x["failed"],x["miou_n"]),
             frac(x["corrected"],x["misses"]) if x["method"]!="B" else "—",
             frac(x["harmed"],x["hits"]) if x["method"]!="B" else "—"] for x in metrics[:5]]),
        "tIoU는 예측과 GT의 시간 교집합 길이 ÷ 합집합 길이다. 반올림과 clipping을 하지 않는다. "
        "mIoU는 실행된 모든 query의 평균 tIoU × 100이다. R@τ는 tIoU≥τ인 query 비율이다. "
        "파싱 실패는 EOS 뒤 구간을 추출하지 못한 경우다. 전체 실패에는 EOS 미도달과 비정상 구간도 포함하며 모두 0점이다. "
        "조건별 기술 결측은 분모에서 뺐다. 교정은 B의 오답이 0.5 이상이 된 경우, 훼손은 B 정답이 0.5 미만으로 떨어진 경우다.",
        "## 같은 영상에서의 차이",
        table(["비교","공통 n","평균 차이 [95% 구간]","개선 / 동률 / 악화","빈 반복"],[
            [v["label"],v["delta_n"],ci(v,"delta"),f"{v['gain']} / {v['tie']} / {v['loss']}",v["delta_invalid"]] for v in paired]),
        f"각 행은 앞 조건에서 뒤 조건을 뺀 영상별 tIoU 차이의 평균이다. 영상당 한 query이며 seed {SEED}로 "
        f"영상 ID를 한 묶음씩 {DRAWS:,}회 복원 추출했다. 같은 영상의 모든 조건을 함께 고르고 유효한 반복의 "
        "2.5·97.5 백분위수를 구했다. |차이|≤10⁻¹⁰은 동률이다. 한 seed에서 얻은 구간은 재학습 변동을 반영하지 않는다.",
        ref(run/"figures/paired_effects.png",out,"관찰 위치와 답 선택의 평균 차이",True),
        ref(run/"figures/paired_effects.pdf",out,"인쇄용 PDF"),
        "## 어느 위치를 고르고 언제 기존 답을 지켰는가",
        table(["S 행동","영상","선택률 %","평균 S − B","평균 S − U"],[
            [x["action"],x["n"],pts(x["rate"],False),pts(x["S_B"]),pts(x["S_U"])] for x in tables["actions"]]),
        "L1~L4는 시간순 사분구간이다. 선택률 분모는 행동이 기록된 영상이다. "
        "행동별 점수는 S가 그 위치를 고른 서로 다른 영상에서 관측했으므로 위치 자체의 우열을 비교할 수 없다.",
        table(["조건","공통 n","새 답 채택","B 정답 유지","S의 훼손 방지","교정 기회 놓침"],[
            [d["label"],d["n"],frac(d["accepted"],d["n"]),frac(d["preserved"],d["initial_hits"]),
             frac(d["protected"],d["threatened"]),frac(d["missed"],d["opportunities"])] for d in decision]),
        "새 답 채택은 선택한 행동의 답을 쓴 비율이며 유효한 답이 한 개뿐인 경우도 포함한다. "
        "정답 유지는 B 정답 중 최종 정답인 수다. 훼손 방지는 B 정답·S 오답에서 B를 유지한 수다. "
        "교정 기회 놓침은 B 오답·S 정답인데 최종 오답을 낸 수다. 기준은 tIoU 0.5이고 빈 분모는 NA다.",
        "## 새 화상의 기여와 두 후보를 고르는 효과",
        f"선택한 행동의 신규 화상을 쓴 S와 같은 위치에 B 화상을 복제한 Pa의 차이는 {ci(p['S_Pa'],'delta')}점이다. "
        "Pa의 greedy 답은 정책의 결정을 확정한 뒤에만 채점했다. 이 비교에는 복제한 내용과 시간 표기가 "
        "어긋나는 영향도 들어간다.",
        f"검증기 입력의 v만 영상 사이에서 섞은 경우에 비해 S+E의 차이는 {ci(p['E_E_shuffle'],'delta')}점이다. "
        "한 번의 셔플 대조로 영상 근거에 대한 인과적 의존성을 확인할 수 없다. E는 기존의 m(Xa)에 더해 "
        "복제 입력의 m(Pa)를 복원할 수 있는 정보를 받는다.",
        f"같은 영상에서 B와 S 중 GT로 더 높은 점수를 고른 사후 mIoU는 {pts(m['oracle']['miou'],False)}점이다. "
        f"사후 최선 − S는 {ci(p['oracle_S'],'delta')}점, 사후 최선 − S+E는 {ci(p['oracle_E'],'delta')}점이다. "
        "두 후보가 모두 틀린 경우 선택만으로 해결하기 어렵다. 이 상한에는 GT가 필요하므로 실사용 성능과 구분한다.",
        "## 관찰량과 연산 비용",
        table(["조건","n","평균 새 화상 수","평균 forward","시간 합계 초","응답당 초","최대 GiB"],[
            [r["label"],r["n"],num(r["mean_new_frames"],1),num(r["mean_forwards"]),num(r["seconds"]),
             num(r["mean_seconds"],3),num(r["peak_gib"])] for r in cost[:-1]]),
        "비용은 각 방법이 B부터 독립적으로 실행됐을 때 필요한 연산을 누적했다. 공통 연산이 여러 조건에 들어가므로 "
        "행끼리 합산하지 않는다. 시간은 GPU 동기화 후 측정한 경과 시간으로 CPU 영상 전처리와 PCA·MLP 비용은 별도다. "
        "최대 GiB는 해당 방법을 구성하는 연산의 최대 GPU 할당량이다.",
        f"E와 V는 새 화상 수가 같다. E의 추가 비용은 공통 {extra['n']}개에서 총 "
        f"{num(extra['forwards'],0)} forward, 입력 {num(extra['input_tokens'],0)} token, "
        f"고정 후보 {num(extra['teacher_tokens'],0)} token, {num(extra['seconds'])}초다. "
        f"평균 시간 차이는 영상당 {num(extra['mean_seconds'],4)}초다. Pa의 진단용 자유 생성은 E의 추론 비용에 넣지 않았다.",
        "## 초기 성능을 통제한 보조 점검",
        f"초기 confidence가 25백분위에서 75백분위로 높아질 때, 초기 tIoU와 log(D)가 같은 조건에서 "
        f"S+E − S+V가 얼마나 달라지는지 추정했다. M2 계수는 {ci(m2,'beta')}점이다. "
        "이 계수는 두 방식의 상대적 이득이 달라지는 정도이며 주 비교의 평균 차이와 구분한다.",
        "## 범위와 재현",
        f"Train {len(split['train'])}개, Dev {len(split['val'])}개, Pilot {n}개 query를 고정했다. "
        f"Pilot 결정이 없는 영상은 {len(missing)}개다. 학습한 모듈은 관찰 선택기와 두 비교기다. "
        "언어 모델은 동결했고 기존 구간 GT로 학습 보상을 계산했다. 주 결과는 마지막 5 epoch 모델로 고정했다.",
        f"Run ID `{study['run_id']}` · [학습 및 Dev·confidence별 수치](APPENDIX.md) · [실험 명세서와 재개 명령](SPECIFICATION.md)"]
    appendix = [
        f"# 부록 · 관찰 선택기와 답 검증 · pilot {n} query",
        "[핵심 보고서](REPORT.md) · [실험 명세서](SPECIFICATION.md)",
        "## 학습 자료와 평가 범위",
        f"S 학습에 필요한 다섯 행동의 보상을 확보한 Train 영상은 {sel['complete_train']}개, "
        f"제외는 {len(sel.get('excluded',[]))}개다. 보상이 모두 같은 영상 {sel.get('tied_rewards','NA')}개를 유지했다. "
        f"최종 S 학습은 {sel['updates']}회 업데이트했다. 네 fold에서 각자 제외된 영상의 행동을 생성해 검증기 학습에 썼다.",
        f"검증기 회귀 학습은 {ver['eligible']}개다. 개선 {ver['improved']}개, 동률 {ver['tied']}개, "
        f"악화 {ver['harmed']}개이며 각 검증기를 {ver['updates']}회 업데이트했다. "
        f"선택이 미리 결정되는 경우 {ver['deterministic']}개는 회귀 학습에서만 뺐다. "
        "개선과 악화는 선택한 새 답의 tIoU에서 기존 tIoU를 뺀 값의 부호로 판정했다.",
        ("개선 또는 악화 사례가 없어 단방향에 치우친 학습 자료다. 항상 B를 유지하거나 항상 S를 사용하는 방법과 비교해야 한다."
         if ver.get("one_sided") else "항상 B를 유지하거나 항상 S를 사용하는 두 비교 기준은 본문 표의 B와 S다."),
        f"Pilot의 S, V, E에서 행동과 두 후보의 문장, token ID, 입력 hash와 frame ID로 계산한 SHA-256이 같은지 "
        f"{len(data)}개 행에서 대조했다. V와 E의 최종 점수가 실제 선택된 후보의 점수와 같은지도 확인했다.",
        "Pilot 기술 결측 ID는 "+(", ".join(missing) if missing else "없음")+"이다. "
        "신규 화상 수는 B에 없던 원본 frame 수다. Pa는 기존 영상 화상을 복제하므로 추가 입력 슬롯은 있어도 새 화상은 0장이다.",
        "## Dev 추이",
        "S는 각 epoch의 행동으로 평가하고, V와 E는 5 epoch S의 행동을 고정했다. Dev 결과로 checkpoint를 선택하지 않았다.",
        table(["모듈","Epoch","유효 실행 수","mIoU","R@0.5 %","R@0.7 %","실패 수"],[
            [LABEL[r["module"]],r["epoch"],r["n"],pts(r["miou"],False),
              pts(r["recalled05"]/r["n"],False) if r["n"] else "NA",pts(r["recalled07"]/r["n"],False) if r["n"] else "NA",
              r["failed"]] for r in tables["dev"]]),
        "## 토큰 처리 비용",
        "입력은 각 forward에 필요한 영상·prompt 문맥의 기록을 누적했다. 생성 token은 실제 greedy 출력 수다. "
        "고정 후보 token은 교차 채점에 추가로 넣은 응답 prefix 수다. greedy는 출력 token마다 한 번, "
        "고정 후보 채점은 후보마다 한 번 forward한다.",
        table(["조건","입력 token","생성 token","고정 후보 token","forward","평균 forward"],[
            [r["label"],*[num(r[k],0) for k in ("input_tokens","output_tokens","teacher_tokens","forwards")],
             num(r["mean_forwards"])] for r in cost]),
        "## 초기 confidence에 따라 달라지는 차이",
        "유효한 B에서 시작·종료 정수부 token마다 상위 30개 확률을 재정규화하고 1 − H / ln(30)의 최솟값을 취했다. "
        "검산 C_int는 전 어휘 entropy의 시작·종료별 평균을 다시 평균한 뒤 10⁻⁸을 더한 값의 역수다. "
        "각 지표의 평균순위 r로 p = (r − 0.5) / n과 Q = 1 + floor(5p)를 계산해 동률을 보존했다.",
        "M0는 상수항과 x = 2p − 1을 사용한다. M1은 초기 tIoU와 0.3·0.5·0.7의 양의 초과분, 0과 1 표시 변수를 "
        "추가한다. M2는 log(D)를, M2+는 시작·종료 정수부 자릿수와 log(GT 길이 / D)를 더한다. "
        "분위와 순위를 고정하고 매 bootstrap에서 다시 적합했다. 계수는 75백분위 − 25백분위이며 음수이면 낮은 "
        "confidence에서 앞 조건의 상대적 이득이 크다. 희소 층의 외삽과 여러 비교에 유의해야 한다."]
    for key in MEASURES:
        appendix.extend([f"### {key}",
            table(["분위","n","B","U","S","S+V","S+E","S+E − S+V","S+V − S","S − U"],[
                [f"Q{r['q']}",r["n"],*[pts(r[k],False) for k in METHODS],*[pts(r[k]) for k in PRIMARY]]
                for r in tables["quintiles"] if r["measure"]==key]),
            table(["결과","모형","n","계수 [95% 구간]","Q25 예측","Q75 예측","미식별 반복"],[
                [p[r["outcome"]]["label"],r["model"],r["n"],ci(r,"beta"),pts(r["p25"]),pts(r["p75"]),r["beta_invalid"]]
                for r in tables["models"] if r["measure"]==key])])
    appendix.extend(["## 검증기 결정이 달라진 사례",
        "S+E − S+V의 절댓값이 큰 영상을 각 방향에서 최대 세 개씩 골랐다. v는 실제 추가 입력에서의 두 답의 "
        "평균 정수부 log 확률 차이에서 복제 입력의 같은 차이를 뺀 값이다. "
        "양수이면 신규 화상이 새 답을 상대적으로 지지했다는 뜻이다. 정답 여부는 GT로 따로 평가했다.",
        wide_example(data),
        "## 집계 원자료",
        "CSV는 tIoU와 정답률을 0–1, 관측 차이를 −1–1로 저장했다. 같은 영상에서 필요한 조건이 실행된 경우만 짝지었다. "
        "빈 분모는 NA다. 초기 tIoU 층은 0, (0, 0.3), [0.3, 0.5), [0.5, 0.7), [0.7, 1]이며 10개 미만을 희소 셀로 표시한다.",
        " · ".join(ref(run/"metrics"/(key+".csv"),out,key) for key in tables)])
    return "\n\n".join(pilot)+"\n","\n\n".join(appendix)+"\n"


def generate(run:Path,out:Path,split:dict):
    run,out = Path(run),Path(out)
    study = json.loads((run/"metadata/study.json").read_text(encoding="utf-8"))
    hashes = split_check(split)
    data,saved,missing = assemble(load_rows(run/"evaluation/decisions.jsonl"),split)
    frozen = run/"validation/frozen_decisions.json"
    if frozen.exists():
        lock = json.loads(frozen.read_text(encoding="utf-8"))
        for key,r in saved.items():
            check(lock["actions"][key]==r["action"] and lock["pairs"][key]==r["candidate_sha256"]["S"],
                  f"pilot action or candidate changed after freeze: {key}")
            for name in GATES:
                choice = lock["decisions"][key].get(name)
                check(choice==r["decision"][name] or
                      (choice is None and not study["verifier_summary"].get("trainable",True)),
                      f"decision changed after freeze: {key}/{name}")
    w = boot_weights(len(data))
    tables = dict(performance=method_metrics(data,w,len(split["test"])),paired=compare(data,w),
                  decisions=decisions_metrics(data),cost=costs(data,saved),
                  dev=development(load_rows(run/"evaluation/dev.jsonl"),split))
    actions = []
    for choice in ACTIONS:
        use = np.array([r["action"]==choice for r in data],bool)
        row = dict(action=choice,n=int(use.sum()),rate=float(use.mean()))
        for metric in ("S_B","S_U"):
            describe(row,metric,np.where(use,array(data,metric),NAN),w)
        actions.append(row)
    check(sum(row["n"] for row in actions)==len(data),"action denominator changed")
    tables["actions"]=actions
    tables["quintiles"],tables["cells"],tables["models"] = conditional(data,w)
    tables["wide"] = data
    for key,rows in tables.items():
        save_csv(run/"metrics"/(key+".csv"),rows)
    report_plot(run,tables["paired"])
    body,appendix = draft(run,out,split,study,data,missing,tables)
    save_text(out/"REPORT.md",body)
    save_text(out/"APPENDIX.md",appendix)
    result = clean(dict(passed=True,complete=not missing,run_id=study["run_id"],queries=len(data),
                        target=len(split["test"]),missing=missing,source_hashes=hashes,
                        candidate_hash_matches=len(data),bootstrap={"unit":"video_id","draws":DRAWS,"seed":SEED},
                        table_rows={k:len(v) for k,v in tables.items()},primary=tables["paired"][0],
                        paired=tables["paired"],decisions=tables["decisions"],extra_cost=tables["cost"][-1]))
    save_text(run/"validation/analysis.json",json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    return result
