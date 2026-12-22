<!-- report-appendix:APPENDIX.md parts=7 -->
<!-- report-part:0:begin -->
# 추가 학습 없이 같은 질문을 풀면 두 모델은 얼마나 다를까?

full 9,404개 · pilot 300개 질문

세 TimeLens 데이터셋의 전체 질문 9,404개를 비교했다. 영상에서 초당 두 장씩 뽑아 먼저 보여 주고 그 뒤 질문을 읽혔다. 표에서 이 순서를 video_query로 표시한다.

**전체 질문에서 예측 구간과 정답의 겹침을 평균한 점수는 Qwen2.5가 34.88점, Qwen3가 49.41점이었다.** 100점 만점이며 같은 채점 규칙을 쓴 결과다. 아래의 300개 비교는 이 중 같은 질문으로 다른 설정을 맞춰 본 별도 분석이다. 실행별 응답 수를 더하면 같은 질문이 여러 번 들어간다.

정답 구간(GT)은 사람이 표시한 행동의 시작부터 끝까지다. 예측과 정답이 겹친 시간을 두 구간 중 어느 하나에라도 포함된 시간으로 나누면 IoU가 된다. 예를 들어 정답이 2~6초이고 예측이 4~8초라면 2초가 겹치고 두 구간을 합하면 6초다. 이때 IoU는 2/6로 약 0.33이다. mIoU는 질문마다 계산한 IoU의 평균이다. R@0.5는 IoU가 0.5 이상인 질문의 비율이다. 두 값 모두 높을수록 좋다.

집계 시각: 2026-11-02T19:28:59.795752+09:00. GPU 추론 없이 기존 응답 39,116개를 재채점하고, 별도 sampling rollout 6,000개는 기존 검증된 통계를 통합했다.

동일 실행의 response·top30 trace·attention 사본은 한 번만 집계했다. pilot은 full의 부분집합이며, 서로 다른 실행 버전과 rollout을 합쳐 하나의 성능으로 계산하지 않았다.

<!-- report-part:0:end -->
<!-- report-part:1:begin -->
## 어떤 실행의 답을 다시 채점했나

한 질문을 모델이나 순서를 바꿔 여러 번 처리했다. 표의 응답 수는 서로 다른 질문 수와 다르다.

| 실행 식별자 | 응답 수 | 집계에 사용한 기록 |
|---|---:|---|
| full_benchmark_v1 | 18,808 | raw responses, re-scored |
| legacy_qwen25_pilot | 300 | raw responses, re-scored |
| legacy_qwen3 | 18,808 | raw responses, re-scored |
| restricted_head_526 | 600 | raw responses, re-scored |
| thinking_pilot_2fps | 600 | raw responses, re-scored |
| stochastic_rollout | 6,000 | existing validated summary; 6000 response files counted, candidate traces not reloaded |

<!-- report-part:1:end -->
<!-- report-part:2:begin -->
## 같은 9,404개 질문에서 비교한 결과

모델과 입력 순서를 고정하고 각 데이터셋의 행을 읽는다. all은 데이터셋 평균을 다시 평균하지 않고 모든 질문에 같은 비중을 준 결과다.

모든 성능은 %. 본문은 반올림 없는 동일 parser 재채점 값이다. 원래 반올림 규칙 및 저장 점수는 CSV·JSON에서 함께 제공한다. `all`은 query 수에 따른 가중 평균이다.

| Run | 모델 | FPS | input order | Dataset | N / 목표 | mIoU | R@.3 | R@.5 | R@.7 |
|---|---|---:|---|---|---:|---:|---:|---:|---:|
| full_benchmark_v1 | Qwen2.5-VL-7B-Instruct | 2 | video_query | activitynet-timelens | 4500/4500 | 32.07 | 44.93 | 29.80 | 16.22 |
| full_benchmark_v1 | Qwen2.5-VL-7B-Instruct | 2 | video_query | all | 9404/9404 | 34.88 | 50.40 | 30.90 | 16.37 |
| full_benchmark_v1 | Qwen2.5-VL-7B-Instruct | 2 | video_query | charades-timelens | 3363/3363 | 39.47 | 60.54 | 33.96 | 16.77 |
| full_benchmark_v1 | Qwen2.5-VL-7B-Instruct | 2 | video_query | qvhighlights-timelens | 1541/1541 | 33.02 | 44.26 | 27.45 | 15.90 |
| full_benchmark_v1 | Qwen3-VL-8B-Instruct | 2 | video_query | activitynet-timelens | 4500/4500 | 46.88 | 62.60 | 50.82 | 34.76 |
| full_benchmark_v1 | Qwen3-VL-8B-Instruct | 2 | video_query | all | 9404/9404 | 49.41 | 66.96 | 52.95 | 34.49 |
| full_benchmark_v1 | Qwen3-VL-8B-Instruct | 2 | video_query | charades-timelens | 3363/3363 | 48.17 | 69.58 | 50.67 | 27.21 |
| full_benchmark_v1 | Qwen3-VL-8B-Instruct | 2 | video_query | qvhighlights-timelens | 1541/1541 | 59.53 | 73.98 | 64.11 | 49.58 |
| legacy_qwen3 | Qwen3-VL-8B-Instruct | 2 | query_video | activitynet-timelens | 4500/4500 | 32.27 | 41.78 | 33.51 | 23.42 |
| legacy_qwen3 | Qwen3-VL-8B-Instruct | 2 | query_video | all | 9404/9404 | 37.89 | 50.00 | 40.00 | 26.36 |
| legacy_qwen3 | Qwen3-VL-8B-Instruct | 2 | query_video | charades-timelens | 3363/3363 | 45.90 | 63.25 | 49.12 | 28.55 |
| legacy_qwen3 | Qwen3-VL-8B-Instruct | 2 | query_video | qvhighlights-timelens | 1541/1541 | 36.82 | 45.10 | 39.07 | 30.18 |
| legacy_qwen3 | Qwen3-VL-8B-Instruct | 2 | video_query | activitynet-timelens | 4500/4500 | 46.86 | 62.62 | 50.80 | 34.71 |
| legacy_qwen3 | Qwen3-VL-8B-Instruct | 2 | video_query | all | 9404/9404 | 49.40 | 66.97 | 52.93 | 34.46 |
| legacy_qwen3 | Qwen3-VL-8B-Instruct | 2 | video_query | charades-timelens | 3363/3363 | 48.17 | 69.58 | 50.67 | 27.21 |
| legacy_qwen3 | Qwen3-VL-8B-Instruct | 2 | video_query | qvhighlights-timelens | 1541/1541 | 59.53 | 73.98 | 64.11 | 49.58 |

