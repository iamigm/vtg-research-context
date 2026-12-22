# 반올림 기준 자릿수별 불확실성 · pilot · 300 queries

**시작과 끝 중 어느 시각을 초 단위로 더 자주 맞힐까?**

질문 300개에 대해 두 모델이 답한 시각을 초 단위로 반올림해 정답과 비교했다. 시작과 끝을 따로 채점하므로 한 답에서 한쪽만 맞힐 수도 있다.

Qwen3에서 분석 가능한 답 294개 중 시작은 107개, 종료는 43개가 일치했다. Qwen2.5도 시작을 더 자주 맞혔다. 시간 구간이 충분히 겹쳐도 정확히 같은 초를 쓰지 못하면 여기서는 틀린 것으로 센다.

**불확실성의 계산 방법**

모델이 다음에 쓸 수 있는 단위를 토큰(token)이라고 한다. 여기서는 확률이 높은 토큰 30개만 남긴다. 이들의 원래 확률 합 M으로 각 확률을 나눠 합이 1이 되게 한다. 이때 qᵢ = pᵢ/M이고, 불확실성은 H₃₀ = −Σ qᵢ ln qᵢ다.

한 후보에 확률이 모두 몰리면 0이고, 30개가 똑같으면 ln(30) ≈ 3.401197 nat이다. raw는 출력 규칙을 적용하기 전, processed는 적용한 뒤의 확률이다. 각각의 상위 30개를 다시 고른다. 이 값은 후보 사이에서 얼마나 망설였는지를 나타낸다.

정답으로 완성할 수 있는지는 지금까지 쓴 부분에 허용된 형식으로 뒷부분을 이어 쓸 수 있는지를 따로 검사한다. 실제로 모델이 그 답을 낼 확률은 이 판정으로 알 수 없다. 원래 답과 전체 어휘로 측정한 기록은 보존했다.


[샘플별 영상·토큰 HTML](../report.html)

예측 endpoint를 기존 평가와 동일한 Python `round(float(value))`로 반올림한 결과가 GT와 같으면 모든 생성 step을 정답으로 처리한다. 다르면 각 prefix에서 반올림 정답으로 완성할 수 있는지 검사한다. 정수부에서 가능성이 사라지면 해당 숫자가 최초 오류다. 소수부도 동일하게 정답 가능성이 실제로 처음 사라지는 숫자 step을 최초 오류로 표시한다. 소수점으로 앞당기지 않는다. 정수 종료로 가능성이 사라지면 종료 단계가 최초 오류다. 후보 표기는 원자료와 동일하게 음이 아닌 초, 정수 또는 소수 한 자리, 불필요한 선행 0 없음으로 제한한다. 시작과 종료를 각각 판정한다. Python 반올림은 정확히 .5일 때 가까운 짝수로 처리한다.

예: GT 24에 대한 23.9는 모두 정답. 23.4는 23.까지 정답 가능, 숫자 4가 최초 오류다. 35.0은 첫 숫자 3, 25.0은 숫자 5에서 정답 가능성이 사라진다. 빨간 표시 first_error와 실제 가능성 상실 actual_feasibility_loss는 항상 일치한다. GT 문자 일치 여부는 참고 필드로만 남긴다.

기존 동일 pilot 300개 × 두 모델의 저장된 분포를 재사용했다. 초 단위 표기 594개 응답 / 1,188개 endpoint를 분석하고 MM:SS 6개는 제외했다. 새 추론 없이 저장된 raw top-30 확률로 entropy를 재계산했다.

## 시작과 종료 시각을 따로 맞힌 횟수

start는 시작, end는 종료다. all은 세 데이터셋을 합친 행이다. 오른쪽 끝에서 빗나간 시각을 숫자를 고르다 틀린 경우와 소수점을 찍거나 숫자를 끝내다 틀린 경우로 나눴다.

| 모델 | 데이터셋 | 대상 | N | 반올림 정답 N | 최초 오류 숫자/소수점·종료 N |
|---|---|---|---:|---:|---|
| qwen25 | all | start | 300 | 67 | 233/0 |
| qwen25 | all | end | 300 | 25 | 275/0 |
| qwen25 | charades-timelens | start | 100 | 26 | 74/0 |
| qwen25 | charades-timelens | end | 100 | 11 | 89/0 |
| qwen25 | activitynet-timelens | start | 100 | 17 | 83/0 |
| qwen25 | activitynet-timelens | end | 100 | 7 | 93/0 |
| qwen25 | qvhighlights-timelens | start | 100 | 24 | 76/0 |
| qwen25 | qvhighlights-timelens | end | 100 | 7 | 93/0 |
| qwen3 | all | start | 294 | 107 | 187/0 |
| qwen3 | all | end | 294 | 43 | 248/3 |
| qwen3 | charades-timelens | start | 100 | 43 | 57/0 |
| qwen3 | charades-timelens | end | 100 | 11 | 87/2 |
| qwen3 | activitynet-timelens | start | 96 | 25 | 71/0 |
| qwen3 | activitynet-timelens | end | 96 | 9 | 87/0 |
| qwen3 | qvhighlights-timelens | start | 98 | 39 | 59/0 |
| qwen3 | qvhighlights-timelens | end | 98 | 23 | 74/1 |

## 처음 틀리기 전과 뒤의 불확실성

각 query 내부에서 해당 상태의 step entropy를 평균한 뒤 query 간 평균한다. 95% CI는 query bootstrap 1,000회. 최초 오류 행은 소수점 또는 종료 토큰도 포함한다. 최종 정답/오답 endpoint 행은 모든 숫자 step으로 별도 집계하며 다른 행과 중복된다.

