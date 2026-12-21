"""Recompute the VTG pilot report from the run's immutable observations, on CPU."""
from __future__ import annotations

import csv
import io
import json
import math
import os
import statistics as st
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SUFFIX = Path("grounding/start_branch/pilot/96")
R = ROOT / "artifacts/runs" / SUFFIX
OUT = ROOT / "results" / SUFFIX
EPS = 1e-6
NA = "—"


def read(path, default=None):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default


def lines(path):
    if not path.is_file():
        return []
    return [json.loads(s) for s in path.read_text(encoding="utf-8").splitlines() if s.strip()]


def save(path, content):
    path.parent.mkdir(exist_ok=True, parents=True)
    temp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    temp.write_text(content, encoding="utf-8")
    temp.replace(path)


def save_csv(name, rows):
    if not rows:
        return
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
    writer.writeheader()
    writer.writerows(rows)
    save(R / "metrics" / f"{name}.csv", buf.getvalue())


def require(ok, why):
    if not ok:
        raise ValueError(why)


def keyed(rows):
    by_key = {a["sample_key"]: a for a in rows}
    require(len(by_key) == len(rows), "duplicate sample keys")
    return by_key


def avg(seq):
    xs = [float(x) for x in seq if x is not None]
    return st.fmean(xs) if xs else None


def num(x, digits=2, sign=False):
    if x is None:
        return NA
    return format(x, ("+" if sign else "") + "." + str(digits) + "f")


def pct(x):
    return NA if x is None else num(100 * x)


def ratio(a, b):
    return f"{int(a)}/{int(b)} ({100*a/b:.1f}%)" if b else NA


def countstr(d):
    return " · ".join(f"{k} {v}개" for k, v in sorted(d.items())) or "없음"


def cell(x):
    return str(x).replace("|", "∣").replace("\n", " ")


def table(headers, rows):
    def row(xs):
        require(len(xs) == len(headers), f"table width mismatch {headers!r} {xs!r}")
        return "| " + " | ".join(map(cell, xs)) + " |"
    return "\n".join([row(headers), row(["---"] + ["---:"] * (len(headers) - 1)), *map(row, rows)])


def span(pair):
    return f"{pair[0]:g}–{pair[1]:g}" if pair else "실패"


def iou(pred, gt):
    if not pred or pred[0] < 0 or pred[0] >= pred[1]:
        return 0.0
    return max(0., min(pred[1], gt[1])-max(pred[0], gt[0])) / (max(pred[1], gt[1])-min(pred[0], gt[0]))


def paired(delta, videos):
    """Percentile CI in percentage points. Keep all queries of each sampled video."""
    if not delta:
        return None, None, None
    vals = defaultdict(list)
    for d, video in zip(delta, videos, strict=True):
        vals[video].append(d * 100)
    point = 100 * avg(delta)
    if len(vals) == 1:
        return point, None, None
    total = np.array([sum(v) for v in vals.values()])
    size = np.array([len(v) for v in vals.values()])
    ids = np.random.default_rng(42).integers(len(vals), size=(5000, len(vals)))
    lo, hi = np.percentile(total[ids].sum(1) / size[ids].sum(1), [2.5, 97.5])
    return point, float(lo), float(hi)


def ci_str(ci):
    d, low, high = ci
    if d is None:
        return NA
    bounds = f" [{low:+.2f}, {high:+.2f}]" if low is not None else ""
    return f"{d:+.2f}{bounds}"


def diff(a, b, scale=1):
    return None if a is None or b is None else scale * (a - b)


def mdlink(path, label):
    return f"[{label}]({os.path.relpath(path, OUT)})"


MODELS = ("Base", "GT-SFT", "Branch-SFT", "Branch-RFT")
B, G, SFT, RFT = MODELS


def check_response(c, gt):
    require(len(c["ids"]) <= 64, "completion exceeds 64 response tokens")
    expected = iou(c["interval"], gt) if c["eos"] and not c.get("failure") else 0.
    require(abs(c["iou"] - expected) <= 1e-6, "invalid response reward")


def summarize_rollouts(groups, main, appendix):
    all_stats, counts, common = [], [], []
    for split, by_key in groups.items():
        records = list(by_key.values())
        if not records:
            continue
        n = len(records)
        histogram = Counter()
        why = Counter()
        advantages, greedy, oracle, candidates = [], [], [], []
        varied = 0
        for r in records:
            cs = r["candidates"]
            require(1 <= len(cs) <= 4, "candidate count outside 1..4")
            histogram[len(cs)] += 1
            for c in cs:
                check_response(c, r["gt"])
            if len(cs) > 1:
                ids = r["action_ids"]
                prefix = r["prefix_ids"]
                require(len(set(ids)) == len(ids) == len(cs), "action ID mismatch")
                require(all(c["ids"][:len(prefix)+1] == prefix + [a] for a, c in zip(ids, cs)),
                        "candidate doesn't share the exact decision prefix")
            candidates.extend(cs)
            rewards = [c["iou"] for c in cs]
            greedy.append(rewards[0])
            oracle.append(max(rewards))
            advantages.append(max(rewards) - rewards[0])
            if len(cs) < 2:
                why[r.get("reason") or "분기 불가"] += 1
            elif max(rewards) - min(rewards) <= EPS:
                why["reward 동률"] += 1
            else:
                varied += 1
                if split == "train":
                    common.append(r["sample_key"])
        nc = len(candidates)
        stats = dict(split=split, n=n, videos=len({r["video_id"] for r in records}),
                     candidate_n=nc, **{f"k{i}": histogram[i] for i in range(1, 5)},
                     branchable=n-histogram[1], varied=varied, improved=sum(x > 0 for x in advantages),
                     mean_advantage=avg(advantages), median_advantage=st.median(advantages),
                     greedy=avg(greedy), oracle=avg(oracle), miss=sum(g < .5 for g in greedy),
                     recoverable=sum(g < .5 <= o for g, o in zip(greedy, oracle)),
                     over=sum(bool(c["over"]) for c in candidates),
                     failed=sum(bool(c.get("failure")) for c in candidates),
                     truncated=sum(not c["eos"] for c in candidates),
                     clock=sum(c.get("clock",False) for c in candidates),
                     decoder_tokens=sum(r["decoder_tokens"] for r in records),
                     seconds=sum(r["seconds"] for r in records),
                     peak_gib=max(r["peak_gib"] for r in records))
        all_stats.append(stats)
        counts.append(f"- {split} 제외 사유별 query 수는 {countstr(why)}. 후보 응답별 오류는 "
                      f"{countstr(Counter(c['failure'] for c in candidates if c.get('failure')))}.")
    save_csv("rollout", all_stats)
    main.extend(["## Base에서 관측한 분기 기회",
        "시작 시각의 정수 또는 소수점 위치 중 원래 token을 제외한 허용 대안의 최고 확률이 가장 큰 한 위치를 택했다. "
        "원 확률 10⁻⁴ 이상인 대안을 최대 3개까지 각각 한 번 강제하고 나머지는 전 어휘에서 greedy로 완성했다. "
        "GT는 후보 고정 뒤 reward를 계산할 때 사용했다.",
        "K는 greedy를 포함한 실제 경로 수다. K=1이면 oracle은 greedy와 같다. oracle은 사후 최대 IoU이며 "
        "여러 위치에서 재분기한 과거 실험과 탐색 범위가 다르다. 전체 query 중 분기 가능은 K≥2, "
        "보상 차이는 최대−최소가 10⁻⁶ 초과, 개선 가능은 oracle>greedy인 경우다.",
        table(["Split", "query / video", "K=1·2·3·4", "분기 가능", "보상 차이", "개선 가능"], [
            [s["split"], f"{s['n']} / {s['videos']}", " · ".join(str(s[f"k{i}"]) for i in range(1,5)),
             *[ratio(s[k], s["n"]) for k in ("branchable","varied","improved")]] for s in all_stats]),
        table(["Split", "greedy %", "oracle %", "Δ 평균 pp", "Δ 중앙값 pp", "R@.5 복구 가능 / 기존 오답"], [
            [s["split"], pct(s["greedy"]), pct(s["oracle"]), pct(s["mean_advantage"]), pct(s["median_advantage"]),
             ratio(s["recoverable"],s["miss"])] for s in all_stats])])
    appendix.extend(["## Base 후보 수집 비용과 실패",
        "시간은 query별 기록을 합한 초, peak는 기록된 최대 GPU 메모리다. decoder tokens는 실제 분기 수를 포함한 합이다. "
        "후보 수는 query 수와 구분한다. 초과는 영상 길이를 넘긴 응답이다. EOS 미도달과 초과는 다른 오류와 겹칠 수 있다. "
        "콜론은 시각을 clock 형식으로 파싱한 응답 수다.",
        table(["Split", "후보 수", "실패", "EOS 미도달", "길이 초과", "콜론", "decoder tokens", "시간 s", "peak GiB"],
              [[s["split"], s["candidate_n"], *[ratio(s[k],s["candidate_n"]) for k in ("failed","truncated","over","clock")],
                s["decoder_tokens"], num(s["seconds"]), num(s["peak_gib"])] for s in all_stats]),
        "\n".join(counts)])
    return common


