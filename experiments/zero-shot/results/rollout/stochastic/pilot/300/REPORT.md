<!-- report-appendix:APPENDIX.md parts=3 -->
<!-- report-part:0:begin -->
# 무작위로 답을 다섯 번 생성한 효과 · pilot 300 query

**같은 장면의 시작과 끝을 여러 번 무작위로 답하게 하면 평균적으로 더 정확할까?** Charades-TimeLens, ActivityNet-TimeLens, QVHighlights-TimeLens에서 각각 100개씩 뽑은 300개 질문으로 비교했다. 같은 질문에 모델 2개, 방식 2개, 각각 5회로 총 6,000개 응답을 만들었다. 각 질문에서 모델은 문장에 나온 행동이 영상의 몇 초부터 몇 초까지인지 답했다. 이 보고서의 점수는 100점으로 환산했다.

**무작위로 만든 다섯 답의 평균은 기존 한 번의 답보다 낮았다.** 세 데이터셋의 평균 점수를 100점으로 환산하면 Qwen3의 변화는 top-k에서 -3.28점, top-p에서 -2.20점이었다. Qwen2.5에서는 두 설정 모두 -7.87점이었다.

다음 토큰의 후보를 확률 순위로 제한하는 top-k와, 누적 확률이 정한 값에 도달할 때까지만 남기는 top-p를 따로 시험했다. 남은 후보에서 확률에 따라 하나를 뽑는 과정을 답변 끝까지 반복했다. 같은 질문에 대해 이렇게 답을 다섯 번 만들었다.

동일 pilot 300개 × 두 모델 × 두 sampling 방식 × 5회 = 6,000개 응답, 107,105개 생성 단계. 기존 zero-shot과 같은 입력 hash를 확인했다.

**두 실험은 top-k만 적용(p=1) / top-p만 적용(k=0)하는 분리 실험이다.** Qwen3 k=20/p=0.8, Qwen2.5 라이브러리 기본 k=50/p=1.0을 사용한다. 모델 카드에서 k와 p를 함께 쓰는 설정 자체의 재현은 아니다. 매 단계에는 truncation 후 유한 score를 가진 후보 전체를 저장했다. 고정 top-30 기록은 하지 않는다.

Qwen3 [모델 카드](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct)는 일반 태스크에 temperature=0.7, top_k=20, top_p=0.8, repetition_penalty=1.0, presence_penalty=1.5를 제시한다. Presence penalty는 이미 생성된 토큰에 한 번씩 차감한다. 최대 길이는 zero-shot과 비교하도록 512토큰을 유지했다.

사용자 지시에 따라 Qwen2.5는 Transformers 라이브러리 sampling 기본값 temperature=1.0, top_k=50, top_p=1.0, repetition_penalty=1.0을 명시적으로 적용한다. 모델 배포 파일의 temperature=0.000001/repetition_penalty=1.05와 다르다. Top-p only에서는 top_k=0으로 꺼 p=1.0 전체 어휘 sampling을 수행한다. Qwen2.5 모델 카드가 권장하는 수치라고 주장하지 않는다.

설정 원문과 retrieval 시각/해시는 `../../../../../artifacts/runs/rollout/stochastic/pilot/300/sources/`에 보존했다. 실제 설정은 [../../../../../artifacts/runs/rollout/stochastic/pilot/300/metadata/config.json](../../../../../artifacts/runs/rollout/stochastic/pilot/300/metadata/config.json)에 기록했다. 각 sample/rollout의 seed는 sample ID·rollout 번호·42에서 SHA-256으로 결정하며 두 방식과 모델 사이에 동일하게 대응시켰다. 동일 seed는 서로 다른 분포에서 동일 응답을 보장하지 않는다.

<!-- report-part:0:end -->
<!-- report-part:2:begin -->

## 다섯 답의 평균과 그중 가장 좋은 답의 차이

