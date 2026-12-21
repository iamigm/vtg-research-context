# 실험별 정량 결과표

2026-12-21 [실험 목록](../EXPERIMENTS.json)에 포함된 표 78개를 아래에 연결했다. 현재 확인한 압축 표 32개를 더하면 총 110개다.

[압축 CSV 목록과 복원 방법](SERVER_TABLES.md) · 현재 확인 32개 · 이전 사본 0개 · 사본 없음 0개

이전 사본과 사본이 없는 표는 현재 합계에서 제외했다. 행 수는 열 이름과 빈 줄을 제외한 레코드 수다. 질의 하나에 여러 조건이나 토큰이 대응할 수 있어 표본 수와 다를 수 있다.

## 기준선·숫자 불확실성·후보 탐색 · 51개

| 실행·분석 경로 | 결과표 | 행 수 | 열 수 |
| --- | --- | ---: | ---: |
| baseline/all_zeroshot/overview | [metrics.csv](../evidence/experiments/zero-shot/artifacts/runs/baseline/all_zeroshot/overview/metrics/metrics.csv) | 52 | 25 |
| baseline/all_zeroshot/overview | [rollout_metrics.csv](../evidence/experiments/zero-shot/artifacts/runs/baseline/all_zeroshot/overview/metrics/rollout_metrics.csv) | 12 | 13 |
| rollout/deterministic/pilot/300 | [boundary_errors.csv](../evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/boundary_errors.csv) | 17 | 17 |
| rollout/deterministic/pilot/300 | [branch_role_summary.csv](../evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/branch_role_summary.csv) | 13 | 16 |
| rollout/deterministic/pilot/300 | [end_decimal_cases.csv](../evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/end_decimal_cases.csv) | 19 | 19 |
| rollout/deterministic/pilot/300 | [marginal_efficiency.csv](../evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/marginal_efficiency.csv) | 48 | 12 |
| rollout/deterministic/pilot/300 | [recovery_and_selection.csv](../evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/recovery_and_selection.csv) | 36 | 17 |
| rollout/deterministic/pilot/300 | [start_end_coupling.csv](../evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/start_end_coupling.csv) | 2 | 16 |
| rollout/deterministic/pilot/600 | [boundary_errors.csv](../evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/boundary_errors.csv) | 17 | 17 |
| rollout/deterministic/pilot/600 | [branch_role_summary.csv](../evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/branch_role_summary.csv) | 13 | 16 |
| rollout/deterministic/pilot/600 | [end_decimal_cases.csv](../evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/end_decimal_cases.csv) | 59 | 19 |
| rollout/deterministic/pilot/600 | [marginal_efficiency.csv](../evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/marginal_efficiency.csv) | 48 | 12 |
| rollout/deterministic/pilot/600 | [recovery_and_selection.csv](../evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/recovery_and_selection.csv) | 36 | 17 |
| rollout/deterministic/pilot/600 | [start_end_coupling.csv](../evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/start_end_coupling.csv) | 2 | 16 |
| rollout/deterministic/pilot/900 | [boundary_errors.csv](../evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/boundary_errors.csv) | 17 | 17 |
| rollout/deterministic/pilot/900 | [branch_role_summary.csv](../evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/branch_role_summary.csv) | 13 | 16 |
| rollout/deterministic/pilot/900 | [end_decimal_cases.csv](../evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/end_decimal_cases.csv) | 84 | 19 |
| rollout/deterministic/pilot/900 | [marginal_efficiency.csv](../evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/marginal_efficiency.csv) | 48 | 12 |
| rollout/deterministic/pilot/900 | [recovery_and_selection.csv](../evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/recovery_and_selection.csv) | 36 | 17 |
| rollout/deterministic/pilot/900 | [start_end_coupling.csv](../evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/start_end_coupling.csv) | 2 | 16 |
| uncertainty/span_head/pilot/300 | [paired.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/metrics/paired.csv) | 600 | 18 |
| uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis | [candidate_axis.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/candidate_axis.csv) | 24 | 14 |
| uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis | [candidate_future.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/candidate_future.csv) | 88 | 15 |
| uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis | [future_axis.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/future_axis.csv) | 32 | 14 |
| uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis | [length_control.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/length_control.csv) | 573 | 18 |
| uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis | [position_axis.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/position_axis.csv) | 128 | 16 |
| uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis | [three_axis_cross.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/three_axis_cross.csv) | 696 | 18 |
| uncertainty/token_analysis/full/9404/digit_correctness/first_error_distance | [group_statistics.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/first_error_distance/metrics/group_statistics.csv) | 12 | 9 |
| uncertainty/token_analysis/full/9404/digit_correctness/first_error_distance | [role_statistics.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/first_error_distance/metrics/role_statistics.csv) | 58 | 10 |
| uncertainty/token_analysis/full/9404/digit_correctness | [conditions.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metrics/conditions.csv) | 128 | 10 |
| uncertainty/token_analysis/full/9404/digit_correctness | [digit_stratified.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metrics/digit_stratified.csv) | 799 | 13 |
| uncertainty/token_analysis/full/9404/digit_correctness | [position_conditional_accuracy.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metrics/position_conditional_accuracy.csv) | 60 | 10 |
| uncertainty/token_analysis/full/9404/digit_correctness | [role_conditions.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metrics/role_conditions.csv) | 240 | 11 |
| uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis | [candidate_axis.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/candidate_axis.csv) | 22 | 14 |
| uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis | [candidate_future.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/candidate_future.csv) | 60 | 15 |
| uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis | [future_axis.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/future_axis.csv) | 26 | 14 |
| uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis | [length_control.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/length_control.csv) | 256 | 18 |
| uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis | [per_blue_step.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/per_blue_step.csv) | 1,353 | 38 |
| uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis | [position_axis.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/position_axis.csv) | 120 | 16 |
| uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis | [three_axis_cross.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/three_axis_cross.csv) | 338 | 18 |
| uncertainty/token_analysis/pilot/300/digit_correctness | [conditions.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/conditions.csv) | 115 | 10 |
| uncertainty/token_analysis/pilot/300/digit_correctness | [digit_stratified.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/digit_stratified.csv) | 614 | 13 |
| uncertainty/token_analysis/pilot/300/digit_correctness | [per_endpoint.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/per_endpoint.csv) | 1,188 | 15 |
| uncertainty/token_analysis/pilot/300/digit_correctness | [position_conditional_accuracy.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/position_conditional_accuracy.csv) | 60 | 10 |
| uncertainty/token_analysis/pilot/300/digit_correctness | [role_conditions.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/role_conditions.csv) | 222 | 11 |
| uncertainty/token_analysis/pilot/300/entropy_iou | [per_query.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/entropy_iou/metrics/per_query.csv) | 600 | 11 |
| uncertainty/token_analysis/pilot/300/numeric_uncertainty | [category_summary.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/numeric_uncertainty/metrics/category_summary.csv) | 73 | 9 |
| uncertainty/token_analysis/pilot/300/numeric_uncertainty | [digit_stratified_summary.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/numeric_uncertainty/metrics/digit_stratified_summary.csv) | 316 | 12 |
| uncertainty/token_analysis/pilot/300/numeric_uncertainty | [endpoint_role_summary.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/numeric_uncertainty/metrics/endpoint_role_summary.csv) | 76 | 10 |
| uncertainty/token_analysis/pilot/300/prefix_entropy | [excluded.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/prefix_entropy/metrics/excluded.csv) | 6 | 4 |
| uncertainty/token_analysis/pilot/300/top30_renormalized | [per_query.csv](../evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/top30_renormalized/metrics/per_query.csv) | 600 | 18 |