<!-- report-part:2:end -->
<!-- report-part:3:begin -->
## 같은 질문 300개에서만 비교한 결과

여기서는 각 데이터셋에서 100개씩 같은 질문을 사용했다. 위의 전체 결과와 점수가 달라질 수 있다.

모든 성능은 %. 본문은 반올림 없는 동일 parser 재채점 값이다. 원래 반올림 규칙 및 저장 점수는 CSV·JSON에서 함께 제공한다. `all`은 query 수에 따른 가중 평균이다.

| Run | 모델 | FPS | input order | Dataset | N / 목표 | mIoU | R@.3 | R@.5 | R@.7 |
|---|---|---:|---|---|---:|---:|---:|---:|---:|
| full_benchmark_v1 | Qwen2.5-VL-7B-Instruct | 2 | video_query | activitynet-timelens | 100/100 | 29.74 | 41.00 | 26.00 | 14.00 |
| full_benchmark_v1 | Qwen2.5-VL-7B-Instruct | 2 | video_query | all | 300/300 | 33.60 | 49.67 | 29.00 | 13.33 |
| full_benchmark_v1 | Qwen2.5-VL-7B-Instruct | 2 | video_query | charades-timelens | 100/100 | 40.32 | 60.00 | 37.00 | 18.00 |
| full_benchmark_v1 | Qwen2.5-VL-7B-Instruct | 2 | video_query | qvhighlights-timelens | 100/100 | 30.74 | 48.00 | 24.00 | 8.00 |
| full_benchmark_v1 | Qwen3-VL-8B-Instruct | 2 | video_query | activitynet-timelens | 100/100 | 40.63 | 55.00 | 42.00 | 27.00 |
| full_benchmark_v1 | Qwen3-VL-8B-Instruct | 2 | video_query | all | 300/300 | 48.22 | 63.67 | 50.00 | 34.33 |
| full_benchmark_v1 | Qwen3-VL-8B-Instruct | 2 | video_query | charades-timelens | 100/100 | 46.90 | 63.00 | 48.00 | 31.00 |
| full_benchmark_v1 | Qwen3-VL-8B-Instruct | 2 | video_query | qvhighlights-timelens | 100/100 | 57.13 | 73.00 | 60.00 | 45.00 |
| legacy_qwen25_pilot | Qwen2.5-VL-7B-Instruct | 2 | video_query | activitynet-timelens | 100/100 | 29.74 | 41.00 | 26.00 | 14.00 |
| legacy_qwen25_pilot | Qwen2.5-VL-7B-Instruct | 2 | video_query | all | 300/300 | 33.60 | 49.67 | 29.00 | 13.33 |
| legacy_qwen25_pilot | Qwen2.5-VL-7B-Instruct | 2 | video_query | charades-timelens | 100/100 | 40.32 | 60.00 | 37.00 | 18.00 |
| legacy_qwen25_pilot | Qwen2.5-VL-7B-Instruct | 2 | video_query | qvhighlights-timelens | 100/100 | 30.74 | 48.00 | 24.00 | 8.00 |
| legacy_qwen3 | Qwen3-VL-8B-Instruct | 2 | query_video | activitynet-timelens | 100/100 | 27.46 | 34.00 | 30.00 | 22.00 |
| legacy_qwen3 | Qwen3-VL-8B-Instruct | 2 | query_video | all | 300/300 | 35.88 | 46.33 | 38.33 | 27.00 |
| legacy_qwen3 | Qwen3-VL-8B-Instruct | 2 | query_video | charades-timelens | 100/100 | 47.12 | 60.00 | 51.00 | 35.00 |
| legacy_qwen3 | Qwen3-VL-8B-Instruct | 2 | query_video | qvhighlights-timelens | 100/100 | 33.06 | 45.00 | 34.00 | 24.00 |
| legacy_qwen3 | Qwen3-VL-8B-Instruct | 2 | video_query | activitynet-timelens | 100/100 | 40.63 | 55.00 | 42.00 | 27.00 |
| legacy_qwen3 | Qwen3-VL-8B-Instruct | 2 | video_query | all | 300/300 | 48.22 | 63.67 | 50.00 | 34.33 |
| legacy_qwen3 | Qwen3-VL-8B-Instruct | 2 | video_query | charades-timelens | 100/100 | 46.90 | 63.00 | 48.00 | 31.00 |
| legacy_qwen3 | Qwen3-VL-8B-Instruct | 2 | video_query | qvhighlights-timelens | 100/100 | 57.13 | 73.00 | 60.00 | 45.00 |
| thinking_pilot_2fps | Qwen3-VL-8B-Thinking | 2 | query_video | activitynet-timelens | 100/100 | 38.98 | 52.00 | 42.00 | 25.00 |
| thinking_pilot_2fps | Qwen3-VL-8B-Thinking | 2 | query_video | all | 300/300 | 47.91 | 65.67 | 52.33 | 32.67 |
| thinking_pilot_2fps | Qwen3-VL-8B-Thinking | 2 | query_video | charades-timelens | 100/100 | 44.04 | 66.00 | 50.00 | 23.00 |
| thinking_pilot_2fps | Qwen3-VL-8B-Thinking | 2 | query_video | qvhighlights-timelens | 100/100 | 60.72 | 79.00 | 65.00 | 50.00 |
| thinking_pilot_2fps | Qwen3-VL-8B-Thinking | 2 | video_query | activitynet-timelens | 100/100 | 42.15 | 57.00 | 44.00 | 29.00 |
| thinking_pilot_2fps | Qwen3-VL-8B-Thinking | 2 | video_query | all | 300/300 | 48.62 | 65.33 | 51.33 | 36.00 |
| thinking_pilot_2fps | Qwen3-VL-8B-Thinking | 2 | video_query | charades-timelens | 100/100 | 42.36 | 64.00 | 47.00 | 24.00 |
| thinking_pilot_2fps | Qwen3-VL-8B-Thinking | 2 | video_query | qvhighlights-timelens | 100/100 | 61.35 | 75.00 | 63.00 | 55.00 |

