# Appendix · 답을 만드는 규칙이 다른 실험들

full 9,404개 · pilot 300개 질문

같은 질문에 여러 번 답하거나 출력 가능한 단어의 범위를 제한하면 무엇이 달라질까?

여기서 제한 head는 모델이 다음 글자를 고를 때 비교할 후보를 줄이는 방식이다. 확률 표집은 매번 확률을 따라 다음 글자를 뽑아 여러 답을 얻는다. 여러 답 중 정답과 가장 잘 겹친 답을 사후에 찾은 값은 실제 한 번의 예측과 따로 본다.

정답 구간(GT)은 사람이 표시한 행동의 시작부터 끝까지다. 예측과 정답이 겹친 시간을 두 구간 중 어느 하나에라도 포함된 시간으로 나누면 IoU가 된다. 예를 들어 정답이 2~6초이고 예측이 4~8초라면 2초가 겹치고 두 구간을 합하면 6초다. 이때 IoU는 2/6로 약 0.33이다. mIoU는 질문마다 계산한 IoU의 평균이다. R@0.5는 IoU가 0.5 이상인 질문의 비율이다. 두 값 모두 높을수록 좋다.

[핵심 보고서](REPORT.md)


<!-- report-part:4:begin -->
## 출력 후보를 제한했을 때

모든 성능은 %. 본문은 반올림 없는 동일 parser 재채점 값이다. 원래 반올림 규칙 및 저장 점수는 CSV·JSON에서 함께 제공한다. `all`은 query 수에 따른 가중 평균이다.

| Run | 모델 | FPS | input order | Dataset | N / 목표 | mIoU | R@.3 | R@.5 | R@.7 |
|---|---|---:|---|---|---:|---:|---:|---:|---:|
| restricted_head_526 | Qwen2.5-VL-7B-Instruct | 2 | video_query | activitynet-timelens | 100/100 | 34.94 | 47.00 | 35.00 | 20.00 |
| restricted_head_526 | Qwen2.5-VL-7B-Instruct | 2 | video_query | all | 300/300 | 39.81 | 56.33 | 39.00 | 22.33 |
| restricted_head_526 | Qwen2.5-VL-7B-Instruct | 2 | video_query | charades-timelens | 100/100 | 39.45 | 59.00 | 38.00 | 17.00 |
| restricted_head_526 | Qwen2.5-VL-7B-Instruct | 2 | video_query | qvhighlights-timelens | 100/100 | 45.05 | 63.00 | 44.00 | 30.00 |
| restricted_head_526 | Qwen3-VL-8B-Instruct | 2 | video_query | activitynet-timelens | 100/100 | 36.93 | 51.00 | 34.00 | 25.00 |
| restricted_head_526 | Qwen3-VL-8B-Instruct | 2 | video_query | all | 300/300 | 43.24 | 59.00 | 42.67 | 29.67 |
| restricted_head_526 | Qwen3-VL-8B-Instruct | 2 | video_query | charades-timelens | 100/100 | 37.25 | 55.00 | 36.00 | 24.00 |
| restricted_head_526 | Qwen3-VL-8B-Instruct | 2 | video_query | qvhighlights-timelens | 100/100 | 55.54 | 71.00 | 58.00 | 40.00 |

<!-- report-part:4:end -->
<!-- report-part:5:begin -->
## 가능한 답을 확률에 따라 여러 번 뽑았을 때

기존 검증된 ../../../../artifacts/runs/baseline/all_zeroshot/overview/metrics/summary.json과 ../../../../artifacts/runs/baseline/all_zeroshot/overview/validation/validation.json을 사용했다. 이 섹션은 원래 반올림 채점 값이며 raw 재채점이 아니다. 각 query 5회 생성, 벤치마크별 100 query / 500 rollout이다. Oracle any-of-5는 GT를 본 상한이며 실제 추론 성능이 아니다.

| 모델 | 방식 | Dataset | Query | Rollout | mIoU % | R@.5 % | Oracle any5 R@.5 % |
|---|---|---|---:|---:|---:|---:|---:|
| qwen25 | top_k | charades-timelens | 100 | 500 | 32.98 | 30.00 | 56.00 |
| qwen25 | top_k | activitynet-timelens | 100 | 500 | 20.98 | 17.40 | 38.00 |
| qwen25 | top_k | qvhighlights-timelens | 100 | 500 | 23.88 | 16.40 | 43.00 |
| qwen25 | top_p | charades-timelens | 100 | 500 | 32.98 | 30.00 | 56.00 |
| qwen25 | top_p | activitynet-timelens | 100 | 500 | 20.98 | 17.40 | 38.00 |
| qwen25 | top_p | qvhighlights-timelens | 100 | 500 | 23.88 | 16.40 | 43.00 |
| qwen3 | top_k | charades-timelens | 100 | 500 | 43.63 | 47.80 | 63.00 |
| qwen3 | top_k | activitynet-timelens | 100 | 500 | 38.72 | 40.40 | 57.00 |
| qwen3 | top_k | qvhighlights-timelens | 100 | 500 | 53.24 | 57.40 | 73.00 |
| qwen3 | top_p | charades-timelens | 100 | 500 | 44.49 | 49.00 | 59.00 |
| qwen3 | top_p | activitynet-timelens | 100 | 500 | 39.42 | 40.40 | 51.00 |
| qwen3 | top_p | qvhighlights-timelens | 100 | 500 | 54.92 | 59.60 | 71.00 |

<!-- report-part:5:end -->
