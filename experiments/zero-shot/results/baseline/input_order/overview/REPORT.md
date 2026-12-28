# 영상부터 보여 줄까, 질문부터 읽힐까?

full 9,404개 · pilot 300개 질문

Qwen3에 같은 9,404개 질문을 두 순서로 제시했다. 아래 표에서 전체와 별도로 표시한 300개 질문은 Qwen2.5와 Qwen3를 같은 조건에서 비교하기 위한 표본이다.

**예를 들어 ActivityNet-TimeLens 4,500개에서는 영상을 먼저 줬을 때 평균 46.79점, 질문을 먼저 줬을 때 32.24점이었다.** 이 차이는 해당 데이터셋에서 나온 값이다. 다른 데이터셋은 같은 이름의 두 행을 짝지어 비교해야 한다.

표에서 video_query는 영상을 먼저, query_video는 질문을 먼저 제시한 경우다. 같은 질문에 순서만 바꿔 두 번 답했으므로 응답 수가 질문 수의 두 배다.

정답 구간(GT)은 사람이 표시한 행동의 시작부터 끝까지다. 예측과 정답이 겹친 시간을 두 구간 중 어느 하나에라도 포함된 시간으로 나누면 IoU가 된다. 예를 들어 정답이 2~6초이고 예측이 4~8초라면 2초가 겹치고 두 구간을 합하면 6초다. 이때 IoU는 2/6로 약 0.33이다. mIoU는 질문마다 계산한 IoU의 평균이다. R@0.5는 IoU가 0.5 이상인 질문의 비율이다. 두 값 모두 높을수록 좋다.


공용 저장소의 원본 예측만으로 재집계했다. Attention 측정값이나 NPZ를 읽지 않는다. Qwen3 전체 9,404개 input order 비교와 두 모델의 동일 pilot 300개를 구분한다.

| 모델 | 표본 | 순서 | 벤치마크 | N | mIoU (%) | R@1 .3 (%) | R@1 .5 (%) | R@1 .7 (%) |
|---|---|---|---|---:|---:|---:|---:|---:|
| qwen3 | full_9404 | video_query | charades-timelens | 3363 | 48.35 | 69.19 | 53.58 | 27.62 |
| qwen3 | full_9404 | video_query | activitynet-timelens | 4500 | 46.79 | 62.20 | 51.27 | 34.47 |
| qwen3 | full_9404 | video_query | qvhighlights-timelens | 1541 | 59.42 | 73.85 | 64.37 | 49.38 |
| qwen3 | full_9404 | query_video | charades-timelens | 3363 | 46.05 | 63.19 | 49.69 | 28.75 |
| qwen3 | full_9404 | query_video | activitynet-timelens | 4500 | 32.24 | 41.49 | 33.76 | 23.44 |
| qwen3 | full_9404 | query_video | qvhighlights-timelens | 1541 | 36.93 | 45.04 | 39.26 | 30.30 |
| qwen25 | pilot_300 | video_query | charades-timelens | 100 | 40.65 | 61.00 | 42.00 | 17.00 |
| qwen25 | pilot_300 | video_query | activitynet-timelens | 100 | 29.96 | 41.00 | 27.00 | 15.00 |
| qwen25 | pilot_300 | video_query | qvhighlights-timelens | 100 | 30.83 | 50.00 | 24.00 | 8.00 |
| qwen3 | pilot_300 | video_query | charades-timelens | 100 | 47.53 | 65.00 | 49.00 | 31.00 |
| qwen3 | pilot_300 | video_query | activitynet-timelens | 100 | 40.77 | 55.00 | 43.00 | 28.00 |
| qwen3 | pilot_300 | video_query | qvhighlights-timelens | 100 | 57.13 | 73.00 | 62.00 | 45.00 |

Qwen3는 역순에서 mIoU와 R@1 .3/.5가 세 벤치마크 모두 낮아졌다. Charades의 R@1 .7은 역순이 1.13%p 높다. 모델 간 비교는 동일 pilot_300 행을 사용해야 한다.

[실패 예측 참조](../../../../artifacts/runs/baseline/input_order/overview/metrics/invalid_prediction_refs.csv) · [집계 CSV](../../../../artifacts/runs/baseline/input_order/overview/metrics/benchmark_metrics.csv) · [전체 지표](../../../../artifacts/runs/baseline/input_order/overview/metrics/summary.json) · [순수 예측과 재사용 방법](../../../../artifacts/common/predictions/legacy/README.md)

[Span-head 실험](../../../uncertainty/span_head/pilot/300/REPORT.md) · [Top-30 실험](../../../uncertainty/token_analysis/pilot/300/REPORT.md) · [별도 attention 분석](../../../../../attention/results/input_order/timelens_instruct/full/9404/final_report.md)

순수 예측 캐시는 기존 full-head 생성 결과에서 측정 필드만 분리했다. Qwen3 원본 생성에는 출력을 변경하지 않는 attention 계측이 있었고, Qwen2.5는 full-head 기준선 실행에서 얻었다. 새 추론을 실행한 결과는 아니다. 디코더에 관한 후속 진단은 [기록](../../../operations/mmco_diagnosis/pilot/300/REPORT.md)을 참고한다.
