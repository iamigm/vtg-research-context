# 실험 명세서 · GT-SFT · Charades-TimeLens pilot 96 query

[핵심 보고서](REPORT.md) · [사례와 평가 검증](APPENDIX.md)

## 설정과 학습 신호

| 항목 | 기록 |
| --- | ---: |
| Run ID | `charades-gt-sft-7560f0efd7b3` |
| Base | `/home/irteam/backbones/models/Qwen3-VL-8B-Instruct` |
| Revision | `0c351dd01ed87e9c1b53cbc748cba10e6187ff3b` |
| GPU | NVIDIA H200 × 1 |
| 환경 | Python 3.10.20 · PyTorch 2.6.0+cu124 · Transformers 4.57.1 · flash-attn 2.7.4.post1 |
| 연산 | bfloat16 · flash_attention_2 · LoRA master weights와 optimizer state는 FP32 |
| Seed | 42 |
| LoRA | rank 8 · alpha 16 · dropout 0 · 3,833,856 trainable parameters |
| 적용 위치 | 언어 decoder 36개 블록의 self-attention q_proj, v_proj · 모든 Base 가중치 동결 |
| Optimizer | AdamW · 기준 lr 2e-05 · weight decay 0 · gradient clipping 1 |
| Schedule | constant · warmup 0 steps |
| Effective batch | microbatch 1 × accumulation 4 × GPU 1장 = 4 query |
| 학습량 | 64 steps/epoch × 5 epoch = 320 optimizer steps · 1,280회 입력 |
| 평가 | 각 조건에서 query당 greedy 1회 · 최대 64개 응답 token · 마지막 epoch 사용 |

학습 목표는 각 query에서 정답 응답과 EOS에 해당하는 token의 full-vocabulary cross entropy 평균이다. Teacher forcing으로 정답 시각을 초 단위 소수 첫째 자리로 직렬화한다. 응답과 EOS를 예측하는 위치에만 loss를 계산했다. 영상·prompt와 padding의 label을 −100으로 마스킹했다. 네 query의 loss를 평균해 한 번 업데이트했다. 학습은 use_cache=False이며 누적 묶음 중 6,000 token을 초과한 입력이 있으면 non-reentrant gradient checkpointing을 적용했다.

원본 Instruct 모델에서 LoRA와 optimizer를 새로 초기화했다. Train은 최초 추출한 256개 전체다. 분기 가능 여부나 보상 차이에 따른 선별 없이 영상·query·GT만 사용했다. 매 epoch마다 전체 256개를 한 번씩 섞어 64·128·192·256·320 step에서 checkpoint를 남겼다. 각 query의 실제 노출은 모두 5회였다.

## 입력과 출력

기존 VTG pilot의 256개 학습 query와 96개 평가 query를 같은 순서로 선정하고 원본 annotation과 대조했다. Dev는 Charades-STA train에서 분리한 96개 영상으로 구성했다. Train·Dev·Pilot의 원본 video ID는 서로 겹치지 않는다. 입력 순서는 `video_query`이며 2 FPS와 목표 면적 100,352 pixels를 적용했다. PTS 기반 frame sampling으로 시각에 가장 가까운 frame을 선택한다. 홀수 개이면 마지막 frame을 한 번 반복한다.

기존 TimeLens prompt의 치환 위치에 query를 넣는다.

```text
Please find the visual event described by the sentence '{}', determining its starting and ending times. The format should be: 'The event happens in <start time> - <end time> seconds'.
```

GT-SFT 정답 응답 형식은 아래와 같으며 마지막에 EOS를 추가한다.

```text
The event happens in {start:.1f} - {end:.1f} seconds.
```

## Epoch별 실측

| Epoch | 입력 | 고유 영상 | Steps | 누적 step | 평균 loss | 평균 grad norm | 시간 초 | 최대 GiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 256 | 256 | 64 | 64 | 0.52264 | 0.51556 | 152.58 | 45.64 |
| 2 | 256 | 256 | 64 | 128 | 0.47489 | 0.49254 | 148.58 | 47.30 |
| 3 | 256 | 256 | 64 | 192 | 0.46556 | 0.50328 | 148.64 | 47.25 |
| 4 | 256 | 256 | 64 | 256 | 0.45814 | 0.54817 | 146.99 | 47.45 |
| 5 | 256 | 256 | 64 | 320 | 0.44999 | 0.63314 | 147.61 | 47.25 |

| Epoch | 첫 lr | 마지막 lr | Gradient checkpointing 적용 step |
| --- | ---: | ---: | ---: |
| 1 | 2e-05 | 2e-05 | 5 |
| 2 | 2e-05 | 2e-05 | 5 |
| 3 | 2e-05 | 2e-05 | 5 |
| 4 | 2e-05 | 2e-05 | 5 |
| 5 | 2e-05 | 2e-05 | 5 |

