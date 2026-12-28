# 영상을 먼저 보여 줄 때와 질문부터 읽힐 때 무엇이 달라질까?

full · 9,404개 질문

TimeLens의 같은 질문 9,404개를 두 순서로 제시했다. Qwen3가 답을 쓸 때 영상 전체에 얼마나 주목했는지, 그중 얼마나 정답 장면에 집중했는지를 따로 셌다.

**질문부터 읽히면 영상에 주는 가중치는 커졌지만, 그 안에서 정답이 차지한 몫은 세 데이터셋 모두 작아졌다.** 예를 들어 Charades의 경우 전체 입력 중 영상의 몫은 7.65%에서 13.35%로 늘었다. 영상 안에서만 보면 정답의 몫은 21.11%에서 19.71%로 줄었다. 두 비율은 분모가 다르다.

여기서 **attention**은 모델이 입력의 각 부분에 주는 가중치다. 영상에 준 가중치만 모아 시간순으로 놓으면 어느 장면을 많이 참고했는지 볼 수 있다. 가중치가 가장 큰 시점이 최고점(peak)이고, 찾으려는 행동의 실제 시작부터 끝까지가 정답 구간(GT)이다. 최고점이 정답 안에 있어도 시작과 끝을 정확히 맞혔다는 뜻은 아니다.

전체 9,404쌍의 attention 측정 결과다. 원본 예측은 공용 pure zero-shot 저장소에서 읽고, 이 폴더에는 attention 배열·측정값·검증과 비교 결과만 둔다.

수치쌍은 **video → query / query → video**, 단위는 %다.

| 벤치마크 | 영상 attention 총량 | 영상 내 GT 비중 | 전체 key 중 GT 비중 | 초반 10% peak 빈도 |
|---|---:|---:|---:|---:|
| charades-timelens | 7.65 / 13.35 | 21.11 / 19.71 | 1.59 / 2.60 | 99.14 / 87.12 |
| activitynet-timelens | 7.04 / 13.21 | 21.51 / 18.44 | 1.48 / 2.40 | 97.87 / 88.58 |
| qvhighlights-timelens | 7.15 / 13.08 | 27.13 / 22.53 | 1.90 / 2.90 | 99.03 / 95.98 |

역순에서는 영상 attention 총량은 증가하지만 영상 내부 GT 비중은 감소한다. 초반 peak 빈도도 낮아지지만 여전히 높다. 서로 다른 생성 답변의 관측값이므로 이 변화가 성능 차이의 원인이라고 단정하지 않는다.

Consumed answer 행(EOS 제외), L8–21, head·token 평균이다. 실제 post-RoPE·KV-cache Q/K로 FP32 softmax를 재구성하며 FlashAttention 출력은 변경하지 않았다.

[지표 CSV](../../../../../artifacts/runs/input_order/timelens_instruct/full/9404/metrics/dataset_metrics.csv) · [전체 집계](../../../../../artifacts/runs/input_order/timelens_instruct/full/9404/metrics/final_results.json) · [그래프](../../../../../artifacts/runs/input_order/timelens_instruct/full/9404/figures/final_comparison.png) · [검증](../../../../../artifacts/runs/input_order/timelens_instruct/full/9404/validation/final_aggregation_validation.json)

[순수 예측 저장소](../../../../../../zero-shot/artifacts/common/predictions/legacy/README.md) · [Zero-shot 성능 비교](../../../../../../zero-shot/results/baseline/input_order/overview/REPORT.md)