부분 완료 행은 선택된 일부 샘플의 결과이므로 완료된 300개 결과와 직접 비교하면 안 된다. Instruct greedy(max512)와 Thinking sampling(T=1,p=.95,k=20,seed42,max16384)은 생성 정책과 예산이 달라 checkpoint만의 효과가 아니다. 이 집계에 남은 실행의 요청 FPS는 2이며, 실제 프레임 sampling은 원본 fps 및 기존 최대 768프레임 제한을 따른다. min_tokens=64,total_tokens=14336을 유지한다.

<!-- report-part:3:end -->
<!-- report-part:6:begin -->
## 해석 및 중복 처리

- Qwen2.5-VL-7B-Instruct: 기존 baseline과 full_benchmark_v1의 대응 300개 중 raw IoU가 달라진 응답은 0개다. 실행 버전을 분리해 보존했다. 동일 IoU는 동일 생성 토큰을 뜻하지 않는다.
- Qwen3-VL-8B-Instruct: 기존 baseline과 full_benchmark_v1의 대응 9,404개 중 raw IoU가 달라진 응답은 25개다. 실행 버전을 분리해 보존했다. 동일 IoU는 동일 생성 토큰을 뜻하지 않는다.
- 2fps pilot video_query: Instruct 48.22%, Thinking 48.62%, 차이 +0.40pp mIoU.
- 2fps pilot query_video: Instruct 35.88%, Thinking 47.91%, 차이 +12.03pp mIoU.

원본 예측과 파생 측정은 변경하지 않았다. smoke 검사·중단된 old cohort·성능과 무관한 entropy/attention 파생값은 별도 성능 실행으로 세지 않았다. top30 pilot은 full_benchmark_v1에서 재사용한 동일 응답이므로 중복 합산하지 않았다.

[지표 CSV](../../../../artifacts/runs/baseline/all_zeroshot/overview/metrics/metrics.csv) · [샘플별 재채점 CSV](../../../../artifacts/runs/baseline/all_zeroshot/overview/metrics/sample_metrics.csv) · [전체 JSON](../../../../artifacts/runs/baseline/all_zeroshot/overview/metrics/summary.json) · [출처 SHA-256](../../../../artifacts/runs/baseline/all_zeroshot/overview/metadata/sources.json) · [검증](../../../../artifacts/runs/baseline/all_zeroshot/overview/validation/validation.json) · [rollout 원 보고서](../../../rollout/stochastic/pilot/300/REPORT.md)
<!-- report-part:6:end -->
## Appendix

[상세 방법·조건별 결과·검증](APPENDIX.md)는 상단 `appendix` 메뉴에서도 열 수 있다.