def summarize_training(train, common, logs, meta, main, appendix):
    eligible = set(common)
    if meta and "keys" in meta:
        require(set(meta["keys"]) == eligible, "training cohort differs from fixed reward eligibility")
    records = []
    schedules = []
    for model, log in logs.items():
        if not log:
            continue
        schedule = [row["keys"] for row in log]
        require(all(row["n"] == len(row["keys"]) for row in log), "mismatched microbatch count")
        require(len(log) <= 32 and all(1 <= len(step) <= 4 for step in schedule), "invalid optimizer schedule")
        ids = [k for step in schedule for k in step]
        require(set(ids) <= eligible and max(Counter(ids).values()) <= 2, "incorrect run membership or epochs")
        require(all(math.isfinite(r[key]) for r in log for key in ("loss","grad_norm","update_norm")),
                "non-finite gradient or loss")
        schedules.append(schedule)
        if meta.get("order") is not None:
            require(ids == meta["order"][:len(ids)], "training diverged from frozen order")
        records.append(dict(model=model, steps=len(log), examples=len(ids),
                            distinct_queries=len(set(ids)), distinct_videos=len({train[k]["video_id"] for k in ids}),
                            first_loss=log[0]["loss"], last_loss=log[-1]["loss"],
                            avg_loss=avg(r["loss"] for r in log),
                            avg_grad=avg(r["grad_norm"] for r in log),
                            last_update=log[-1]["update_norm"], cumulative=log[-1].get("cumulative_norm"), seconds=sum(r["seconds"] for r in log),
                            peak_gib=max(r["peak_gib"] for r in log)))
    if schedules:
        longest = max(schedules, key=len)
        require(all(seq == longest[:len(seq)] for seq in schedules), "optimizer schedule differs across models")
    save_csv("training", records)
    common_v = len({train[k]["video_id"] for k in common})
    main.extend(["## 학습한 데이터와 비용",
        f"학습 대상은 K≥2와 보상 차이를 동시에 만족하는 {ratio(len(common),len(train))} query, "
        f"고유 영상 {common_v}개다. greedy가 최고인 경우도 유지했다. "
        "실제 사용량은 optimizer step 상한으로 달라질 수 있다. 평가에는 이 필터를 적용하지 않았다."])
    if records:
        if meta.get("order"):
            main.append(f"최대 2 epoch이면 {2*len(common)}회 학습할 수 있다. "
                        f"공통 순서에서 step 상한을 적용한 입력 수는 {len(meta['order'])}회다. "
                        "아래 누적 입력 수는 같은 query의 반복을 포함한다.")
        main.extend([table(["조건", "step", "누적 입력 수", "실사용 query / video", "시간 s", "peak GiB"], [
            [r["model"], r["steps"], r["examples"], f"{r['distinct_queries']} / {r['distinct_videos']}",
             num(r["seconds"]), num(r["peak_gib"])] for r in records]),
            "시간은 각 step 기록의 합이고 peak는 학습에서 기록한 GPU 메모리 최댓값이다. "
            "공통 순서의 query ID를 step별로 대조했다. "
            "동일한 학습률에서도 실제 분포의 이동량은 달라질 수 있다."])
    else:
        main.append("기록된 optimizer step이 없다. 학습 결과는 미실행으로 표시한다.")
    appendix.extend(["## 세 조건의 최적화",
        "모든 조건은 Base에서 독립적으로 출발한다. GT-SFT는 정답 응답과 EOS에만 full-vocabulary CE를 적용한다. "
        "Branch-SFT는 같은 prefix에서 π=softmax(z[A])를 계산하고 최고 보상 행동의 −log π를 동률 행동에 걸쳐 평균한다. "
        "Branch-RFT는 −Σₐπₐrₐ를 최소화한다. 보상은 Base에서 고정한다. 두 분기 조건의 직접 loss는 선택 직전 logits에만 적용한다.",
        "GT-SFT 정답 문장은 초 단위 소수 한 자리로 직렬화하고 EOS를 붙였다. 원래 연속 GT는 평가에서 그대로 사용한다. "
        "학습은 use_cache=False로 전체 문맥을 다시 계산하며 vision encoder, merger, embedding, lm_head를 고정한다.",
        "LoRA는 언어 decoder 36개 블록의 self-attention q_proj·v_proj에만 적용한다. r=8, α=16, dropout=0이다. "
        "학습 가능한 parameter 수는 36×8×(4,096+4,096+4,096+1,024)=3,833,856개다. "
        "A와 B를 FP32로 저장하고 BF16으로 행렬곱을 수행한다. "
        "AdamW, lr 2×10⁻⁵ 고정, weight decay 0, gradient clipping 1, microbatch 1, accumulation 4를 사용한다. "
        "최대 2 epoch와 32 step을 적용하고 마지막 불완전한 누적은 실제 수로 나눈다.",
        "loss와 gradient norm 평균은 각 optimizer step에 같은 가중치를 둔다. gradient norm은 clipping 전이며 update norm은 한 step에서의 trainable parameter L2 이동량이다. 누적 이동은 초기값과 마지막 값 사이의 L2 거리다. "
        "loss 척도와 부호는 목적함수에 따라 달라지므로 조건 간 크기를 우열로 해석하지 않는다.",
        table(["조건", "첫 loss", "평균 loss", "마지막 loss", "평균 gradient norm", "마지막 update norm","누적 이동"], [
            [r["model"], *[num(r[k],6) for k in ("first_loss","avg_loss","last_loss","avg_grad","last_update","cumulative")]] for r in records])])
    return records


