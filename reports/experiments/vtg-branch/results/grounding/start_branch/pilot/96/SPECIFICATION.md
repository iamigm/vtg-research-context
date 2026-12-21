# 실험 명세서 · VTG 시작 시각 분기와 종료 예측

**Charades-TimeLens pilot · 96 query** · 2026-12-21 KST · seed 42

Qwen3-VL-8B-Instruct를 NVIDIA H200 한 장에서 실행했다. 세 adapter는 같은 128개 영상을 같은 순서로 학습했다. **조건당 32 optimizer steps, effective batch size 4, 실제 0.533 epoch**다.

| 핵심 항목 | 실행 기록 |
| --- | --- |
| Run ID | `charades-start-20261221-184334-910dfe25` |
| 본 실험 elapsed time | **26분 29.34초** · 모델 로딩 시작부터 마지막 patch 측정까지 |
| 세 조건의 학습 단계 합계 | **2분 54.75초** · 조건별 약 58초 |
| 최대 GPU 할당 메모리 | **45.54 GiB** · PyTorch가 기록한 최대 할당량 |
| 학습량 | 조건당 128 query · 128개 고유 영상 · 3개 조건 합계 384회 입력 |
| 평가량 | 96개 고유 영상 × 4조건 · 자유 생성 384개 |

## 1. 모델과 실행 환경

| 항목 | 값 |
| --- | --- |
| Base | Qwen3-VL-8B-Instruct · 미세조정 전 Instruct checkpoint |
| 모델 revision | `0c351dd01ed87e9c1b53cbc748cba10e6187ff3b` |
| GPU | NVIDIA H200 × 1 · nvidia-smi 기준 총 143,771 MiB · driver 580.196.11 |
| 연산 정밀도 | BF16 forward · FP32 LoRA master weights, optimizer state, 후보 softmax |
| 소프트웨어 | Python 3.10.20 · PyTorch 2.6.0+cu124 · Transformers 4.57.1 · FlashAttention 2 (2.7.4.post1) |
| LoRA 구현 | PyTorch 직접 구현 · 언어 decoder 36개 블록의 self-attention `q_proj`, `v_proj` 총 72개 모듈 |
| LoRA 설정 | rank 8 · alpha 16 · dropout 0 · scale = alpha/rank = 2 |
| 파라미터 수 | Base 8,767,123,696개 · 조건당 LoRA 3,833,856개 · Base 대비 0.04373% |
| 동결 범위 | vision encoder, merger, embedding, lm_head와 모든 Base 가중치 |

## 2. 학습 설정과 실제 실행량

| 항목 | 설정 및 적용 결과 |
| --- | --- |
| Optimizer | AdamW · learning rate 2e-05 · constant schedule · warmup 0 step |
| 정규화 | weight decay 0 · gradient norm clipping 1 |
| Microbatch size | GPU당 1 query · gradient accumulation 4회 |
| Effective batch size | 1 × 4 × 1 GPU = **4 query/update** |
| Epoch 상한 | 2 epoch · 최대 32 optimizer steps 중 먼저 도달하는 조건에서 종료 |
| 실제 epoch | 32 × 4 ÷ 240 = **0.533 epoch** · 첫 epoch의 53.3%에서 step 상한 도달 |
| 실행 순서 | seed 42로 공통 집합을 섞고 처음 128개를 중복 없이 사용 · 세 조건의 초기 LoRA 가중치와 순서 동일 |
| 학습 메모리 | `use_cache=False` · 누적 묶음 중 입력이 6,000 token을 넘으면 decoder에 non-reentrant gradient checkpointing 적용 |
| 추론 batch size | 1 query · 평가 모드에서 greedy decoding · 응답당 최대 64 token |

1 epoch의 분모는 보상이 다른 후보를 가진 **학습 가능 query 240개**다. 같은 query의 여러 후보는 한 번의 의사결정을 구성하므로 batch size에 별도로 더하지 않는다.

| 조건 | 학습 신호 |
| --- | --- |
| Base | 학습 없이 고정한 기준 모델 |
| GT-SFT | 정답 구간을 소수 첫째 자리로 직렬화하고 응답과 EOS에만 full-vocabulary CE 적용 |
| Branch-SFT | 같은 prefix의 후보 중 최고 tIoU 행동에 CE 적용 · 최고 보상 동률이면 균등한 target 사용 |
| Branch-RFT | 같은 후보에서 기대 tIoU를 최대화 · loss = −Σₐ π(a) r(a) · Base continuation의 보상 고정 |

두 분기 조건은 시작 시각의 한 token에서 후보별 logits만 모아 softmax를 계산한다. 별도 추론 경로 정답은 사용하지 않는다. 보상에는 기존 GT의 시작·종료 timestamp가 필요하다.

## 3. 시간과 메모리

본 실험은 18:45:01.147부터 19:11:30.486까지 진행했다. 시각은 KST 기준이다. 별도로 수행한 frame 준비 82.49초와 smoke test 49.09초, 종료 후 보고서 생성 및 화면 검증은 아래 총시간에서 제외했다.

| 단계 | 측정 범위 | 경과 시간 (초) |
| --- | --- | ---: |
| Base self-rollout | train 390.65초 + eval 144.84초 | 535.49 |
| LoRA 학습 | 3조건 순차 실행 | 174.75 |
| 행동 평가 | 자유 생성, 고정 분기, 시작 고정 · 4조건 | 437.01 |
| 영상 개입 및 activation patching | 16 query × 4조건 | 437.01 |
| 로딩과 단계 전환 등 | 전체 경과 시간에서 네 단계의 합을 뺀 값 | 5.08 |
| **본 실험 전체** | **종료 시각 − 시작 시각** | **1,589.34** |

