"""Render the recorded Charades pilot's execution specification without loading a model."""
import csv
from datetime import datetime
import json
from pathlib import Path
import re
from statistics import mean
import os

ROOT = Path(__file__).resolve().parents[1]
SCOPE = Path("grounding/start_branch/pilot/96")
R = ROOT / "artifacts/runs" / SCOPE
OUT = ROOT / "results" / SCOPE


def read(path):
    return json.loads((R / path).read_text())


def rows(name):
    with (R / "metrics" / (name + ".csv")).open(newline="") as stream:
        return list(csv.DictReader(stream))


def ref(name, label):
    path = R / name
    assert path.is_file(), path
    return f"[{label}]({os.path.relpath(path, OUT)})"


def generate():
    cfg, env, plan = [read(f"metadata/{k}.json") for k in ("config", "environment", "train")]
    valid = read("validation/report.json")
    smoke, frames = read("validation/smoke.json"), read("validation/frame_check.json")
    assert valid["complete"] and cfg["run_id"] == valid["run_id"]
    opt, lora = cfg["optimizer"], cfg["lora"]
    models = cfg["conditions"][1:]
    n, used, steps = len(plan["keys"]), len(plan["order"]), plan["steps"]
    batch = opt["microbatch"] * opt["accumulation"]
    assert used == steps * batch == len(set(plan["order"]))
    assert set(plan["order"]) <= set(plan["keys"]) and steps == opt["max_steps"]
    schedule = {x["stage"]: x for x in rows("timing")}
    training = {x["model"]: x for x in rows("training")}
    def seconds(prefix):
        return sum(float(x["seconds"]) for k, x in schedule.items() if k.startswith(prefix))
    peak = max(float(x["peak_gib"]) for x in schedule.values())
    events = [json.loads(s) for s in (R / "logs/progress.log").read_text().splitlines()
              if s.startswith('{"timestamp":')]
    last = next(i for i, e in enumerate(events) if e["stage"] == "patch " + models[-1]
                and e["completed"] == e["total"])
    start = next(e for e in reversed(events[:last]) if e["stage"] == "loading")
    t0, t1 = [datetime.fromisoformat(e["timestamp"]) for e in (start, events[last])]
    elapsed = (t1 - t0).total_seconds()
    assert len(schedule) == 13 and elapsed >= seconds("")
    # Sum tensor shapes from the safetensors headers. Never load model weights.
    import math
    base_params = 0
    for shard in sorted(Path(cfg["model"]).glob("model-*.safetensors")):
        with shard.open("rb") as fp:
            header = json.loads(fp.read(int.from_bytes(fp.read(8), "little")))
        base_params += sum(math.prod(tensor["shape"]) for key, tensor in header.items()
                           if key != "__metadata__")
    assert base_params > 0
    gpu = env["gpu_stats"]
    mem = int(re.search(r"/\s*(\d+)MiB", gpu)[1])
    driver = re.search(r"Driver Version:\s*([\d.]+)", gpu)[1]
    details, init, params = [], set(), set()
    for m in models:
        meta = read(f"adapters/{m}/adapter_config.json")
        init.add(meta["init_sha256"])
        params.add(meta["trainable"])
        log = [json.loads(s) for s in (R / f"training/{m}.jsonl").read_text().splitlines()]
        assert [k for e in log for k in e["keys"]] == plan["order"]
        assert len(log) == steps and all(e["n"] == batch for e in log)
        ckpt = ", ".join(str(e["step"]) for e in log if e["checkpointing"]) or "없음"
        details.append(f"| {m} | {steps} | {used} | {ckpt} | {seconds('train '+m):.2f} | "
                       f"{float(training[m]['seconds']):.2f} | {float(training[m]['peak_gib']):.2f} |")
    assert len(init) == len(params) == 1
    split = read("metadata/split_manifest.json")
    used_ids = set(plan["order"])
    training_samples = [s for s in split["train"] if s["sample_key"] in used_ids]
    assert len({s["video_id"] for s in training_samples}) == used
    input_stats, hw = [], set()
    for label, samples in (("실제 학습", training_samples), ("평가", split["eval"])):
        inputs = [read("inputs/"+s["sample_key"]+".json") for s in samples]
        hw.update(tuple(d["hw"]) for d in inputs)
        def span(values):
            return f"{mean(values):,.1f} ({min(values):,}–{max(values):,})"
        input_stats.append(f"| {label} | {len(samples)} | "
            f"{span([d['plan']['packed_frames'] for d in inputs])} | "
            f"{span([d['visual_tokens'] for d in inputs])} | "
            f"{span([d['input_tokens'] for d in inputs])} |")
    roll = {x["split"]: x for x in rows("rollout")}
    branch = next(x for x in rows("branch") if x["model"] == "Base" and x["K"] == "전체")
    forced = next(x for x in rows("forced") if x["model"] == "Base" and x["which"] == "near")
    gt_over = sum(s["span"][0][1] > s["duration"] for s in training_samples)
    content = f"""# 실험 명세서 · VTG 시작 시각 분기와 종료 예측

**Charades-TimeLens pilot · {cfg['eval']} query** · {t0:%Y-%m-%d} KST · seed {cfg['seed']}

Qwen3-VL-8B-Instruct를 {env['gpu']} 한 장에서 실행했다. 세 adapter는 같은 {used}개 영상을 같은 순서로 학습했다. **조건당 {steps} optimizer steps, effective batch size {batch}, 실제 {used/n:.3f} epoch**다.

| 핵심 항목 | 실행 기록 |
| --- | --- |
| Run ID | `{cfg['run_id']}` |
| 본 실험 elapsed time | **{int(elapsed//60)}분 {elapsed%60:.2f}초** · 모델 로딩 시작부터 마지막 patch 측정까지 |
| 세 조건의 학습 단계 합계 | **{int(seconds('train ')//60)}분 {seconds('train ')%60:.2f}초** · 조건별 약 58초 |
| 최대 GPU 할당 메모리 | **{peak:.2f} GiB** · PyTorch가 기록한 최대 할당량 |
| 학습량 | 조건당 {used} query · {used}개 고유 영상 · 3개 조건 합계 {used*len(models)}회 입력 |
| 평가량 | {cfg['eval']}개 고유 영상 × 4조건 · 자유 생성 {cfg['eval']*4}개 |

## 1. 모델과 실행 환경

| 항목 | 값 |
| --- | --- |
| Base | {Path(cfg['model']).name} · 미세조정 전 Instruct checkpoint |
| 모델 revision | `{cfg['revision']}` |
| GPU | {env['gpu']} × 1 · nvidia-smi 기준 총 {mem:,} MiB · driver {driver} |
| 연산 정밀도 | BF16 forward · FP32 LoRA master weights, optimizer state, 후보 softmax |
| 소프트웨어 | Python {env['python'].split()[0]} · PyTorch {env['torch']} · Transformers {env['transformers']} · FlashAttention 2 ({env['flash_attn']}) |
| LoRA 구현 | PyTorch 직접 구현 · 언어 decoder 36개 블록의 self-attention `q_proj`, `v_proj` 총 72개 모듈 |
| LoRA 설정 | rank {lora['rank']} · alpha {lora['alpha']} · dropout {lora['dropout']} · scale = alpha/rank = {lora['alpha']/lora['rank']:g} |
| 파라미터 수 | Base {base_params:,}개 · 조건당 LoRA {next(iter(params)):,}개 · Base 대비 {next(iter(params))/base_params:.5%} |
| 동결 범위 | vision encoder, merger, embedding, lm_head와 모든 Base 가중치 |

## 2. 학습 설정과 실제 실행량

| 항목 | 설정 및 적용 결과 |
| --- | --- |
| Optimizer | {opt['name']} · learning rate {opt['lr']:.0e} · constant schedule · warmup 0 step |
| 정규화 | weight decay {opt['weight_decay']} · gradient norm clipping {opt['clip']} |
| Microbatch size | GPU당 {opt['microbatch']} query · gradient accumulation {opt['accumulation']}회 |
| Effective batch size | {opt['microbatch']} × {opt['accumulation']} × 1 GPU = **{batch} query/update** |
| Epoch 상한 | {opt['epochs']} epoch · 최대 {opt['max_steps']} optimizer steps 중 먼저 도달하는 조건에서 종료 |
| 실제 epoch | {steps} × {batch} ÷ {n} = **{used/n:.3f} epoch** · 첫 epoch의 {used/n:.1%}에서 step 상한 도달 |
| 실행 순서 | seed {cfg['seed']}로 공통 집합을 섞고 처음 {used}개를 중복 없이 사용 · 세 조건의 초기 LoRA 가중치와 순서 동일 |
| 학습 메모리 | `use_cache=False` · 누적 묶음 중 입력이 6,000 token을 넘으면 decoder에 non-reentrant gradient checkpointing 적용 |
| 추론 batch size | 1 query · 평가 모드에서 greedy decoding · 응답당 최대 {cfg['max_tokens']} token |

1 epoch의 분모는 보상이 다른 후보를 가진 **학습 가능 query {n}개**다. 같은 query의 여러 후보는 한 번의 의사결정을 구성하므로 batch size에 별도로 더하지 않는다.

| 조건 | 학습 신호 |
| --- | --- |
| Base | 학습 없이 고정한 기준 모델 |
| GT-SFT | 정답 구간을 소수 첫째 자리로 직렬화하고 응답과 EOS에만 full-vocabulary CE 적용 |
| Branch-SFT | 같은 prefix의 후보 중 최고 tIoU 행동에 CE 적용 · 최고 보상 동률이면 균등한 target 사용 |
| Branch-RFT | 같은 후보에서 기대 tIoU를 최대화 · loss = −Σₐ π(a) r(a) · Base continuation의 보상 고정 |

두 분기 조건은 시작 시각의 한 token에서 후보별 logits만 모아 softmax를 계산한다. 별도 추론 경로 정답은 사용하지 않는다. 보상에는 기존 GT의 시작·종료 timestamp가 필요하다.

## 3. 시간과 메모리

본 실험은 {t0.time().isoformat(timespec='milliseconds')}부터 {t1.time().isoformat(timespec='milliseconds')}까지 진행했다. 시각은 KST 기준이다. 별도로 수행한 frame 준비 {frames['elapsed']:.2f}초와 smoke test {smoke['seconds']:.2f}초, 종료 후 보고서 생성 및 화면 검증은 아래 총시간에서 제외했다.

| 단계 | 측정 범위 | 경과 시간 (초) |
| --- | --- | ---: |
| Base self-rollout | train {seconds('Base train'):.2f}초 + eval {seconds('Base eval'):.2f}초 | {seconds('Base '):,.2f} |
| LoRA 학습 | 3조건 순차 실행 | {seconds('train '):,.2f} |
| 행동 평가 | 자유 생성, 고정 분기, 시작 고정 · 4조건 | {seconds('evaluation '):,.2f} |
| 영상 개입 및 activation patching | {valid['planned_cases']} query × 4조건 | {seconds('patch '):,.2f} |
| 로딩과 단계 전환 등 | 전체 경과 시간에서 네 단계의 합을 뺀 값 | {elapsed-seconds(''):,.2f} |
| **본 실험 전체** | **종료 시각 − 시작 시각** | **{elapsed:,.2f}** |

| 학습 조건 | Steps | Query | Checkpointing 적용 step | 학습 단계 (초) | Step 시간 합 (초) | Peak GiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(details)}

학습 단계 시간은 단계 시작부터 마지막 step 기록까지 측정했다. Step 시간 합은 각 step 내부에서 측정한 시간만 더하므로 상태 저장 등 일부 처리 시간이 빠진다. Peak GiB는 `torch.cuda.max_memory_allocated()`를 2³⁰으로 나눈 값이다.

## 4. 데이터와 입력

- **Train**은 Charades-STA 공식 train에서 영상당 1개씩 {cfg['train']} query를 추출했다. 허용 대안이 없는 {plan['excluded']['no_alternative']}개와 보상 범위가 10⁻⁶ 이하인 {plan['excluded']['flat_reward']}개를 제외했다. 실제 학습에 사용한 {used}개 중 {gt_over}개는 GT 종료가 영상 길이를 넘었다. 평가 규칙에 따라 원래 시각을 유지했다.
- **Eval**은 Charades-TimeLens test에서 영상당 1개씩 {cfg['eval']} query를 고정했다. Train 선택 전에 TimeLens 평가 영상, Charades-STA test 및 기존 pilot 900의 video ID를 제외했다. 선택한 train과 eval 간 원본 영상 SHA-256 중복은 {frames['train_eval_sha_overlap']}건이다.
- **입력**은 video → query 순서다. 원본 PTS에서 {cfg['fps']} FPS로 프레임을 선택하고 프레임당 목표 면적 {cfg['area']:,} pixels에 맞춰 종횡비를 유지하며 bicubic resize를 적용했다. 인접 2개 프레임을 시간축으로 병합했다.
- 실제 H×W는 {', '.join(f'{h}×{w}' for h,w in sorted(hw))}였다. 아래 표는 query당 평균과 괄호 안 최솟값–최댓값이다. Frame 수는 padding을 포함하고 입력 token 수는 영상과 prompt를 합한 값이다.

| 구분 | Query | Frames | Visual tokens | 전체 입력 tokens |
| --- | ---: | ---: | ---: | ---: |
{chr(10).join(input_stats)}

TimeLens prompt에서 `{{}}`에 query를 넣었다.

```text
{cfg['prompt']}
```

## 5. Self-rollout과 평가

Base의 시작 시각에서 정수 자리 또는 소수점 위치 한 곳을 선택했다. 원 확률 10⁻⁴ 이상인 시간 표기 대안 중 가장 높은 확률을 가진 위치를 고르고 greedy와 대안 최대 {cfg['alternatives']}개를 비교했다. 각 행동 뒤에는 전 어휘에서 greedy로 완성했다. 이렇게 생성한 응답은 train {roll['train']['candidate_n']}개, eval {roll['eval']['candidate_n']}개다.

후보가 고정된 뒤 연속 시간 tIoU를 교집합 길이 ÷ 합집합 길이로 계산했다. 반올림과 clipping은 적용하지 않았다. EOS 미도달, 파싱 실패, 길이 0 이하의 보상은 0이다.

| 평가 | 조건별 query 수 | 지표와 해석 |
| --- | ---: | --- |
| 자유 생성 | {cfg['eval']} | 단일 greedy 응답의 평균 tIoU와 tIoU가 0.5, 0.7 이상인 비율 · 높을수록 좋음 |
| 고정 분기 | {branch['n']} | 같은 prefix의 최고 보상 행동 선택률과 확률합 · 후보 내부와 전체 어휘의 argmax를 구분 |
| 시작 고정 | {forced['n']} | GT 시작에 가까운 시작과 먼 시작을 각각 강제 · 유효 응답의 평균 절대 종료 오차가 작을수록 좋음 |
| 영상 개입 | {valid['planned_cases']} | 영상 위치와 시작 시각의 2×2 조합 · 0부터 센 decoder 블록 11, 23, 29에서 구분자 마지막 token의 residual을 교체 |

평가별 query는 동일한 {cfg['eval']}개 영상에서 파생되며 합산하지 않는다. 자유 생성 mIoU 차이는 영상 ID 단위 paired bootstrap 5,000회로 95% 구간을 구했다. 한 seed에서 얻은 결과다.

## 실행 근거

[결과 보고서](REPORT.md) · [상세 분석과 검증](APPENDIX.md) · {ref('metadata/config.json','실행 설정')} · {ref('metadata/environment.json','환경')} · {ref('metadata/split_manifest.json','데이터 출처')} · {ref('metadata/train.json','학습 순서')} · {ref('metrics/timing.csv','단계별 시간')} · {ref('metrics/training.csv','학습 통계')} · {ref('logs/progress.log','실행 로그')}

```bash
cd /home/irteam/experiments/{ROOT.name}
python3 -B _lib/specification.py
```
"""
    target = OUT / "SPECIFICATION.md"
    if not target.exists() or target.read_text() != content:
        target.write_text(content)
    return target


if __name__ == "__main__":
    print(generate())
