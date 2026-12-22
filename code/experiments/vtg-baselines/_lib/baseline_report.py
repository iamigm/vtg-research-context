"""CPU-only validation and reporting for the Charades pilot zero-shot / GT-SFT run."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import os
import statistics
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCOPE = Path("grounding/gt_sft/pilot/96")
R = ROOT / "artifacts/runs" / SCOPE
OUT = ROOT / "results" / SCOPE
TRAIN_N, TRAIN_V, EVAL_N, EVAL_V, EPOCHS = 256, 256, 96, 96, 5
THRESHOLDS = (.3, .5, .7)
DRAWS = 5000
BOOT_SEED = 42
TIE = 1e-10
NA = "—"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(name):
    return json.loads((R / name).read_text(encoding="utf-8"))


def rows(name):
    with (R / name).open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def save(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def csv_text(data):
    text = io.StringIO(newline="")
    writer = csv.DictWriter(text, fieldnames=list(data[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
    return text.getvalue()


def keyed(records, n, title):
    result = {}
    for row in records:
        k = row["sample_key"]
        check(k not in result and k, f"{title} repeated or missing key {k}")
        result[k] = row
    check(len(result) == n, f"{title} expected {n}, got {len(result)}")
    return result


def mean(seq):
    xs = [x for x in seq if x is not None]
    return statistics.fmean(xs) if xs else None


def div(a, b):
    return a / b if b else None


def fmt(x, places=2, signed=False):
    return NA if x is None else format(x, ("+" if signed else "") + ",." + str(places) + "f")


def pc(x):
    return NA if x is None else fmt(100*x)


def ratio(a, b):
    return f"{a:,}/{b:,} ({pc(a/b)}%)" if b else NA


def table(headers, values):
    def line(row):
        check(len(row) == len(headers), "table width mismatch")
        cells = [str(s).replace("|", "∣").replace("\n", " ") for s in row]
        return "| " + " | ".join(cells) + " |"
    return "\n".join([line(headers), line(["---"] + ["---:"]*(len(headers)-1)), *map(line, values)])


def span(x):
    return f"{x[0]:g}–{x[1]:g}" if x else NA


def duration(seconds):
    h, rem = divmod(round(seconds), 3600)
    m, s = divmod(rem, 60)
    return f"{h}시간 {m}분 {s}초" if h else f"{m}분 {s}초"


def iou(gt, interval):
    a, b = gt
    c, d = interval
    return max(0., min(b,d)-max(a,c)) / (max(b,d)-min(a,c))


def score_response(resp, gt, seconds, key):
    """Check the saved deterministic scorer independently, including its failure order."""
    pair = resp["interval"]
    check(pair is None or (len(pair) == 2 and all(map(math.isfinite, pair))), f"{key} invalid interval")
    check(isinstance(resp["eos"], bool), f"{key} missing EOS status")
    failure = ("truncated" if not resp["eos"] else "parse" if pair is None else
               "nonpositive" if not 0 <= pair[0] < pair[1] else None)
    over = bool(pair and max(pair) > seconds)
    score = 0. if failure else iou(gt, pair)
    check(resp["failure"] == failure and resp["over"] == over, f"{key} failure or duration flag")
    check(math.isclose(score, resp["iou"], rel_tol=0, abs_tol=1e-8), f"{key} tIoU")
    return dict(iou=score, over=over, failure=failure, parse_missing=pair is None,
                start=None if failure else abs(pair[0]-gt[0]), end=None if failure else abs(pair[1]-gt[1]),
                interval=pair)


def summarize(model, obs):
    n = len(obs)
    hits = [sum(x["iou"] >= t for x in obs) for t in THRESHOLDS]
    failures = Counter(x["failure"] for x in obs)
    missing = sum(x["parse_missing"] for x in obs)
    over = sum(x["over"] for x in obs)
    valid = failures[None]
    return dict(model=model, queries=n, videos=len({x["video_id"] for x in obs}),
                miou=mean(x["iou"] for x in obs), r03=hits[0]/n, r05=hits[1]/n, r07=hits[2]/n,
                hits03=hits[0], hits05=hits[1], hits07=hits[2], valid=valid,
                failed=n-valid, failed_rate=(n-valid)/n, parse_missing=missing, parse_missing_rate=missing/n,
                parse=failures["parse"], truncated=failures["truncated"], nonpositive=failures["nonpositive"],
                over=over, over_rate=over/n, start_mae_s=mean(x["start"] for x in obs),
                end_mae_s=mean(x["end"] for x in obs))


def paired_metrics(before, after, draws=DRAWS):
    """Sample video clusters with replacement and renormalize by sampled query count."""
    check([x["sample_key"] for x in before] == [x["sample_key"] for x in after], "unpaired evaluation")
    names = ("mIoU","R@0.3","R@0.5","R@0.7","start MAE","end MAE")
    n = len(before)
    videos = sorted({x["video_id"] for x in before})
    index = {video:i for i,video in enumerate(videos)}
    clusters = np.zeros((len(index), len(names)+2), dtype=np.float64)
    wins = ties = both_valid = 0
    for a,b in zip(before, after):
        check(a["video_id"] == b["video_id"], "unpaired video")
        row = clusters[index[a["video_id"]]]
        diff = b["iou"]-a["iou"]
        wins += int(diff > TIE)
        ties += int(abs(diff) <= TIE)
        row[0] += 100*diff
        for j,t in enumerate(THRESHOLDS, 1):
            row[j] += 100*(int(b["iou"] >= t)-int(a["iou"] >= t))
        row[-2] += 1
        if not (a["failure"] or b["failure"]):
            both_valid += 1
            row[4] += b["start"]-a["start"]
            row[5] += b["end"]-a["end"]
            row[-1] += 1

    def normalize(sums):
        den = sums[..., [6,6,6,6,7,7]]
        return np.divide(sums[..., :6], den, out=np.full_like(den, np.nan), where=den>0)

    delta = normalize(clusters.sum(axis=0))
    rng = np.random.default_rng(BOOT_SEED)
    sampled = np.empty((draws, len(names)), dtype=np.float64)
    for start in range(0, draws, 64):
        size = min(64, draws-start)
        selected = rng.integers(len(videos), size=(size, len(videos)))
        sampled[start:start+size] = normalize(clusters[selected].sum(axis=1))
    result = []
    for j, name in enumerate(names):
        valid = sampled[np.isfinite(sampled[:,j]),j]
        lo,hi = (map(float,np.quantile(valid,[.025,.975])) if len(valid) and len(videos)>1 else (None,None))
        result.append(dict(metric=name, unit="pp" if j<4 else "s", n=n if j<4 else both_valid,
                           videos=len(videos) if j<4 else int(np.sum(clusters[:,-1]>0)),
                           delta=float(delta[j]) if math.isfinite(delta[j]) else None,
                           ci_low=lo, ci_high=hi, bootstrap_valid=len(valid)))
    transition = []
    for t in THRESHOLDS:
        miss = sum(x["iou"]<t for x in before)
        recovered = sum(x["iou"]<t<=y["iou"] for x,y in zip(before,after))
        harmed = sum(y["iou"]<t<=x["iou"] for x,y in zip(before,after))
        transition.append(dict(threshold=t, n=n, base_hits=n-miss, base_misses=miss, recovered=recovered,
                               recovered_rate=div(recovered,miss), harmed=harmed, harmed_rate=div(harmed,n-miss),
                               both_hit=n-miss-harmed, both_miss=miss-recovered, net=recovered-harmed))
    counts = dict(wins=wins, ties=ties, losses=n-wins-ties, valid_pairs=both_valid)
    return result,transition,counts


def quality_examples(before, after):
    """Select extrema by sign, favoring distinct video IDs in each direction."""
    pairs = [(a,b,b["iou"]-a["iou"]) for a,b in zip(before,after)]
    result = []
    for label, sign in (("개선",1),("악화",-1)):
        seen = set()
        for a,b,diff in sorted(pairs, key=lambda p:(-sign*p[2],p[0]["sample_key"])):
            if sign*diff <= TIE or len(seen)==3:
                break
            if a["video_id"] in seen:
                continue
            seen.add(a["video_id"])
            if a["failure"] or b["failure"]:
                change = f"{a['failure'] or '성공'} → {b['failure'] or '성공'}"
            else:
                change = f"시작 {b['start']-a['start']:+.2f}초, 종료 {b['end']-a['end']:+.2f}초"
            result.append([label,a["video_id"],a["query"],span(a["gt"]),span(a["interval"]),
                           span(b["interval"]),fmt(100*diff,2,True),change])
    return result


MODELS = ("Base", "GT-SFT")
DEV_N = 96
DEV_MODELS = ("Base", *(f"epoch_{k}" for k in range(1,EPOCHS+1)))
TRAIN_LOG = "training/GT-SFT.jsonl"


def check_split(cfg, split, dev_manifest):
    check((cfg["train"],cfg["eval"],cfg["optimizer"]["epochs"]) == (TRAIN_N,EVAL_N,EPOCHS),
          "unexpected pilot size or epoch count")
    train = keyed(split["train"], TRAIN_N, "train")
    test = keyed(split["eval"], EVAL_N, "evaluation")
    videos = [{x["video_id"] for x in group.values()} for group in (train,test)]
    check((len(videos[0]),len(videos[1])) == (TRAIN_V,EVAL_V), "video counts differ from pilot")
    check(not videos[0].intersection(videos[1]) and not train.keys() & test.keys(), "train/eval overlap")
    dev = keyed(dev_manifest["dev"],DEV_N,"Dev")
    dev_ids = {x["video_id"] for x in dev.values()}
    check(len(dev_ids)==DEV_N and not dev_ids.intersection(videos[0] | videos[1]), "Dev video overlap")
    check(not dev.keys() & (train.keys() | test.keys()), "Dev query overlap")
    for key,row in {**train,**test,**dev}.items():
        a,b = row["span"][0]
        check(0 <= a < b and math.isfinite(b) and row["duration"]>0, f"{key} invalid reference")
    return train, test, dev


def training_metrics(cfg, train, orders, log):
    opt = cfg["optimizer"]
    batch = opt["microbatch"]*opt["accumulation"]
    per_epoch = cfg["steps_per_epoch"]
    check(opt["schedule"]=="constant" and opt["warmup_steps"]==0 and opt["lr"]==2e-5,
          "this experiment requires constant lr 2e-5, no warmup")
    check(opt["microbatch"]==1 and batch==4 and all(x["lr"]==opt["lr"] for x in log),
          "effective batch or observed learning rate changed")
    exposures = Counter(key for step in log for key in step["keys"])
    check(exposures==Counter({k:EPOCHS for k in train}),"each train query must appear exactly five times")
    check(len(orders)==EPOCHS and per_epoch*EPOCHS == cfg["total_steps"] == len(log),
          "incomplete training or optimizer step count")
    check(per_epoch == math.ceil(len(train)/batch), "epoch size does not match effective batch")
    result = []
    for epoch,order in enumerate(orders,1):
        check(len(order)==len(train) and set(order)==set(train), f"epoch {epoch} is not a permutation")
        first = (epoch-1)*per_epoch
        steps = log[first:first+per_epoch]
        for j,x in enumerate(steps):
            check((x["step"],x["epoch"],x["epoch_step"]) == (first+j+1,epoch,j+1),
                  f"invalid step index at epoch {epoch}, step {j+1}")
            check(x["keys"]==order[j*batch:(j+1)*batch] and x["n"]==len(x["keys"]), "training order changed")
            for key in ("loss","grad_norm","lr","peak_gib","seconds"):
                check(math.isfinite(x[key]) and x[key]>=0, f"invalid {key} at {x['step']}")
        result.append(dict(epoch=epoch, steps=per_epoch, last_step=steps[-1]["step"],
                           queries=len(order), videos=len({train[k]["video_id"] for k in order}),
                           loss=mean(x["loss"] for x in steps), grad_norm=mean(x["grad_norm"] for x in steps),
                           first_lr=steps[0]["lr"], last_lr=steps[-1]["lr"],
                           checkpoint_steps=sum(bool(x["checkpointing"]) for x in steps),
                           seconds=math.fsum(x["seconds"] for x in steps),
                           peak_gib=max(x["peak_gib"] for x in steps)))
    return result


def evaluation_metrics(cfg, test, dev=False):
    observations, summaries, hashes = [], [], {}
    folder = "evaluation/dev" if dev else "evaluation"
    for model in (DEV_MODELS if dev else MODELS):
        data = keyed(rows(f"{folder}/{model}.jsonl"),len(test),model)
        check(set(data)==set(test), f"evaluation cohort changed for {model}")
        observed = []
        for key,meta in test.items():
            row = data[key]
            check(row["gt"]==meta["span"][0] and row["query"]==meta["query"] and
                  row["video_id"]==meta["video_id"] and abs(row["duration"]-meta["duration"])<1e-6,
                  f"GT or input identity changed for {model}/{key}")
            check(row["input_hashes"] and row["input_hashes"]==hashes.setdefault(key,row["input_hashes"]),
                  f"unpaired input hashes for {key}")
            scope = "Dev" if dev else "Pilot"
            check(row.get("condition",model)==model and row.get("scope",scope)==scope,
                  f"condition mismatch for {scope}/{model}/{key}")
            free = row["free"]
            check(0<len(free["ids"])<=cfg["max_tokens"], f"invalid generation length for {key}")
            for field in ("seconds","peak_gib"):
                check(math.isfinite(row[field]) and row[field]>=0, f"invalid {field} for {key}")
            score = score_response(free,row["gt"],row["duration"],key)
            score.update({field:row[field] for field in ("sample_key","query","video_id","gt")})
            observed.append(score)
        summary = summarize(model, observed)
        summary.update(seconds=math.fsum(a["seconds"] for a in data.values()),
                       peak_gib=max(a["peak_gib"] for a in data.values()),
                       output_tokens=sum(len(a["free"]["ids"]) for a in data.values()))
        observations.append(observed)
        summaries.append(summary)
    return summaries, observations


def dev_metrics(cfg,dev):
    metrics, obs = evaluation_metrics(cfg,dev,dev=True)
    for epoch, (row,current) in enumerate(zip(metrics,obs)):
        row["epoch"] = epoch
        row["delta_miou_pp"] = (row["miou"]-metrics[0]["miou"])*100
        for t in THRESHOLDS:
            tag = f"0{int(10*t)}"
            misses = len(dev)-metrics[0]["hits"+tag]
            recovered = sum(a["iou"]<t<=b["iou"] for a,b in zip(obs[0],current))
            harmed = sum(b["iou"]<t<=a["iou"] for a,b in zip(obs[0],current))
            check(row["hits"+tag]-metrics[0]["hits"+tag]==recovered-harmed,"Dev transitions mismatch")
            row["recovered"+tag] = recovered if epoch else None
            row["harmed"+tag] = harmed if epoch else None
            row["recovered_rate"+tag] = div(recovered,misses) if epoch else None
            row["harmed_rate"+tag] = div(harmed,len(dev)-misses) if epoch else None
    return metrics


def dev_tables(dev):
    base = dev[0]
    def tx(row,tag):
        if not row["epoch"]:
            return NA
        return f"{row['recovered'+tag]} / {row['harmed'+tag]}"
    return [
        "## Dev에서 확인한 epoch별 변화",
        f"Charades-STA train에서 학습과 겹치지 않게 고정한 {DEV_N}개 영상의 {DEV_N}개 query를 사용했다. "
        f"Base와 다섯 checkpoint의 응답은 총 {len(dev)*DEV_N}개다. 아래 Δ는 각 epoch의 mIoU에서 "
        "같은 Dev의 Base mIoU를 뺀 값이다. 이 표로 주 평가 checkpoint를 고르지 않는다.",
        table(["Dev 조건","mIoU %","Δ %p","R@0.3 %","R@0.5 %","R@0.7 %","파싱 실패","교정 / 훼손 @0.5","교정 / 훼손 @0.7"],[
            [r["model"],pc(r["miou"]),fmt(r["delta_miou_pp"],2,True) if r["epoch"] else NA,
             pc(r["r03"]),pc(r["r05"]),pc(r["r07"]),ratio(r["parse_missing"],r["queries"]),tx(r,"05"),tx(r,"07")]
            for r in dev]),
        f"교정은 Base 기준 미달에서 이상으로, 훼손은 기준 이상에서 미달로 바뀐 query 수다. "
        f"Dev의 Base 정답 수는 0.5 기준 {base['hits05']}개, 0.7 기준 {base['hits07']}개다. "
        "Dev와 pilot은 서로 다른 영상과 annotation을 사용하므로 합산하지 않는다."]


def confidence(row):
    if row["ci_low"] is None:
        return NA
    return f"[{fmt(row['ci_low'],3,True)}, {fmt(row['ci_high'],3,True)}]"


def write_report(cfg, free, paired, transition, counts, epochs, examples, train_gt_over, eval_gt_over, dev_gt_over, dev):
    from urllib.parse import quote

    base, sft = free
    primary, r05 = paired[0], paired[2]
    flip = transition[1]
    ci_note = ("mIoU 차이의 95% 구간은 0을 포함한다." if primary["ci_low"] <= 0 <= primary["ci_high"]
               else "mIoU 차이의 95% 구간 전체가 0보다 높다." if primary["ci_low"]>0
               else "mIoU 차이의 95% 구간 전체가 0보다 낮다.")
    # The fixed pilot has exactly one query per video. Keep the same tie break as the appendix.
    sample_keys = {x["video_id"]: x["sample_key"] for x in read("metadata/split_manifest.json")["eval"]}
    links = []
    for direction in ("개선","악화"):
        first = next((row for row in examples if row[0]==direction), None)
        if first:
            video, delta = first[1], first[6]
            key = quote(sample_keys[video], safe="")
            links.append(f"[최대 {direction} · {video} ({delta}%p)](detail.html#sample={key})")
    training_time = math.fsum(x["seconds"] for x in epochs)
    peak = max(r["peak_gib"] for r in [*free,*dev,*epochs])
    body = [
        f"# VTG · Zero-shot과 GT-SFT 비교 · Charades-TimeLens pilot {EVAL_N} query",
        f"평가 영상 {EVAL_V}개에서 같은 {EVAL_N}개 query를 짝지었다. "
        f"**Δ = GT-SFT(epoch {EPOCHS}) − Base(zero-shot)**이며 반올림 전 점수로 계산했다. "
        f"Charades-STA Dev {DEV_N}개는 학습 경과를 확인하는 별도 집합이다.",
        table(["지표","Base %",f"GT-SFT epoch {EPOCHS} %","Δ %p","Δ의 95% 구간 %p"],[
            [v["metric"],pc(base[k]),pc(sft[k]),fmt(v["delta"],3,True),confidence(v)]
            for k,v in zip(("miou","r03","r05","r07"),paired[:4])]),
        f"**Query별 tIoU**는 {counts['wins']}개에서 개선되고 {counts['losses']}개에서 악화됐다. "
        f"동률은 {counts['ties']}개였다. {ci_note}",
        f"**R@0.5** 정답은 {base['hits05']}개에서 {sft['hits05']}개로 변했다({fmt(r05['delta'],2,True)}%p). "
        f"Base 오답 {flip['base_misses']}개 중 {flip['recovered']}개를 교정했고 "
        f"정답 {flip['base_hits']}개 중 {flip['harmed']}개를 훼손했다.",
        *(["결과에서 보기 · " + " · ".join(links)] if links else []),
        "## 후속 RL 비교 기준",
        f"동일한 원본 모델과 초기 LoRA, Train {TRAIN_N}개와 epoch별 순서, optimizer 설정, "
        f"{cfg['total_steps']}회 update를 유지한다. 같은 pilot에 영상 입력·prompt·greedy 1회·"
        f"{cfg['max_tokens']} token 상한·채점 규칙을 그대로 적용한다. "
        "각 query에서 **RL − GT-SFT**와 **RL − Base**를 따로 계산하고, 학습용 rollout 비용도 별도로 기록한다.",
        "## 실험 조건과 평가 방법",
        f"Charades-STA train의 고정된 {TRAIN_N}개 query를 보상이나 후보 수로 거르지 않고 "
        f"{EPOCHS} epoch 동안 매번 한 번씩 학습했다. 총 {TRAIN_N*EPOCHS:,}회 입력을 사용했다. "
        f"학습 영상 {TRAIN_V}개와 평가 영상 {EVAL_V}개 사이의 원본 video ID 중복은 0개다.",
        "Base는 미세조정 전 Instruct checkpoint다. GT-SFT는 GT 시간 구간을 정답 응답으로 학습한 "
        f"마지막 checkpoint다. 평가 점수로 checkpoint를 선택하지 않았다. "
        f"두 조건에서 각각 한 번 greedy로 새로 생성해 총 {2*EVAL_N}개 응답을 평가했다.",
        "연속 시간 tIoU는 예측과 GT 구간의 교집합 길이를 합집합 길이로 나눈 값이다. 구간을 반올림하거나 영상 길이로 자르지 않는다. "
        "EOS 미도달, 시각 추출 실패, 음수 시작 또는 길이 0 이하인 구간은 0점이다. "
        "mIoU는 전체 query의 tIoU 평균, R@τ는 tIoU≥τ인 query의 비율이다. 두 지표 모두 높을수록 좋다.",
        table(["조건","유효 응답","시작 MAE 초","종료 MAE 초","파싱 실패","전체 실패","길이 초과"],[
            [r["model"],r["valid"],fmt(r["start_mae_s"],3),fmt(r["end_mae_s"],3),
             *[ratio(r[k],r["queries"]) for k in ("parse_missing","failed","over")]] for r in free]),
        "시작·종료 MAE는 각 조건의 유효 응답에서 해당 경계의 |예측−GT|를 평균한 값으로 낮을수록 좋다. "
        "파싱 실패는 구간을 추출하지 못한 경우이며 EOS 미도달과 겹칠 수 있다. 전체 실패는 0점 처리 사유의 합집합이다. "
        "길이 초과는 추출된 구간의 한쪽 경계가 영상 끝을 넘은 경우로 별도로 센다. 세 비율의 분모는 각 조건의 전체 query다.",
        "## 동일 query에서의 경계 오차 변화",
        table(["지표","유효 쌍","GT-SFT − Base (초)","Δ의 95% 구간 (초)"],[
            [v["metric"],v["n"],fmt(v["delta"],3,True),confidence(v)] for v in paired[4:]]),
        f"시작·종료 MAE 차이는 두 조건 모두에서 유효한 {counts['valid_pairs']}개 query만 짝지어 계산했다. "
        "음수이면 GT-SFT의 오차가 더 작다. mIoU와 R@ 차이는 실패를 포함한 전체 query를 사용한다.",
        "## 영상 단위 paired bootstrap",
        f"seed {BOOT_SEED}로 영상 ID {EVAL_V}개를 복원 추출하고, 선택한 영상의 모든 query를 두 조건에서 함께 포함했다. "
        f"이를 {DRAWS:,}회 반복해 query 평균 차이 분포의 2.5·97.5 백분위수를 사용했다. "
        "이 pilot에는 영상당 query가 한 개다. 한 seed의 탐색 결과이므로 이 구간은 재학습에 따른 변동을 반영하지 않는다.",
        *dev_tables(dev),
        "## 계산 비용과 해석 범위",
        f"평균 학습 loss는 첫 epoch에서 {fmt(epochs[0]['loss'],5)}, 마지막 epoch에서 {fmt(epochs[-1]['loss'],5)}였다. "
        "각 query의 정답 응답과 EOS에 대한 token 평균 cross entropy를 네 query 단위로 평균하고 "
        "epoch 내 64개 step의 평균을 냈다. 학습 loss가 낮을수록 정답 token에 부여한 확률이 높다.",
        f"학습 step 시간 합계는 {duration(training_time)}다. Pilot 평가 기록의 시간 합계는 Base {fmt(base['seconds'])}초, "
        f"GT-SFT {fmt(sft['seconds'])}초이며 Dev 여섯 조건은 {fmt(sum(x['seconds'] for x in dev))}초다. "
        f"학습·평가에서 기록한 GPU 최대 할당량은 {fmt(peak)} GiB다. "
        "모델 준비와 보고서 작성 시간을 합친 전체 경과 시간은 별도로 해석해야 한다.",
        f"GT 종료가 영상 길이를 넘는 annotation은 Train {train_gt_over}/{TRAIN_N}, Dev {dev_gt_over}/{DEV_N}, "
        f"Pilot {eval_gt_over}/{EVAL_N}개다. "
        "원래 정답을 유지했다. Charades-STA와 Charades-TimeLens는 서로 다른 annotation을 사용한다. "
        "이 비교는 정답 응답 학습 후의 변화만 측정하며, 보상 최적화나 추론 경로 선택 효과를 분리하지 않는다.",
        "## 재현 자료",
        f"Run ID `{cfg['run_id']}` · [실험 명세서](SPECIFICATION.md) · [교정·훼손과 예시](APPENDIX.md)",
        f"원자료와 검증 기록은 `{R}`에 있다. `bash run.sh`로 현재 run을 재개한다. "
        "아래 명령은 완료된 이 run에서 보고서만 다시 집계한다.",
        f"```bash\ncd {ROOT}\n../_shared/timelens/.venv_recovered/bin/python -B _lib/baseline_report.py\n```"]
    appendix = [
        f"# 부록 · Charades-TimeLens pilot {EVAL_N} query",
        "[핵심 보고서](REPORT.md) · [실험 명세서](SPECIFICATION.md)",
        "## 정답 기준별 변화",
        "교정은 Base의 tIoU가 기준 미만이고 GT-SFT가 기준 이상인 경우다. 훼손은 반대로 바뀐 경우다. "
        "비율은 각각 Base 오답 수와 정답 수로 나눈다. 순증은 교정 수에서 훼손 수를 뺀 값이다.",
        table(["기준","둘 다 정답","둘 다 오답","교정 / Base 오답","훼손 / Base 정답","순증"],[
            [fmt(x["threshold"],1),x["both_hit"],x["both_miss"],ratio(x["recovered"],x["base_misses"]),
             ratio(x["harmed"],x["base_hits"]),x["net"]] for x in transition]),
        "## 개선과 악화 사례",
        "각 방향에서 |ΔtIoU|가 가장 큰 서로 다른 영상의 사례를 최대 세 개씩 골랐다. 동률은 sample ID 순이다. "
        "구간과 경계 오차 변화의 단위는 초다. 음수는 해당 경계가 GT에 가까워졌다는 뜻이다. "
        "예측의 변화로부터 영상 속 행동을 정확히 이해했는지까지 판정할 수 없다.",
        table(["방향","영상","query","GT","Base","GT-SFT","ΔIoU %p","경계 절대오차 변화"],examples)
        if examples else "변화가 관측된 query가 없었다.",
        "## 생성 상태",
        "실패 원인은 EOS 미도달, 파싱 실패, 유효하지 않은 구간 순서로 하나씩 배정했다. "
        "이 세 항목의 합은 전체 실패 수다. 길이 초과는 독립 지표다. 동률은 |ΔtIoU|≤10⁻¹⁰으로 집계했다.",
        table(["조건","EOS 미도달","파싱 실패만","잘못된 구간","전체 실패","길이 초과","응답 token 합계"],[
            [r["model"],r["truncated"],r["parse"],r["nonpositive"],r["failed"],r["over"],r["output_tokens"]] for r in free]),
        "## Dev 응답 상태와 경계 오차",
        "MAE는 각 조건에서 유효한 응답만 대상으로 한다. 전체 실패와 길이 초과의 분모는 각 조건의 모든 Dev query다.",
        table(["Dev 조건","유효","전체 실패","길이 초과","시작 MAE 초","종료 MAE 초"],[
            [r["model"],r["valid"],ratio(r["failed"],r["queries"]),ratio(r["over"],r["queries"]),
             fmt(r["start_mae_s"],3),fmt(r["end_mae_s"],3)] for r in dev]),
        "## 재검증",
        "두 조건의 sample ID, video ID, query, GT, duration, 입력 hash를 대조했다. 응답별 실패 사유와 초과 여부를 "
        "검사하고 저장된 구간으로 tIoU를 다시 계산했다. 매 epoch에서 전체 학습 집합과 고정 순서를 실제 step별로 확인했다. "
        "paired bootstrap의 유효 반복 수와 원단위 지표는 CSV에 남겼다. 비율은 CSV에서 0–1, 표에서 %로 표시한다."]
    return "\n\n".join(body)+"\n", "\n\n".join(appendix)+"\n"


def specification(cfg, env, epochs, free, dev):
    opt, lora = cfg["optimizer"],cfg["lora"]
    settings = [
        ["Run ID",f"`{cfg['run_id']}`"],
        ["Base",f"`{cfg['model']}`"],
        ["Revision",f"`{cfg['revision']}`"],
        ["GPU",f"{env['gpu']} × 1"],
        ["환경",f"Python {str(env['python']).split()[0]} · PyTorch {env['torch']} · Transformers {env['transformers']} · flash-attn {env['flash_attn']}"],
        ["연산",f"{cfg['dtype']} · {cfg['attention']} · LoRA master weights와 optimizer state는 FP32"],
        ["Seed",cfg["seed"]],
        ["LoRA",f"rank {lora['rank']} · alpha {lora['alpha']} · dropout {lora['dropout']} · {cfg['trainable']:,} trainable parameters"],
        ["적용 위치",f"언어 decoder 36개 블록의 self-attention {', '.join(lora['targets'])} · 모든 Base 가중치 동결"],
        ["Optimizer",f"{opt['name']} · 기준 lr {opt['lr']:.2g} · weight decay {opt['weight_decay']} · gradient clipping {opt['clip']}"],
        ["Schedule",f"{opt['schedule']} · warmup {opt['warmup_steps']} steps"],
        ["Effective batch",f"microbatch {opt['microbatch']} × accumulation {opt['accumulation']} × GPU 1장 = {opt['microbatch']*opt['accumulation']} query"],
        ["학습량",f"{cfg['steps_per_epoch']} steps/epoch × {EPOCHS} epoch = {cfg['total_steps']} optimizer steps · {TRAIN_N*EPOCHS:,}회 입력"],
        ["평가",f"각 조건에서 query당 greedy 1회 · 최대 {cfg['max_tokens']}개 응답 token · 마지막 epoch 사용"]]
    content = [
        f"# 실험 명세서 · GT-SFT · Charades-TimeLens pilot {EVAL_N} query",
        "[핵심 보고서](REPORT.md) · [사례와 평가 검증](APPENDIX.md)",
        "## 설정과 학습 신호",
        table(["항목","기록"],settings),
        "학습 목표는 각 query에서 정답 응답과 EOS에 해당하는 token의 full-vocabulary cross entropy 평균이다. "
        "Teacher forcing으로 정답 시각을 초 단위 소수 첫째 자리로 직렬화한다. 응답과 EOS를 예측하는 위치에만 "
        "loss를 계산했다. 영상·prompt와 padding의 label을 −100으로 마스킹했다. 네 query의 loss를 평균해 한 번 업데이트했다. "
        "학습은 use_cache=False이며 누적 묶음 중 6,000 token을 초과한 입력이 있으면 "
        "non-reentrant gradient checkpointing을 적용했다.",
        "원본 Instruct 모델에서 LoRA와 optimizer를 새로 초기화했다. Train은 최초 추출한 256개 전체다. "
        "분기 가능 여부나 보상 차이에 따른 선별 없이 영상·query·GT만 사용했다. 매 epoch마다 전체 256개를 한 번씩 "
        "섞어 64·128·192·256·320 step에서 checkpoint를 남겼다. 각 query의 실제 노출은 모두 5회였다.",
        "## 입력과 출력",
        f"기존 VTG pilot의 {TRAIN_N}개 학습 query와 {EVAL_N}개 평가 query를 같은 순서로 선정하고 원본 annotation과 대조했다. "
        f"Dev는 Charades-STA train에서 분리한 {DEV_N}개 영상으로 구성했다. Train·Dev·Pilot의 원본 video ID는 서로 겹치지 않는다. "
        f"입력 순서는 `{cfg['input_order']}`이며 {cfg['fps']} FPS와 목표 면적 {cfg['area']:,} pixels를 적용했다. "
        "PTS 기반 frame sampling으로 시각에 가장 가까운 frame을 선택한다. 홀수 개이면 마지막 frame을 한 번 반복한다.",
        "기존 TimeLens prompt의 치환 위치에 query를 넣는다.",
        "```text\n"+cfg["prompt"]+"\n```",
        "GT-SFT 정답 응답 형식은 아래와 같으며 마지막에 EOS를 추가한다.",
        "```text\nThe event happens in {start:.1f} - {end:.1f} seconds.\n```",
        "## Epoch별 실측",
        table(["Epoch","입력","고유 영상","Steps","누적 step","평균 loss","평균 grad norm","시간 초","최대 GiB"],[
            [e["epoch"],e["queries"],e["videos"],e["steps"],e["last_step"],fmt(e["loss"],5),fmt(e["grad_norm"],5),
             fmt(e["seconds"]),fmt(e["peak_gib"])] for e in epochs]),
        table(["Epoch","첫 lr","마지막 lr","Gradient checkpointing 적용 step"],[
            [e["epoch"],f"{e['first_lr']:.8g}",f"{e['last_lr']:.8g}",e["checkpoint_steps"]] for e in epochs]),
        "평균 loss와 gradient norm은 step별 기록의 산술평균이다. 학습 시간은 해당 epoch의 step 시간 합계다. "
        "메모리는 해당 범위 안에 기록된 PyTorch 최대 할당량 중 최댓값으로, 1 GiB는 2³⁰ bytes다. "
        "GPU의 다른 프로세스가 차지한 메모리는 포함하지 않는다.",
        table(["평가 집합","조건","응답","총 시간 초","응답당 초","최대 GiB"],[
            [split,e["model"],e["queries"],fmt(e["seconds"]),fmt(e["seconds"]/e["queries"],3),fmt(e["peak_gib"])]
            for split,group in (("Pilot",free),("Dev",dev)) for e in group]),
        "평가 총 시간은 조건별 query 시간의 합계다. 응답당 시간은 이 값을 응답 수로 나눈 값이다."]
    frame = R / "validation/frame_check.json"
    if frame.exists():
        data = read("validation/frame_check.json")
        check(data["train_eval_sha_overlap"]==0 and data["prior_prompt_and_tensors_matched"]==TRAIN_N+EVAL_N,
              "frame checks incomplete or changed")
        content.extend(["## 입력 검증",
            f"기존 pilot과 prompt·입력 텐서가 일치한 경우는 {data['prior_prompt_and_tensors_matched']}건이다. "
            f"Train과 평가 영상 간 파일 SHA-256 중복은 0건이다. 별도 입력 검증은 {fmt(data['elapsed'])}초 걸렸다."])
        frames = data.get("source_checks",[])
        if frames:
            def stats(field):
                vals = [v[field] for v in frames]
                return f"{mean(vals):,.1f} ({min(vals):,}–{max(vals):,})"
            content.append(table(["전체 입력","평균 (최소–최대)"],[
                ["Frame 수 (padding 포함)",stats("frames")],["Visual token 수",stats("visual_tokens")],
                ["입력 token 수",stats("input_tokens")]]))
    progress = R / "logs/progress.log"
    if progress.is_file():
        times = {}
        for line in progress.read_text(encoding="utf-8").splitlines():
            if not line.startswith('{"timestamp":'):
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if event.get("run_id")==cfg["run_id"] and event.get("stage") in ("loading","GPU complete"):
                times.setdefault(event["stage"],datetime.fromisoformat(event["timestamp"]))
        if "GPU complete" in times and "loading" in times:
            elapsed = (times["GPU complete"] - times["loading"]).total_seconds()
            content.append(f"모델 로딩 시작부터 마지막 GPU 검증까지 실제 경과 시간은 {duration(elapsed)} "
                           f"({fmt(elapsed)}초)다. 재개 대기 시간이 있으면 포함하며 보고서 생성은 제외한다.")
    smoke = read("validation/smoke.json")
    content.extend(["## 첫 update 검증",
        f"첫 batch의 {smoke['gradient_accumulation']}개 개별 loss 평균은 {fmt(smoke['loss'],6)}, "
        f"gradient norm은 {fmt(smoke['grad_norm'],6)}이었다. EOS와 label shift, 응답 외 영역의 mask, "
        f"전체 어휘 loss, 학습 모듈 {smoke['modules']}개 및 동결 파라미터의 gradient 부재를 점검했다. "
        "첫 update는 320회 학습에 포함한다.",
        "## 재현과 비교를 위해 고정한 항목",
        "고정 cohort에서 매 epoch 새 순서를 생성했다. `metadata/order.json`에 epoch별 ID 순서를 저장했다. "
        "`artifacts/common/charades_pilot/protocol.json`에 네 query 단위의 batch 경계와 초기 LoRA 가중치 "
        "hash, step별 learning rate를 보존했다. 실제 학습 순서와 전체 step의 고정 학습률을 대조했다.",
        f"AdamW의 β는 {opt.get('betas',NA)}, ε는 {opt.get('eps',NA)}이다. "
        "첫 step부터 마지막 step까지 동일한 학습률을 사용했다. 각 epoch에서 adapter와 재개 상태를 저장했다.",
        "## 원본 영상과 시각 검증"])
    audit = read("validation/dev_check.json")
    content.extend([
        "Train과 Dev에서 공식 Charades-STA test, Charades-TimeLens 전체 평가 영상과 기존 pilot900을 제외했다. "
        "Train·Dev·Pilot을 두 집합씩 대조했을 때 원본 video ID와 파일 SHA-256의 중복은 모두 0건이었다. "
        "Train과 Dev를 각각 세 제외 목록과 대조한 결과도 0건이었다. "
        "시각 단위는 초다. PTS에서 k/2초에 가장 가까운 frame을 재확인했다. GT 종료가 길이를 넘은 경우를 "
        "annotation의 영상 길이와 실제 decode한 frame 수 ÷ 원본 FPS 두 기준으로 구분했다. 정답은 수정하지 않았다.",
        table(["집합","Query","영상","고유 SHA-256","PTS 검증","GT 초과 · annotation","GT 초과 · decode"],[
            [key.capitalize(), *[audit["groups"][key][field] for field in
                ("queries","videos","unique_sha256","pts_verified","gt_end_after_duration","gt_end_after_decoded_duration")]]
            for key in ("train","dev","pilot")])])
    content.extend(["## 원자료",
        f"실행 디렉터리는 `{R}`이다. `metadata/split_manifest.json`과 `metadata/order.json`은 "
        "고정 cohort와 epoch별 순서를 기록한다. `metadata/dev_manifest.json`은 별도 Dev 목록이다. "
        "`evaluation/`과 `evaluation/dev/`의 조건별 응답, `training/GT-SFT.jsonl`의 "
        "step 로그를 읽어 집계한다. `metrics/`에 조건별 성능, paired 차이, 기준별 교정·훼손 및 학습 비용을 보관한다. "
        "입력 기록과 생성된 보고서의 SHA-256은 `validation/report.json`에서 확인할 수 있다."])
    return "\n\n".join(content)+"\n"


def generate():
    """Refuse partial or misaligned runs before writing any result files."""
    cfg = read("metadata/config.json")
    env = read("metadata/environment.json")
    train, test, dev_set = check_split(cfg, read("metadata/split_manifest.json"),read("metadata/dev_manifest.json"))
    audit = read("validation/dev_check.json")
    check(audit["passed"] and audit["time_unit"]=="seconds" and audit["target_fps"]==cfg["fps"],
          "Dev timing or source validation failed")
    check(audit["dev_manifest_sha256"]==digest(R/"metadata/dev_manifest.json") and
          audit["split_manifest_sha256"]==digest(R/"metadata/split_manifest.json"), "source audit changed")
    for key,source in (("train",train),("pilot",test),("dev",dev_set)):
        stats = audit["groups"][key]
        check(all(stats[x]==len(source) for x in ("queries","videos","unique_sha256","pts_verified")),
              f"{key} source/PTS validation incomplete")
        check(stats["gt_end_after_duration"]==sum(x["span"][0][1]>x["duration"] for x in source.values()),
              f"{key} duration flags differ")
    check(len(audit["pairs"])==3 and all(not p["id_overlap"] and not p["sha_overlap"] for p in audit["pairs"].values()),
          "source identity overlap")
    check(audit["external"] and all(v[field]==0 for v in audit["external"].values()
          for field in ("train_id_overlap","train_sha_overlap","dev_id_overlap","dev_sha_overlap")), "forbidden overlap")
    plan = read("metadata/order.json")
    order = plan["epochs"]
    if "eval" in plan:
        check(plan["eval"]==list(test), "fixed evaluation order changed")
    for field,name in (("split_sha256","metadata/split_manifest.json"),("order_sha256","metadata/order.json")):
        if field in cfg:
            check(cfg[field]==digest(R/name), f"checksum mismatch for {name}")
    log = list(rows(TRAIN_LOG))
    epochs = training_metrics(cfg,train,order,log)
    smoke = read("validation/smoke.json")
    check(all(smoke[key] for key in ("passed","causal_shift","eos","masked_prompt","full_vocabulary","frozen_gradients")),
          "first-batch verification failed")
    check(smoke["trainable"]==cfg["trainable"]==3833856 and smoke["modules"]==72 and
          smoke["optimizer_updates"]==1 and smoke["gradient_accumulation"]==4 and
          [x["key"] for x in smoke["first_batch"]]==log[0]["keys"] and smoke["grad_norm"]>0 and
          math.isclose(smoke["loss"],log[0]["loss"]) and math.isclose(smoke["loss"],mean(smoke["individual_loss"])),
          "first-batch loss, order or adapter mismatch")
    common = ROOT / "artifacts/common/charades_pilot"
    protocol = common / "protocol.json"
    if protocol.is_file():
        frozen = json.loads(protocol.read_text(encoding="utf-8"))
        check(frozen["lr_by_optimizer_step"]==[r["lr"] for r in log], "learning rate differs from protocol")
        check(all(cfg[k]==v for k,v in frozen["shared"].items()), "configuration differs from protocol")
    comparison = read("validation/comparison.json")
    for key,expected in (("steps",cfg["total_steps"]),("epochs",EPOCHS),("training_exposures",TRAIN_N*EPOCHS),
                         ("passed",True),("run_id",cfg["run_id"]),("identical_eval_inputs",EVAL_N),
                         ("identical_dev_inputs",DEV_N),("dev_responses",DEV_N*len(DEV_MODELS)),
                         ("pilot_responses",EVAL_N*len(MODELS))):
        check(comparison[key]==expected, f"GPU and report disagree on {key}")
    for field,path in (("protocol_sha256",protocol),("inputs_sha256",common/"input_hashes.json"),
                       ("adapter_sha256",R/"adapters/GT-SFT/adapter_model.safetensors")):
        check(comparison[field]==digest(path), f"checksum mismatch for {field}")
    checkpoints = read("validation/checkpoints.json")
    check(checkpoints["passed"] and checkpoints["run_id"]==cfg["run_id"] and
          [c["steps"] for c in checkpoints["checkpoints"]]==[e["last_step"] for e in epochs],
          "adapter or resumption state not verified for every epoch")
    dev = dev_metrics(cfg,dev_set)
    free, observed = evaluation_metrics(cfg,test)
    paired, transition, counts = paired_metrics(*observed)
    for j,name in enumerate(("miou","r03","r05","r07")):
        delta = (free[1][name]-free[0][name])*100
        check(abs(delta-paired[j]["delta"])<1e-8, f"paired {name} mismatch")
        if j:
            check(abs(delta-100*transition[j-1]["net"]/EVAL_N)<1e-8, f"transition {name} mismatch")
    check(sum(counts[k] for k in ("wins","losses","ties"))==EVAL_N, "unpaired counts")
    over = [sum(x["span"][0][1] > x["duration"] for x in data.values()) for data in (train,test,dev_set)]
    report, appendix = write_report(cfg,free,paired,transition,counts,epochs,quality_examples(*observed),*over,dev)
    spec = specification(cfg,env,epochs,free,dev)
    output = {OUT/"REPORT.md":report, OUT/"APPENDIX.md":appendix, OUT/"SPECIFICATION.md":spec}
    for name,data in (("free",free),("dev",dev),("paired",paired),("thresholds",transition),("training",epochs)):
        output[R / "metrics" / f"{name}.csv"] = csv_text(data)
    inputs = ["metadata/config.json","metadata/environment.json","metadata/split_manifest.json","metadata/order.json",
              TRAIN_LOG,"metadata/dev_manifest.json","validation/dev_check.json",
              *[f"evaluation/{m}.jsonl" for m in MODELS],*[f"evaluation/dev/{m}.jsonl" for m in DEV_MODELS]]
    for name in ("frame_check","smoke","comparison","exposures","checkpoints"):
        if (R / f"validation/{name}.json").is_file():
            inputs.append(f"validation/{name}.json")
    if (R/"metadata/evaluation_plan.json").is_file():
        inputs.append("metadata/evaluation_plan.json")
    for path,text in output.items():
        save(path,text)
        check(path.read_text(encoding="utf-8")==text, f"failed to verify {path.name}")
    info = dict(complete=True,passed=True,run_id=cfg["run_id"],scope="pilot",queries=EVAL_N,videos=EVAL_V,
                train_queries=TRAIN_N,train_videos=TRAIN_V,steps=cfg["total_steps"],epochs=EPOCHS,
                evaluation={m:EVAL_N for m in MODELS},metrics=free,training=epochs,paired=paired,counts=counts,
                dev_evaluation={m:DEV_N for m in DEV_MODELS},dev_metrics=dev,exposures_per_query=EPOCHS,
                transitions=transition,bootstrap={"unit":"video_id","draws":DRAWS,"seed":BOOT_SEED},
                source_sha256={name:digest(R/name) for name in inputs},
                output_sha256={os.path.relpath(path,ROOT):digest(path) for path in output})
    save(R / "validation/report.json",json.dumps(info,indent=2,ensure_ascii=False,allow_nan=False)+"\n")
    return info


def self_test():
    """Tiny CPU regression tests. Never write into a run."""
    samples = {}
    for label,pair,eos,fail,over,expected in [
        ("perfect",[1,3],True,None,False,1.),("late",[2,4],True,None,False,1/3),
        ("outside",[1,5],True,None,True,.5),("truncated",[1,3],False,"truncated",False,0.),
        ("empty",None,True,"parse",False,0.),("inverted",[3,1],True,"nonpositive",False,0.)]:
        resp = dict(interval=pair,eos=eos,failure=fail,over=over,iou=expected)
        samples[label] = score_response(resp,[1,3],4,label)
    def make(scores):
        return [dict(samples[key],sample_key=str(i),video_id="x" if i<2 else "y") for i,key in enumerate(scores)]
    a = make(("perfect","empty","late"))
    b = make(("late","perfect","outside"))
    p,t,c = paired_metrics(a,b,256)
    check(abs(p[0]["delta"]-100*(1-2/3+.5-1/3)/3)<1e-8, "query weighting")
    check(p[0]["videos"]==2 and p[4]["n"]==2, "cluster or MAE denominator")
    check(t[1]["recovered"]==2 and t[1]["harmed"]==1 and c["losses"]==1, "paired threshold")
    check(paired_metrics(a,b,256)==(p,t,c), "bootstrap stability")
    none = make(("empty","empty","empty"))
    check(paired_metrics(none,b,8)[0][4]["delta"] is None, "empty MAE")
    try:
        keyed([a[0],a[0]],2,"duplicate test")
    except ValueError:
        pass
    else:
        raise AssertionError("duplicate accepted")
    return {"passed":True,"scoring_cases":len(samples),"paired_and_clustered":True}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Charades-TimeLens pilot96 report")
    parser.add_argument("--self-test",action="store_true")
    args = parser.parse_args()
    print(json.dumps(self_test() if args.self_test else generate(),ensure_ascii=False,allow_nan=False))