**점수를 읽는 법**　문장에서 설명한 행동의 정답 구간을 GT라고 한다. 예측과 정답이 겹친 시간을 둘 중 하나에라도 속한 시간으로 나누면 IoU다. 예를 들어 정답은 2–6초이고 예측은 2–4초라면 2초가 겹치고 전체는 4초여서 IoU는 0.5다. 질문별 IoU를 평균한 값이 mIoU다. R@0.5는 IoU가 0.5 이상인 질문의 비율이다. R@0.3과 R@0.7도 같은 방식으로 기준만 바꾼다. 모두 높을수록 정확하다.

예를 들어 Charades-TimeLens 100개 질문에서 Qwen3에 top-p를 적용하면 평균 점수는 47.53점에서 44.49점으로 내려갔다. 다섯 답 중 하나라도 IoU 0.5를 넘거나 같았던 질문은 59.00%였다. 이 비율은 좋은 답을 매번 알아볼 수 있다고 가정한 상한이다.

표의 각 행은 해당 데이터셋의 질문 100개다. 각 질문에서 다섯 번의 점수를 먼저 평균했다. 마지막 열은 서로 다른 답을 평균 몇 개 만들었는지 보여 준다.

| 모델 | 방식 | 벤치마크 | baseline mIoU (%) | rollout 평균 mIoU (%) | baseline R@.5 (%) | rollout 평균 R@.5 (%) | oracle any-of-5 R@.5 (%) | 평균 고유 응답 수 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| qwen25 | top_k | charades-timelens | 40.65 | 32.98 | 42.00 | 30.00 | 56.00 | 4.91 |
| qwen25 | top_k | activitynet-timelens | 29.96 | 20.98 | 27.00 | 17.40 | 38.00 | 4.95 |
| qwen25 | top_k | qvhighlights-timelens | 30.83 | 23.88 | 24.00 | 16.40 | 43.00 | 5.00 |
| qwen25 | top_p | charades-timelens | 40.65 | 32.98 | 42.00 | 30.00 | 56.00 | 4.91 |
| qwen25 | top_p | activitynet-timelens | 29.96 | 20.98 | 27.00 | 17.40 | 38.00 | 4.95 |
| qwen25 | top_p | qvhighlights-timelens | 30.83 | 23.88 | 24.00 | 16.40 | 43.00 | 5.00 |
| qwen3 | top_k | charades-timelens | 47.53 | 43.63 | 49.00 | 47.80 | 63.00 | 4.74 |
| qwen3 | top_k | activitynet-timelens | 40.77 | 38.72 | 43.00 | 40.40 | 57.00 | 4.75 |
| qwen3 | top_k | qvhighlights-timelens | 57.13 | 53.24 | 62.00 | 57.40 | 73.00 | 4.77 |
| qwen3 | top_p | charades-timelens | 47.53 | 44.49 | 49.00 | 49.00 | 59.00 | 4.62 |
| qwen3 | top_p | activitynet-timelens | 40.77 | 39.42 | 43.00 | 40.40 | 51.00 | 4.52 |
| qwen3 | top_p | qvhighlights-timelens | 57.13 | 54.92 | 62.00 | 59.60 | 71.00 | 4.59 |

평균 지표는 query마다 rollout 5개를 동일 가중 평균한 후 100개 query를 집계한 값이다. 500개 rollout을 독립 query로 해석하지 않는다. oracle any-of-5는 GT를 보고 가장 좋은 답을 고르는 상한이며 실제 배포 성능이 아니다.

## 숫자를 하나 쓸 때 몇 개의 선택지가 남았나

다음 표의 후보 수는 완성된 문장 수와 다르다. 한 번에 토큰 하나를 뽑기 직전까지 남긴 선택지 수다.

