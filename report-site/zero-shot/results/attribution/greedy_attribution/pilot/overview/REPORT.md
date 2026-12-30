# Pilot overview · attribution/greedy_attribution/pilot

모델이 특정 시각을 답할 때 어떤 정보에 민감했을까? 질문 900개에서 원래 답과 다른 숫자를 비교한 지점은 3,600곳이었다. 그중 숫자를 바꿔 끝까지 답한 직접 비교 기록이 있는 곳은 2,432곳이고, 원래 구간과 뚜렷이 달라진 곳은 879곳이었다. 한 질문에 여러 지점이 있다.

작은 표본의 모든 질문이 큰 표본의 앞부분에 그대로 포함된다. 가장 넓은 결과는 900개이고, 앞 단계는 같은 결과를 더 작은 범위에서 살펴보기 위한 것이다.


| 표본 범위 | 보고서·사양 | 고정 코호트 |
|---|---|---|
| pilot300 · 300질문 | [REPORT.md](../300/REPORT.md) | [고정300개](../../../../../artifacts/common/cohorts/nested_pilot_v1/pilot_300/samples.json) |
| pilot600 · 600질문 | [REPORT.md](../600/REPORT.md) | [고정600개](../../../../../artifacts/common/cohorts/nested_pilot_v1/pilot_600/samples.json) |
| pilot900 · 900질문 | [REPORT.md](../900/REPORT.md) | [고정900개](../../../../../artifacts/common/cohorts/nested_pilot_v1/pilot_900/samples.json) |

[전체 실험 목록](../../../../../../index.html)
