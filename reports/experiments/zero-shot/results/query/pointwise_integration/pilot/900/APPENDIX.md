# Pointwise integration · pilot 900 query · 검증 중간 기록

이 페이지는 실행 전 검증과 채점 변경 기록입니다. 본 평가의 분모는 조건별 900 query입니다.

20 query × 19조건에서 378/380개(99.47%)가 파싱됐습니다. 기존에 종료 token까지 요구했을 때 유효한 답은 315/380개입니다. 오류는 0건입니다.

[smoke 판정](../../../../../artifacts/runs/query/pointwise_integration/pilot/900/validation/smoke_1.json) · [실행 상태](../../../../../artifacts/runs/query/pointwise_integration/pilot/900/metadata/status.json)

최초 판정에서 단건과 배치의 구간이 5/50개(10.0%) 달라 최초에는 batch 크기 1로 실행했습니다.

[50개 대응 결과](../../../../../artifacts/runs/query/pointwise_integration/pilot/900/validation/batch_single.json)

수정 명세에 따라 답이 끝나지 않아도 유효한 구간을 채점합니다. smoke에서 361/380개가 유효하고, 배치와 단건의 차이는 8/50개입니다. 사용자 지시로 2% 기준은 진단용으로 전환하고, V는 단건으로 유지하며 남은 T는 최대 72개씩 처리합니다. [재채점 검증](../../../../../artifacts/runs/query/pointwise_integration/pilot/900/validation/rescoring.json)