같은 답에도 숫자가 여러 개 있을 수 있다. N query는 해당 유형이 나온 질문 수, N step은 실제로 센 생성 단계 수다. 같은 시각에서 처음 틀리기 전의 숫자와 오류 이후의 숫자를 구분한다.

| 모델 | 대상 | 경우 | N query / N step | 평균 H [95% CI] |
|---|---|---|---|---|
| qwen25 | start | 첫 숫자 정답 | 208 / 208 | 0.872 [0.793, 0.959] |
| qwen25 | start | 첫 숫자 오답 | 92 / 92 | 1.544 [1.443, 1.637] |
| qwen25 | start | 이전까지 정답 → 정답 | 113 / 152 | 1.402 [1.271, 1.536] |
| qwen25 | start | 이전까지 정답 → 최초 오답 | 141 / 141 | 1.956 [1.882, 2.032] |
| qwen25 | start | 이전 오류 이후 숫자 | 195 / 277 | 2.036 [1.960, 2.103] |
| qwen25 | start | all_correct_endpoints | 67 / 168 | 1.194 [1.068, 1.335] |
| qwen25 | start | not_all_correct_endpoints | 233 / 702 | 1.685 [1.638, 1.727] |
| qwen25 | end | 첫 숫자 정답 | 156 / 156 | 0.435 [0.347, 0.546] |
| qwen25 | end | 첫 숫자 오답 | 144 / 144 | 0.772 [0.659, 0.895] |
| qwen25 | end | 이전까지 정답 → 정답 | 58 / 84 | 1.076 [0.852, 1.266] |
| qwen25 | end | 이전까지 정답 → 최초 오답 | 131 / 131 | 1.334 [1.214, 1.439] |
| qwen25 | end | 이전 오류 이후 숫자 | 261 / 406 | 1.848 [1.774, 1.917] |
| qwen25 | end | all_correct_endpoints | 25 / 74 | 1.320 [1.137, 1.488] |
| qwen25 | end | not_all_correct_endpoints | 275 / 847 | 1.325 [1.267, 1.378] |
| qwen3 | start | 첫 숫자 정답 | 212 / 212 | 0.412 [0.356, 0.471] |
| qwen3 | start | 첫 숫자 오답 | 82 / 82 | 1.045 [0.937, 1.163] |
| qwen3 | start | 이전까지 정답 → 정답 | 143 / 221 | 1.131 [1.007, 1.254] |
| qwen3 | start | 이전까지 정답 → 최초 오답 | 105 / 105 | 1.450 [1.316, 1.584] |
| qwen3 | start | 이전 오류 이후 숫자 | 150 / 213 | 1.679 [1.541, 1.807] |
| qwen3 | start | all_correct_endpoints | 107 / 286 | 0.939 [0.824, 1.059] |
| qwen3 | start | not_all_correct_endpoints | 187 / 547 | 1.218 [1.144, 1.288] |
| qwen3 | end | 첫 숫자 정답 | 183 / 183 | 0.352 [0.285, 0.426] |
| qwen3 | end | 첫 숫자 오답 | 111 / 111 | 0.737 [0.624, 0.858] |
| qwen3 | end | 이전까지 정답 → 정답 | 75 / 137 | 1.041 [0.882, 1.196] |
| qwen3 | end | 이전까지 정답 → 최초 오답 | 137 / 137 | 1.372 [1.279, 1.460] |
| qwen3 | end | 이전 오류 이후 숫자 | 233 / 339 | 1.684 [1.600, 1.769] |
| qwen3 | end | 이전까지 정답 가능 → 최초 오류 (서식) | 3 / 3 | 0.771 [0.010, 2.237] |
| qwen3 | end | all_correct_endpoints | 43 / 144 | 0.972 [0.834, 1.111] |
| qwen3 | end | not_all_correct_endpoints | 251 / 763 | 1.223 [1.164, 1.280] |

![시작](../../../../../../artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/figures/start_roles.png)

![종료](../../../../../../artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/figures/end_roles.png)

가로축은 구분선으로 나눈 자릿수·서식 범주이며 시간이 아니다. 칸 안 색상별 좌우 위치는 가독성을 위한 배치다. 파랑은 첫 숫자를 포함해 정답 가능성을 유지한 숫자, 빨강은 정답 가능성이 처음 사라진 step, 회색은 이전에 이미 가능성이 사라진 뒤의 숫자다. 생성 전 빈 문자열은 정답 가능 상태로 두므로 첫 숫자도 파랑 또는 빨강으로 표시한다. 첫 숫자별 정량 집계는 별도로 유지한다.

## 해석

오류 전 상태는 GT 문자 자체의 일치가 아니라 반올림 정답으로 완성 가능한 prefix를 뜻한다. 소수점이나 종료 구분자 자체가 가능한 완성 후보를 없애는 경우에는 그 서식 step이 최초 오류다. 첫 숫자도 동일한 가능성 기준으로 파랑 또는 빨강으로 표시한다. 반올림 endpoint 일치와 전체 구간 IoU는 다른 지표다. entropy는 원래 생성 경로의 분포이며 인과 효과를 뜻하지 않는다.

[전체 step](../../../../../../artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/per_step.csv) · [endpoint](../../../../../../artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/per_endpoint.csv) · [경우별](../../../../../../artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/conditions.csv) · [자리별](../../../../../../artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/role_conditions.csv) · [조건부 상태 비율](../../../../../../artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/position_conditional_accuracy.csv) · [자릿수 통제](../../../../../../artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/digit_stratified.csv)