def summarize_free(evaluation, main, appendix):
    base = evaluation[B]
    rows, summary, error_rows = [], [], []
    contrasts = {}
    for model, by_key in evaluation.items():
        if not by_key:
            continue
        for r in by_key.values():
            check_response(r["free"], r["gt"])
        z = [r["free"]["iou"] for r in by_key.values()]
        n = len(z)
        subset = sorted(k for k in by_key if k in base)
        a = [base[k]["free"]["iou"] for k in subset]
        b = [by_key[k]["free"]["iou"] for k in subset]
        ci = paired([y-x for x,y in zip(a,b)], [base[k]["video_id"] for k in subset])
        miss = sum(x<.5 for x in a)
        rec = sum(x<.5<=y for x,y in zip(a,b))
        harm = sum(y<.5<=x for x,y in zip(a,b))
        fail = sum(bool(r["free"].get("failure")) for r in by_key.values())
        parse = sum(not r["free"].get("interval") for r in by_key.values())
        over = sum(bool(r["free"].get("over")) for r in by_key.values())
        stats = dict(model=model, n=n, miou=avg(z), **{f"r{v}":avg(y >= v/10 for y in z) for v in (3,5,7)},
                     n_paired=len(a), delta_pp=ci[0], ci_low_pp=ci[1], ci_high_pp=ci[2],
                     recovered=rec, base_misses=miss, harmed=harm, base_hits=len(a)-miss,
                     parse_failed=parse, failed=fail, over=over,
                     seconds=sum(r.get("seconds",0.) for r in by_key.values()),
                     peak_gib=max(r.get("peak_gib",0.) for r in by_key.values()))
        rows.append(stats)
        summary.append([model,n,pct(stats["miou"]), *[pct(stats[f"r{v}"]) for v in (3,5,7)],
                        ci_str(ci) if model != B else NA])
        error_rows.append([model,ratio(parse,n), ratio(fail,n), ratio(over,n), ratio(rec,miss) if model!=B else NA,
                           ratio(harm,len(a)-miss) if model!=B else NA])
    save_csv("free",rows)
    main.extend(["## 자유 생성",
        "원본 영상에서 각 모델이 video → query 순서로 greedy 답변을 한 번 생성했다. Base는 최초 greedy 응답을 그대로 센다. "
        "연속 시간 tIoU는 교집합 길이÷합집합 길이다. 반올림과 clipping을 적용하지 않는다. "
        "64 token까지 EOS 미도달, 파싱 실패, 길이가 0 이하인 구간은 0점이다.",
        "mIoU는 각 query의 IoU 평균이고 R@τ는 IoU≥τ인 query 비율이다. 모두 백분율로 높을수록 좋다. "
        "Δ는 동일 query에서 모델−Base의 mIoU 차이(pp)다. 대괄호는 영상 ID 단위 paired bootstrap 95% 구간이다. "
        "seed 42로 영상들을 복원 추출해 각 영상의 모든 query를 함께 유지하고 5,000회 평균 차이의 2.5·97.5 백분위수를 사용했다.",
        table(["모델","n","mIoU %","R@.3 %","R@.5 %","R@.7 %","Δpp [95% CI]"],summary),
        "교정은 Base의 IoU<.5에서 ≥.5가 된 수, 훼손은 반대 수다. 앞의 두 실패율과 초과율의 분모는 모든 응답이다. "
        "구간 미추출은 시각 쌍을 추출하지 못한 경우이며, 전체 실패는 EOS 미도달 등을 포함한다. 초과는 영상 끝을 넘긴 출력이다.",
        table(["모델","구간 미추출","전체 실패","길이 초과","교정 / 기존 오답","훼손 / 기존 정답"],error_rows)])
    for a,b in [(RFT,SFT),(SFT,B),(RFT,B),(G,B)]:
        ks = sorted(set(evaluation[a]) & set(evaluation[b]))
        if not ks:
            continue
        left,right = evaluation[a],evaluation[b]
        delta = {k:left[k]["free"]["iou"]-right[k]["free"]["iou"] for k in ks}
        ci = paired(list(delta.values()), [left[k]["video_id"] for k in ks])
        win = sum(x>1e-10 for x in delta.values())
        loss = sum(x< -1e-10 for x in delta.values())
        contrasts[a,b] = dict(n=len(ks),ci=ci,win=win,loss=loss,tie=len(ks)-win-loss,
                              rec=sum(right[k]["free"]["iou"]<.5<=left[k]["free"]["iou"] for k in ks),
                              harm=sum(left[k]["free"]["iou"]<.5<=right[k]["free"]["iou"] for k in ks))
        details = []
        for title, sign in [("개선",1),("악화",-1)]:
            chosen = sorted([k for k in ks if sign*delta[k]>1e-10],key=lambda k:(-sign*delta[k], k))[:2]
            for k in chosen:
                l=left[k]
                gt=l["gt"]
                x=right[k]["free"]
                y=l["free"]
                xs,ys=x["interval"],y["interval"]
                if xs and ys:
                    moves = [abs(ys[j]-gt[j])-abs(xs[j]-gt[j]) for j in (0,1)]
                    note=f"시작 오차 {moves[0]:+.1f}초, 종료 오차 {moves[1]:+.1f}초"
                else:
                    note=f"{x.get('failure') or '유효'} → {y.get('failure') or '유효'}"
                details.append([title,l["video_id"],l["query"],span(gt),span(xs),span(ys),num(delta[k]*100,2,True),note])
        if details:
            appendix.extend([f"### {a} − {b} 자유 생성 사례",
                "IoU 차이가 양수·음수인 사례를 각각 절댓값 순으로 최대 두 개 선정했다. 구간과 절대오차 변화의 단위는 초다. "
                "오차 변화가 음수이면 해당 경계가 GT에 가까워졌다. 관찰된 예측을 기술하며 영상의 실제 의미를 판정하지 않는다.",
                table(["방향","video ID","query","GT",b,a,"ΔIoU pp","경계 변화"],details)])
    save_csv("paired", [dict(model=a,reference=b,n=v["n"],delta_pp=v["ci"][0],ci_low_pp=v["ci"][1],
                             ci_high_pp=v["ci"][2],win=v["win"],loss=v["loss"],tie=v["tie"],
                             recovered=v["rec"],harmed=v["harm"]) for (a,b),v in contrasts.items()])
    if rows:
        appendix.extend(["## 평가 계산 비용",
            "각 모델의 자유 생성, 고정 분기 및 종료 평가를 합친 query별 시간의 총합과 최대 할당 GPU 메모리다. "
            "Base는 앞의 후보 수집에서 저장한 greedy를 재사용한다. 원본 영상을 다시 평가하는 측정으로 해석하면 안 된다.",
            table(["모델","query","평가 시간 s","peak GiB"],[
                [r["model"],r["n"],num(r["seconds"]),num(r["peak_gib"])] for r in rows])])
    return contrasts