평균 loss와 gradient norm은 step별 기록의 산술평균이다. 학습 시간은 해당 epoch의 step 시간 합계다. 메모리는 해당 범위 안에 기록된 PyTorch 최대 할당량 중 최댓값으로, 1 GiB는 2³⁰ bytes다. GPU의 다른 프로세스가 차지한 메모리는 포함하지 않는다.

| 평가 집합 | 조건 | 응답 | 총 시간 초 | 응답당 초 | 최대 GiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pilot | Base | 96 | 62.98 | 0.656 | 18.00 |
| Pilot | GT-SFT | 96 | 69.15 | 0.720 | 18.02 |
| Dev | Base | 96 | 64.42 | 0.671 | 20.93 |
| Dev | epoch_1 | 96 | 71.53 | 0.745 | 20.94 |
| Dev | epoch_2 | 96 | 71.25 | 0.742 | 20.94 |
| Dev | epoch_3 | 96 | 71.08 | 0.740 | 20.94 |
| Dev | epoch_4 | 96 | 70.73 | 0.737 | 20.94 |
| Dev | epoch_5 | 96 | 71.49 | 0.745 | 20.94 |

평가 총 시간은 조건별 query 시간의 합계다. 응답당 시간은 이 값을 응답 수로 나눈 값이다.

## 입력 검증

기존 pilot과 prompt·입력 텐서가 일치한 경우는 352건이다. Train과 평가 영상 간 파일 SHA-256 중복은 0건이다. 별도 입력 검증은 34.64초 걸렸다.

| 전체 입력 | 평균 (최소–최대) |
| --- | ---: |
| Frame 수 (padding 포함) | 63.6 (20–390) |
| Visual token 수 | 2,962.6 (910–17,745) |
| 입력 token 수 | 3,292.6 (1,044–19,636) |

모델 로딩 시작부터 마지막 GPU 검증까지 실제 경과 시간은 22분 0초 (1,319.68초)다. 재개 대기 시간이 있으면 포함하며 보고서 생성은 제외한다.

## 첫 update 검증

첫 batch의 4개 개별 loss 평균은 0.585126, gradient norm은 0.372078이었다. EOS와 label shift, 응답 외 영역의 mask, 전체 어휘 loss, 학습 모듈 72개 및 동결 파라미터의 gradient 부재를 점검했다. 첫 update는 320회 학습에 포함한다.

## 재현과 비교를 위해 고정한 항목

고정 cohort에서 매 epoch 새 순서를 생성했다. `metadata/order.json`에 epoch별 ID 순서를 저장했다. `artifacts/common/charades_pilot/protocol.json`에 네 query 단위의 batch 경계와 초기 LoRA 가중치 hash, step별 learning rate를 보존했다. 실제 학습 순서와 전체 step의 고정 학습률을 대조했다.

AdamW의 β는 [0.9, 0.999], ε는 1e-08이다. 첫 step부터 마지막 step까지 동일한 학습률을 사용했다. 각 epoch에서 adapter와 재개 상태를 저장했다.

## 원본 영상과 시각 검증

Train과 Dev에서 공식 Charades-STA test, Charades-TimeLens 전체 평가 영상과 기존 pilot900을 제외했다. Train·Dev·Pilot을 두 집합씩 대조했을 때 원본 video ID와 파일 SHA-256의 중복은 모두 0건이었다. Train과 Dev를 각각 세 제외 목록과 대조한 결과도 0건이었다. 시각 단위는 초다. PTS에서 k/2초에 가장 가까운 frame을 재확인했다. GT 종료가 길이를 넘은 경우를 annotation의 영상 길이와 실제 decode한 frame 수 ÷ 원본 FPS 두 기준으로 구분했다. 정답은 수정하지 않았다.

| 집합 | Query | 영상 | 고유 SHA-256 | PTS 검증 | GT 초과 · annotation | GT 초과 · decode |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Train | 256 | 256 | 256 | 256 | 34 | 34 |
| Dev | 96 | 96 | 96 | 96 | 21 | 21 |
| Pilot | 96 | 96 | 96 | 96 | 0 | 0 |

## 원자료

실행 디렉터리는 `/home1/irteam/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96`이다. `metadata/split_manifest.json`과 `metadata/order.json`은 고정 cohort와 epoch별 순서를 기록한다. `metadata/dev_manifest.json`은 별도 Dev 목록이다. `evaluation/`과 `evaluation/dev/`의 조건별 응답, `training/GT-SFT.jsonl`의 step 로그를 읽어 집계한다. `metrics/`에 조건별 성능, paired 차이, 기준별 교정·훼손 및 학습 비용을 보관한다. 입력 기록과 생성된 보고서의 SHA-256은 `validation/report.json`에서 확인할 수 있다.
