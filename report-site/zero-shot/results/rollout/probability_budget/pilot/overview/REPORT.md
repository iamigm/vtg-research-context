# Pilot overview · rollout/probability_budget/pilot

같은 계산량으로 좋은 시간 구간을 찾고 그중 하나를 고를 수 있을까? 900개 질문에서 계산 상한 2,048로 확률을 우선한 탐색(native_mass)을 했을 때 모델 확률로 고른 후보의 평균 겹침 점수는 0.5275였다. 정답을 보고 가장 좋은 후보를 고르면 0.8418이었다.

실제로 다른 모델의 검증을 받아 최종 답을 쓴 결과는 [300개](../300/end_to_end/REPORT.md)와 [900개](../900/end_to_end/REPORT.md)에서 연결해 볼 수 있다.

작은 표본의 모든 질문이 큰 표본의 앞부분에 그대로 포함된다. 가장 넓은 결과는 900개이고, 앞 단계는 같은 결과를 더 작은 범위에서 살펴보기 위한 것이다.


| 표본 범위 | 보고서·사양 | 고정 코호트 |
|---|---|---|
| pilot300 · 300질문 | [REPORT.md](../300/REPORT.md) | [고정300개](../../../../../artifacts/common/cohorts/nested_pilot_v1/pilot_300/samples.json) |
| pilot900 · 900질문 | [REPORT.md](../900/REPORT.md) | [고정900개](../../../../../artifacts/common/cohorts/nested_pilot_v1/pilot_900/samples.json) |

[전체 실험 목록](../../../../../../index.html)