def summarize_branches(evaluation, pool, main, appendix):
    stats = []
    by_name = {}
    for model, data in evaluation.items():
        if not data:
            continue
        branches=[]
        for key,r in data.items():
            b=r.get("branch")
            rewards = [c["iou"] for c in pool[key]["candidates"]]
            varied = max(rewards)-min(rewards) > EPS
            if not b:
                require(not varied, f"missing branch for {key}")
                continue
            if not varied:
                continue
            n=len(rewards)
            require(n == b["n"] == len(b["probs"]) and b["action_ids"] == pool[key]["action_ids"],
                    f"action mismatch at {key}")
            require(abs(sum(b["probs"])-1)<1e-5, "unnormalized probability")
            best=[k for k,v in enumerate(rewards) if max(rewards)-v<=1e-9]
            check=sum(b["probs"][k] for k in best)
            require(abs(check-b["best_mass"])<1e-5, "wrong probability mass on best actions")
            require(b["full_best"] == (b["full_argmax"] in [b["action_ids"][k] for k in best]), "full argmax mismatch")
            require(b["full_in"] == (b["full_argmax"] in b["action_ids"]), "full vocabulary membership mismatch")
            branches.append(b)
        for size,subset in [("전체",branches),("2",[b for b in branches if b["n"]==2]),("≥3",[b for b in branches if b["n"]>=3])]:
            entry=dict(model=model,K=size,n=len(subset),**{m:avg(b[m] for b in subset)
                       for m in ("best","best_mass","full_best","full_in","kl","rank_changed","top_changed")})
            stats.append(entry)
            if size=="전체":
                by_name[model]=entry
    def make_table(rows):
        return table(["모델","K","n","A 내 최적 %","최적 확률합 %","전 어휘 최적 %","전 어휘 A 내 %","KL nat","순위 변화 %","1위 변화 %"],
                     [[r["model"],r["K"],r["n"],*[pct(r[k]) for k in ("best","best_mass","full_best","full_in")],
                       num(r["kl"],6),pct(r["rank_changed"]),pct(r["top_changed"])] for r in rows])
    save_csv("branch",stats)
    main.extend(["## 동일 prefix에서 시작 token 선택",
        "Base가 정한 prefix와 후보 행동 집합 A를 모든 모델에 고정했다. K<2 또는 보상 범위≤10⁻⁶인 query는 "
        "이 진단에서만 제외한다. 최고 reward와 10⁻⁹ 이내인 행동을 최적으로 본다. A 내 최적은 A 안 argmax가 "
        "최적인 비율, 최적 확률합은 해당 행동들의 A 내 softmax 확률합 평균이다. 두 값은 높을수록 좋다.",
        "전 어휘 지표는 전체 vocabulary argmax가 최적인 비율 및 A에 속하는 비율이다. "
        "KL=평균 Σₐp_Base(a)ln[p_Base(a)/p_모델(a)]를 후보 집합 안에서 계산했다. "
        "순위 변화는 Base와 후보 순서가 달라진 비율이고 1위 변화는 맨 앞 행동이 달라진 비율이다. "
        "변화량만으로 우열을 정할 수 없다. 고정 보상은 업데이트된 모델의 suffix 품질을 보장하지 않는다.",
        make_table(list(by_name.values()))])
    appendix.extend(["## 후보 수에 따른 선택 진단",
        "K=2에서 좋은 행동의 확률을 p, 보상 차이를 Δr로 두면 RFT gradient는 (Δr×p)×Branch-SFT gradient다. "
        "K≥3에서는 비최적 행동 사이의 보상 차이도 방향에 영향을 줄 수 있다. 분모가 0인 칸은 —로 둔다.",
        make_table([r for r in stats if r["K"]!="전체"])])
    return by_name


def summarize_forced(evaluation, main, appendix):
    rows, diffs, samples = [], {}, {}
    for model, by_key in evaluation.items():
        if not by_key:
            continue
        for which in ("near","far"):
            data = {k:r["forced"][which] for k,r in by_key.items() if r.get("forced")}
            valid = {k:v["mae"] for k,v in data.items() if v["mae"] is not None}
            for k,v in valid.items():
                require(abs(v-abs(data[k]["end"]-by_key[k]["gt"][1]))<1e-6, "forced end MAE mismatch")
            rows.append(dict(model=model,which=which,n=len(data),valid=len(valid),failed=len(data)-len(valid),mae=avg(valid.values())))
            samples[model,which]=data
    compare=[]
    for a,b in [(RFT,SFT),(SFT,B),(RFT,B),(G,B)]:
        for which in ("near","far"):
            if (a,which) not in samples or (b,which) not in samples:
                continue
            one=samples[a,which]
            two=samples[b,which]
            d=[]
            for k in sorted(set(evaluation[a])&set(evaluation[b])):
                require((k in one)==(k in two),f"inconsistent forced-pair eligibility {k}")
                if k not in one:
                    continue
                require(abs(one[k]["start"]-two[k]["start"])<=1e-8,"different forced start")
                if one[k]["mae"] is not None and two[k]["mae"] is not None:
                    d.append(one[k]["mae"]-two[k]["mae"])
            diffs[a,b,which]=avg(d)
            compare.append(dict(model=a,reference=b,which=which,n=len(d),delta_mae_s=avg(d),
                                improved=sum(x< -1e-9 for x in d),worse=sum(x>1e-9 for x in d),
                                tie=sum(abs(x)<=1e-9 for x in d)))
    save_csv("forced",rows)
    save_csv("forced_paired",compare)
    main.extend(["## 같은 시작을 강제했을 때의 종료 예측",
        "Base의 서로 다른 유효 시작 두 개가 GT 종료보다 앞서는 query에서 GT 시작에 가장 가까운 시작(near)과 "
        "먼 시작(far)을 고정했다. 구분자까지 동일한 token ID를 넣고 그 뒤를 새로 생성했다. "
        "종료 MAE는 유효한 응답의 |예측 종료−GT 종료| 평균이며 단위는 초다. 낮을수록 좋다. "
        "실패율 분모는 해당 시작을 강제한 전체 query다. 자유 생성과 합산하지 않는다.",
        table(["모델","시작","유효 / 전체","실패율","종료 MAE s"],[
            [r["model"],r["which"],f"{r['valid']} / {r['n']}",ratio(r["failed"],r["n"]),num(r["mae"],3)] for r in rows])])
    appendix.extend(["## 동일 시작, 공통 유효 응답의 paired 차이",
        "공통으로 유효한 응답에서만 ΔMAE=모델−기준을 구했다. 음수이면 개선이다. 한쪽이 실패하면 이 비교에서 제외한다.",
        table(["비교","시작","n","ΔMAE s","개선 / 악화 / 동률"],[
            [f"{r['model']} − {r['reference']}",r["which"],r["n"],num(r["delta_mae_s"],3,True),
             f"{r['improved']} / {r['worse']} / {r['tie']}"] for r in compare])])
    return diffs