| 모델 | 방식 | 벤치마크 | 평균 후보 수 | 양의 확률 후보가 1개인 step 비율 (%) |
|---|---|---|---:|---:|
| qwen25 | top_k | charades-timelens | 51.20 | 0.00 |
| qwen25 | top_k | activitynet-timelens | 51.04 | 0.00 |
| qwen25 | top_k | qvhighlights-timelens | 51.02 | 0.00 |
| qwen25 | top_p | charades-timelens | 152064.00 | 0.00 |
| qwen25 | top_p | activitynet-timelens | 152064.00 | 0.00 |
| qwen25 | top_p | qvhighlights-timelens | 152064.00 | 0.00 |
| qwen3 | top_k | charades-timelens | 20.20 | 0.00 |
| qwen3 | top_k | activitynet-timelens | 20.20 | 0.00 |
| qwen3 | top_k | qvhighlights-timelens | 20.18 | 0.00 |
| qwen3 | top_p | charades-timelens | 1.61 | 81.13 |
| qwen3 | top_p | activitynet-timelens | 1.62 | 79.19 |
| qwen3 | top_p | qvhighlights-timelens | 1.53 | 80.90 |

후보 수 통계는 응답 안에서 step 평균을 내고 응답 간 평균했다. top-k 경계의 logit 동률은 Hugging Face 구현에 따라 k개보다 많이 남을 수 있다. HTML은 해당 후보도 모두 표시한다. top-p는 temperature·penalty 적용 후 분포에 적용하며 다른 top-k 제한을 사용하지 않는다.

sampling 확률은 필터 후 분포를 재정규화한 실제 추출 확률이다. 필터 전 확률과 raw LM-head 확률을 함께 표시해 구분한다. 유한 score라도 FP32 softmax underflow로 확률 0이 될 수 있어 유한 후보 수와 양의 확률 후보 수를 따로 기록했다. 토큰 확률을 구간 정답 확률로 해석하면 안 된다.

- qwen25 top_k: 세 벤치마크 평균 mIoU 차이 -7.87 pp, 평균 고유 응답 4.95/5. Sampling 설정 변경의 관측 결과이며 후보 집합 크기만의 인과 효과는 아니다.
- qwen25 top_p: 세 벤치마크 평균 mIoU 차이 -7.87 pp, 평균 고유 응답 4.95/5. Sampling 설정 변경의 관측 결과이며 후보 집합 크기만의 인과 효과는 아니다.
- qwen3 top_k: 세 벤치마크 평균 mIoU 차이 -3.28 pp, 평균 고유 응답 4.75/5. Sampling 설정 변경의 관측 결과이며 후보 집합 크기만의 인과 효과는 아니다.
- qwen3 top_p: 세 벤치마크 평균 mIoU 차이 -2.20 pp, 평균 고유 응답 4.58/5. Sampling 설정 변경의 관측 결과이며 후보 집합 크기만의 인과 효과는 아니다.

기존 decoder와 프레임 전처리를 유지했다. 앞선 MMCO 진단에서 sparse Decord와 순차 Decord 사이에 9개 영상의 표본 픽셀 차이가 있었으므로 입력 디코딩 품질에 관한 기존 한계도 유지된다.

[영상·생성 단계별 전체 후보 집합 HTML](report.html) · [정량 JSON](../../../../../artifacts/runs/rollout/stochastic/pilot/300/metrics/summary.json) · [진행 로그](../../../../../artifacts/runs/rollout/stochastic/pilot/300/logs/progress.log)
<!-- report-part:2:end -->
## 채점 기준과 표의 단위

질문이 한 개라면 여러 번 답해도 질문 수는 한 개다. 성공률 차이를 나타내는 %p는 두 백분율을 그대로 뺀 값이다.

IoU=예측·GT 시간 구간의 교집합 길이/합집합 길이, mIoU=평가 query의 IoU 평균, R@τ=IoU≥τ인 query 수/평가 query 수(τ=.3/.5/.7)다. 모두 높을수록 좋으며 % 표시는 100을 곱한다. Δpp=100×(방법−기준)이다. Oracle은 GT로 고른 후보 집합의 사후 상한이며 실제 선택 성능과 구분한다. 반복 응답은 query 안에서 평균한 뒤 query 간 집계한다.

## 상세 설정과 조건별 결과

[상세 방법·조건별 결과·검증](APPENDIX.md)는 상단 `appendix` 메뉴에서도 열 수 있다.
