# Pilot overview · rollout/temporal_mode_search/pilot

**계획한 600개 질문 중 2개만 끝낸 뒤 중단한 실험이다.** 계산량을 token 수로 제한하자 세 방법의 우선순위 차이를 충분히 시험하기 어려웠다. 완료한 ActivityNet 한 질문과 Charades 한 질문에서 세 방법의 평균 IoU는 모두 0.9170이었다. 이 두 사례로 600개 질문의 성능이나 우열을 추정할 수 없다.

[시도 횟수로 제한한 후속 실험](capped_rollouts/REPORT.md)은 300·600·900개 질문을 모두 평가했다. 아래 600개 항목은 중단된 초기 기록이다.


| 표본 범위 | 보고서·사양 | 고정 코호트 |
|---|---|---|
| pilot600 · 600질문 | [REPORT.md](../600/REPORT.md) | [고정600개](../../../../../artifacts/common/cohorts/nested_pilot_v1/pilot_600/samples.json) |

[전체 실험 목록](../../../../../../index.html)