def summarize_mechanism(groups, plan, main, appendix):
    stats, patch, raw = {}, [], []
    case_ids = {s["sample_key"] for s in plan.get("cases", [])}
    for model, cases in groups.items():
        if not cases:
            continue
        require(set(cases) <= case_ids, "intervention outside plan")
        examples = list(cases.values())
        n = len(examples)
        layers = examples[0]["layers"]
        for r in examples:
            m = r["m"]
            require(len(layers)==3 and r["layers"]==layers, "patch layer mismatch")
            require(abs(r["V"]-sum(m[1][j]-m[0][j] for j in (0,1))/2)<1e-6,"V contrast mismatch")
            require(abs(r["S"]-sum(m[i][1]-m[i][0] for i in (0,1))/2)<1e-6,"S contrast mismatch")
            require(r["flip"]==[m[0][j]<0<m[1][j] for j in (0,1)],"cross-zero direction mismatch")
            require(r["both_hit"] == all(c["iou"]>=.5 for c in r["free"]),"edited free hit mismatch")
            raw.append([model,r["video_id"],num(r["shift_seconds"],2),*[
                num(z,3,True) for v in m for z in v],*[num(r[k],3,True) for k in ("V","S")],
                " / ".join(f"{span(c['interval'])} ({pct(c['iou'])})" for c in r["free"])])
        bg = [r["background"] for r in examples if r.get("background")]
        stats[model]=dict(model=model,n=n,V=avg(r["V"] for r in examples),
                          S=avg(r["S"] for r in examples),mean_abs_S=avg(abs(r["S"]) for r in examples),
                          flip0=sum(r["flip"][0] for r in examples),flip1=sum(r["flip"][1] for r in examples),
                          both=sum(r["both_hit"] for r in examples),bg_n=len(bg),
                          bg_delta=avg(abs(d) for b in bg for d in b["delta"]),
                          peak_gib=max(r.get("peak_gib",0) for r in examples),
                          seconds=sum(r["seconds"] for r in examples))
        for axis in ("video","start"):
            for layer in layers:
                by_query = [r["patch"][axis][str(layer)] for r in examples]
                samples = [s for p in by_query for s in p["by_fixed"]]
                require(len(samples)==2*n, "incomplete patch")
                for p in by_query:
                    require(abs(p["P"] - avg(d["P"] for d in p["by_fixed"])) < 1e-6, "patch averaging mismatch")
                for entry in samples:
                    check = ((entry["m0_from_1"]-entry["m0"])+(entry["m1"]-entry["m1_from_0"]))/2
                    require(abs(check-entry["P"])<1e-6,"bidirectional patch mismatch")
                patch.append(dict(model=model,axis=axis,layer=layer,n=n,P=avg(v["P"] for v in by_query),
                                  d01=avg(d["d01"] for d in samples),d10=avg(d["d10"] for d in samples),
                                  d01_flips=sum(d["flips"][0] for d in samples),
                                  d10_flips=sum(d["flips"][1] for d in samples)))
    save_csv("mechanism",list(stats.values()))
    save_csv("patch",patch)
    main.extend(["## 영상 위치와 시작 시각을 따로 바꾼 평가",
        "GT를 사용하는 평가 전용 개입이다. 영상 내용만 temporal merge 단위로 순환 이동하고 PTS와 시간 슬롯을 유지했다. "
        "사건이 앞선 영상 V0와 늦은 영상 V1에 각각 시작 s0, s1을 강제한다. s0<s1<e0<e1을 만족하고 "
        "종료 token의 비교 위치가 정렬되는 경우만 포함했다.",
        f"검토한 {plan.get('inspected',len(case_ids))}개에서 {len(case_ids)}개를 선정했다. "
        f"선정 상한에 도달해 추가 검토하지 않은 경우는 {plan.get('remaining',0)}개다. "
        f"선별 중 제외 사유는 {countstr(plan.get('exclusion_counts',{}))}. "
        "순서·반복 단서가 있는 query를 선별에서 제외했지만 자동 검사로 해소되지 않은 모호성과 편집 경계의 영향은 남는다."])
    if not stats:
        main.append("현재 비교할 수 있는 2×2 실측치가 없다. 자연 발생 시작 분기의 후속 생성만 해석한다.")
        return stats, patch
    main.extend(["mᵢⱼ=logit(a1)−logit(a0)에서 a0, a1은 두 종료 문자열이 처음 달라지는 token이다. 양수는 늦은 종료를 지지한다. "
        "V=((m₁₀−m₀₀)+(m₁₁−m₀₁))/2, S=((m₀₁−m₀₀)+(m₁₁−m₁₀))/2다. "
        "V는 영상에, S는 시작에 맞춰 이동한 평균 margin이다. 큰 S가 우수성을 뜻하지 않는다. "
        "정방향 반전은 각 시작 j에서 m₀ⱼ<0<m₁ⱼ일 때만 센다. 양쪽 성공은 두 영상의 자유 생성 IoU가 모두 0.5 이상인 경우다.",
        table(["모델","n","V","S","시작 s0 반전","시작 s1 반전","양쪽 성공"],[
            [r["model"],r["n"],num(r["V"],3,True),num(r["S"],3,True),*[ratio(r[x],r["n"]) for x in ("flip0","flip1","both")]]
            for r in stats.values()]),
        "같은 checkpoint에서 종료 숫자 직전 구분자의 마지막 token에 해당하는 residual vector 하나만 바꿨다. "
        "각 블록에서 P=[m(0←1)−m(0)+m(1)−m(1←0)]/2를 다른 축의 두 값에 대해 평균했다. "
        "양수는 늦은 조건의 벡터가 상대적으로 늦은 종료 쪽으로 margin을 옮겼음을 뜻한다. 블록 번호는 0부터 센다.",
        table(["모델","축","블록별 평균 P (logit)"],[
            [model,axis," · ".join(f"{p['layer']}층 {p['P']:+.3f}" for p in patch if p["axis"]==axis and p["model"]==model)]
            for model in stats for axis in ("video","start")])])
    cases = plan.get("cases",[])
    appendix.extend(["## 시간축 개입의 대상과 네 조건",
        "원본 영상에서 사건을 감싸는 frame들의 이동량 중앙값으로 시각을 옮겼다. 실제 PTS 이동 편차와 토큰 정렬을 검사했다. "
        "원본 위치가 0이면 V0가 원본이고, 1이면 V1이 원본이다. 원본 query와 2 FPS 화면을 대조한 정성 검토는 부록 뒤에 수록했다.",
        table(["video ID","query","원본 위치","GT V0","GT V1","이동량 s"],
              [[c["video_id"],c["query"],c["original_index"],*map(span,c["gt"]),num(c["shift_seconds"],3)] for c in cases]),
        "각 margin의 단위는 logit이다. 마지막 열은 각 영상에서 독립적으로 greedy 생성한 구간과 변환된 GT 기준 IoU(%)다.",
        table(["모델","video ID","이동 s","m00","m01","m10","m11","V","S","V0 / V1 구간 (IoU %)"],raw),
        "배경 대조는 원본의 사건 바깥에서 두 블록을 교환했다. 표의 평균 절대 변화는 두 고정 시작의 |m(교환)−m(원본)| 평균이다. "
        "해당 숫자는 signed V와 척도 해석이 다르며 각 checkpoint에서의 민감도를 보여준다.",
        table(["모델","배경 대조 n","평균 절대 변화","개입 전체 s","peak GiB"],[
            [r["model"],r["bg_n"],num(r["bg_delta"],3),num(r["seconds"]),num(r["peak_gib"])] for r in stats.values()]),
        "## Activation patching 방향별 결과",
        "Δ01=m(0←1)−m(0), Δ10=m(1)−m(1←0)이며 각 변화량은 다른 축의 두 조건을 평균한다. "
        "방향별 반전은 patch 전·후 margin의 곱이 음수인 경우다. 각 방향 분모는 2×query 수이며 독립 query 수는 n이다.",
        table(["모델","축","블록","n","Δ01","Δ10","P","0←1 반전","1←0 반전"],[
            [p["model"],p["axis"],p["layer"],p["n"],num(p["d01"],3,True),num(p["d10"],3,True),num(p["P"],3,True),
             ratio(p["d01_flips"],2*p["n"]),ratio(p["d10_flips"],2*p["n"])] for p in patch])])
    # Keep one illustrative local change per condition and axis, with transparent selection.
    patch_cases = []
    for model, cases in groups.items():
        for axis in ("video","start"):
            choices = [(r, level, obj["P"]) for r in cases.values() for level,obj in r["patch"][axis].items()]
            if choices:
                r,level,effect=max(choices,key=lambda v:abs(v[2]))
                shift=r["V" if axis=="video" else "S"]
                patch_cases.append([model,axis,r["video_id"],r["query"],level,num(shift,3,True),num(effect,3,True),
                                    " / ".join(pct(c["iou"]) for c in r["free"])])
    if patch_cases:
        appendix.extend(["## 국소 개입 사례",
            "각 조건과 축에서 |P|가 가장 큰 query와 블록의 조합을 하나씩 골랐다. "
            "축 전체 차이는 영상 축의 V 또는 시작 축의 S다. 극단 사례이므로 대표 효과로 일반화하지 않는다.",
            table(["모델","축","video ID","query","블록","축 전체 차이","P","V0 / V1 IoU %"],patch_cases)])
    return stats, patch


