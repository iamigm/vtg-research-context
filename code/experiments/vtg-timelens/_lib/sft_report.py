"""CPU checks and paired Pilot tables for GT-SFT, using only B predictions."""
from __future__ import annotations

import csv
import io
import math
import os
from collections import Counter
from pathlib import Path

import numpy as np
from tokenizers import Tokenizer

import cohort
import decoding
from provenance import COM, MODEL, read, save, sha, write
import train_sft

TAGS = {"test":("Base","epoch_5"),"val":("Base",)+tuple(f"epoch_{e}" for e in range(1,6))}
NAMES = {"Base":"Zero-shot",**{f"epoch_{e}":f"GT-SFT epoch {e}" for e in range(1,6)}}


def _table(path,rows):
    f = io.StringIO(newline="")
    writer = csv.DictWriter(f,fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    write(path,f.getvalue())


def _require(ok,error):
    if not ok:
        raise ValueError("GT-SFT validation failed: "+error)


def validate_responses(rows,split,common=COM):
    """Key-align all methods and reconstruct their predictions from token IDs."""
    tok = Tokenizer.from_file(str(MODEL/"tokenizer.json"))
    size = tok.get_vocab_size()
    stop = read(MODEL/"generation_config.json")["eos_token_id"]
    eos = set(stop if isinstance(stop,list) else [stop])
    sources = {(scope,s["sample_key"]):s for scope in TAGS for s in split[scope]}
    expected = {(scope,tag,key) for scope,key in sources for tag in TAGS[scope]}
    groups,metas = {},{}
    for r in rows:
        scope,tag,key = r["scope"],r["tag"],r["sample_key"]
        index = scope,tag,key
        _require(index in expected and index not in groups,str(index))
        s = sources[scope,key]
        if key not in metas:
            f = common/"inputs"/key/"B.json"
            m = read(f)
            p = cohort.load_plan(s)
            _require(m["sample_key"]==key and m["video_id"]==s["video_id"] and m["condition"]=="B" and
                     not m["uses_gt"] and m["source_sha256"]==s["source_sha256"] and
                     m["frame_ids"]==m["rgb_ids"]==p["conditions"]["B"]["frame_ids"] and
                     m["source_pts"]==p["conditions"]["B"]["source_pts"] and
                     m["time_strings"]==[f"<{t:.1f} seconds>" for t in p["conditions"]["B"]["centers"]],
                     "B frame IDs or time labels "+key)
            metas[key] = m,sha(f)
        m,meta_sha = metas[key]
        _require(r["video_id"]==s["video_id"] and r["query"]==s["query"] and r["gt"]==s["span"][0] and
                 r["duration"]==s["D"] and r["condition"]=="B", "sample "+key)
        _require(all(r[k]==m[k] for k in ("input_hash","input_tokens","visual_tokens")) and
                 r.get("input_metadata_sha256",meta_sha)==meta_sha, "input hashes "+key)
        ids = r["ids"]
        _require(0<len(ids)<=64 and all(type(t) is int and 0<=t<size for t in ids) and
                 not eos.intersection(ids[:-1]) and (ids[-1] in eos or len(ids)==64), "EOS or cap "+key)
        text = tok.decode(ids,skip_special_tokens=True)
        parsed = decoding.parsed(text,ids[-1] in eos)
        _require(text==r["answer"] and all(parsed[k]==r[k] for k in ("failure","interval")) and
                 r.get("eos",parsed["eos"]) is parsed["eos"], "token decode "+key)
        value = 0.0
        if not parsed["failure"]:
            a,b = parsed["interval"]
            c,d = s["span"][0]
            value = max(0,min(b,d)-max(a,c))/max(1e-12,max(b,d)-min(a,c))
        _require(math.isfinite(r["iou"]) and 0<=r["iou"]<=1 and
                 math.isclose(value,r["iou"],abs_tol=1e-12,rel_tol=0), "tIoU "+key)
        _require(all(math.isfinite(r[k]) and r[k]>=0 for k in ("seconds","peak_gib")), "cost "+key)
        groups[index] = r
    _require(groups.keys()==expected,"incomplete scope, epoch or query coverage")
    return {(scope,tag):[groups[scope,tag,s["sample_key"]] for s in split[scope]]
            for scope in TAGS for tag in TAGS[scope]}


def summarize(groups):
    evaluation,paired = [],[]
    for scope,tags in TAGS.items():
        base = groups[scope,"Base"]
        zero = np.array([r["iou"] for r in base])
        n = len(base)
        draws = np.random.default_rng(42).integers(n,size=(2000,n))
        for tag in tags:
            rows = groups[scope,tag]
            scores = np.array([r["iou"] for r in rows])
            delta = scores-zero
            ci = np.percentile(delta[draws].mean(1),[2.5,97.5])
            failures = Counter(r["failure"] for r in rows)
            stats = dict(scope=scope,tag=tag,n=n,miou=float(scores.mean()),delta=float(delta.mean()),
                         ci_low=float(ci[0]),ci_high=float(ci[1]),parse_failed=failures["parse"],
                         parse_failed_rate=failures["parse"]/n,truncated=failures["truncated"],
                         nonpositive=failures["nonpositive"],invalid=n-failures[None],
                         improved=int((delta>0).sum()),unchanged=int((delta==0).sum()),worse=int((delta<0).sum()),
                         seconds=sum(r["seconds"] for r in rows),peak_gib=max(r["peak_gib"] for r in rows),
                         generated_tokens=sum(len(r["ids"]) for r in rows))
            for h,p in ((.5,"r5"),(.7,"r7")):
                b,t = zero>=h,scores>=h
                recovered = int((t&~b).sum())
                harmed = int((~t&b).sum())
                _require(recovered-harmed==int(t.sum()-b.sum()),"recall identity")
                stats.update({p:float(t.mean()),p+"_delta":(recovered-harmed)/n,
                              p+"_recovered":recovered,p+"_harmed":harmed,
                              p+"_miss":int((~b).sum()),p+"_hit":int(b.sum())})
            evaluation.append(stats)
            if tag!="Base":
                for old,new in zip(base,rows):
                    _require(old["sample_key"]==new["sample_key"] and old["input_hash"]==new["input_hash"],
                             "paired alignment")
                    paired.append(dict(scope=scope,tag=tag,sample_key=old["sample_key"],video_id=old["video_id"],
                                       base_iou=old["iou"],iou=new["iou"],delta=new["iou"]-old["iou"],
                                       r5_change=int(new["iou"]>=.5)-int(old["iou"]>=.5),
                                       r7_change=int(new["iou"]>=.7)-int(old["iou"]>=.7)))
    return evaluation,paired


def training_table(rows):
    result = []
    for e in range(1,6):
        steps = [r for r in rows if r["epoch"]==e]
        _require(len(steps)==64 and sum(r["n"] for r in steps)==256,"training coverage")
        result.append(dict(epoch=e,step=steps[-1]["step"],updates=len(steps),exposures=sum(r["n"] for r in steps),
                           mean_loss=sum(r["loss"] for r in steps)/len(steps),
                           avg_grad_norm=sum(r["grad_norm"] for r in steps)/len(steps),
                           checkpointed_updates=sum(r["checkpointing"] for r in steps),
                           seconds=sum(r["seconds"] for r in steps),peak_gib=max(r["peak_gib"] for r in steps)))
    return result


def _pair_text(base,new):
    escape = lambda s: str(s).replace("|","&#124;").replace("\n"," ").replace("<","&lt;")
    def fmt(pair):
        return "파싱 실패" if pair is None else f"{pair[0]:g}–{pair[1]:g}"
    change = 100*(new["iou"]-base["iou"])
    if base["failure"] or new["failure"]:
        reason = f'{base["failure"] or "유효"} → {new["failure"] or "유효"}'
    else:
        a,b = [abs(base["interval"][k]-base["gt"][k])-abs(new["interval"][k]-base["gt"][k]) for k in (0,1)]
        reason = f"시작 {a:+.1f}, 종료 {b:+.1f}"
    return (f'| {escape(base["video_id"])} | {escape(base["query"])} | {fmt(base["gt"])} | '
            f'{fmt(base["interval"])} | {fmt(new["interval"])} | {change:+.2f} | {reason} |')


def render(run,out,split,groups,evaluation,training,cfg):
    base,end = evaluation[:2]
    assert base["tag"]=="Base" and end["scope"]=="test" and end["tag"]=="epoch_5"
    trend = "높아졌다" if end["delta"]>0 else "낮아졌다" if end["delta"]<0 else "같았다"
    direction = ("이 구간은 0을 포함해 평균 효과의 방향을 확정하기 어렵다." if
                 end["ci_low"]<=0<=end["ci_high"] else "이 구간은 0을 포함하지 않는다.")
    lines = [
        "# Charades-TimeLens · GT-SFT · pilot 256",
        "",
        f'Test 256개에서 GT-SFT epoch 5의 mIoU는 {100*end["miou"]:.2f}점으로, '
        f'Zero-shot {100*base["miou"]:.2f}점과 비교해 {trend} '
        f'(차이 {100*end["delta"]:+.2f}점, paired bootstrap 95% 구간 '
        f'{100*end["ci_low"]:+.2f}~{100*end["ci_high"]:+.2f}점). {direction} '
        f'R@0.5 기준으로 기존 오답 {end["r5_miss"]}개 중 {end["r5_recovered"]}개를 교정했고, '
        f'기존 정답 {end["r5_hit"]}개 중 {end["r5_harmed"]}개를 훼손했다. '
        f'R@0.5 변화는 {100*end["r5_delta"]:+.2f}%p다.',
        "",
        "## 고정한 평가 조건",
        "",
        "Charades-TimeLens에서 Train 256개, Val 96개, Test 256개를 분리했다. 각 영상에서 query 하나를 사용했다. "
        "세 집합 사이에 원본 video ID와 파일 SHA-256 중복이 없다. Test는 탐색용 pilot이며 Val은 학습 경과를 확인하는 데 썼다. "
        "주 비교 시점은 평가 전에 epoch 5로 고정했다. Test는 두 조건으로 512개, Val은 여섯 조건으로 576개 응답을 비교한다.",
        "",
        "동일한 B 입력으로 평가했다. 원본 PTS 기준 길이 D초에서 처음과 끝에 잔여 시간을 균등하게 두고 "
        "완전한 1초마다 2장을 골랐다. 기존 종횡비와 목표 100,352 pixels/frame을 적용했다. "
        "영상과 TimeLens query 순으로 입력해 전 어휘 greedy로 EOS까지 최대 64개 token을 생성했다. "
        "각 응답의 입력 해시, 시간 표기, token ID, 원문, 파싱 상태와 tIoU를 재검산했다.",
        "",
        "## 평가 결과",
        "",
        "| 집합 | 조건 | mIoU | 차이(점) | R@0.5(%) | R@0.7(%) | 교정/훼손 @0.5 | 교정/훼손 @0.7 | 파싱 실패(%) | EOS 미도달 | 비양수 구간 | 시간(s) | peak(GiB) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in evaluation:
        lines.append(f'| {r["scope"].title()} | {NAMES[r["tag"]]} | {100*r["miou"]:.2f} | {100*r["delta"]:+.2f} | '
                     f'{100*r["r5"]:.2f} | {100*r["r7"]:.2f} | {r["r5_recovered"]}/{r["r5_harmed"]} | '
                     f'{r["r7_recovered"]}/{r["r7_harmed"]} | {100*r["parse_failed_rate"]:.2f} | '
                     f'{r["truncated"]} | {r["nonpositive"]} | {r["seconds"]:.1f} | {r["peak_gib"]:.2f} |')
    lines += [
        "",
        "tIoU는 두 연속 구간의 교집합 길이를 합집합 길이로 나눈 값이다. 채점 중 시각을 반올림하거나 영상 길이로 자르지 않았다. "
        "파싱 실패, EOS 미도달, 비양수 구간은 0점이다. 파싱 실패율은 EOS에 도달했지만 구간을 읽지 못한 응답 수를 전체 query 수로 나눈 값이다.",
        "",
        "mIoU는 전체 tIoU 평균에 100을 곱한 점수다. R@τ는 tIoU가 τ 이상인 query 비율이다. 두 지표 모두 높을수록 좋다. "
        "차이는 같은 집합의 Zero-shot 대비 값이다. 교정은 임계값 미만에서 이상으로, 훼손은 이상에서 미만으로 바뀐 건수다. "
        "두 건수의 차이를 전체 query 수로 나누면 Recall 변화와 같다. 영상 단위로 두 결과를 함께 2,000회 복원 추출해 "
        "평균 차이의 2.5·97.5 백분위수를 계산했다(seed 42). CSV의 점수와 비율은 0~1, 차이는 −1~1 척도다.",
        "",
        "## Test 변화 사례",
        "",
        f'tIoU가 개선된 영상은 {end["improved"]}개, 악화된 영상은 {end["worse"]}개, 동률은 {end["unchanged"]}개다. '
        "각 방향에서 변화 폭이 큰 순서로 최대 두 사례를 골랐다. 마지막 열은 Zero-shot의 경계 절대 오차에서 "
        "GT-SFT의 오차를 뺀 초 단위 값으로, 양수일 때 해당 경계가 GT에 가까워졌다.",
        "",
        "| Video ID | Query | GT(s) | Zero-shot(s) | Epoch 5(s) | tIoU 차이(점) | 경계 오차 감소(s) |",
        "|---|---|---|---|---|---:|---|"]
    pairs = list(zip(groups["test","Base"],groups["test","epoch_5"]))
    for sign in (1,-1):
        changed = [p for p in pairs if sign*(p[1]["iou"]-p[0]["iou"])>0]
        changed.sort(key=lambda p:(-sign*(p[1]["iou"]-p[0]["iou"]),p[0]["sample_key"]))
        lines.extend(_pair_text(*p) for p in changed[:2])
    if end["unchanged"]==end["n"]:
        lines.append("| 변화 없음 | — | — | — | — | 0 | — |")
    lines += [
        "",
        "## 학습과 연산량",
        "",
        "새 LoRA와 AdamW를 seed 42로 초기화했다. 언어 decoder 36개 블록의 q_proj와 v_proj 72개 모듈에 "
        "rank 8, alpha 16, dropout 0을 적용해 3,833,856개 파라미터를 학습했다. BF16 forward와 FP32 LoRA 및 optimizer를 썼다. "
        "정답 구간을 소수 첫째 자리로 직렬화한 응답과 EOS에만 전 어휘 cross-entropy를 적용했다. "
        "영상·prompt·padding은 마스킹했다. microbatch 1, gradient accumulation 4, 고정 학습률 2×10⁻⁵, "
        "warmup 0, weight decay 0, gradient clipping 1을 사용했다. 묶음에 6,000 token 초과 입력이 있으면 "
        "non-reentrant gradient checkpointing을 적용했다.",
        "",
        "| Epoch | 누적 update | 노출 | 평균 loss | 평균 gradient norm | checkpointing update | 시간(s) | peak(GiB) |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in training:
        lines.append(f'| {r["epoch"]} | {r["step"]} | {r["exposures"]} | {r["mean_loss"]:.5f} | '
                     f'{r["avg_grad_norm"]:.4f} | {r["checkpointed_updates"]} | {r["seconds"]:.1f} | {r["peak_gib"]:.2f} |')
    lines += [
        "",
        f'각 epoch에 256개 query를 한 번씩 사용했다. 320회 업데이트와 1,280회 노출을 검증했다. '
        f'학습 step 시간 합계는 {sum(r["seconds"] for r in training):.1f}초다. '
        "loss는 각 응답의 token 평균 cross-entropy를 query 단위로 평균한 값으로 낮을수록 학습 정답에 높은 확률을 부여한다. "
        "gradient norm은 clipping 직전의 L2 norm을 step별로 평균했다.",
        "",
        "학습 시간은 입력 대기와 forward, backward, optimizer update, 파라미터 해시 검증을 포함한 step 시간의 합이다. "
        "평가 시간은 응답별 GPU 전송과 greedy 생성 시간을 합한 값으로 재사용한 응답도 최초 실행 시간을 포함한다. "
        "두 시간 모두 checkpoint 저장과 보고서 생성은 제외한다. peak는 해당 구간에 관측한 최대 GPU 할당 메모리다.",
        "",
        "## 재현",
        "",
        f'Run ID `{cfg["run_id"]}` · Qwen3-VL-8B-Instruct · revision `{cfg["revision"]}` · H200 1장',
        "",
        "프로젝트 루트에서 `bash run.sh sft`로 학습과 평가를 실행하고, 저장된 결과로 보고서만 다시 만들 때는 "
        "`bash run.sh report gt_sft`를 실행한다.",
        ""]
    for name in ("evaluation","training","paired"):
        relative = os.path.relpath(run/"metrics"/(name+".csv"),out)
        lines.append(f"- [{name}.csv]({relative})")
    return "\n".join(lines)+"\n"


def generate(run,out,split):
    run,out = Path(run),Path(out)
    checked = train_sft.verify_training(split)
    cfg = read(run/"metadata/config.json")
    assert checked["passed"] and checked["run_id"]==cfg["run_id"]
    responses = run/"evaluation/responses.jsonl"
    rows = train_sft.lines(responses)
    groups = validate_responses(rows,split)
    summary,paired = summarize(groups)
    training = training_table(train_sft.lines(train_sft.LOG))
    for name,table in (("evaluation",summary),("paired",paired),("training",training)):
        _table(run/"metrics"/(name+".csv"),table)
    text = render(run,out,split,groups,summary,training,cfg)
    write(out/"REPORT.md",text)
    result = dict(passed=True,run_id=cfg["run_id"],train_steps=checked["steps"],
                  matched_val_inputs=len(split["val"]),matched_test_inputs=len(split["test"]),
                  responses=len(rows),terms_recomputed=True,rows_sha256=sha(responses),
                  report_sha256=sha(out/"REPORT.md"),primary=summary[1])
    save(run/"validation/report.json",result)
    return result
