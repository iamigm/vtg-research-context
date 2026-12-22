# TimeLens pilot: full-head autoregressive top-30 · pilot · 300 queries

**답을 쓰는 과정까지 기록하면 원래 답이 바뀔까?**

질문 300개에 두 모델이 답할 때 매번 다음에 쓸 후보 중 확률이 높은 30개를 저장했다. 600개 응답 모두 처음부터 끝까지 기존 답과 같은 토큰을 골랐다.

아래 성능표는 당시의 예측이 그대로 재현됐는지 보여 준다. 후보 30개는 각 순간 모델이 고려한 대안이다. 질문 하나에 완성된 답변 30개를 생성했다는 뜻으로 읽으면 안 된다.

**불확실성의 계산 방법**

모델이 다음에 쓸 수 있는 단위를 토큰(token)이라고 한다. 여기서는 확률이 높은 토큰 30개만 남긴다. 이들의 원래 확률 합 M으로 각 확률을 나눠 합이 1이 되게 한다. 이때 qᵢ = pᵢ/M이고, 불확실성은 H₃₀ = −Σ qᵢ ln qᵢ다.

한 후보에 확률이 모두 몰리면 0이고, 30개가 똑같으면 ln(30) ≈ 3.401197 nat이다. raw는 출력 규칙을 적용하기 전, processed는 적용한 뒤의 확률이다. 각각의 상위 30개를 다시 고른다. 이 값은 후보 사이에서 얼마나 망설였는지를 나타낸다.

정답으로 완성할 수 있는지는 지금까지 쓴 부분에 허용된 형식으로 뒷부분을 이어 쓸 수 있는지를 따로 검사한다. 실제로 모델이 그 답을 낼 확률은 이 판정으로 알 수 없다. 원래 답과 전체 어휘로 측정한 기록은 보존했다.


기존 pilot 100개 × 3개 벤치마크 × 2개 모델 = 600개 응답, 총 10,775개 생성 step을 기록했다. EOS step도 포함한다.

기존 `experiments/zero-shot/predictions/cohorts/pilot_300/samples.json`의 seed 42 표본을 그대로 사용했다. 별도의 원본 TimeLens pilot manifest는 발견되지 않아 앞선 실험에서 정한 표본이며, 이번 실험에서 재추출하지 않았다.

모든 600개 응답에서 생성 token ID 전체가 저장된 기존 zero-shot full-head 결과와 정확히 일치했다. 따라서 아래 grounding 지표도 기존 full-head와 동일하다. 숫자 제한 head를 적용하지 않았다.

정답과 예측의 교집합 길이를 합집합 길이로 나눈 점수가 IoU다. R@0.5는 100개 질문 중 점수가 0.5 이상인 비율이고 mIoU는 점수의 평균을 백분율로 표시한 값이다. 두 지표 모두 높을수록 좋다.

| 모델 | 벤치마크 | N | R@0.3 (%) | R@0.5 (%) | R@0.7 (%) | mIoU (%) | 평균 생성 토큰 |
|---|---|---:|---:|---:|---:|---:|---:|
| qwen25 | charades-timelens | 100 | 61.00 | 42.00 | 17.00 | 40.65 | 17.30 |
| qwen25 | activitynet-timelens | 100 | 41.00 | 27.00 | 15.00 | 29.96 | 18.13 |
| qwen25 | qvhighlights-timelens | 100 | 50.00 | 24.00 | 8.00 | 30.83 | 18.48 |
| qwen3 | charades-timelens | 100 | 65.00 | 49.00 | 31.00 | 47.53 | 17.14 |
| qwen3 | activitynet-timelens | 100 | 55.00 | 43.00 | 28.00 | 40.77 | 18.22 |
| qwen3 | qvhighlights-timelens | 100 | 73.00 | 62.00 | 45.00 | 57.13 | 18.48 |

확률은 BF16 모델의 logits를 FP32로 변환하여 **전체 LM-head 어휘**에 softmax를 적용한 값이다. 저장된 top-30을 확률 합으로 나누어 재정규화했다. 선택 token이 top-30 밖이면 조건부 확률은 0이다. HTML 기본 표시는 generation processor 이전 raw 분포이며, 보정 후 분포도 선택할 수 있다. Qwen2.5의 repetition penalty는 1.05, Qwen3는 1.0이다. Greedy decoding이므로 이 분포는 실제 무작위 샘플링을 의미하지 않는다.