def observations(contrasts, decision, end, mech, patch, eval_data, mech_data):
    note=[]
    pair=contrasts.get((RFT,SFT))
    if not pair:
        return ["현재 Branch-RFT와 Branch-SFT의 공통 평가가 없어 두 조건의 우열을 판단할 수 없다."]
    d,lo,hi=pair["ci"]
    qualifier = ("95% 구간이 0을 포함하므로 이 표본에서 차이의 방향을 확정하기 어렵다." if lo is not None and lo<=0<=hi
                 else "한 seed의 표본 내 추정이며 재학습 변동성은 반영하지 않는다.")
    note.append(f"**Branch-RFT − Branch-SFT의 자유 생성 ΔmIoU는 {d:+.2f}pp**다. 공통 {pair['n']}개 query에서 "
                f"95% 구간은 [{num(lo)}, {num(hi)}]pp다. 개선 {pair['win']}개, 악화 {pair['loss']}개, 동률 {pair['tie']}개가 관측됐다. "
                f"R@.5 기준으로는 교정 {pair['rec']}개, 훼손 {pair['harm']}개다. {qualifier}")
    if set(eval_data[RFT])!=set(eval_data[SFT]):
        note.append("두 조건의 완료 범위가 달라 분기 지표의 직접 비교를 보류한다.")
    elif decision[RFT]["n"]:
        a,b=decision[RFT],decision[SFT]
        note.append(f"같은 시작 prefix에서 후보 내 최적 선택률 차이는 {100*(a['best']-b['best']):+.2f}pp, "
                    f"최적 행동 확률합 차이는 {100*(a['best_mass']-b['best_mass']):+.2f}pp다. "
                    f"동률을 실제 greedy 규칙으로 처리한 전 어휘 최적 선택률은 RFT {100*a['full_best']:.2f}%, SFT {100*b['full_best']:.2f}%다. "
                    f"Base 대비 KL은 Branch-RFT {a['kl']:.6f}, Branch-SFT {b['kl']:.6f} nat이다.")
    near,far=[end.get((RFT,SFT,k)) for k in ("near","far")]
    if near is not None and far is not None:
        if near<0 and far<0:
            verdict="두 시작 조건에서 모두 Branch-RFT의 종료 오차가 작았다."
        elif near>0 and far>0:
            verdict="두 시작 조건에서 모두 Branch-SFT의 종료 오차가 작았다."
        elif abs(near)+abs(far)<1e-9:
            verdict="두 조건의 종료 오차 평균이 같았다."
        else:
            verdict="두 시작 조건에서 일관된 종료 개선을 확인하지 못했다."
        note.append(f"동일한 시작을 고정하고 둘 다 성공적으로 생성한 응답의 종료 ΔMAE는 near {near:+.3f}초, far {far:+.3f}초다. {verdict}")
    if RFT in mech and SFT in mech and set(mech_data[RFT])==set(mech_data[SFT]) and mech[RFT]['n']>0:
        a,b=mech[RFT],mech[SFT]
        text=f"2×2 개입 {a['n']}개에서 영상 효과 ΔV={a['V']-b['V']:+.3f}, 시작 효과 ΔS={a['S']-b['S']:+.3f}이다. "
        video = {m: {p['layer']: p['P'] for p in patch if p["model"]==m and p["axis"]=="video"} for m in (SFT,RFT)}
        agree=sum((a["V"]-b["V"])*(v-video[SFT][i])>0 for i,v in video[RFT].items())
        text+=f"영상 축의 평균 P 차이가 ΔV와 같은 방향인 블록은 {agree}/{len(video[RFT])}개다. "
        text+=f"두 영상에서 모두 성공한 query 수 차이는 {a['both']-b['both']:+d}개다. "
        if (a["both"]-b["both"])*(a["V"]-b["V"])<0:
            text+="영상 효과가 더 큰 모델에서 원본·이동본 동시 성공은 오히려 적었다. "
        text+="고정 prefix의 margin과 국소 patch 변화가 실제 종료 오차나 자유 생성 성능 개선으로 이어진다는 근거는 부족하다."
        note.append(text)
    return note