## 입력 변환과 실패 유형 · 4개

| 실행·분석 경로 | 결과표 | 행 수 | 열 수 |
| --- | --- | ---: | ---: |
| failure_modes/input_settings/pilot/200 | [baseline_paired_cases.csv](../evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/metrics/baseline_paired_cases.csv) | 200 | 17 |
| failure_modes/input_settings/pilot/200 | [case_metrics.csv](../evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/metrics/case_metrics.csv) | 200 | 14 |
| failure_modes/input_settings/pilot/200 | [setting_case_metrics.csv](../evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/metrics/setting_case_metrics.csv) | 600 | 14 |
| failure_modes/input_settings/pilot/200 | [stratified_analysis.csv](../evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/metrics/stratified_analysis.csv) | 6 | 9 |

## 입력 순서와 Attention · 16개

| 실행·분석 경로 | 결과표 | 행 수 | 열 수 |
| --- | --- | ---: | ---: |
| input_order/timelens_instruct/full/9404 | [dataset_metrics.csv](../evidence/experiments/attention/artifacts/runs/input_order/timelens_instruct/full/9404/metrics/dataset_metrics.csv) | 6 | 10 |
| input_order/timelens_instruct/full/9404 | [paired_metrics.csv](../evidence/experiments/attention/artifacts/runs/input_order/timelens_instruct/full/9404/metrics/paired_metrics.csv) | 9,404 | 5 |
| token_attention/mtla/pilot/300/generation/distribution_analysis | [sample_metrics.csv](../evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/distribution_analysis/metrics/sample_metrics.csv) | 1,786 | 32 |
| token_attention/mtla/pilot/300/generation | [sample_metrics.csv](../evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/metrics/sample_metrics.csv) | 300 | 82 |
| token_attention/mtla/pilot/300/hidden | [entropy_matched_metrics.csv](../evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/metrics/entropy_matched_metrics.csv) | 300 | 18 |
| token_attention/mtla/pilot/300/hidden | [query_token_metrics.csv](../evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/metrics/query_token_metrics.csv) | 3,207 | 20 |
| token_attention/mtla/pilot/300/hidden | [video_token_metrics.csv](../evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/metrics/video_token_metrics.csv) | 300 | 17 |
| token_attention/mtla/pilot/300 | [sample_metrics.csv](../evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/metrics/sample_metrics.csv) | 300 | 19 |
| token_attention/mtla/pilot/300/query | [sample_metrics.csv](../evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/metrics/sample_metrics.csv) | 300 | 32 |
| token_attention/mtla/pilot/300/spatial | [counterfactual_metrics.csv](../evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/spatial/metrics/counterfactual_metrics.csv) | 150 | 8 |
| token_attention/mtla/pilot/300/spatial | [spatial_metrics.csv](../evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/spatial/metrics/spatial_metrics.csv) | 275 | 22 |
| baseline/input_order/overview/consistency | [largest_gt_degradation.csv](../evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency/metrics/largest_gt_degradation.csv) | 50 | 35 |
| baseline/input_order/overview/consistency | [largest_gt_improvement.csv](../evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency/metrics/largest_gt_improvement.csv) | 50 | 35 |
| baseline/input_order/overview/consistency | [largest_normalized_shift.csv](../evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency/metrics/largest_normalized_shift.csv) | 50 | 35 |
| baseline/input_order/overview | [benchmark_metrics.csv](../evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/metrics/benchmark_metrics.csv) | 12 | 9 |
| baseline/input_order/overview | [invalid_prediction_refs.csv](../evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/metrics/invalid_prediction_refs.csv) | 741 | 8 |