| 학습 조건 | Steps | Query | Checkpointing 적용 step | 학습 단계 (초) | Step 시간 합 (초) | Peak GiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GT-SFT | 32 | 128 | 25 | 58.42 | 55.77 | 45.54 |
| Branch-SFT | 32 | 128 | 25 | 58.24 | 55.83 | 45.48 |
| Branch-RFT | 32 | 128 | 25 | 58.09 | 55.64 | 45.48 |

학습 단계 시간은 단계 시작부터 마지막 step 기록까지 측정했다. Step 시간 합은 각 step 내부에서 측정한 시간만 더하므로 상태 저장 등 일부 처리 시간이 빠진다. Peak GiB는 `torch.cuda.max_memory_allocated()`를 2³⁰으로 나눈 값이다.

## 4. 데이터와 입력

- **Train**은 Charades-STA 공식 train에서 영상당 1개씩 256 query를 추출했다. 허용 대안이 없는 5개와 보상 범위가 10⁻⁶ 이하인 11개를 제외했다. 실제 학습에 사용한 128개 중 18개는 GT 종료가 영상 길이를 넘었다. 평가 규칙에 따라 원래 시각을 유지했다.
- **Eval**은 Charades-TimeLens test에서 영상당 1개씩 96 query를 고정했다. Train 선택 전에 TimeLens 평가 영상, Charades-STA test 및 기존 pilot 900의 video ID를 제외했다. 선택한 train과 eval 간 원본 영상 SHA-256 중복은 0건이다.
- **입력**은 video → query 순서다. 원본 PTS에서 2 FPS로 프레임을 선택하고 프레임당 목표 면적 100,352 pixels에 맞춰 종횡비를 유지하며 bicubic resize를 적용했다. 인접 2개 프레임을 시간축으로 병합했다.
- 실제 H×W는 224×416, 256×384, 288×352, 352×288, 384×256, 416×224였다. 아래 표는 query당 평균과 괄호 안 최솟값–최댓값이다. Frame 수는 padding을 포함하고 입력 token 수는 영상과 prompt를 합한 값이다.

| 구분 | Query | Frames | Visual tokens | 전체 입력 tokens |
| --- | ---: | ---: | ---: | ---: |
| 실제 학습 | 128 | 63.8 (22–260) | 2,967.2 (1,001–11,830) | 3,297.9 (1,142–13,074) |
| 평가 | 96 | 61.3 (20–112) | 2,860.1 (910–5,096) | 3,180.1 (1,044–5,646) |

TimeLens prompt에서 `{}`에 query를 넣었다.

```text
Please find the visual event described by the sentence '{}', determining its starting and ending times. The format should be: 'The event happens in <start time> - <end time> seconds'.
```

## 5. Self-rollout과 평가

Base의 시작 시각에서 정수 자리 또는 소수점 위치 한 곳을 선택했다. 원 확률 10⁻⁴ 이상인 시간 표기 대안 중 가장 높은 확률을 가진 위치를 고르고 greedy와 대안 최대 3개를 비교했다. 각 행동 뒤에는 전 어휘에서 greedy로 완성했다. 이렇게 생성한 응답은 train 980개, eval 367개다.

후보가 고정된 뒤 연속 시간 tIoU를 교집합 길이 ÷ 합집합 길이로 계산했다. 반올림과 clipping은 적용하지 않았다. EOS 미도달, 파싱 실패, 길이 0 이하의 보상은 0이다.

| 평가 | 조건별 query 수 | 지표와 해석 |
| --- | ---: | --- |
| 자유 생성 | 96 | 단일 greedy 응답의 평균 tIoU와 tIoU가 0.5, 0.7 이상인 비율 · 높을수록 좋음 |
| 고정 분기 | 91 | 같은 prefix의 최고 보상 행동 선택률과 확률합 · 후보 내부와 전체 어휘의 argmax를 구분 |
| 시작 고정 | 92 | GT 시작에 가까운 시작과 먼 시작을 각각 강제 · 유효 응답의 평균 절대 종료 오차가 작을수록 좋음 |
| 영상 개입 | 16 | 영상 위치와 시작 시각의 2×2 조합 · 0부터 센 decoder 블록 11, 23, 29에서 구분자 마지막 token의 residual을 교체 |

평가별 query는 동일한 96개 영상에서 파생되며 합산하지 않는다. 자유 생성 mIoU 차이는 영상 ID 단위 paired bootstrap 5,000회로 95% 구간을 구했다. 한 seed에서 얻은 결과다.

## 실행 근거

[결과 보고서](REPORT.md) · [상세 분석과 검증](APPENDIX.md) · [실행 설정](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metadata/config.json) · [환경](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metadata/environment.json) · [데이터 출처](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metadata/split_manifest.json) · [학습 순서](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metadata/train.json) · [단계별 시간](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metrics/timing.csv) · [학습 통계](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metrics/training.csv) · [실행 로그](../../../../../artifacts/runs/grounding/start_branch/pilot/96/logs/progress.log)

```bash
cd /home/irteam/experiments/vtg-branch
python3 -B _lib/specification.py
```