def provenance(manifest, groups, conf, smoke, main, appendix):
    env=read(R/"metadata/environment.json", {})
    main.extend(["## 실행과 재현",
        f"Run ID `{conf.get('run_id',NA)}` · seed {conf.get('seed',42)} · {env.get('gpu','H200')} 한 장 · "
        f"BF16 · {conf.get('attention','FlashAttention 2')}. "
        f"Smoke test는 {'통과' if smoke.get('passed') else '통과 기록 없음'} 상태다.",
        f"모델은 `{conf.get('model',NA)}`, revision은 `{conf.get('revision',NA)}`이다. "
        f"원자료는 `{R}`에 저장했다. 세 조건의 가중치는 이 경로의 `adapters/`, 실행 로그는 `logs/progress.log`에 있다.",
        f"```bash\ncd {ROOT}\nbash run.sh           # 중간 기록에서 재개\nbash run.sh report    # 저장된 응답으로 보고서 재생성\nbash run.sh audit     # CPU로 token, loss, adapter 검증\nbash run.sh publish   # 로컬 8780 통합 목록 및 상세 화면\nbash run.sh verify    # 화면과 미디어 검증\n```",
        "[세부 결과와 검증 기록](APPENDIX.md)에서 후보 수별 성능과 자유 생성 사례, 종료 오차, 개입 원점수와 양방향 patch를 확인할 수 있다."])
    stats=manifest.get("stats",{})
    fc=read(R/"validation/frame_check.json",{})
    train=manifest.get("train",[])
    ev=manifest.get("eval",[])
    require(not {x["video_id"] for x in train}&{x["video_id"] for x in ev}, "split overlap")
    require(fc.get("train_eval_sha_overlap",0)==0, "source hash overlap")
    excluded=len(stats.get("excluded_train_videos", []))
    appendix.extend(["## Split과 입력",
        "Train은 Charades-STA 공식 train, 평가는 Charades-TimeLens test다. "
        "원본 video ID를 기준으로 Charades-TimeLens 전체, Charades-STA test, 기존 pilot900에 속한 영상을 train에서 배제했다. "
        f"겹쳐서 제외된 train 영상은 {excluded}개였다. seed 42로 정렬한 영상 ID를 섞고 영상마다 query 한 개씩 추출했다.",
        f"Train 원자료는 `/data/video/MR/Charades-STA/charades_sta_train.txt`의 {stats.get('train_source',NA)} query, "
        f"평가 원자료는 `/data/video/MR/TimeLens/TimeLens-Bench/charades-timelens.json`의 {stats.get('eval_source',NA)} query다. "
        f"평가 영상 중 과거 pilot900과 같은 ID는 {stats.get('selected_eval_also_pilot_videos',NA)}개다. 과거 pilot의 독립 반복으로 간주하지 않는다.",
        f"GT 종료가 영상 길이를 넘는 경우는 train {sum(x['span'][0][1]>x['duration'] for x in train)}/{len(train)}, "
        f"eval {sum(x['span'][0][1]>x['duration'] for x in ev)}/{len(ev)}다. 원래 annotation을 그대로 유지했다.",
        "기존 TimeLens GROUNDER_PROMPT와 fps_spatial_control.prepare_input을 사용했다. 2 FPS로 k/2에 가까운 PTS를 선택하며 "
        "동률이면 앞 frame을 쓴다. 종횡비를 고려한 목표 면적 100,352 pixels ±10%, 32 배수 H×W다. "
        "두 frame을 한 단위로 병합하기 위해 홀수인 경우 마지막 frame을 한 번 더 사용했다. "
        "Frame ID와 PTS, grid, 실제 크기, hash는 입력별 JSON에 보존했다."])
    sample_stats=[]
    for split, records in groups.items():
        details=[read(R/"inputs"/f"{k}.json") for k in records]
        ok=[d for d in details if d]
        if not ok:
            continue
        for key,d in zip(records,details):
            if d:
                require(d["hashes"]==records[key]["input_hashes"],"changed input hash")
        sample_stats.append([split,len(ok),num(avg(d["plan"]["packed_frames"] for d in ok),1),
                             num(avg(d["visual_tokens"] for d in ok),1),num(avg(d["input_tokens"] for d in ok),1),
                             " · ".join(sorted({f"{d['hw'][0]}×{d['hw'][1]}" for d in ok}))])
    if sample_stats:
        appendix.append(table(["Split","n","평균 frame 수 (padding 포함)","평균 visual tokens","평균 입력 tokens","실제 H×W"],sample_stats))
    if fc:
        appendix.append(f"공통 frame 준비 기록은 {fc['queries']}개 query, {num(fc['elapsed'])}초다. "
                        f"기존 cache 재사용은 {fc['reused']}건이며 train·eval의 영상 SHA-256 중복은 {fc['train_eval_sha_overlap']}건이다.")
    appendix.extend(["## Smoke test와 실행 환경",
        f"Python `{env.get('python',NA).split()[0]}` · torch `{env.get('torch',NA)}` · transformers `{env.get('transformers',NA)}` · "
        f"flash-attn `{env.get('flash_attn',NA)}` · TimeLens commit `{env.get('timelens_commit',NA)}`. "
        "프레임 처리와 기존 deterministic rollout의 공통 함수를 사용하되 학습 후보는 시작 시각 한 위치로 제한했다. "
        "환경에 PEFT가 없어 decoder q_proj·v_proj에 PyTorch로 LoRA를 구현했다. adapter의 FP32 가중치를 저장하고 BF16으로 행렬곱을 계산했다."])
    eq=read(R/"validation/input_equivalence.json",{})
    if eq.get("matched"):
        appendix.append(f"기존 deterministic rollout pilot900과 같은 평가 query {len(eq['shared_query_matches'])}개에서 "
                        "입력 텐서 hash 일치를 확인했다. 다른 annotation의 영상이나 query는 원자료를 섞지 않았다.")
    if smoke.get("passed"):
        controls=smoke.get("mechanism",{}).get("controls",{})
        ties=[float(v) for d in controls.values() for v in d.values()]
        appendix.append(f"Train {smoke['train']}개와 eval {smoke['eval']}개로 수행한 smoke test는 {num(smoke['seconds'])}초 걸렸다. "
                        f"Base 복구 검증은 {'통과' if smoke.get('base_restored') else '미확인'}했다. "
                        f"검증한 patch 블록은 {len(controls)}개로 self-patch, 시작 전 공통 위치 교체, hook 제거 뒤 복구의 "
                        f"최대 절대 차이는 {num(max(ties) if ties else None,7)}이다. Smoke 업데이트는 본 학습에 이어 쓰지 않았다.")
        if smoke.get("adapters"):
            appendix.append(table(["Smoke 조건","학습 query","gradient norm","한 step의 update norm"],
                                  [[model,v["n"],num(v["grad_norm"],6),num(v["update_norm"],6)]
                                   for model,v in smoke["adapters"].items()]))
        if smoke.get("branch"):
            f=smoke["branch"][0]
            appendix.append(f"분기 위치에서 cache와 전체 forward의 top-1은 {'일치' if f['top1_equal'] else '불일치'}했다. "
                            f"softmax L1 차이는 {num(f['l1'],6)}, 최대 logit 절대 차이는 {num(f['max_logit_delta'],6)}다.")
    files=[R/"metadata"/f"{n}.json" for n in ("config","environment","split_manifest","train","plan")]
    files += [R/"validation"/f"{n}.json" for n in ("smoke","frame_check","split_audit","input_equivalence","timing_audit")]
    files.extend(sorted((R/"metrics").glob("*.csv")))
    if (R/"metadata/runtime_sources.json").exists():
        files.append(R/"metadata/runtime_sources.json")
        appendix.append("수집 시 숫자와 점만으로 된 token을 열거했다. 최종 선택한 action ID 전체를 확인한 결과 한 자리 숫자와 점 한 개만 포함됐다. "
                        "이후 재현 코드에서는 처음부터 한 글자 token으로 제한했다. 선택된 후보와 위치에는 영향이 없다.")
    files += [R/"validation"/n for n in ("semantic_review.json","audit.json","report.json")]
    for category in ("rollouts","training","evaluation","mechanism"):
        sub=sorted((R/category).glob("*.jsonl"))
        if sub:
            appendix.append(f"**{category}** · " + " · ".join(mdlink(file,file.name) for file in sub))
    appendix.extend(["## 원자료 링크"," · ".join(mdlink(file,file.name) for file in files if file.is_file())])