## 프레임과 질문의 유사도 · 1개

| 실행·분석 경로 | 결과표 | 행 수 | 열 수 |
| --- | --- | ---: | ---: |
| compute_cost/embedding_vs_generation_16fps/pilot/300/measurements | [per_sample.csv](../evidence/experiments/similarity/artifacts/runs/compute_cost/embedding_vs_generation_16fps/pilot/300/measurements/per_sample.csv) | 900 | 17 |

## 공간 해상도와 시간 샘플링 · 6개

| 실행·분석 경로 | 결과표 | 행 수 | 열 수 |
| --- | --- | ---: | ---: |
| sampling/fps_spatial_control/pilot/300 | [summary.csv](../evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metrics/summary.csv) | 80 | 13 |
| sampling/spatial_allocation/allocation_sweep/pilot/900 | [axes.csv](../evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/metrics/axes.csv) | 10,080 | 11 |
| sampling/spatial_allocation/allocation_sweep/pilot/900 | [metrics.csv](../evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/metrics/metrics.csv) | 1,872 | 8 |
| sampling/spatial_allocation/budget_comparison/pilot/900 | [compute_cost.csv](../evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/metrics/compute_cost.csv) | 7,200 | 8 |
| sampling/spatial_allocation/budget_comparison/pilot/900 | [metrics.csv](../evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/metrics/metrics.csv) | 360 | 8 |
| sampling/spatial_allocation/budget_comparison/pilot/900 | [spatial_inputs.csv](../evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/metrics/spatial_inputs.csv) | 1,800 | 14 |