모든 단계를 센 열과 숫자만 센 열을 비교한다. 정형 문구에서 자주 고르는 표현이 있어 숫자를 쓸 때보다 전체 답이 더 확실해 보일 수 있다.

| 모델 | 벤치마크 | 모든 step 평균 선택 확률 (%) | 숫자 step 평균 선택 확률 (%) | 평균 top-30 질량 (%) | 평균 entropy (nat) | raw 최대 확률보다 낮은 토큰 선택 |
|---|---|---:|---:|---:|---:|---:|
| qwen25 | charades-timelens | 82.98 | 44.49 | 100.00 | 0.455 | 79 |
| qwen25 | activitynet-timelens | 81.33 | 45.09 | 100.00 | 0.495 | 76 |
| qwen25 | qvhighlights-timelens | 81.01 | 45.86 | 100.00 | 0.491 | 72 |
| qwen3 | charades-timelens | 86.12 | 53.83 | 100.00 | 0.365 | 0 |
| qwen3 | activitynet-timelens | 85.32 | 57.11 | 100.00 | 0.407 | 0 |
| qwen3 | qvhighlights-timelens | 87.18 | 63.85 | 100.00 | 0.361 | 0 |

동률 토큰의 top-k 표시 순서는 greedy argmax의 선택 순서와 다를 수 있다. 선택 확률이 최대 확률과 같은지 검증하며 동률은 불일치로 세지 않는다. 숫자 step은 토큰 문자열이 공백을 제외하고 숫자 또는 소수인 경우로 정의했다. 각 step에 동일한 가중치를 주므로 긴 응답의 영향이 더 크다. 자연어 정형 문구의 높은 확률이 전체 평균을 높일 수 있어 숫자 step을 별도로 제시했다. 토큰 확률은 영상 구간 정답 확률이나 calibration 지표가 아니다.

- charades-timelens: Qwen3의 mIoU는 Qwen2.5보다 +6.88 percentage points, R@0.5는 +7.00 percentage points 차이였다.
- activitynet-timelens: Qwen3의 mIoU는 Qwen2.5보다 +10.81 percentage points, R@0.5는 +16.00 percentage points 차이였다.
- qvhighlights-timelens: Qwen3의 mIoU는 Qwen2.5보다 +26.31 percentage points, R@0.5는 +38.00 percentage points 차이였다.

동일한 입력·프롬프트·프레임 전처리와 greedy 설정(max_new_tokens=512)을 재사용했다. 공식 시간 파서 및 반올림 후 첫 구간 IoU를 사용했다. GPU는 H200에서 CUDA MPS로 두 모델의 4개 shard를 병렬 실행했다. 확률 기록은 logits를 변경하지 않는 forward hook과 processor로 수행했다. 기록 비용이 포함되므로 실행 시간은 모델 순수 추론 속도 비교용이 아니다.

[영상 및 step별 top-30 탐색](report.html) · [정량 JSON](../../../../../artifacts/runs/uncertainty/token_analysis/pilot/300/metrics/summary.json) · [step별 CSV](../../../../../artifacts/runs/uncertainty/token_analysis/pilot/300/metrics/step_metrics.csv)

HTML은 로컬 HTTP 서버로 열고 모델별 원본 JSON을 직접 읽는다. 별도의 응답 복제본을 만들지 않는다. 영상은 브라우저용 무음 H.264 사본이며 모델 입력 원본은 변경하지 않았다. GT/예측 구간 버튼으로 영상 시각을 이동할 수 있다. 생성 step 번호는 영상 시각이 아니다.

디코더 진단: 292개 고유 영상 중 55개에서 sparse Decord MMCO 경고가 재현됐고, 그중 9개는 순차 Decord와 표본 RGB hash가 달랐다. 기존 baseline과 동일 생성 토큰이라는 사실은 입력 영상의 디코딩 정확성까지 보증하지 않는다. 원본 입력/decoder를 그대로 유지한 비교 결과이며, 자세한 범위와 증거는 [디코더 진단 보고서](../../../../operations/mmco_diagnosis/pilot/300/REPORT.md)를 참고한다.