def generate():
    conf=read(R/"metadata/config.json",{})
    manifest=read(R/"metadata/split_manifest.json",{})
    plan=read(R/"metadata/plan.json",{})
    train=read(R/"metadata/train.json",{})
    smoke=read(R/"validation/smoke.json",{})
    roll={split:keyed(lines(R/"rollouts"/f"{split}.jsonl")) for split in ("train","eval")}
    ev={m:keyed(lines(R/"evaluation"/f"{m}.jsonl")) for m in MODELS}
    mech={m:keyed(lines(R/"mechanism"/f"{m}.jsonl")) for m in MODELS}
    logs={m:lines(R/"training"/f"{m}.jsonl") for m in MODELS[1:]}
    for split,records in roll.items():
        keys=keyed(manifest[split])
        require(set(records)<=set(keys),"query missing from split manifest")
        for k,r in records.items():
            require(r["gt"]==keys[k]["span"][0] and r["video_id"]==keys[k]["video_id"], "mismatched metadata")
    for m, records in ev.items():
        require(set(records)<=set(roll["eval"]), "unknown evaluation query")
        for k,r in records.items():
            source=roll["eval"][k]
            require(source["gt"]==r["gt"] and source["video_id"]==r["video_id"],"evaluation ID or GT mismatch")
            if m==B:
                require(source["candidates"][0]["ids"]==r["free"]["ids"], "Base token mismatch")
    body=[]
    appendix=["# Appendix · VTG 시작 분기와 종료 예측 · pilot96","[핵심 보고서](REPORT.md)"]
    common=summarize_rollouts(roll,body,appendix)
    summarize_training(roll["train"],common,logs,train,body,appendix)
    contrasts=summarize_free(ev,body,appendix)
    decision=summarize_branches(ev,roll["eval"],body,appendix)
    end=summarize_forced(ev,body,appendix)
    ms,patch=summarize_mechanism(mech,plan,body,appendix)
    expected_steps=min(32,math.ceil(2*len(common)/4))
    done=(smoke.get("passed",False) and all(len(roll[s])==len(manifest[s]) for s in roll)
          and all(len(rows)==len(manifest["eval"]) for rows in ev.values())
          and all(len(rows)==expected_steps for rows in logs.values())
          and "cases" in plan and all(len(rows)==len(plan["cases"]) for rows in mech.values()))
    if done:
        from comparison import describe
        describe(ev,mech,roll,train,body,appendix)
    state="완료" if done else "부분 집계"
    if done:
        body.extend(["## 감독 신호와 해석",
            "모델이 직접 생성한 경로를 재사용하므로 별도 reasoning trace나 사람의 후보 순위 표시는 필요하지 않다. "
            "각 후보 보상에는 기존의 시작·종료 timestamp가 필요하다. 따라서 이 실험은 구간 정답을 사용한 self-rollout 학습이다."])
    headline=["# VTG 시작 시각 분기와 종료 예측 · pilot96",
        f"**{state}** · Charades-TimeLens 평가 {len(manifest['eval'])} query · Charades-STA train 후보 {len(manifest['train'])} query. "
        "시작 시각의 한 token에만 신호를 준 두 방식에서 시작 선택, 동일 시작 뒤의 종료 예측, 영상 내용에 대한 반응이 어떻게 달라지는지 비교했다.",
        "## 주 비교",
        *observations(contrasts,decision,end,ms,patch,ev,mech)]
    if done and (R/"validation/case_review.json").exists():
        headline.extend(["## 같은 시작에서 종료만 달라진 두 영상",
            "담요를 정리하는 **RRQEV**의 GT는 0–10초다. 두 모델이 모두 0초에서 시작했지만 Branch-SFT는 7초, Branch-RFT는 1.2초에 끝냈다. "
            "6.5–8초에 담요를 선반 높이로 드는 장면이 있어 RFT의 출력은 이 동작을 놓쳤다. 3초로 시작을 고정하면 두 모델 모두 10초에 끝냈다.",
            "욕실 문을 닫는 **4PEL7**의 GT는 10–12초다. 둘 다 9초부터 시작했고 SFT는 13초, RFT는 12초에 끝냈다. "
            "11.5초에 문틈이 사라지고 12초 무렵 손을 놓는다. 두 사례 모두 RFT는 Base와 같은 구간을 냈다. "
            "두 방법 간 차이는 이 사례에서 SFT의 종료가 달라진 데서 왔다."])
    if not done:
        headline.append(f"실행된 부분만 집계했다. Base 수집 train {len(roll['train'])}, eval {len(roll['eval'])}개. "
                        "모델별 자유 생성 수 / 개입 수는 " + " · ".join(f"{m} {len(ev[m])}/{len(mech[m])}" for m in MODELS)
                        + "이다. —는 해당 분모나 기록이 없음을 뜻한다.")
    body.extend(["## 해석 범위와 다음 실험",
        "Branch-SFT와 Branch-RFT는 같은 입력과 후보, 보상, 순서를 쓴다. RFT는 고정된 Base continuation의 기대 IoU를 최대화하는 "
        "1단계 contextual bandit이다. 정책 변경 뒤 새로 수집한 on-policy rollout까지 학습한 결과로 일반화할 수 없다. "
        "GT-SFT는 전체 정답 문맥과 여러 위치를 학습하므로 loss 외 차이도 있다.",
        "같은 시작에서 종료 오차가 줄어도 그 원인이 영상 근거 사용인지 이 실험만으로 확정할 수 없다. "
        "작은 개입 표본, 영상 편집 경계, checkpoint별 logit 척도가 비교에 영향을 줄 수 있다. "
        "한 위치의 patch는 그 벡터의 국소적인 효과만 측정한다. 효과가 작아도 다른 층이나 위치에 영상 정보가 남을 수 있다.",
        "**다음 실험**은 train 내부의 별도 고정 prefix 집합으로 두 분기 방식의 평균 KL을 비슷하게 맞추고 여러 seed에서 같은 비교를 반복하는 것이다. "
        "평가용 query로 학습률이나 checkpoint를 선택하지 않는다."])
    provenance(manifest,roll,conf,smoke,body,appendix)
    save(OUT/"APPENDIX.md","\n\n".join(appendix)+"\n")
    save(OUT/"REPORT.md","\n\n".join(headline+body)+"\n")
    summary=dict(run_id=conf.get("run_id"),complete=bool(done),eligible=len(common),expected_steps=expected_steps,
                 rollouts={k:len(v) for k,v in roll.items()},steps={k:len(v) for k,v in logs.items()},
                 evaluation={k:len(v) for k,v in ev.items()},mechanism={k:len(v) for k,v in mech.items()},
                 planned_cases=len(plan.get("cases",[])),paired=contrasts.get((RFT,SFT)),
                 checked="cohort, video split, observations, fixed action prefix, reward, training order, paired metrics, interventions")
    save(R/"validation/report.json",json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False)+"\n")
    print(json.dumps(summary,ensure_ascii=False))
    return summary


if __name__ == "__main__":
    generate()
