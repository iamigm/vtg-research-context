# Pointwise integration · Zero-shot · pilot 900 query

**검증 및 실행 중입니다.** 1차와 같은 900 query에서 Qwen3-VL-8B-Instruct가 시점별 메모를 사건 구간으로 옮길 수 있는지 확인합니다. 영상만 쓰는 A와 영상·메모를 함께 쓰는 V, 길이와 메모만 쓰는 T를 비교합니다.

본 평가 대상은 19조건 × 900 query입니다. 전체 채점과 CSV 검증을 마치면 이 페이지에 최종 보고서가 표시됩니다. 그 전에는 [실행 상태](../../../../../artifacts/runs/query/pointwise_integration/pilot/900/metadata/status.json)에서 검증 단계와 완료한 응답 수를 확인할 수 있습니다.

종료 token이 없어도 유효한 구간이 읽히면 tIoU를 계산합니다. 기존 응답에도 같은 기준을 적용합니다. 영상과 메모의 입력, greedy decoding, 최대 512 token은 유지하며 CUDA Graph로 생성 단계를 가속했습니다. 주 비교 세 가지가 있는 V는 단건으로 유지하고, 긴 응답이 많은 T는 실행 도중부터 최대 72개씩 처리합니다. 배치와 단건 차이의 사후 분석은 [판단 기록](DEVIATIONS.md)에 정리했습니다.

[실험 설계](SPEC.md) · [판단 기록](DEVIATIONS.md)
