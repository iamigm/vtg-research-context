# VTG 실험 변경 이력

## 2026-11-02T19:12:52.797388+09:00

원본 파일 직접 관찰: 22개 실행, 335개 코드·의존성 파일. 이전 commit: a0824288d3fab917db04d016eeb32d32e170f3c1.

추가 503 / 변경 0 / 현재 원본에서 사라짐 84. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

초기 실험 중심 전환. 관련 실험의 계보·차이·수치는 EXPERIMENTS.md와 groups/에 정리했다. 과거 채팅은 현재 트리에서 제외하고 이전 Git commit에 보존했다.

## 2026-11-02T19:27:19.660097+09:00

원본 파일 직접 관찰: 23개 실행, 341개 코드·의존성 파일. 이전 commit: 54fe905696f584f59e74a60e9ea50efb094f3e12.

추가 108 / 변경 4 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/fps_spatial_control.py
- code/experiments/zero-shot/_lib/fps_spatial_report.py
- code/experiments/zero-shot/_lib/fps_spatial_smoke.py
- code/experiments/zero-shot/_lib/fps_spatial_supervisor.py
- evidence/experiments/zero-shot/artifacts/common/cohorts/nested_pilot_v1/pilot_300/samples.json
- evidence/experiments/zero-shot/artifacts/common/cohorts/nested_pilot_v1/pilot_600/samples.json
- evidence/experiments/zero-shot/artifacts/common/cohorts/nested_pilot_v1/pilot_900/samples.json
- evidence/experiments/zero-shot/artifacts/runs/all_zeroshot_v1/metrics/metrics.csv
- evidence/experiments/zero-shot/artifacts/runs/all_zeroshot_v1/metrics/rollout_metrics.csv
- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/fps_spatial_control.py
- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/fps_spatial_report.py
- evidence/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/input_order/consistency_v1/metrics/largest_gt_degradation.csv
- evidence/experiments/zero-shot/artifacts/runs/input_order/consistency_v1/metrics/largest_gt_improvement.csv
- evidence/experiments/zero-shot/artifacts/runs/input_order/consistency_v1/metrics/largest_normalized_shift.csv
- evidence/experiments/zero-shot/artifacts/runs/input_order/metrics/benchmark_metrics.csv
- evidence/experiments/zero-shot/artifacts/runs/input_order/metrics/invalid_prediction_refs.csv
- evidence/experiments/zero-shot/artifacts/runs/spatial_budget_pilot900_v1/metrics/compute_cost.csv
- evidence/experiments/zero-shot/artifacts/runs/spatial_budget_pilot900_v1/metrics/metrics.csv
- evidence/experiments/zero-shot/artifacts/runs/spatial_budget_pilot900_v1/metrics/spatial_inputs.csv
- evidence/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/metrics/digit_conditions.csv
- evidence/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/metrics/paired_2fps_8fps.csv
- evidence/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/metrics/per_endpoint.csv
- evidence/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/metrics/performance_metrics.csv
- evidence/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/metrics/token_trace_metrics.csv
- evidence/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/metrics/token_trace_per_response.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_span_head/metrics/paired.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/blue_analysis/metrics/candidate_axis.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/blue_analysis/metrics/candidate_future.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/blue_analysis/metrics/future_axis.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/blue_analysis/metrics/length_control.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/blue_analysis/metrics/per_blue_step.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/blue_analysis/metrics/position_axis.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/blue_analysis/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/blue_analysis/metrics/three_axis_cross.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/metrics/conditions.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/metrics/digit_stratified.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/metrics/per_endpoint.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/metrics/position_conditional_accuracy.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/metrics/role_conditions.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/entropy_iou/metrics/per_query.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/integrated/sources/prefix_entropy/summary.json
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/numeric_uncertainty/metrics/category_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/numeric_uncertainty/metrics/digit_stratified_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/numeric_uncertainty/metrics/endpoint_role_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/prefix_entropy/metrics/excluded.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30/prefix_entropy/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/blue_analysis/metrics/candidate_axis.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/blue_analysis/metrics/candidate_future.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/blue_analysis/metrics/future_axis.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/blue_analysis/metrics/length_control.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/blue_analysis/metrics/position_axis.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/blue_analysis/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/blue_analysis/metrics/three_axis_cross.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/first_error_distance/metrics/group_statistics.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/first_error_distance/metrics/role_statistics.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/metrics/conditions.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/metrics/digit_stratified.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/metrics/position_conditional_accuracy.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/metrics/role_conditions.csv
- evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/metrics/summary.json
- reports/experiments/zero-shot/results/fps_spatial_control_pilot300_v1/SPATIAL_AUDIT.md
- reports/experiments/zero-shot/results/fps_spatial_control_pilot300_v1/SPEC.md
- evidence/experiments/attention/artifacts/runs/dynamics/metrics/summary.json
- evidence/experiments/attention/artifacts/runs/generation/distribution_analysis/metrics/sample_metrics.csv
- evidence/experiments/attention/artifacts/runs/generation/distribution_analysis/metrics/summary.json
- evidence/experiments/attention/artifacts/runs/generation/metrics/sample_metrics.csv
- evidence/experiments/attention/artifacts/runs/hidden/metrics/entropy_matched_metrics.csv
- evidence/experiments/attention/artifacts/runs/hidden/metrics/query_token_metrics.csv
- evidence/experiments/attention/artifacts/runs/hidden/metrics/summary.json
- evidence/experiments/attention/artifacts/runs/hidden/metrics/video_token_metrics.csv
- evidence/experiments/attention/artifacts/runs/overview/metrics/sample_metrics.csv
- evidence/experiments/attention/artifacts/runs/query/metrics/sample_metrics.csv
- evidence/experiments/attention/artifacts/runs/spatial/metrics/counterfactual_metrics.csv
- evidence/experiments/attention/artifacts/runs/spatial/metrics/spatial_metrics.csv
- evidence/experiments/attention/artifacts/runs/timelens_order/metrics/dataset_metrics.csv
- evidence/experiments/attention/artifacts/runs/timelens_order/metrics/paired_metrics.csv
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/pilot_100/metrics/baseline_paired_cases.csv
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/pilot_100/metrics/case_metrics.csv
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/pilot_100/metrics/setting_case_metrics.csv
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/pilot_100/metrics/stratified_analysis.csv
- evidence/experiments/similarity/artifacts/runs/pilot_300_16fps_cost_v1/measurements/per_sample.csv
- conversations/01a0cdf4-f9ee-7d22-a760-a253660fb045.md
- conversations/01a0e7a6-4380-7cf2-ab28-04fd79163847.md
- conversations/01a0eb98-2716-7e21-8366-1f182062f967.md
- conversations/01a0ebf8-47fb-7fd0-b80a-36c612c5f275.md
- conversations/01a0eca8-0b26-78f2-bbae-59a2a32c457e.md
- conversations/01a0f09d-8388-75d0-b859-814e032a9039.md
- conversations/01a0f0a4-087b-7912-88d8-2b2d7053a830.md
- conversations/01a11511-6b4d-7120-abec-81d084deaba4.md
- conversations/01a11543-617e-7c51-89d2-4878a1b84d65.md
- conversations/01a11a8b-1fbb-7991-94dc-3a3ba2db00a4.md
- conversations/01a11b61-a962-76e0-9337-5892b74d66e1.md
- conversations/01a13f33-09f0-7042-985f-7d112c123f6a.md
- conversations/01a13f3f-a47e-7c80-9c2e-0be40df386d7.md
- conversations/01a153a1-eddc-75b1-a442-3b3ed0ebf708.md
- conversations/01a1689a-0c59-7920-8e01-475d6b29c0c5.md
- conversations/01a1715b-f50f-7c52-83e4-6d235e825199.md
- conversations/01a1715e-ffa1-7fe1-9ef4-2f1dc8e65b58.md
- conversations/01a1806c-2311-77a0-888a-04546017331f.md
- conversations/01a186f0-efb7-7550-b57f-7340962f10e3.md
- conversations/01a18c45-0978-7563-9999-067f29e4426e.md
- conversations/01a1902b-c9f9-7243-aa08-3f6204b2e32e.md
- conversations/01a192da-87cd-7582-8f38-d022b7d79a99.md
- conversations/01a19350-4a1d-7572-b26c-ae796896677a.md
- conversations/01a19bb6-3014-7f63-b648-622dd1487d58.md
- code/experiments/zero-shot/_lib/aggregate_all_zeroshot.py
- code/experiments/zero-shot/_lib/spatial_sweep_supervisor.py
- evidence/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/metadata/status.json
- reports/experiments/zero-shot/results/spatial_sampling_pilot900_v2/REPORT.md

## 2026-11-02T19:38:41.162177+09:00

원본 파일 직접 관찰: 22개 실행, 336개 코드·의존성 파일. 이전 commit: 75d856ce627c183ef8c8c85932eef249a5d0d3b5.

추가 3 / 변경 12 / 현재 원본에서 사라짐 19. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/fps_spatial_smoke.py
- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/fps_spatial_supervisor.py
- context/specs/01a18c45-0978-7563-9999-067f29e4426e/Pasted text.txt
- reports/experiments/zero-shot/README.md
- code/experiments/zero-shot/_lib/aggregate_all_zeroshot.py
- code/experiments/zero-shot/_lib/fps_spatial_control.py
- code/experiments/zero-shot/_lib/fps_spatial_supervisor.py
- evidence/experiments/zero-shot/artifacts/runs/all_zeroshot_v1/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/all_zeroshot_v1/metrics/metrics.csv
- evidence/experiments/zero-shot/artifacts/runs/all_zeroshot_v1/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/fps_spatial_control.py
- evidence/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/metadata/status.json
- reports/experiments/zero-shot/results/all_zeroshot_v1/REPORT.md
- conversations/01a19bb6-3014-7f63-b648-622dd1487d58.md
- 원본 부재: code/experiments/zero-shot/_lib/pilot_8fps.py
- 원본 부재: code/experiments/zero-shot/_lib/pilot_8fps_traces.py
- 원본 부재: code/experiments/zero-shot/_lib/report_pilot_8fps.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/code/response_only_runner.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/metrics/digit_conditions.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/metrics/paired_2fps_8fps.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/metrics/per_endpoint.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/metrics/performance_metrics.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/metrics/summary.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/metrics/token_trace_metrics.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/metrics/token_trace_per_response.csv
- 원본 부재: code/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/performance/code/before_pilot_8fps.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/performance/code/before_pilot_8fps_traces.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/performance/code/benchmark.py
- 원본 부재: reports/experiments/zero-shot/results/thinking_vs_instruct_8fps_v1/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/thinking_vs_instruct_8fps_v1/TOKEN_TRACE_REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/thinking_vs_instruct_8fps_v1/performance/REPORT.md

## 2026-11-02T19:40:10.390500+09:00

원본 파일 직접 관찰: 22개 실행, 336개 코드·의존성 파일. 이전 commit: 6d58ec1949cbc4451ce471295965528c0ef2c59b.

추가 0 / 변경 2 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/metadata/status.json

## 2026-11-02T20:39:42.001749+09:00

원본 파일 직접 관찰: 22개 실행, 337개 코드·의존성 파일. 이전 commit: 1e109494917692926a4ce28d52305c07d7f9eb9a.

추가 1 / 변경 7 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/spatial_sweep_report_s42.py
- code/experiments/zero-shot/_lib/spatial_sweep_parallel_supervisor.py
- code/experiments/zero-shot/_lib/spatial_sweep_runtime.py
- code/experiments/zero-shot/_lib/spatial_sweep_supervisor.py
- evidence/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/metadata/status.json
- reports/experiments/zero-shot/results/spatial_sampling_pilot900_v2/REPORT.md
- conversations/01a18c45-0978-7563-9999-067f29e4426e.md

## 2026-11-02T21:00:00.002254+09:00

원본 파일 직접 관찰: 22개 실행, 337개 코드·의존성 파일. 이전 commit: 616256d96894c1421c6688c8de10afb36d0ff401.

추가 0 / 변경 2 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/metadata/status.json

## 2026-11-03T00:00:00.002294+09:00

원본 파일 직접 관찰: 22개 실행, 337개 코드·의존성 파일. 이전 commit: 433781a989cb9ce235687f78763f89e05117dbb1.

추가 0 / 변경 2 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/metadata/status.json

## 2026-11-03T00:33:13.358641+09:00

원본 파일 직접 관찰: 22개 실행, 337개 코드·의존성 파일. 이전 commit: 5d6a6964f1828f68fced28ed446fb8d37f9fca5b.

추가 0 / 변경 3 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/metadata/status.json
- conversations/01a18c45-0978-7563-9999-067f29e4426e.md

## 2026-11-03T09:00:00.001468+09:00

원본 파일 직접 관찰: 22개 실행, 337개 코드·의존성 파일. 이전 commit: 190adc6190f94d59c1d9e1570ac2882962d36c97.

추가 6 / 변경 3 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/metrics/axes.csv
- evidence/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/metrics/metrics.csv
- reports/experiments/zero-shot/results/spatial_sampling_pilot900_v2/A_high.md
- reports/experiments/zero-shot/results/spatial_sampling_pilot900_v2/A_low.md
- reports/experiments/zero-shot/results/spatial_sampling_pilot900_v2/B_high.md
- reports/experiments/zero-shot/results/spatial_sampling_pilot900_v2/B_low.md
- evidence/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/metadata/status.json
- reports/experiments/zero-shot/results/spatial_sampling_pilot900_v2/REPORT.md

## 2026-11-03T15:34:46.211247+09:00

원본 파일 직접 관찰: 22개 실행, 349개 코드·의존성 파일. 이전 commit: b3fa11451c879463b0a1ca4b5b98cd7301f5c78f.

추가 13 / 변경 10 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/initial/fps_spatial_control.py
- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/initial/fps_spatial_report.py
- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/initial/fps_spatial_smoke.py
- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/initial/fps_spatial_supervisor.py
- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_control.py
- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_report.py
- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_smoke.py
- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_supervisor.py
- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_control.py
- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_report.py
- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_smoke.py
- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_supervisor.py
- evidence/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/metadata/recovery_20261103/status.json
- code/experiments/zero-shot/_lib/fps_spatial_control.py
- code/experiments/zero-shot/_lib/fps_spatial_report.py
- code/experiments/zero-shot/_lib/fps_spatial_supervisor.py
- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/fps_spatial_control.py
- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/fps_spatial_report.py
- code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/fps_spatial_supervisor.py
- evidence/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/metadata/status.json
- reports/experiments/zero-shot/results/fps_spatial_control_pilot300_v1/SPEC.md
- conversations/01a18c45-0978-7563-9999-067f29e4426e.md
- conversations/01a19bb6-3014-7f63-b648-622dd1487d58.md

## 2026-11-03T17:05:38.610079+09:00

원본 파일 직접 관찰: 23개 실행, 352개 코드·의존성 파일. 이전 commit: 5c2746ba8d8d81aa848cfb896433f950e3f0918f.

추가 6 / 변경 4 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/conditional_rollout_budget.py
- code/experiments/zero-shot/artifacts/runs/conditional_rollout_budget_pilot30_v1/code/conditional_rollout_budget.py
- code/experiments/zero-shot/artifacts/runs/conditional_rollout_budget_pilot30_v1/code/fps_spatial_control.py
- evidence/experiments/zero-shot/artifacts/runs/conditional_rollout_budget_pilot30_v1/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/conditional_rollout_budget_pilot30_v1/metadata/status.json
- reports/experiments/zero-shot/results/conditional_rollout_budget_pilot30_v1/SPEC.md
- reports/experiments/zero-shot/README.md
- reports/experiments/zero-shot/artifacts/README.md
- evidence/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/metadata/status.json
- conversations/01a19bb6-3014-7f63-b648-622dd1487d58.md

## 2026-11-03T18:00:00.000434+09:00

원본 파일 직접 관찰: 23개 실행, 354개 코드·의존성 파일. 이전 commit: a72e6b6c7b500f41843f4b64a7953f98c380ef88.

추가 7 / 변경 3 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/conditional_rollout_analysis.py
- code/experiments/zero-shot/artifacts/runs/conditional_rollout_budget_pilot30_v1/code/conditional_rollout_analysis.py
- evidence/experiments/zero-shot/artifacts/runs/conditional_rollout_budget_pilot30_v1/metrics/budget.csv
- reports/experiments/zero-shot/results/conditional_rollout_budget_pilot30_v1/ANALYSIS.md
- reports/experiments/zero-shot/results/conditional_rollout_budget_pilot30_v1/NEXT_EXPERIMENT.md
- reports/experiments/zero-shot/results/conditional_rollout_budget_pilot30_v1/REPORT.md
- reports/experiments/zero-shot/results/conditional_rollout_budget_pilot30_v1/STRATA.md
- reports/experiments/zero-shot/README.md
- code/experiments/zero-shot/_lib/conditional_rollout_budget.py
- evidence/experiments/zero-shot/artifacts/runs/conditional_rollout_budget_pilot30_v1/metadata/status.json

## 2026-11-03T21:00:00.003212+09:00

원본 파일 직접 관찰: 25개 실행, 366개 코드·의존성 파일. 이전 commit: cdadd5da870c0522a3e19690578938dd592df53f.

추가 20 / 변경 2 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/deterministic_rollout300.py
- code/experiments/zero-shot/_lib/deterministic_rollout300_report.py
- code/experiments/zero-shot/_lib/deterministic_rollout900.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/code/conditional_rollout_budget.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/code/deterministic_rollout300.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/code/deterministic_rollout300_report.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/code/deterministic_rollout900.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/code/fps_spatial_control.py
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/conditional_rollout_budget.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/deterministic_rollout300.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/deterministic_rollout300_report.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/fps_spatial_control.py
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metadata/status.json
- reports/experiments/zero-shot/results/deterministic_rollout_additional600_v2/SPEC.md
- reports/experiments/zero-shot/results/deterministic_rollout_pilot300_v2/REPORT.md
- reports/experiments/zero-shot/results/deterministic_rollout_pilot300_v2/SPEC.md
- reports/experiments/zero-shot/results/deterministic_rollout_pilot300_v2/STRATA.md
- reports/experiments/zero-shot/README.md
- reports/experiments/zero-shot/artifacts/README.md

## 2026-11-04T00:00:00.000955+09:00

원본 파일 직접 관찰: 27개 실행, 372개 코드·의존성 파일. 이전 commit: 11675f61a6b3600b799fd7c66cd121cc7f5c7e52.

추가 14 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/deterministic_rollout300.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/deterministic_rollout300_report.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/deterministic_rollout900.py
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/deterministic_rollout300.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/deterministic_rollout300_report.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/deterministic_rollout900.py
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metadata/status.json
- reports/experiments/zero-shot/results/deterministic_rollout_additional600_v2/REPORT.md
- reports/experiments/zero-shot/results/deterministic_rollout_additional600_v2/STRATA.md
- reports/experiments/zero-shot/results/deterministic_rollout_pilot600_v2/REPORT.md
- reports/experiments/zero-shot/results/deterministic_rollout_pilot600_v2/STRATA.md
- reports/experiments/zero-shot/results/deterministic_rollout_pilot900_v2/REPORT.md
- reports/experiments/zero-shot/results/deterministic_rollout_pilot900_v2/STRATA.md
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/metadata/status.json

## 2026-11-04T00:33:36.262216+09:00

원본 파일 직접 관찰: 27개 실행, 381개 코드·의존성 파일. 이전 commit: 1acdefd3b0181bbb209a3891f5d8bcf16941d45d.

추가 29 / 변경 13 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/deterministic_rollout_diagnostics.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/code/reporting/deterministic_rollout300_report.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/code/reporting/deterministic_rollout_diagnostics.py
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/metrics/boundary_errors.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/metrics/branch_role_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/metrics/marginal_efficiency.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/metrics/recovery_and_selection.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/metrics/start_end_coupling.csv
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/reporting/deterministic_rollout300_report.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/reporting/deterministic_rollout_diagnostics.py
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metrics/boundary_errors.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metrics/branch_role_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metrics/marginal_efficiency.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metrics/recovery_and_selection.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metrics/start_end_coupling.csv
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/reporting/deterministic_rollout300_report.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/reporting/deterministic_rollout_diagnostics.py
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metrics/boundary_errors.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metrics/branch_role_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metrics/marginal_efficiency.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metrics/recovery_and_selection.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metrics/start_end_coupling.csv
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/deterministic_rollout300_report.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/deterministic_rollout_diagnostics.py
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metrics/boundary_errors.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metrics/branch_role_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metrics/marginal_efficiency.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metrics/recovery_and_selection.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metrics/start_end_coupling.csv
- code/experiments/zero-shot/_lib/deterministic_rollout300_report.py
- reports/experiments/zero-shot/artifacts/README.md
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/deterministic_rollout300_report.py
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/deterministic_rollout300_report.py
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/metadata/status.json
- reports/experiments/zero-shot/results/deterministic_rollout_additional600_v2/REPORT.md
- reports/experiments/zero-shot/results/deterministic_rollout_pilot300_v2/REPORT.md
- reports/experiments/zero-shot/results/deterministic_rollout_pilot300_v2/STRATA.md
- reports/experiments/zero-shot/results/deterministic_rollout_pilot600_v2/REPORT.md
- reports/experiments/zero-shot/results/deterministic_rollout_pilot900_v2/REPORT.md
- conversations/01a19bb6-3014-7f63-b648-622dd1487d58.md

## 2026-11-04T01:47:13.883220+09:00

원본 파일 직접 관찰: 27개 실행, 402개 코드·의존성 파일. 이전 commit: 665859e7bd6d0703580279f4216221d1333483c5.

추가 23 / 변경 24 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.css
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.js
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.py
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer_check.py
- code/experiments/zero-shot/_lib/rollout_distribution_integrate.py
- code/experiments/zero-shot/_lib/rollout_distribution_parallel.py
- code/experiments/zero-shot/_lib/rollout_distribution_viewer.js
- code/experiments/zero-shot/_lib/rollout_distribution_viewer_check.py
- code/experiments/zero-shot/_lib/rollout_token_distributions.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/distribution_capture/conditional_rollout_budget.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/distribution_capture/fps_spatial_control.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/distribution_capture/rollout_token_distributions.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/deterministic_rollout_viewer.css
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/deterministic_rollout_viewer.js
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/deterministic_rollout_viewer.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/rollout_distribution_parallel.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/rollout_distribution_viewer.js
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/rollout_distribution_viewer_check.py
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metrics/end_decimal_cases.csv
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/web/distributions.js
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/web/viewer.js
- reports/experiments/zero-shot/results/deterministic_rollout_pilot900_v2/END_DECIMAL_CASES.md
- reports/experiments/zero-shot/README.md
- code/experiments/zero-shot/_lib/deterministic_rollout300_report.py
- code/experiments/zero-shot/_lib/deterministic_rollout_diagnostics.py
- reports/experiments/zero-shot/artifacts/README.md
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/code/reporting/deterministic_rollout_diagnostics.py
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/metrics/branch_role_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/metrics/start_end_coupling.csv
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/reporting/deterministic_rollout_diagnostics.py
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metrics/branch_role_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metrics/start_end_coupling.csv
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/reporting/deterministic_rollout_diagnostics.py
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metrics/branch_role_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metrics/start_end_coupling.csv
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/deterministic_rollout_diagnostics.py
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metrics/branch_role_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metrics/start_end_coupling.csv
- evidence/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/metadata/status.json
- reports/experiments/zero-shot/results/deterministic_rollout_additional600_v2/REPORT.md
- reports/experiments/zero-shot/results/deterministic_rollout_pilot300_v2/REPORT.md
- reports/experiments/zero-shot/results/deterministic_rollout_pilot600_v2/REPORT.md
- reports/experiments/zero-shot/results/deterministic_rollout_pilot900_v2/REPORT.md
- conversations/01a19bb6-3014-7f63-b648-622dd1487d58.md

## 2026-11-04T03:02:31.147942+09:00

원본 파일 직접 관찰: 23개 실행, 525개 코드·의존성 파일. 이전 commit: ead6ef5119a1400c1cd18a3aa4583621ecec9db2.

추가 405 / 변경 141 / 현재 원본에서 사라짐 241. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/rollout_pilot_html_watch.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/_lib/build_index.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/_lib/check_comparison.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/_lib/check_result_viewers.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/_lib/organize_results.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/_lib/unify_artifact_hierarchy.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/_lib/update_hierarchy_consumers.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/_lib/validate_result_layout.py
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/attention/README.md
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/attention/_lib/timelens_report.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/similarity/_lib/benchmark_16fps.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/similarity/_lib/integrate_adjacent.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/similarity/_lib/prepare.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/similarity/_lib/prepare_media.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/similarity/_lib/report_16fps.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/similarity/_lib/run_pipeline.py
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/README.md
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/run.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/adaptive_temporal_sampling.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/aggregate_all_zeroshot.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/artifact_store.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/boundary_oracle_analysis.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/boundary_oracle_inputs.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/cleanup_duplicate_artifacts.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/compact_selected_frames.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/compare_thinking_instruct.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/conditional_rollout_budget.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/deterministic_rollout300.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/deterministic_rollout900.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/deterministic_rollout_viewer.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/fps_spatial_control.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/fps_spatial_supervisor.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_actual_density.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_dataset_diagnostics.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_density_combined.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_density_pilot.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_density_prefetch.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_density_queue.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_density_sweep.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_fraction_comparison.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_threshold_report.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_video_fraction_axes.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_actual.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_extent.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_inputs.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_overview.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_prefetch.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_report_tables.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_supervisor.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/rollout_distribution_integrate.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/rollout_pilot_html_watch.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/rollout_token_distributions.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/spatial_budget_pilot900.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/spatial_budget_report.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/spatial_budget_supervisor.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/spatial_sweep900.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/spatial_sweep_parallel_supervisor.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/spatial_sweep_supervisor.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_blue_analysis.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_blue_analysis_finish.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_digit_correctness.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_digit_correctness_browser.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_digit_correctness_finish.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_digit_correctness_serve.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_digit_role_entropy.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_endpoint_gt_entropy.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_entropy_integrated.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_entropy_integrated_browser.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_entropy_integrated_serve.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_entropy_iou.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_first_error_distance.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_full_blue_impl.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_full_digit_browser.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_full_digit_finish.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_full_digit_impl.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_full_digit_media.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_full_digit_prepare.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_full_digit_serve.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_mmco_diagnose.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_numeric_uncertainty.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_prefix_entropy.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_profile_preparation.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_rollout.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_rollout_report.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_span_head.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_span_markdown.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_span_monitor.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_span_report.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_top30.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_top30_browser.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_top30_finish.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_top30_full_worker.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_top30_media.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_top30_progress.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_top30_report.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_top30_serve.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_validate_video_cache.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_verify_cached_pipeline.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/timelens_verify_throughput.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/wait_for_cache_cleanup.py
- code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/zeroshot_report.py
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/artifacts/README.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/all_zeroshot_v1/REPORT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/fps_spatial_control_pilot300_v1/SPATIAL_AUDIT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/fps_spatial_control_pilot300_v1/SPEC.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/input_order/REPORT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/input_order/consistency_v1/REPORT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/spatial_budget_pilot900_v1/REPORT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/thinking_vs_instruct_v1/REPORT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/timelens_span_head/REPORT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/timelens_top30/REPORT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/timelens_top30/digit_correctness/REPORT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/timelens_top30/digit_correctness/blue_analysis/REPORT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/timelens_top30/entropy_iou/REPORT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/timelens_top30/integrated/REPORT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/timelens_top30/mmco_diagnosis/REPORT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/timelens_top30/numeric_uncertainty/REPORT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/timelens_top30/prefix_entropy/REPORT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/timelens_top30_full/digit_correctness/REPORT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/timelens_top30_full/digit_correctness/blue_analysis/REPORT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/timelens_top30_full/digit_correctness/first_error_distance/REPORT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/timelens_top30_full/performance/CACHE_REPORT.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/timelens_top30_full/performance/PIPELINE_REVIEW.md
- reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/timelens_top30_full/performance/REPORT.md
- evidence/experiments/zero-shot/artifacts/runs/baseline/all_zeroshot/overview/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/baseline/all_zeroshot/overview/metrics/metrics.csv
- evidence/experiments/zero-shot/artifacts/runs/baseline/all_zeroshot/overview/metrics/rollout_metrics.csv
- evidence/experiments/zero-shot/artifacts/runs/baseline/all_zeroshot/overview/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency_v1/code/analyze.py
- code/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency_v1/code/build_viewer.py
- code/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency_v1/code/serve.py
- evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency_v1/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency_v1/metrics/largest_gt_degradation.csv
- evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency_v1/metrics/largest_gt_improvement.csv
- evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency_v1/metrics/largest_normalized_shift.csv
- evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency_v1/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/metrics/benchmark_metrics.csv
- evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/metrics/invalid_prediction_refs.csv
- evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/baseline/thinking_vs_instruct/pilot/300/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/reporting/deterministic_rollout_viewer.css
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/reporting/deterministic_rollout_viewer.js
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/reporting/deterministic_rollout_viewer.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/reporting/rollout_distribution_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metrics/end_decimal_cases.csv
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/web/distributions.js
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/reporting/deterministic_rollout_viewer.css
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/reporting/deterministic_rollout_viewer.js
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/reporting/deterministic_rollout_viewer.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/reporting/rollout_distribution_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metrics/end_decimal_cases.csv
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/web/distributions.js
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/operations/inference_performance/full/9404/code/observe.py
- code/experiments/zero-shot/artifacts/runs/operations/inference_performance/full/9404/code/observe_after.py
- code/experiments/zero-shot/artifacts/runs/operations/inference_performance/full/9404/code/worker_before_cache.py
- evidence/experiments/zero-shot/artifacts/runs/operations/mmco_diagnosis/pilot/300/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/operations/selected_frame_cache_migration/shared/v1/code/boundary_oracle_inputs.py
- code/experiments/zero-shot/artifacts/runs/operations/selected_frame_cache_migration/shared/v1/code/pilot900_inputs.py
- evidence/experiments/zero-shot/artifacts/runs/operations/selected_frame_cache_migration/shared/v1/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/fps_spatial_control.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/fps_spatial_report.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/fps_spatial_smoke.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/fps_spatial_supervisor.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/initial/fps_spatial_control.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/initial/fps_spatial_report.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/initial/fps_spatial_smoke.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/initial/fps_spatial_supervisor.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_control.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_report.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_smoke.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_supervisor.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_control.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_report.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_smoke.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_supervisor.py
- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metadata/recovery_20261103/status.json
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/code/gt_density_batch.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/code/pilot900_inputs.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/code/shared_selected_frames.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/code/spatial_budget_before_overlap.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/code/spatial_budget_pilot900.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/code/spatial_budget_report.py
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/metrics/compute_cost.csv
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/metrics/metrics.csv
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/metrics/spatial_inputs.csv
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/code/gt_density_batch.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/code/memory_fix_spatial_sweep_runtime.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/code/memory_fix_spatial_sweep_supervisor.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/code/pilot900_inputs.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/code/runtime_before_memory_fix.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/code/spatial_sweep900.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/code/spatial_sweep_inputs.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/code/spatial_sweep_report.py
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/metrics/axes.csv
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/metrics/metrics.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/metrics/paired.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/protocol.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/reports/summary.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/results/qwen25/shard0/config.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/results/qwen25/shard1/config.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/results/qwen3/shard0/config.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/results/qwen3/shard1/config.json
- code/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/scripts/monitor.py
- code/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/scripts/report.py
- code/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/scripts/run.py
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/samples/qwen25/shard0/config.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/samples/qwen25/shard1/config.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/samples/qwen3/shard0/config.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/samples/qwen3/shard1/config.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/samples/qwen3/shard2/config.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/samples/qwen3/shard3/config.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/samples/qwen3/smoke/config.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/candidate_axis.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/candidate_future.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/future_axis.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/length_control.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/position_axis.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/three_axis_cross.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/first_error_distance/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/first_error_distance/metrics/group_statistics.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/first_error_distance/metrics/role_statistics.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metrics/conditions.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metrics/digit_stratified.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metrics/position_conditional_accuracy.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metrics/role_conditions.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/web/style.css
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/web/viewer.js
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/candidate_axis.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/candidate_future.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/future_axis.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/length_control.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/per_blue_step.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/position_axis.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/three_axis_cross.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/conditions.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/digit_stratified.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/per_endpoint.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/position_conditional_accuracy.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/role_conditions.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/web/manifest.js
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/web/style.css
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/web/viewer.js
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/entropy_iou/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/entropy_iou/metrics/per_query.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/entropy_iou/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/metadata/status.json
- reports/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/digit_role_entropy/REPORT.md
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/digit_role_entropy/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/digit_role_entropy/summary.json
- reports/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/endpoint_gt_entropy/REPORT.md
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/endpoint_gt_entropy/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/endpoint_gt_entropy/summary.json
- reports/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/prefix_entropy/REPORT.md
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/prefix_entropy/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/prefix_entropy/summary.json
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/web/manifest.js
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/web/style.css
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/web/viewer.js
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/numeric_uncertainty/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/numeric_uncertainty/metrics/category_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/numeric_uncertainty/metrics/digit_stratified_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/numeric_uncertainty/metrics/endpoint_role_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/numeric_uncertainty/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/prefix_entropy/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/prefix_entropy/metrics/excluded.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/prefix_entropy/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/web/manifest.js
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/web/viewer.js
- reports/experiments/zero-shot/results/baseline/all_zeroshot/overview/REPORT.md
- reports/experiments/zero-shot/results/baseline/input_order/overview/REPORT.md
- reports/experiments/zero-shot/results/baseline/input_order/overview/consistency_v1/REPORT.md
- reports/experiments/zero-shot/results/baseline/thinking_vs_instruct/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/baseline/thinking_vs_instruct/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/deterministic_rollout_pilot300_v2/END_DECIMAL_CASES.md
- reports/experiments/zero-shot/results/deterministic_rollout_pilot600_v2/END_DECIMAL_CASES.md
- reports/experiments/zero-shot/results/operations/inference_performance/full/9404/CACHE_REPORT.md
- reports/experiments/zero-shot/results/operations/inference_performance/full/9404/PIPELINE_REVIEW.md
- reports/experiments/zero-shot/results/operations/inference_performance/full/9404/REPORT.md
- reports/experiments/zero-shot/results/operations/mmco_diagnosis/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/operations/mmco_diagnosis/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/operations/selected_frame_cache_migration/shared/v1/REPORT.md
- reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/SPATIAL_AUDIT.md
- reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/SPEC.md
- reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_v1/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_v1/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_v1/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_v1/pilot/900/SPEC.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_v1/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/sweep_v2/pilot/900/A_high.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/sweep_v2/pilot/900/A_low.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/sweep_v2/pilot/900/B_high.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/sweep_v2/pilot/900/B_low.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/sweep_v2/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/sweep_v2/pilot/900/SPEC.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/sweep_v2/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/span_head/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/span_head/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/first_error_distance/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/digit_correctness/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/entropy_iou/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/integrated/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/numeric_uncertainty/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/prefix_entropy/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/overview/REPORT.md
- evidence/experiments/attention/artifacts/runs/input_order/timelens_instruct/full/9404/metadata/status.json
- evidence/experiments/attention/artifacts/runs/input_order/timelens_instruct/full/9404/metrics/dataset_metrics.csv
- evidence/experiments/attention/artifacts/runs/input_order/timelens_instruct/full/9404/metrics/paired_metrics.csv
- evidence/experiments/attention/artifacts/runs/input_order/timelens_instruct/full/9404/metrics/summary.json
- code/experiments/attention/artifacts/runs/input_order/timelens_thinking/pilot/300/code/source.py
- evidence/experiments/attention/artifacts/runs/input_order/timelens_thinking/pilot/300/metadata/config.json
- evidence/experiments/attention/artifacts/runs/input_order/timelens_thinking/pilot/300/metadata/status.json
- evidence/experiments/attention/artifacts/runs/input_order/timelens_thinking/pilot/300/metrics/summary.json
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/metrics/summary.json
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/distribution_analysis/metrics/sample_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/distribution_analysis/metrics/summary.json
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/metrics/sample_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/metrics/summary.json
- code/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/fonts/LICENSE
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/metrics/entropy_matched_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/metrics/query_token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/metrics/summary.json
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/metrics/video_token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/metrics/sample_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/metrics/summary.json
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/metrics/sample_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/metrics/summary.json
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/spatial/metrics/counterfactual_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/spatial/metrics/spatial_metrics.csv
- reports/experiments/attention/results/input_order/timelens_instruct/full/9404/final_report.md
- reports/experiments/attention/results/input_order/timelens_thinking/pilot/300/FINAL_REPORT.md
- reports/experiments/attention/results/input_order/timelens_thinking/pilot/300/REPORT.md
- reports/experiments/attention/results/input_order/timelens_thinking/pilot/300/SCHEMA.md
- reports/experiments/attention/results/input_order/timelens_thinking/pilot/overview/REPORT.md
- reports/experiments/attention/results/token_attention/mtla/pilot/300/REPORT.md
- reports/experiments/attention/results/token_attention/mtla/pilot/300/dynamics/FINDINGS.md
- reports/experiments/attention/results/token_attention/mtla/pilot/300/generation/FINDINGS.md
- reports/experiments/attention/results/token_attention/mtla/pilot/300/generation/distribution_analysis/REPORT.md
- reports/experiments/attention/results/token_attention/mtla/pilot/300/generation/head_analysis/REPORT.md
- reports/experiments/attention/results/token_attention/mtla/pilot/300/query/FINDINGS.md
- reports/experiments/attention/results/token_attention/mtla/pilot/overview/REPORT.md
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/metrics/baseline_paired_cases.csv
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/metrics/case_metrics.csv
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/metrics/setting_case_metrics.csv
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/metrics/stratified_analysis.csv
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/metrics/summary.json
- reports/experiments/analysis/failure_mode_timestamp/failure_cases/results/failure_modes/input_settings/pilot/200/REPORT.md
- reports/experiments/analysis/failure_mode_timestamp/failure_cases/results/failure_modes/input_settings/pilot/overview/REPORT.md
- evidence/experiments/similarity/artifacts/runs/compute_cost/embedding_vs_generation_16fps/pilot/300/config/config.json
- evidence/experiments/similarity/artifacts/runs/compute_cost/embedding_vs_generation_16fps/pilot/300/measurements/per_sample.csv
- evidence/experiments/similarity/artifacts/runs/compute_cost/embedding_vs_generation_16fps/pilot/300/measurements/summary.json
- evidence/experiments/similarity/artifacts/runs/frame_query/cosine_2fps/full/9404/summary.json
- evidence/experiments/similarity/artifacts/runs/frame_query/cosine_2fps/full/9404/clip/config.json
- evidence/experiments/similarity/artifacts/runs/frame_query/cosine_2fps/full/9404/clip/status.json
- evidence/experiments/similarity/artifacts/runs/frame_query/cosine_2fps/full/9404/qwen/config.json
- evidence/experiments/similarity/artifacts/runs/frame_query/cosine_2fps/full/9404/qwen/status.json
- evidence/experiments/similarity/artifacts/runs/frame_query/cosine_2fps/pilot/300/summary.json
- evidence/experiments/similarity/artifacts/runs/frame_query/cosine_2fps/pilot/300/clip/config.json
- evidence/experiments/similarity/artifacts/runs/frame_query/cosine_2fps/pilot/300/clip/status.json
- evidence/experiments/similarity/artifacts/runs/frame_query/cosine_2fps/pilot/300/qwen/config.json
- evidence/experiments/similarity/artifacts/runs/frame_query/cosine_2fps/pilot/300/qwen/status.json
- reports/experiments/similarity/results/compute_cost/embedding_vs_generation_16fps/pilot/300/REPORT.md
- reports/experiments/similarity/results/compute_cost/embedding_vs_generation_16fps/pilot/overview/REPORT.md
- reports/experiments/similarity/results/frame_query/cosine_2fps/full/9404/REPORT.md
- reports/experiments/similarity/results/frame_query/cosine_2fps/pilot/300/REPORT.md
- reports/experiments/similarity/results/frame_query/cosine_2fps/pilot/overview/REPORT.md
- code/experiments/_lib/cleanup_zero_shot_group_links.py
- code/experiments/_lib/finalize_zero_shot_scopes.py
- code/experiments/_lib/group_pilot_families.py
- code/experiments/_lib/group_project_experiments.py
- code/experiments/_lib/group_topic_first.py
- code/experiments/_lib/group_zero_shot.py
- code/experiments/_lib/pilot_catalog.py
- code/experiments/_lib/project_pilot_catalog.py
- code/experiments/_lib/repair_grouped_consumers.py
- code/experiments/_lib/validate_project_grouping.py
- code/experiments/_lib/validate_zero_shot_grouping.py
- conversations/01a1a254-4ff9-79f0-9647-3d3934565691.md
- reports/experiments/zero-shot/README.md
- code/experiments/zero-shot/run.py
- code/experiments/zero-shot/_lib/adaptive_temporal_report.py
- code/experiments/zero-shot/_lib/adaptive_temporal_sampling.py
- code/experiments/zero-shot/_lib/aggregate_all_zeroshot.py
- code/experiments/zero-shot/_lib/artifact_store.py
- code/experiments/zero-shot/_lib/boundary_oracle_analysis.py
- code/experiments/zero-shot/_lib/boundary_oracle_inputs.py
- code/experiments/zero-shot/_lib/boundary_oracle_report.py
- code/experiments/zero-shot/_lib/cleanup_duplicate_artifacts.py
- code/experiments/zero-shot/_lib/compact_selected_frames.py
- code/experiments/zero-shot/_lib/compare_thinking_instruct.py
- code/experiments/zero-shot/_lib/conditional_rollout_budget.py
- code/experiments/zero-shot/_lib/deterministic_rollout300.py
- code/experiments/zero-shot/_lib/deterministic_rollout300_report.py
- code/experiments/zero-shot/_lib/deterministic_rollout900.py
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.css
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.js
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.py
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer_check.py
- code/experiments/zero-shot/_lib/fps_spatial_control.py
- code/experiments/zero-shot/_lib/fps_spatial_report.py
- code/experiments/zero-shot/_lib/fps_spatial_supervisor.py
- code/experiments/zero-shot/_lib/gt_actual_density.py
- code/experiments/zero-shot/_lib/gt_actual_density_report.py
- code/experiments/zero-shot/_lib/gt_dataset_diagnostics.py
- code/experiments/zero-shot/_lib/gt_density_combined.py
- code/experiments/zero-shot/_lib/gt_density_pilot.py
- code/experiments/zero-shot/_lib/gt_density_prefetch.py
- code/experiments/zero-shot/_lib/gt_density_queue.py
- code/experiments/zero-shot/_lib/gt_density_sweep.py
- code/experiments/zero-shot/_lib/gt_density_sweep_report.py
- code/experiments/zero-shot/_lib/gt_fraction_comparison.py
- code/experiments/zero-shot/_lib/gt_threshold_report.py
- code/experiments/zero-shot/_lib/gt_video_fraction_axes.py
- code/experiments/zero-shot/_lib/pilot900_actual.py
- code/experiments/zero-shot/_lib/pilot900_density_report.py
- code/experiments/zero-shot/_lib/pilot900_extent.py
- code/experiments/zero-shot/_lib/pilot900_inputs.py
- code/experiments/zero-shot/_lib/pilot900_overview.py
- code/experiments/zero-shot/_lib/pilot900_prefetch.py
- code/experiments/zero-shot/_lib/pilot900_report_tables.py
- code/experiments/zero-shot/_lib/pilot900_supervisor.py
- code/experiments/zero-shot/_lib/rollout_distribution_integrate.py
- code/experiments/zero-shot/_lib/rollout_distribution_viewer.js
- code/experiments/zero-shot/_lib/rollout_distribution_viewer_check.py
- code/experiments/zero-shot/_lib/rollout_token_distributions.py
- code/experiments/zero-shot/_lib/shared_selected_frames.py
- code/experiments/zero-shot/_lib/spatial_budget_pilot900.py
- code/experiments/zero-shot/_lib/spatial_budget_report.py
- code/experiments/zero-shot/_lib/spatial_budget_supervisor.py
- code/experiments/zero-shot/_lib/spatial_sweep900.py
- code/experiments/zero-shot/_lib/spatial_sweep_parallel_supervisor.py
- code/experiments/zero-shot/_lib/spatial_sweep_report.py
- code/experiments/zero-shot/_lib/spatial_sweep_report_s42.py
- code/experiments/zero-shot/_lib/spatial_sweep_supervisor.py
- code/experiments/zero-shot/_lib/temporal_pilot300_run.py
- code/experiments/zero-shot/_lib/timelens_blue_analysis.py
- code/experiments/zero-shot/_lib/timelens_blue_analysis_finish.py
- code/experiments/zero-shot/_lib/timelens_digit_correctness.py
- code/experiments/zero-shot/_lib/timelens_digit_correctness_browser.py
- code/experiments/zero-shot/_lib/timelens_digit_correctness_finish.py
- code/experiments/zero-shot/_lib/timelens_digit_correctness_serve.py
- code/experiments/zero-shot/_lib/timelens_digit_role_entropy.py
- code/experiments/zero-shot/_lib/timelens_endpoint_gt_entropy.py
- code/experiments/zero-shot/_lib/timelens_entropy_integrated.py
- code/experiments/zero-shot/_lib/timelens_entropy_integrated_browser.py
- code/experiments/zero-shot/_lib/timelens_entropy_integrated_serve.py
- code/experiments/zero-shot/_lib/timelens_entropy_iou.py
- code/experiments/zero-shot/_lib/timelens_first_error_distance.py
- code/experiments/zero-shot/_lib/timelens_full_blue_impl.py
- code/experiments/zero-shot/_lib/timelens_full_digit_browser.py
- code/experiments/zero-shot/_lib/timelens_full_digit_finish.py
- code/experiments/zero-shot/_lib/timelens_full_digit_impl.py
- code/experiments/zero-shot/_lib/timelens_full_digit_media.py
- code/experiments/zero-shot/_lib/timelens_full_digit_prepare.py
- code/experiments/zero-shot/_lib/timelens_full_digit_serve.py
- code/experiments/zero-shot/_lib/timelens_mmco_diagnose.py
- code/experiments/zero-shot/_lib/timelens_numeric_uncertainty.py
- code/experiments/zero-shot/_lib/timelens_prefix_entropy.py
- code/experiments/zero-shot/_lib/timelens_profile_preparation.py
- code/experiments/zero-shot/_lib/timelens_rollout.py
- code/experiments/zero-shot/_lib/timelens_rollout_report.py
- code/experiments/zero-shot/_lib/timelens_span_head.py
- code/experiments/zero-shot/_lib/timelens_span_markdown.py
- code/experiments/zero-shot/_lib/timelens_span_monitor.py
- code/experiments/zero-shot/_lib/timelens_span_report.py
- code/experiments/zero-shot/_lib/timelens_top30.py
- code/experiments/zero-shot/_lib/timelens_top30_browser.py
- code/experiments/zero-shot/_lib/timelens_top30_finish.py
- code/experiments/zero-shot/_lib/timelens_top30_full_worker.py
- code/experiments/zero-shot/_lib/timelens_top30_media.py
- code/experiments/zero-shot/_lib/timelens_top30_progress.py
- code/experiments/zero-shot/_lib/timelens_top30_report.py
- code/experiments/zero-shot/_lib/timelens_top30_serve.py
- code/experiments/zero-shot/_lib/timelens_validate_video_cache.py
- code/experiments/zero-shot/_lib/timelens_verify_cached_pipeline.py
- code/experiments/zero-shot/_lib/timelens_verify_throughput.py
- code/experiments/zero-shot/_lib/wait_for_cache_cleanup.py
- code/experiments/zero-shot/_lib/zeroshot_report.py
- reports/experiments/zero-shot/artifacts/README.md
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/deterministic_rollout_viewer.css
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/deterministic_rollout_viewer.js
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/deterministic_rollout_viewer.py
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/rollout_distribution_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/web/distributions.js
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/web/viewer.js
- reports/experiments/zero-shot/results/deterministic_rollout_pilot300_v2/REPORT.md
- reports/experiments/zero-shot/results/deterministic_rollout_pilot600_v2/REPORT.md
- reports/experiments/zero-shot/results/deterministic_rollout_pilot900_v2/REPORT.md
- reports/experiments/attention/README.md
- code/experiments/attention/_lib/dynamics_browser.py
- code/experiments/attention/_lib/dynamics_plot.py
- code/experiments/attention/_lib/spatial_viewer.py
- code/experiments/attention/_lib/timelens_report.py
- reports/experiments/attention/artifacts/README.md
- reports/experiments/analysis/failure_mode_timestamp/README.md
- reports/experiments/analysis/failure_mode_timestamp/failure_cases/README.md
- reports/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/README.md
- reports/experiments/similarity/README.md
- code/experiments/similarity/_lib/benchmark_16fps.py
- code/experiments/similarity/_lib/integrate_adjacent.py
- code/experiments/similarity/_lib/prepare.py
- code/experiments/similarity/_lib/prepare_media.py
- code/experiments/similarity/_lib/report.py
- code/experiments/similarity/_lib/report_16fps.py
- code/experiments/similarity/_lib/run_pipeline.py
- reports/experiments/similarity/artifacts/README.md
- code/experiments/_lib/build_index.py
- code/experiments/_lib/check_comparison.py
- code/experiments/_lib/check_index.py
- code/experiments/_lib/check_result_viewers.py
- code/experiments/_lib/organize_results.py
- code/experiments/_lib/result_layout.py
- code/experiments/_lib/unify_artifact_hierarchy.py
- code/experiments/_lib/update_hierarchy_consumers.py
- code/experiments/_lib/validate_result_layout.py
- 원본 부재: code/experiments/zero-shot/_lib/zeroshot_metrics_png.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/all_zeroshot_v1/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/all_zeroshot_v1/metrics/metrics.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/all_zeroshot_v1/metrics/rollout_metrics.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/all_zeroshot_v1/metrics/summary.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/fps_spatial_control.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/fps_spatial_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/fps_spatial_smoke.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/fps_spatial_supervisor.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/initial/fps_spatial_control.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/initial/fps_spatial_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/initial/fps_spatial_smoke.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/initial/fps_spatial_supervisor.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_control.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_smoke.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_supervisor.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_control.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_smoke.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_supervisor.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/fps_spatial_control_pilot300_v1/metadata/recovery_20261103/status.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/input_order/consistency_v1/code/analyze.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/input_order/consistency_v1/code/build_viewer.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/input_order/consistency_v1/code/serve.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/input_order/consistency_v1/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/input_order/consistency_v1/metrics/largest_gt_degradation.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/input_order/consistency_v1/metrics/largest_gt_improvement.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/input_order/consistency_v1/metrics/largest_normalized_shift.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/input_order/consistency_v1/metrics/summary.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/input_order/metrics/benchmark_metrics.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/input_order/metrics/invalid_prediction_refs.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/input_order/metrics/summary.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/selected_frame_cache_migration_v1/code/boundary_oracle_inputs.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/selected_frame_cache_migration_v1/code/pilot900_inputs.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/selected_frame_cache_migration_v1/metadata/status.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/spatial_budget_pilot900_v1/code/gt_density_batch.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/spatial_budget_pilot900_v1/code/pilot900_inputs.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/spatial_budget_pilot900_v1/code/shared_selected_frames.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/spatial_budget_pilot900_v1/code/spatial_budget_before_overlap.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/spatial_budget_pilot900_v1/code/spatial_budget_pilot900.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/spatial_budget_pilot900_v1/code/spatial_budget_report.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/spatial_budget_pilot900_v1/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/spatial_budget_pilot900_v1/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/spatial_budget_pilot900_v1/metrics/compute_cost.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/spatial_budget_pilot900_v1/metrics/metrics.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/spatial_budget_pilot900_v1/metrics/spatial_inputs.csv
- 원본 부재: code/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/code/gt_density_batch.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/code/memory_fix_spatial_sweep_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/code/memory_fix_spatial_sweep_supervisor.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/code/pilot900_inputs.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/code/runtime_before_memory_fix.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/code/spatial_sweep900.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/code/spatial_sweep_inputs.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/code/spatial_sweep_report.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/metrics/axes.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/spatial_sampling_pilot900_v2/metrics/metrics.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_v1/metrics/summary.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_span_head/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_span_head/metrics/paired.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_span_head/metrics/summary.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_span_head/provenance/aborted_old_cohort/protocol.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_span_head/provenance/aborted_old_cohort/reports/summary.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_span_head/provenance/aborted_old_cohort/results/qwen25/shard0/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_span_head/provenance/aborted_old_cohort/results/qwen25/shard1/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_span_head/provenance/aborted_old_cohort/results/qwen3/shard0/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_span_head/provenance/aborted_old_cohort/results/qwen3/shard1/config.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/timelens_span_head/provenance/aborted_old_cohort/scripts/monitor.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/timelens_span_head/provenance/aborted_old_cohort/scripts/report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/timelens_span_head/provenance/aborted_old_cohort/scripts/run.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_span_head/samples/qwen25/shard0/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_span_head/samples/qwen25/shard1/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_span_head/samples/qwen3/shard0/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_span_head/samples/qwen3/shard1/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_span_head/samples/qwen3/shard2/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_span_head/samples/qwen3/shard3/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_span_head/samples/qwen3/smoke/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/blue_analysis/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/blue_analysis/metrics/candidate_axis.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/blue_analysis/metrics/candidate_future.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/blue_analysis/metrics/future_axis.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/blue_analysis/metrics/length_control.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/blue_analysis/metrics/per_blue_step.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/blue_analysis/metrics/position_axis.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/blue_analysis/metrics/summary.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/blue_analysis/metrics/three_axis_cross.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/metrics/conditions.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/metrics/digit_stratified.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/metrics/per_endpoint.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/metrics/position_conditional_accuracy.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/metrics/role_conditions.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/metrics/summary.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/web/manifest.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/web/style.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/timelens_top30/digit_correctness/web/viewer.js
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/entropy_iou/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/entropy_iou/metrics/per_query.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/entropy_iou/metrics/summary.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/integrated/metadata/status.json
- 원본 부재: reports/experiments/zero-shot/artifacts/runs/timelens_top30/integrated/sources/digit_role_entropy/REPORT.md
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/integrated/sources/digit_role_entropy/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/integrated/sources/digit_role_entropy/summary.json
- 원본 부재: reports/experiments/zero-shot/artifacts/runs/timelens_top30/integrated/sources/endpoint_gt_entropy/REPORT.md
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/integrated/sources/endpoint_gt_entropy/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/integrated/sources/endpoint_gt_entropy/summary.json
- 원본 부재: reports/experiments/zero-shot/artifacts/runs/timelens_top30/integrated/sources/prefix_entropy/REPORT.md
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/integrated/sources/prefix_entropy/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/integrated/sources/prefix_entropy/summary.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/timelens_top30/integrated/web/manifest.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/timelens_top30/integrated/web/style.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/timelens_top30/integrated/web/viewer.js
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/metrics/summary.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/mmco_diagnosis/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/numeric_uncertainty/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/numeric_uncertainty/metrics/category_summary.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/numeric_uncertainty/metrics/digit_stratified_summary.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/numeric_uncertainty/metrics/endpoint_role_summary.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/numeric_uncertainty/metrics/summary.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/prefix_entropy/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/prefix_entropy/metrics/excluded.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30/prefix_entropy/metrics/summary.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/timelens_top30/web/manifest.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/timelens_top30/web/viewer.js
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/blue_analysis/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/blue_analysis/metrics/candidate_axis.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/blue_analysis/metrics/candidate_future.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/blue_analysis/metrics/future_axis.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/blue_analysis/metrics/length_control.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/blue_analysis/metrics/position_axis.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/blue_analysis/metrics/summary.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/blue_analysis/metrics/three_axis_cross.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/first_error_distance/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/first_error_distance/metrics/group_statistics.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/first_error_distance/metrics/role_statistics.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/metrics/conditions.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/metrics/digit_stratified.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/metrics/position_conditional_accuracy.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/metrics/role_conditions.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/metrics/summary.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/web/style.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/timelens_top30_full/digit_correctness/web/viewer.js
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_top30_full/metadata/status.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/timelens_top30_full/performance/code/observe.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/timelens_top30_full/performance/code/observe_after.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/timelens_top30_full/performance/code/worker_before_cache.py
- 원본 부재: reports/experiments/zero-shot/results/all_zeroshot_v1/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/fps_spatial_control_pilot300_v1/SPATIAL_AUDIT.md
- 원본 부재: reports/experiments/zero-shot/results/fps_spatial_control_pilot300_v1/SPEC.md
- 원본 부재: reports/experiments/zero-shot/results/input_order/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/input_order/consistency_v1/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/legacy_quantitative/README.md
- 원본 부재: reports/experiments/zero-shot/results/selected_frame_cache_migration_v1/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/spatial_budget_pilot900_v1/PILOT_300.md
- 원본 부재: reports/experiments/zero-shot/results/spatial_budget_pilot900_v1/PILOT_600.md
- 원본 부재: reports/experiments/zero-shot/results/spatial_budget_pilot900_v1/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/spatial_budget_pilot900_v1/SPEC.md
- 원본 부재: reports/experiments/zero-shot/results/spatial_sampling_pilot900_v2/A_high.md
- 원본 부재: reports/experiments/zero-shot/results/spatial_sampling_pilot900_v2/A_low.md
- 원본 부재: reports/experiments/zero-shot/results/spatial_sampling_pilot900_v2/B_high.md
- 원본 부재: reports/experiments/zero-shot/results/spatial_sampling_pilot900_v2/B_low.md
- 원본 부재: reports/experiments/zero-shot/results/spatial_sampling_pilot900_v2/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/spatial_sampling_pilot900_v2/SPEC.md
- 원본 부재: reports/experiments/zero-shot/results/thinking_vs_instruct_v1/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/timelens_span_head/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/timelens_top30/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/timelens_top30/digit_correctness/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/timelens_top30/digit_correctness/blue_analysis/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/timelens_top30/entropy_iou/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/timelens_top30/integrated/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/timelens_top30/mmco_diagnosis/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/timelens_top30/numeric_uncertainty/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/timelens_top30/prefix_entropy/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/timelens_top30_full/digit_correctness/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/timelens_top30_full/digit_correctness/blue_analysis/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/timelens_top30_full/digit_correctness/first_error_distance/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/timelens_top30_full/performance/CACHE_REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/timelens_top30_full/performance/PIPELINE_REVIEW.md
- 원본 부재: reports/experiments/zero-shot/results/timelens_top30_full/performance/REPORT.md
- 원본 부재: evidence/experiments/attention/artifacts/runs/dynamics/metrics/summary.json
- 원본 부재: evidence/experiments/attention/artifacts/runs/generation/distribution_analysis/metrics/sample_metrics.csv
- 원본 부재: evidence/experiments/attention/artifacts/runs/generation/distribution_analysis/metrics/summary.json
- 원본 부재: evidence/experiments/attention/artifacts/runs/generation/metrics/sample_metrics.csv
- 원본 부재: evidence/experiments/attention/artifacts/runs/generation/metrics/summary.json
- 원본 부재: code/experiments/attention/artifacts/runs/hidden/fonts/LICENSE
- 원본 부재: evidence/experiments/attention/artifacts/runs/hidden/metrics/entropy_matched_metrics.csv
- 원본 부재: evidence/experiments/attention/artifacts/runs/hidden/metrics/query_token_metrics.csv
- 원본 부재: evidence/experiments/attention/artifacts/runs/hidden/metrics/summary.json
- 원본 부재: evidence/experiments/attention/artifacts/runs/hidden/metrics/video_token_metrics.csv
- 원본 부재: evidence/experiments/attention/artifacts/runs/overview/metrics/sample_metrics.csv
- 원본 부재: evidence/experiments/attention/artifacts/runs/overview/metrics/summary.json
- 원본 부재: evidence/experiments/attention/artifacts/runs/query/metrics/sample_metrics.csv
- 원본 부재: evidence/experiments/attention/artifacts/runs/query/metrics/summary.json
- 원본 부재: evidence/experiments/attention/artifacts/runs/spatial/metrics/counterfactual_metrics.csv
- 원본 부재: evidence/experiments/attention/artifacts/runs/spatial/metrics/spatial_metrics.csv
- 원본 부재: code/experiments/attention/artifacts/runs/thinking_pilot_orders_v1/code/source.py
- 원본 부재: evidence/experiments/attention/artifacts/runs/thinking_pilot_orders_v1/metadata/config.json
- 원본 부재: evidence/experiments/attention/artifacts/runs/thinking_pilot_orders_v1/metadata/status.json
- 원본 부재: evidence/experiments/attention/artifacts/runs/thinking_pilot_orders_v1/metrics/summary.json
- 원본 부재: evidence/experiments/attention/artifacts/runs/timelens_order/metadata/status.json
- 원본 부재: evidence/experiments/attention/artifacts/runs/timelens_order/metrics/dataset_metrics.csv
- 원본 부재: evidence/experiments/attention/artifacts/runs/timelens_order/metrics/paired_metrics.csv
- 원본 부재: evidence/experiments/attention/artifacts/runs/timelens_order/metrics/summary.json
- 원본 부재: reports/experiments/attention/results/dynamics/FINDINGS.md
- 원본 부재: reports/experiments/attention/results/generation/FINDINGS.md
- 원본 부재: reports/experiments/attention/results/generation/distribution_analysis/REPORT.md
- 원본 부재: reports/experiments/attention/results/generation/head_analysis/REPORT.md
- 원본 부재: reports/experiments/attention/results/overview/REPORT.md
- 원본 부재: reports/experiments/attention/results/query/FINDINGS.md
- 원본 부재: reports/experiments/attention/results/thinking_pilot_orders_v1/FINAL_REPORT.md
- 원본 부재: reports/experiments/attention/results/thinking_pilot_orders_v1/REPORT.md
- 원본 부재: reports/experiments/attention/results/thinking_pilot_orders_v1/SCHEMA.md
- 원본 부재: reports/experiments/attention/results/timelens_order/final_report.md
- 원본 부재: evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/pilot_100/metrics/baseline_paired_cases.csv
- 원본 부재: evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/pilot_100/metrics/case_metrics.csv
- 원본 부재: evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/pilot_100/metrics/setting_case_metrics.csv
- 원본 부재: evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/pilot_100/metrics/stratified_analysis.csv
- 원본 부재: evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/pilot_100/metrics/summary.json
- 원본 부재: reports/experiments/analysis/failure_mode_timestamp/failure_cases/results/pilot_100/REPORT.md
- 원본 부재: evidence/experiments/similarity/artifacts/runs/full_9404_v1/summary.json
- 원본 부재: evidence/experiments/similarity/artifacts/runs/full_9404_v1/clip/config.json
- 원본 부재: evidence/experiments/similarity/artifacts/runs/full_9404_v1/clip/status.json
- 원본 부재: evidence/experiments/similarity/artifacts/runs/full_9404_v1/qwen/config.json
- 원본 부재: evidence/experiments/similarity/artifacts/runs/full_9404_v1/qwen/status.json
- 원본 부재: evidence/experiments/similarity/artifacts/runs/pilot_300_16fps_cost_v1/config/config.json
- 원본 부재: evidence/experiments/similarity/artifacts/runs/pilot_300_16fps_cost_v1/measurements/per_sample.csv
- 원본 부재: evidence/experiments/similarity/artifacts/runs/pilot_300_16fps_cost_v1/measurements/summary.json
- 원본 부재: evidence/experiments/similarity/artifacts/runs/pilot_300_v1/summary.json
- 원본 부재: evidence/experiments/similarity/artifacts/runs/pilot_300_v1/clip/config.json
- 원본 부재: evidence/experiments/similarity/artifacts/runs/pilot_300_v1/clip/status.json
- 원본 부재: evidence/experiments/similarity/artifacts/runs/pilot_300_v1/qwen/config.json
- 원본 부재: evidence/experiments/similarity/artifacts/runs/pilot_300_v1/qwen/status.json
- 원본 부재: reports/experiments/similarity/results/full_9404_v1/REPORT.md
- 원본 부재: reports/experiments/similarity/results/pilot_300_16fps_cost_v1/REPORT.md
- 원본 부재: reports/experiments/similarity/results/pilot_300_v1/REPORT.md

## 2026-11-04T04:19:55.812632+09:00

원본 파일 직접 관찰: 18개 실행, 533개 코드·의존성 파일. 이전 commit: 70891e4c33b94ae1a35998377eae162eb9853544.

추가 159 / 변경 78 / 현재 원본에서 사라짐 158. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency/code/analyze.py
- code/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency/code/build_viewer.py
- code/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency/code/serve.py
- evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency/metrics/largest_gt_degradation.csv
- evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency/metrics/largest_gt_improvement.csv
- evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency/metrics/largest_normalized_shift.csv
- evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/operations/selected_frame_cache_migration/shared/code/boundary_oracle_inputs.py
- code/experiments/zero-shot/artifacts/runs/operations/selected_frame_cache_migration/shared/code/pilot900_inputs.py
- evidence/experiments/zero-shot/artifacts/runs/operations/selected_frame_cache_migration/shared/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/conditional_budget/pilot/30/code/conditional_rollout_analysis.py
- code/experiments/zero-shot/artifacts/runs/rollout/conditional_budget/pilot/30/code/conditional_rollout_budget.py
- code/experiments/zero-shot/artifacts/runs/rollout/conditional_budget/pilot/30/code/fps_spatial_control.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/conditional_budget/pilot/30/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/conditional_budget/pilot/30/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/conditional_budget/pilot/30/metrics/budget.csv
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/conditional_rollout_budget.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/deterministic_rollout300.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/deterministic_rollout300_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/fps_spatial_control.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/reporting/deterministic_rollout300_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/reporting/deterministic_rollout_diagnostics.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/reporting/deterministic_rollout_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/reporting/deterministic_rollout_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/reporting/deterministic_rollout_viewer.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/reporting/rollout_distribution_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/boundary_errors.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/branch_role_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/end_decimal_cases.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/marginal_efficiency.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/recovery_and_selection.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/start_end_coupling.csv
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/web/distributions.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/deterministic_rollout300.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/deterministic_rollout300_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/deterministic_rollout900.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/reporting/deterministic_rollout300_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/reporting/deterministic_rollout_diagnostics.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/reporting/deterministic_rollout_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/reporting/deterministic_rollout_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/reporting/deterministic_rollout_viewer.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/reporting/rollout_distribution_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/boundary_errors.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/branch_role_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/end_decimal_cases.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/marginal_efficiency.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/recovery_and_selection.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/start_end_coupling.csv
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/web/distributions.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/deterministic_rollout300.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/deterministic_rollout300_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/deterministic_rollout900.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/distribution_capture/conditional_rollout_budget.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/distribution_capture/fps_spatial_control.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/distribution_capture/rollout_token_distributions.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/deterministic_rollout300_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/deterministic_rollout_diagnostics.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/deterministic_rollout_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/deterministic_rollout_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/deterministic_rollout_viewer.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/rollout_distribution_integrate.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/rollout_distribution_parallel.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/rollout_distribution_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/rollout_distribution_viewer_check.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/boundary_errors.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/branch_role_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/end_decimal_cases.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/marginal_efficiency.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/recovery_and_selection.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/start_end_coupling.csv
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/web/distributions.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/web/viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/stochastic/pilot/300/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/stochastic/pilot/300/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/stochastic/pilot/300/metrics/summary.json
- reports/experiments/zero-shot/artifacts/runs/rollout/stochastic/pilot/300/sources/Qwen2.5-VL-7B-Instruct_README.md
- reports/experiments/zero-shot/artifacts/runs/rollout/stochastic/pilot/300/sources/Qwen3-VL-8B-Instruct_README.md
- code/experiments/zero-shot/artifacts/runs/rollout/stochastic/pilot/300/web/manifest.js
- code/experiments/zero-shot/artifacts/runs/rollout/stochastic/pilot/300/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/support/adaptive_temporal_sampling.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/cf730e867c3033a02d6ba92e542f39c6e29facf3d4bbb6691afea7482d32cd19/fps_spatial_control.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/cf730e867c3033a02d6ba92e542f39c6e29facf3d4bbb6691afea7482d32cd19/fps_spatial_report.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/cf730e867c3033a02d6ba92e542f39c6e29facf3d4bbb6691afea7482d32cd19/fps_spatial_smoke.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/cf730e867c3033a02d6ba92e542f39c6e29facf3d4bbb6691afea7482d32cd19/fps_spatial_supervisor.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/gt_density_batch.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/memory_fix_spatial_sweep_runtime.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/memory_fix_spatial_sweep_supervisor.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/pilot900_inputs.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/runtime_before_memory_fix.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/spatial_sweep900.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/spatial_sweep_inputs.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/spatial_sweep_report.py
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/metrics/axes.csv
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/metrics/metrics.csv
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/code/gt_density_batch.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/code/pilot900_inputs.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/code/shared_selected_frames.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/code/spatial_budget_before_overlap.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/code/spatial_budget_pilot900.py
- code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/code/spatial_budget_report.py
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/metrics/compute_cost.csv
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/metrics/metrics.csv
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/metrics/spatial_inputs.csv
- reports/experiments/zero-shot/results/baseline/input_order/overview/consistency/REPORT.md
- reports/experiments/zero-shot/results/operations/selected_frame_cache_migration/shared/REPORT.md
- reports/experiments/zero-shot/results/rollout/conditional_budget/pilot/30/ANALYSIS.md
- reports/experiments/zero-shot/results/rollout/conditional_budget/pilot/30/NEXT_EXPERIMENT.md
- reports/experiments/zero-shot/results/rollout/conditional_budget/pilot/30/REPORT.md
- reports/experiments/zero-shot/results/rollout/conditional_budget/pilot/30/SPEC.md
- reports/experiments/zero-shot/results/rollout/conditional_budget/pilot/30/STRATA.md
- reports/experiments/zero-shot/results/rollout/conditional_budget/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/END_DECIMAL_CASES.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/SPEC.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/END_DECIMAL_CASES.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/END_DECIMAL_CASES.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/rollout/stochastic/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/stochastic/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/A_high.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/A_low.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/B_high.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/B_low.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/SPEC.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/900/SPEC.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/overview/REPORT.md
- code/experiments/_lib/check_family_views.py
- code/experiments/_lib/family_catalog.py
- code/experiments/_lib/family_view.css
- code/experiments/_lib/family_view.js
- code/experiments/_lib/finalize_result_aliases.py
- code/experiments/_lib/merge_rollout_expansion.py
- code/experiments/_lib/organize_completed_rollouts.py
- code/experiments/_lib/remove_result_version_labels.py
- code/experiments/_lib/result_terms.py
- reports/experiments/zero-shot/README.md
- code/experiments/zero-shot/_lib/adaptive_temporal_sampling.py
- code/experiments/zero-shot/_lib/conditional_rollout_budget.py
- code/experiments/zero-shot/_lib/deterministic_rollout300.py
- code/experiments/zero-shot/_lib/deterministic_rollout300_report.py
- code/experiments/zero-shot/_lib/deterministic_rollout900.py
- code/experiments/zero-shot/_lib/deterministic_rollout_diagnostics.py
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.css
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.js
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.py
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer_check.py
- code/experiments/zero-shot/_lib/fps_spatial_supervisor.py
- code/experiments/zero-shot/_lib/rollout_distribution_integrate.py
- code/experiments/zero-shot/_lib/rollout_distribution_parallel.py
- code/experiments/zero-shot/_lib/rollout_distribution_viewer.js
- code/experiments/zero-shot/_lib/rollout_distribution_viewer_check.py
- code/experiments/zero-shot/_lib/rollout_pilot_html_watch.py
- code/experiments/zero-shot/_lib/rollout_token_distributions.py
- code/experiments/zero-shot/_lib/spatial_budget_supervisor.py
- code/experiments/zero-shot/_lib/spatial_sweep900.py
- code/experiments/zero-shot/_lib/spatial_sweep_parallel_supervisor.py
- code/experiments/zero-shot/_lib/spatial_sweep_supervisor.py
- code/experiments/zero-shot/_lib/timelens_rollout_serve.py
- reports/experiments/zero-shot/artifacts/README.md
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/fps_spatial_control.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/fps_spatial_report.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/fps_spatial_supervisor.py
- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/web/viewer.js
- reports/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/prefix_entropy/REPORT.md
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/web/viewer.js
- reports/experiments/zero-shot/results/baseline/all_zeroshot/overview/REPORT.md
- reports/experiments/zero-shot/results/baseline/input_order/overview/REPORT.md
- reports/experiments/zero-shot/results/baseline/thinking_vs_instruct/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/baseline/thinking_vs_instruct/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/operations/inference_performance/full/9404/PIPELINE_REVIEW.md
- reports/experiments/zero-shot/results/operations/mmco_diagnosis/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/SPATIAL_AUDIT.md
- reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/SPEC.md
- reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/span_head/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/first_error_distance/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/digit_correctness/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/entropy_iou/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/integrated/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/numeric_uncertainty/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/prefix_entropy/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/overview/REPORT.md
- reports/experiments/attention/README.md
- reports/experiments/attention/results/input_order/timelens_thinking/pilot/300/FINAL_REPORT.md
- reports/experiments/attention/results/input_order/timelens_thinking/pilot/300/REPORT.md
- reports/experiments/attention/results/input_order/timelens_thinking/pilot/overview/REPORT.md
- reports/experiments/attention/results/token_attention/mtla/pilot/300/dynamics/FINDINGS.md
- reports/experiments/attention/results/token_attention/mtla/pilot/300/generation/FINDINGS.md
- reports/experiments/attention/results/token_attention/mtla/pilot/300/generation/distribution_analysis/REPORT.md
- reports/experiments/attention/results/token_attention/mtla/pilot/overview/REPORT.md
- reports/experiments/analysis/failure_mode_timestamp/failure_cases/README.md
- reports/experiments/analysis/failure_mode_timestamp/failure_cases/results/failure_modes/input_settings/pilot/overview/REPORT.md
- reports/experiments/similarity/README.md
- reports/experiments/similarity/results/compute_cost/embedding_vs_generation_16fps/pilot/300/REPORT.md
- reports/experiments/similarity/results/compute_cost/embedding_vs_generation_16fps/pilot/overview/REPORT.md
- reports/experiments/similarity/results/frame_query/cosine_2fps/pilot/overview/REPORT.md
- code/experiments/_lib/build_index.py
- code/experiments/_lib/check_comparison.py
- code/experiments/_lib/check_index.py
- code/experiments/_lib/check_result_viewers.py
- code/experiments/_lib/index_compare.js
- code/experiments/_lib/pilot_catalog.py
- code/experiments/_lib/project_pilot_catalog.py
- code/experiments/_lib/result_layout.py
- code/experiments/_lib/serve_index.py
- conversations/01a19bb6-3014-7f63-b648-622dd1487d58.md
- conversations/01a1a254-4ff9-79f0-9647-3d3934565691.md
- 원본 부재: code/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency_v1/code/analyze.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency_v1/code/build_viewer.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency_v1/code/serve.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency_v1/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency_v1/metrics/largest_gt_degradation.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency_v1/metrics/largest_gt_improvement.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency_v1/metrics/largest_normalized_shift.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency_v1/metrics/summary.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/conditional_rollout_budget_pilot30_v1/code/conditional_rollout_analysis.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/conditional_rollout_budget_pilot30_v1/code/conditional_rollout_budget.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/conditional_rollout_budget_pilot30_v1/code/fps_spatial_control.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/conditional_rollout_budget_pilot30_v1/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/conditional_rollout_budget_pilot30_v1/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/conditional_rollout_budget_pilot30_v1/metrics/budget.csv
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/code/conditional_rollout_budget.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/code/deterministic_rollout300.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/code/deterministic_rollout300_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/code/deterministic_rollout900.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/code/fps_spatial_control.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/code/reporting/deterministic_rollout300_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/code/reporting/deterministic_rollout_diagnostics.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/metrics/boundary_errors.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/metrics/branch_role_summary.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/metrics/marginal_efficiency.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/metrics/recovery_and_selection.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_additional600_v2/metrics/start_end_coupling.csv
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/conditional_rollout_budget.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/deterministic_rollout300.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/deterministic_rollout300_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/fps_spatial_control.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/reporting/deterministic_rollout300_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/reporting/deterministic_rollout_diagnostics.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/reporting/deterministic_rollout_viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/reporting/deterministic_rollout_viewer.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/reporting/deterministic_rollout_viewer.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/code/reporting/rollout_distribution_viewer.js
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metrics/boundary_errors.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metrics/branch_role_summary.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metrics/end_decimal_cases.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metrics/marginal_efficiency.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metrics/recovery_and_selection.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/metrics/start_end_coupling.csv
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/web/distributions.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/web/viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot300_v2/web/viewer.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/deterministic_rollout300.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/deterministic_rollout300_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/deterministic_rollout900.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/reporting/deterministic_rollout300_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/reporting/deterministic_rollout_diagnostics.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/reporting/deterministic_rollout_viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/reporting/deterministic_rollout_viewer.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/reporting/deterministic_rollout_viewer.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/code/reporting/rollout_distribution_viewer.js
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metrics/boundary_errors.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metrics/branch_role_summary.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metrics/end_decimal_cases.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metrics/marginal_efficiency.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metrics/recovery_and_selection.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/metrics/start_end_coupling.csv
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/web/distributions.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/web/viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot600_v2/web/viewer.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/deterministic_rollout300.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/deterministic_rollout300_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/deterministic_rollout900.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/distribution_capture/conditional_rollout_budget.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/distribution_capture/fps_spatial_control.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/distribution_capture/rollout_token_distributions.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/deterministic_rollout300_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/deterministic_rollout_diagnostics.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/deterministic_rollout_viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/deterministic_rollout_viewer.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/deterministic_rollout_viewer.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/rollout_distribution_parallel.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/rollout_distribution_viewer.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/code/reporting/rollout_distribution_viewer_check.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metrics/boundary_errors.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metrics/branch_role_summary.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metrics/end_decimal_cases.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metrics/marginal_efficiency.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metrics/recovery_and_selection.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/metrics/start_end_coupling.csv
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/web/distributions.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/web/viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/deterministic_rollout_pilot900_v2/web/viewer.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/operations/selected_frame_cache_migration/shared/v1/code/boundary_oracle_inputs.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/operations/selected_frame_cache_migration/shared/v1/code/pilot900_inputs.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/operations/selected_frame_cache_migration/shared/v1/metadata/status.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/code/gt_density_batch.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/code/pilot900_inputs.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/code/shared_selected_frames.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/code/spatial_budget_before_overlap.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/code/spatial_budget_pilot900.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/code/spatial_budget_report.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/metrics/compute_cost.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/metrics/metrics.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_v1/pilot/900/metrics/spatial_inputs.csv
- 원본 부재: code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/code/gt_density_batch.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/code/memory_fix_spatial_sweep_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/code/memory_fix_spatial_sweep_supervisor.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/code/pilot900_inputs.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/code/runtime_before_memory_fix.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/code/spatial_sweep900.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/code/spatial_sweep_inputs.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/code/spatial_sweep_report.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/metrics/axes.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/sweep_v2/pilot/900/metrics/metrics.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_rollout/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_rollout/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/timelens_rollout/metrics/summary.json
- 원본 부재: reports/experiments/zero-shot/artifacts/runs/timelens_rollout/sources/Qwen2.5-VL-7B-Instruct_README.md
- 원본 부재: reports/experiments/zero-shot/artifacts/runs/timelens_rollout/sources/Qwen3-VL-8B-Instruct_README.md
- 원본 부재: code/experiments/zero-shot/artifacts/runs/timelens_rollout/web/manifest.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/timelens_rollout/web/viewer.js
- 원본 부재: reports/experiments/zero-shot/results/baseline/input_order/overview/consistency_v1/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/conditional_rollout_budget_pilot30_v1/ANALYSIS.md
- 원본 부재: reports/experiments/zero-shot/results/conditional_rollout_budget_pilot30_v1/NEXT_EXPERIMENT.md
- 원본 부재: reports/experiments/zero-shot/results/conditional_rollout_budget_pilot30_v1/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/conditional_rollout_budget_pilot30_v1/SPEC.md
- 원본 부재: reports/experiments/zero-shot/results/conditional_rollout_budget_pilot30_v1/STRATA.md
- 원본 부재: reports/experiments/zero-shot/results/deterministic_rollout_additional600_v2/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/deterministic_rollout_additional600_v2/SPEC.md
- 원본 부재: reports/experiments/zero-shot/results/deterministic_rollout_additional600_v2/STRATA.md
- 원본 부재: reports/experiments/zero-shot/results/deterministic_rollout_pilot300_v2/END_DECIMAL_CASES.md
- 원본 부재: reports/experiments/zero-shot/results/deterministic_rollout_pilot300_v2/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/deterministic_rollout_pilot300_v2/SPEC.md
- 원본 부재: reports/experiments/zero-shot/results/deterministic_rollout_pilot300_v2/STRATA.md
- 원본 부재: reports/experiments/zero-shot/results/deterministic_rollout_pilot600_v2/END_DECIMAL_CASES.md
- 원본 부재: reports/experiments/zero-shot/results/deterministic_rollout_pilot600_v2/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/deterministic_rollout_pilot600_v2/STRATA.md
- 원본 부재: reports/experiments/zero-shot/results/deterministic_rollout_pilot900_v2/END_DECIMAL_CASES.md
- 원본 부재: reports/experiments/zero-shot/results/deterministic_rollout_pilot900_v2/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/deterministic_rollout_pilot900_v2/STRATA.md
- 원본 부재: reports/experiments/zero-shot/results/operations/selected_frame_cache_migration/shared/v1/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_v1/pilot/300/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_v1/pilot/600/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_v1/pilot/900/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_v1/pilot/900/SPEC.md
- 원본 부재: reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_v1/pilot/overview/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/sampling/spatial_allocation/sweep_v2/pilot/900/A_high.md
- 원본 부재: reports/experiments/zero-shot/results/sampling/spatial_allocation/sweep_v2/pilot/900/A_low.md
- 원본 부재: reports/experiments/zero-shot/results/sampling/spatial_allocation/sweep_v2/pilot/900/B_high.md
- 원본 부재: reports/experiments/zero-shot/results/sampling/spatial_allocation/sweep_v2/pilot/900/B_low.md
- 원본 부재: reports/experiments/zero-shot/results/sampling/spatial_allocation/sweep_v2/pilot/900/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/sampling/spatial_allocation/sweep_v2/pilot/900/SPEC.md
- 원본 부재: reports/experiments/zero-shot/results/sampling/spatial_allocation/sweep_v2/pilot/overview/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/timelens_rollout/REPORT.md

## 2026-11-04T09:00:00.000308+09:00

원본 파일 직접 관찰: 18개 실행, 533개 코드·의존성 파일. 이전 commit: fcd17923d1266581bfdd85a36875aa9a8efa71eb.

추가 0 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metadata/status.json

## 2026-11-04T11:35:13.945507+09:00

원본 파일 직접 관찰: 18개 실행, 533개 코드·의존성 파일. 이전 commit: cfba42a94e723a276179e90a80d8bd50ca9dba5c.

추가 0 / 변경 2 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metadata/status.json
- conversations/01a19bb6-3014-7f63-b648-622dd1487d58.md

## 2026-11-04T12:00:00.001012+09:00

원본 파일 직접 관찰: 18개 실행, 548개 코드·의존성 파일. 이전 commit: affcd32e6223eb649b22e083645fcf83d516d1b3.

추가 21 / 변경 39 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/rollout_reconsideration.py
- code/experiments/zero-shot/_lib/rollout_reconsideration_check.py
- code/experiments/zero-shot/_lib/rollout_reconsideration_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/reporting/deterministic_rollout_viewer_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/reporting/rollout_distribution_viewer_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/reporting/deterministic_rollout_viewer_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/reporting/rollout_distribution_viewer_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/deterministic_rollout_viewer_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/reconsideration/pilot/600/code/rollout_reconsideration.py
- code/experiments/zero-shot/artifacts/runs/rollout/reconsideration/pilot/600/code/rollout_reconsideration_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/reconsideration/pilot/600/code/rollout_reconsideration_report.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/reconsideration/pilot/600/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/reconsideration/pilot/600/metadata/status.json
- reports/experiments/zero-shot/results/rollout/reconsideration/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/reconsideration/pilot/600/SPEC.md
- reports/experiments/zero-shot/results/rollout/reconsideration/pilot/600/STRATA.md
- reports/experiments/zero-shot/results/rollout/reconsideration/pilot/overview/REPORT.md
- code/experiments/_lib/check_index_preferences.py
- code/experiments/_lib/experiment_theme.css
- code/experiments/_lib/index_catalog.css
- code/experiments/_lib/index_catalog.js
- reports/experiments/zero-shot/README.md
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.css
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.js
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.py
- code/experiments/zero-shot/_lib/rollout_distribution_viewer.js
- code/experiments/zero-shot/_lib/rollout_distribution_viewer_check.py
- reports/experiments/zero-shot/artifacts/README.md
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/reporting/deterministic_rollout_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/reporting/deterministic_rollout_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/reporting/deterministic_rollout_viewer.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/reporting/rollout_distribution_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/web/distributions.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/reporting/deterministic_rollout_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/reporting/deterministic_rollout_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/reporting/deterministic_rollout_viewer.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/reporting/rollout_distribution_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/web/distributions.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/deterministic_rollout_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/deterministic_rollout_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/deterministic_rollout_viewer.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/rollout_distribution_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/rollout_distribution_viewer_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/web/distributions.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/web/viewer.js
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/REPORT.md
- reports/experiments/_lib/README.md
- code/experiments/_lib/build_index.py
- code/experiments/_lib/check_comparison.py
- code/experiments/_lib/check_family_views.py
- code/experiments/_lib/family_catalog.py
- code/experiments/_lib/family_view.css
- code/experiments/_lib/index_compare.js

## 2026-11-04T13:35:23.935355+09:00

원본 파일 직접 관찰: 18개 실행, 549개 코드·의존성 파일. 이전 commit: f408d42cd6bf9d10b63dda880a3b31e2376c7b1c.

추가 4 / 변경 2 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/artifacts/runs/rollout/reconsideration/pilot/300/code/reporting/rollout_reconsideration_report.py
- reports/experiments/zero-shot/results/rollout/reconsideration/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/reconsideration/pilot/300/STRATA.md
- conversations/01a1a468-0ed4-7750-978e-18011c5d8260.md
- evidence/experiments/zero-shot/artifacts/runs/rollout/reconsideration/pilot/600/metadata/status.json
- reports/experiments/zero-shot/results/rollout/reconsideration/pilot/overview/REPORT.md

## 2026-11-04T15:00:00.002351+09:00

원본 파일 직접 관찰: 18개 실행, 550개 코드·의존성 파일. 이전 commit: d8a407618466cc2767bcb4cd2fcad55f6a9b0af6.

추가 1 / 변경 3 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/artifacts/runs/rollout/reconsideration/pilot/600/code/reporting/rollout_reconsideration_report.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/reconsideration/pilot/600/metadata/status.json
- reports/experiments/zero-shot/results/rollout/reconsideration/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/reconsideration/pilot/600/STRATA.md

## 2026-11-04T15:30:43.191821+09:00

원본 파일 직접 관찰: 18개 실행, 556개 코드·의존성 파일. 이전 commit: 1eca87e7a0c5f84b789693904cfdd0f9088e1003.

추가 7 / 변경 17 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/a9520c1d4f0e6cfe8672e01ee86097bca6e3be4769356590f673b0053e83051f/fps_spatial_control.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/a9520c1d4f0e6cfe8672e01ee86097bca6e3be4769356590f673b0053e83051f/fps_spatial_report.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/a9520c1d4f0e6cfe8672e01ee86097bca6e3be4769356590f673b0053e83051f/fps_spatial_smoke.py
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/a9520c1d4f0e6cfe8672e01ee86097bca6e3be4769356590f673b0053e83051f/fps_spatial_supervisor.py
- reports/experiments/zero-shot/results/rollout/reconsideration/shared/NEXT_EXPERIMENT.md
- code/experiments/_lib/check_view_controls.py
- code/experiments/_lib/history_controls.js
- reports/experiments/zero-shot/README.md
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.css
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.js
- code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/fps_spatial_supervisor.py
- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metadata/status.json
- reports/experiments/_lib/README.md
- code/experiments/_lib/build_index.py
- code/experiments/_lib/check_comparison.py
- code/experiments/_lib/check_family_views.py
- code/experiments/_lib/experiment_theme.css
- code/experiments/_lib/family_catalog.py
- code/experiments/_lib/family_view.css
- code/experiments/_lib/family_view.js
- code/experiments/_lib/index_catalog.css
- code/experiments/_lib/index_compare.css
- code/experiments/_lib/index_compare.js
- conversations/01a19bb6-3014-7f63-b648-622dd1487d58.md

## 2026-11-04T17:49:36.419495+09:00

원본 파일 직접 관찰: 18개 실행, 573개 코드·의존성 파일. 이전 commit: eb49a98c49cba6f4b1da0fe1e5a06a65cccacc20.

추가 31 / 변경 50 / 현재 원본에서 사라짐 14. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/rollout_reconsideration_viewer.css
- code/experiments/zero-shot/_lib/rollout_reconsideration_viewer.js
- code/experiments/zero-shot/_lib/rollout_reconsideration_viewer_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/reconsideration/code/reporting/rollout_reconsideration_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/reconsideration/code/reporting/rollout_reconsideration_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/reconsideration/code/reporting/rollout_reconsideration_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/reconsideration/code/reporting/rollout_reconsideration_viewer_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/reconsideration/web/reconsideration.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/reconsideration/web/reconsideration.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/code/rollout_reconsideration.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/code/rollout_reconsideration_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/code/rollout_reconsideration_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/code/reporting/rollout_reconsideration_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/code/reporting/rollout_reconsideration_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/code/reporting/rollout_reconsideration_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/code/reporting/rollout_reconsideration_viewer_check.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/web/reconsideration.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/web/reconsideration.js
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/reconsideration/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/reconsideration/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/reconsideration/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/reconsideration/SPEC.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/reconsideration/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/overview/reconsideration/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/shared/reconsideration/NEXT_EXPERIMENT.md
- code/experiments/_lib/check_bookmark_refresh.py
- code/experiments/_lib/family_bookmarks.js
- code/experiments/_lib/family_view_test_utils.py
- code/experiments/_lib/nest_rollout_reconsideration.py
- reports/experiments/zero-shot/README.md
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.css
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.js
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.py
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer_check.py
- code/experiments/zero-shot/_lib/rollout_distribution_viewer.js
- code/experiments/zero-shot/_lib/rollout_distribution_viewer_check.py
- code/experiments/zero-shot/_lib/rollout_reconsideration.py
- code/experiments/zero-shot/_lib/rollout_reconsideration_report.py
- reports/experiments/zero-shot/artifacts/README.md
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/reporting/deterministic_rollout_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/reporting/deterministic_rollout_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/reporting/deterministic_rollout_viewer.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/reporting/rollout_distribution_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/web/distributions.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/reporting/deterministic_rollout_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/reporting/deterministic_rollout_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/reporting/deterministic_rollout_viewer.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/reporting/rollout_distribution_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/web/distributions.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/deterministic_rollout_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/deterministic_rollout_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/deterministic_rollout_viewer.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/rollout_distribution_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/web/distributions.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/web/viewer.js
- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metadata/status.json
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/REPORT.md
- reports/experiments/_lib/README.md
- code/experiments/_lib/build_index.py
- code/experiments/_lib/check_comparison.py
- code/experiments/_lib/check_family_views.py
- code/experiments/_lib/check_view_controls.py
- code/experiments/_lib/experiment_theme.css
- code/experiments/_lib/family_catalog.py
- code/experiments/_lib/family_view.css
- code/experiments/_lib/family_view.js
- code/experiments/_lib/history_controls.js
- code/experiments/_lib/index_catalog.css
- code/experiments/_lib/index_catalog.js
- code/experiments/_lib/index_compare.js
- code/experiments/_lib/pilot_catalog.py
- conversations/01a19bb6-3014-7f63-b648-622dd1487d58.md
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/reconsideration/pilot/300/code/reporting/rollout_reconsideration_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/reconsideration/pilot/600/code/rollout_reconsideration.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/reconsideration/pilot/600/code/rollout_reconsideration_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/reconsideration/pilot/600/code/rollout_reconsideration_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/reconsideration/pilot/600/code/reporting/rollout_reconsideration_report.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/reconsideration/pilot/600/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/reconsideration/pilot/600/metadata/status.json
- 원본 부재: reports/experiments/zero-shot/results/rollout/reconsideration/pilot/300/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/reconsideration/pilot/300/STRATA.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/reconsideration/pilot/600/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/reconsideration/pilot/600/SPEC.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/reconsideration/pilot/600/STRATA.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/reconsideration/pilot/overview/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/reconsideration/shared/NEXT_EXPERIMENT.md

## 2026-11-04T18:00:00.003322+09:00

원본 파일 직접 관찰: 18개 실행, 573개 코드·의존성 파일. 이전 commit: 8deb279fbd3caff8650d19b90e14e058b13205b0.

추가 0 / 변경 16 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.js
- code/experiments/zero-shot/_lib/rollout_reconsideration_viewer.js
- code/experiments/zero-shot/_lib/rollout_reconsideration_viewer_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/reporting/deterministic_rollout_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/reconsideration/code/reporting/rollout_reconsideration_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/reconsideration/code/reporting/rollout_reconsideration_viewer_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/reconsideration/web/reconsideration.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/code/reporting/deterministic_rollout_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/code/reporting/rollout_reconsideration_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/code/reporting/rollout_reconsideration_viewer_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/web/reconsideration.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/reporting/deterministic_rollout_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/web/viewer.js
- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metadata/status.json

## 2026-11-04T20:25:10.080244+09:00

원본 파일 직접 관찰: 18개 실행, 573개 코드·의존성 파일. 이전 commit: bfd9f016e05840b58f697b850452c8be245a2215.

추가 1 / 변경 4 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- conversations/01a1a53c-e6a1-7181-b338-d38607a7b02b.md
- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metadata/status.json
- code/experiments/_lib/check_view_controls.py
- code/experiments/_lib/family_view.js
- code/experiments/_lib/serve_index.py

## 2026-11-04T21:00:00.004471+09:00

원본 파일 직접 관찰: 18개 실행, 573개 코드·의존성 파일. 이전 commit: 0d324b533f8fe89edd7484a43c8d530bc3e38ad6.

추가 0 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metadata/status.json

## 2026-11-05T00:00:00.001308+09:00

원본 파일 직접 관찰: 18개 실행, 573개 코드·의존성 파일. 이전 commit: 93f91296a51f40a7687928710e3c310112a7eccb.

추가 0 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metadata/status.json

## 2026-11-05T02:08:03.461123+09:00

원본 파일 직접 관찰: 18개 실행, 575개 코드·의존성 파일. 이전 commit: 5953f6c089781c50ba7d383db6aca47582ab8704.

추가 2 / 변경 2 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/event_tree_core.py
- code/experiments/zero-shot/_lib/event_tree_runtime.py
- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metadata/status.json
- conversations/01a19bb6-3014-7f63-b648-622dd1487d58.md

## 2026-11-05T09:00:00.000323+09:00

원본 파일 직접 관찰: 18개 실행, 583개 코드·의존성 파일. 이전 commit: 8ba9a3b1342d4e35a6fbdd5eb27dc1600fa9956c.

추가 19 / 변경 5 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/event_tree_check.py
- code/experiments/zero-shot/_lib/event_tree_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/300/code/reporting/event_tree_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/600/code/reporting/event_tree_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/code/event_tree_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/code/event_tree_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/code/event_tree_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/code/event_tree_runtime.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/metadata/status.json
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/300/STRATA.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/600/STRATA.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/SPEC.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/overview/REPORT.md
- evidence/experiments/_shared/browser_runtime/manifest.json
- reports/experiments/_shared/browser_runtime/system/usr/share/doc/fonts-dejavu-core/README.md
- reports/experiments/zero-shot/README.md
- code/experiments/zero-shot/_lib/event_tree_core.py
- code/experiments/zero-shot/_lib/event_tree_runtime.py
- reports/experiments/zero-shot/artifacts/README.md
- code/experiments/_lib/family_catalog.py

## 2026-11-05T12:00:00.001224+09:00

원본 파일 직접 관찰: 18개 실행, 583개 코드·의존성 파일. 이전 commit: b87ffdcf2c7b49ef62e0df11e814dd49804f9a78.

추가 0 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/metadata/status.json

## 2026-11-05T13:27:56.072984+09:00

원본 파일 직접 관찰: 18개 실행, 586개 코드·의존성 파일. 이전 commit: 86fd29c2f18e958605705c2e49124223c3287c9c.

추가 5 / 변경 9 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/event_tree_failure_analysis.py
- code/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/code/reporting/event_tree_failure_analysis.py
- code/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/code/reporting/event_tree_report.py
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/FINDINGS.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/STRATA.md
- code/experiments/zero-shot/_lib/event_tree_check.py
- code/experiments/zero-shot/_lib/event_tree_report.py
- code/experiments/zero-shot/_lib/event_tree_runtime.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metadata/status.json
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/REPORT.md
- conversations/01a19bb6-3014-7f63-b648-622dd1487d58.md

## 2026-11-05T15:00:00.002367+09:00

원본 파일 직접 관찰: 18개 실행, 586개 코드·의존성 파일. 이전 commit: d686698b35d4bdf5f5d2022b6de4f3784913811c.

추가 0 / 변경 2 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/event_tree_report.py
- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metadata/status.json

## 2026-11-05T17:09:24.870572+09:00

원본 파일 직접 관찰: 18개 실행, 591개 코드·의존성 파일. 이전 commit: 936ac6da4661160b15d450447fb51ededad1f21a.

추가 12 / 변경 27 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/check_fps_family_view.py
- code/experiments/zero-shot/_lib/rollout_method_docs.py
- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metrics/summary.csv
- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metrics/summary.json
- reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/AXES.md
- reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/REPORT.md
- reports/experiments/_shared/math_renderer/README.md
- code/experiments/_shared/math_renderer/katex/LICENSE
- code/experiments/_shared/math_renderer/katex/katex.min.css
- code/experiments/_shared/math_renderer/katex/katex.min.js
- evidence/experiments/_shared/math_renderer/katex/manifest.json
- evidence/backbones/manifests/qwen2_vl_download.json
- code/experiments/zero-shot/_lib/conditional_rollout_budget.py
- code/experiments/zero-shot/_lib/deterministic_rollout300_report.py
- code/experiments/zero-shot/_lib/event_tree_report.py
- code/experiments/zero-shot/_lib/rollout_reconsideration_report.py
- code/experiments/zero-shot/_lib/timelens_rollout_report.py
- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metadata/status.json
- reports/experiments/zero-shot/results/rollout/conditional_budget/pilot/30/REPORT.md
- reports/experiments/zero-shot/results/rollout/conditional_budget/pilot/30/SPEC.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/SPEC.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/reconsideration/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/reconsideration/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/reconsideration/SPEC.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/SPEC.md
- reports/experiments/zero-shot/results/rollout/stochastic/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/overview/REPORT.md
- code/experiments/_lib/family_catalog.py
- code/experiments/_lib/family_view.css
- code/experiments/_lib/family_view.js
- code/experiments/_lib/result_layout.py
- evidence/backbones/manifests/registry.json
- conversations/01a19bb6-3014-7f63-b648-622dd1487d58.md

## 2026-11-05T18:00:00.000942+09:00

원본 파일 직접 관찰: 18개 실행, 592개 코드·의존성 파일. 이전 commit: d441acf70452a9f275b788d47c6bce4918d7f0fb.

추가 10 / 변경 4 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/deterministic_oracle_diversity.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/oracle_diversity/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/oracle_diversity/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/oracle_diversity/metrics/summary.json
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/oracle_diversity/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/oracle_diversity/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/oracle_diversity/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/oracle_diversity/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/oracle_diversity/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/oracle_diversity/STRATA.md
- code/experiments/zero-shot/_lib/deterministic_rollout300_report.py
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/REPORT.md

## 2026-11-05T20:12:48.368276+09:00

원본 파일 직접 관찰: 18개 실행, 606개 코드·의존성 파일. 이전 commit: 57c4edb0c562cb722b8f1dcc51a0517927ac6035.

추가 19 / 변경 19 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/rollout_reconsideration_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/code/rollout_method_docs.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/code/rollout_reconsideration.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/code/rollout_reconsideration_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/code/rollout_reconsideration_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/code/rollout_reconsideration_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/code/rollout_reconsideration_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/code/rollout_reconsideration_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/code/reporting/rollout_reconsideration_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/code/reporting/rollout_reconsideration_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/code/reporting/rollout_reconsideration_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/code/reporting/rollout_reconsideration_viewer_check.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/web/reconsideration.css
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/web/reconsideration.js
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/reconsideration/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/reconsideration/SPEC.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/reconsideration/STRATA.md
- code/experiments/zero-shot/_lib/deterministic_oracle_diversity.py
- code/experiments/zero-shot/_lib/rollout_method_docs.py
- code/experiments/zero-shot/_lib/rollout_reconsideration.py
- code/experiments/zero-shot/_lib/rollout_reconsideration_check.py
- code/experiments/zero-shot/_lib/rollout_reconsideration_report.py
- reports/experiments/zero-shot/artifacts/README.md
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/reconsideration/code/reporting/rollout_reconsideration_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/code/reporting/rollout_reconsideration_report.py
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/oracle_diversity/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/oracle_diversity/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/reconsideration/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/oracle_diversity/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/oracle_diversity/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/reconsideration/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/reconsideration/SPEC.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/oracle_diversity/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/oracle_diversity/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/overview/reconsideration/REPORT.md
- conversations/01a19bb6-3014-7f63-b648-622dd1487d58.md

## 2026-11-06T00:00:00.001284+09:00

원본 파일 직접 관찰: 18개 실행, 607개 코드·의존성 파일. 이전 commit: 9e9f2683e5e8624096932246653eae6cdb2ac4e0.

추가 4 / 변경 12 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/rollout_boundary_clipping.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/boundary_clipping/summary.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/boundary_clipping/summary.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/boundary_clipping/summary.json
- code/experiments/zero-shot/_lib/deterministic_oracle_diversity.py
- code/experiments/zero-shot/_lib/deterministic_rollout300_report.py
- code/experiments/zero-shot/_lib/rollout_reconsideration_report.py
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/oracle_diversity/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/reconsideration/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/oracle_diversity/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/reconsideration/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/oracle_diversity/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/reconsideration/REPORT.md

## 2026-11-06T17:01:35.503378+09:00

원본 파일 직접 관찰: 18개 실행, 607개 코드·의존성 파일. 이전 commit: 9d27d72af46f5db4a6d9dc77b8c0283618e436a9.

추가 1 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-06T17:43:00.401668+09:00

원본 파일 직접 관찰: 18개 실행, 622개 코드·의존성 파일. 이전 commit: 3e6a16962a9c90bc3678d026aa8c24549cdbc75c.

추가 22 / 변경 2 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/temporal_mode_check.py
- code/experiments/zero-shot/_lib/temporal_mode_core.py
- code/experiments/zero-shot/_lib/temporal_mode_report.py
- code/experiments/zero-shot/_lib/temporal_mode_runtime.py
- code/experiments/zero-shot/_lib/temporal_mode_smoke.py
- code/experiments/zero-shot/_lib/temporal_mode_view_check.py
- code/experiments/zero-shot/_lib/temporal_mode_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_smoke.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_view_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/web/viewer.js
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/SPEC.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/overview/REPORT.md
- reports/experiments/zero-shot/artifacts/README.md
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-06T18:00:00.002343+09:00

원본 파일 직접 관찰: 18개 실행, 622개 코드·의존성 파일. 이전 commit: a66f1dc8700f50eb2a2e01c89cb02cf9fc173209.

추가 0 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/metadata/status.json

## 2026-11-06T18:31:16.917350+09:00

원본 파일 직접 관찰: 18개 실행, 631개 코드·의존성 파일. 이전 commit: 4d039f0182c7a8ae9822eadf26438f85bcdd63e3.

추가 9 / 변경 7 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/temporal_mode_parallel.py
- code/experiments/zero-shot/_lib/temporal_mode_parallel_check.py
- code/experiments/zero-shot/_lib/temporal_mode_scope.py
- code/experiments/zero-shot/_lib/temporal_mode_scope_report.py
- code/experiments/zero-shot/_lib/temporal_mode_switch.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_parallel.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_parallel_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_scope.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_scope_report.py
- reports/experiments/zero-shot/artifacts/README.md
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/web/viewer.js
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/SPEC.md
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-06T19:13:34.881447+09:00

원본 파일 직접 관찰: 18개 실행, 631개 코드·의존성 파일. 이전 commit: c17b20b1e4f96ee18099bfa6cc4f3de14a003012.

추가 0 / 변경 2 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/metadata/status.json
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-06T20:06:07.268898+09:00

원본 파일 직접 관찰: 18개 실행, 644개 코드·의존성 파일. 이전 commit: 90582dad5cef8cb6bca223b39bd9951d423b0db0.

추가 19 / 변경 5 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/temporal_mode_capped_check.py
- code/experiments/zero-shot/_lib/temporal_mode_capped_core.py
- code/experiments/zero-shot/_lib/temporal_mode_capped_report.py
- code/experiments/zero-shot/_lib/temporal_mode_capped_runtime.py
- code/experiments/zero-shot/_lib/temporal_mode_capped_smoke.py
- code/experiments/zero-shot/_lib/temporal_mode_capped_view_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_smoke.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_view_check.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/web/viewer.js
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/SPEC.md
- reports/experiments/zero-shot/artifacts/README.md
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/metadata/status.json
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/REPORT.md
- code/experiments/_lib/family_catalog.py
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-06T20:47:31.863588+09:00

원본 파일 직접 관찰: 18개 실행, 654개 코드·의존성 파일. 이전 commit: 49bc8024cdccc7061910975ebc7735b9447ec748.

추가 10 / 변경 8 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/temporal_mode_capped_cost.py
- code/experiments/zero-shot/_lib/temporal_mode_capped_cost_check.py
- code/experiments/zero-shot/_lib/temporal_mode_capped_cost_report.py
- code/experiments/zero-shot/_lib/temporal_mode_capped_cost_runtime.py
- code/experiments/zero-shot/_lib/temporal_mode_capped_cost_smoke.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_cost.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_cost_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_cost_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_cost_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_cost_smoke.py
- reports/experiments/zero-shot/README.md
- reports/experiments/zero-shot/artifacts/README.md
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/web/viewer.js
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/SPEC.md
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-06T21:00:00.001291+09:00

원본 파일 직접 관찰: 18개 실행, 654개 코드·의존성 파일. 이전 commit: cc766456e491109588c2afc75266f945a9db88ac.

추가 0 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/status.json

## 2026-11-06T23:59:43.302798+09:00

원본 파일 직접 관찰: 18개 실행, 666개 코드·의존성 파일. 이전 commit: d343d7a380553f3db8e25025be803cac62e35184.

추가 12 / 변경 8 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/temporal_mode_mps_benchmark.py
- code/experiments/zero-shot/_lib/temporal_mode_mps_check.py
- code/experiments/zero-shot/_lib/temporal_mode_prefix_cache.py
- code/experiments/zero-shot/_lib/temporal_mode_prefix_cache_check.py
- code/experiments/zero-shot/_lib/temporal_mode_prefix_cache_report.py
- code/experiments/zero-shot/_lib/temporal_mode_prefix_cache_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_mps_benchmark.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_mps_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_prefix_cache.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_prefix_cache_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_prefix_cache_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_prefix_cache_runtime.py
- reports/experiments/zero-shot/README.md
- reports/experiments/zero-shot/artifacts/README.md
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/web/viewer.js
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/SPEC.md
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-07T00:00:00.001136+09:00

원본 파일 직접 관찰: 18개 실행, 666개 코드·의존성 파일. 이전 commit: 822d24fb77f326de833d79cf8d3c0a4d8e32c3fc.

추가 0 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/status.json

## 2026-11-07T00:57:11.530197+09:00

원본 파일 직접 관찰: 18개 실행, 666개 코드·의존성 파일. 이전 commit: 2cdb9edcbede45d4ea394797c1d1d0ba30d38422.

추가 0 / 변경 4 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metrics/summary.json
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/REPORT.md
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-07T03:29:20.132248+09:00

원본 파일 직접 관찰: 18개 실행, 666개 코드·의존성 파일. 이전 commit: f539663f26cd34906285450551099dee0d15ebd3.

추가 0 / 변경 7 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/temporal_mode_prefix_cache_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_prefix_cache_report.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metrics/summary.json
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/SPEC.md
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-07T04:16:10.873379+09:00

원본 파일 직접 관찰: 18개 실행, 671개 코드·의존성 파일. 이전 commit: 7754427eecee565d2ddc4e49e052ea20eb20bcbe.

추가 5 / 변경 6 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/temporal_mode_ground_truth.js
- code/experiments/zero-shot/_lib/temporal_mode_ground_truth_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_ground_truth.js
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_ground_truth_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/web/ground_truth.js
- code/experiments/zero-shot/_lib/temporal_mode_prefix_cache_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_prefix_cache_report.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metrics/summary.json
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/REPORT.md
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-07T05:09:50.155183+09:00

원본 파일 직접 관찰: 18개 실행, 683개 코드·의존성 파일. 이전 commit: e9540ca157637755f8d7e69097e4be65313bd540.

추가 12 / 변경 6 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/temporal_mode_continue_pilot.py
- code/experiments/zero-shot/_lib/temporal_mode_cumulative_check.py
- code/experiments/zero-shot/_lib/temporal_mode_cumulative_report.py
- code/experiments/zero-shot/_lib/temporal_mode_cumulative_runtime.py
- code/experiments/zero-shot/_lib/temporal_mode_cumulative_scope.py
- code/experiments/zero-shot/_lib/temporal_mode_cumulative_view_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_continue_pilot.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_cumulative_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_cumulative_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_cumulative_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_cumulative_scope.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_cumulative_view_check.py
- reports/experiments/zero-shot/README.md
- reports/experiments/zero-shot/artifacts/README.md
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metrics/summary.json
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/REPORT.md
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-07T09:00:00.001103+09:00

원본 파일 직접 관찰: 18개 실행, 685개 코드·의존성 파일. 이전 commit: 9e0dd474bab7020b31f68905e69ccaca7bdab503.

추가 33 / 변경 4 / 현재 원본에서 사라짐 27. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_cost.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_cost_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_cost_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_cost_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_cost_smoke.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_smoke.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_view_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_continue_pilot.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_scope.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_view_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_ground_truth.js
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_ground_truth_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_mps_benchmark.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_mps_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_prefix_cache.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_prefix_cache_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_prefix_cache_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_prefix_cache_runtime.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/web/ground_truth.js
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/web/viewer.js
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/SPEC.md
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/web/viewer.js
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/REPORT.md
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_core.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_cost.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_cost_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_cost_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_cost_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_cost_smoke.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_smoke.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_capped_view_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_continue_pilot.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_cumulative_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_cumulative_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_cumulative_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_cumulative_scope.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_cumulative_view_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_ground_truth.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_ground_truth_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_mps_benchmark.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_mps_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_prefix_cache.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_prefix_cache_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_prefix_cache_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/code/temporal_mode_prefix_cache_runtime.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/manifest.json

## 2026-11-07T17:53:08.765130+09:00

원본 파일 직접 관찰: 18개 실행, 687개 코드·의존성 파일. 이전 commit: 3ab89e3c5c3f3de9e4bd5e77ef8fdbefe3503bb9.

추가 7 / 변경 21 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/web/ground_truth.js
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/web/viewer.js
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/300/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/300/capped_rollouts/SPEC.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/overview/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/README.md
- code/experiments/zero-shot/_lib/temporal_mode_continue_pilot.py
- code/experiments/zero-shot/_lib/temporal_mode_cumulative_check.py
- code/experiments/zero-shot/_lib/temporal_mode_cumulative_report.py
- code/experiments/zero-shot/_lib/temporal_mode_cumulative_runtime.py
- code/experiments/zero-shot/_lib/temporal_mode_cumulative_scope.py
- code/experiments/zero-shot/_lib/temporal_mode_cumulative_view_check.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_continue_pilot.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_scope.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_view_check.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metrics/summary.json
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/SPEC.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/SPEC.md
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-07T18:00:00.000660+09:00

원본 파일 직접 관찰: 18개 실행, 687개 코드·의존성 파일. 이전 commit: 4142575564b73cce0955c211cdb1951dc3f58d3b.

추가 0 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metadata/status.json

## 2026-11-07T18:57:08.497879+09:00

원본 파일 직접 관찰: 18개 실행, 687개 코드·의존성 파일. 이전 commit: 911a3ca45996bdf6ed106469c38044e74f790d96.

추가 1 / 변경 8 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- reports/experiments/zero-shot/results/rollout/temporal_mode_search/shared/design_principles/REPORT.md
- reports/experiments/zero-shot/README.md
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metrics/summary.json
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/overview/capped_rollouts/REPORT.md
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-07T21:00:00.000270+09:00

원본 파일 직접 관찰: 18개 실행, 687개 코드·의존성 파일. 이전 commit: be07719c5e39da564e13a2a4551f40fc05c5c53b.

추가 0 / 변경 6 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metrics/summary.json
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/overview/capped_rollouts/REPORT.md

## 2026-11-08T00:00:00.002815+09:00

원본 파일 직접 관찰: 18개 실행, 687개 코드·의존성 파일. 이전 commit: 9c23b9d301ffa53a6c8cfdda81c382894ab39ef8.

추가 0 / 변경 6 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metrics/summary.json
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/overview/capped_rollouts/REPORT.md

## 2026-11-08T02:32:02.050208+09:00

원본 파일 직접 관찰: 18개 실행, 698개 코드·의존성 파일. 이전 commit: 07b6c8ce9ef50657788b9b5f2f822c76ebc1f40a.

추가 11 / 변경 16 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/temporal_mode_case_presentation.py
- code/experiments/zero-shot/_lib/temporal_mode_case_view_check.py
- code/experiments/zero-shot/_lib/temporal_mode_case_viewer.css
- code/experiments/zero-shot/_lib/temporal_mode_case_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/web/case_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/web/case_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_case_presentation.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_case_view_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_case_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_case_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/web/case_viewer.css
- code/experiments/zero-shot/_lib/temporal_mode_cumulative_report.py
- code/experiments/zero-shot/_lib/temporal_mode_ground_truth.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/web/ground_truth.js
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/web/ground_truth.js
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_ground_truth.js
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/web/ground_truth.js
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/web/viewer.js
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/300/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/shared/design_principles/REPORT.md
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-08T05:14:15.909194+09:00

원본 파일 직접 관찰: 18개 실행, 698개 코드·의존성 파일. 이전 commit: 81ceabdc6a8770ad416e849d6d778e7affed76ea.

추가 0 / 변경 27 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/temporal_mode_case_presentation.py
- code/experiments/zero-shot/_lib/temporal_mode_case_view_check.py
- code/experiments/zero-shot/_lib/temporal_mode_case_viewer.css
- code/experiments/zero-shot/_lib/temporal_mode_case_viewer.js
- code/experiments/zero-shot/_lib/temporal_mode_cumulative_report.py
- code/experiments/zero-shot/_lib/temporal_mode_cumulative_view_check.py
- code/experiments/zero-shot/_lib/temporal_mode_ground_truth.js
- code/experiments/zero-shot/_lib/temporal_mode_prefix_cache_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/web/case_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/web/ground_truth.js
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/web/case_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/web/ground_truth.js
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/web/case_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/web/ground_truth.js
- code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/web/viewer.js
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/300/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/300/capped_rollouts/SPEC.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/SPEC.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/SPEC.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/overview/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/shared/design_principles/REPORT.md
- code/experiments/_lib/build_index.py
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-09T02:42:29.182581+09:00

원본 파일 직접 관찰: 18개 실행, 719개 코드·의존성 파일. 이전 commit: 487d4b6d308cbfd66eb7ba9fccf91beaf2254003.

추가 29 / 변경 3 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/interval_distribution_check.py
- code/experiments/zero-shot/_lib/interval_distribution_core.py
- code/experiments/zero-shot/_lib/interval_distribution_launch.py
- code/experiments/zero-shot/_lib/interval_distribution_prepare.py
- code/experiments/zero-shot/_lib/interval_distribution_report.py
- code/experiments/zero-shot/_lib/interval_distribution_runtime.py
- code/experiments/zero-shot/_lib/interval_distribution_semantic.py
- code/experiments/zero-shot/_lib/interval_distribution_verify.py
- code/experiments/zero-shot/_lib/interval_distribution_view_check.py
- code/experiments/zero-shot/_lib/interval_distribution_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/300/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_launch.py
- code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_prepare.py
- code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_semantic.py
- code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_verify.py
- code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_view_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/web/summary.json
- code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/web/viewer.js
- reports/experiments/zero-shot/results/rollout/interval_distribution/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/interval_distribution/pilot/300/SPEC.md
- reports/experiments/zero-shot/results/rollout/interval_distribution/pilot/overview/REPORT.md
- reports/experiments/zero-shot/README.md
- reports/experiments/zero-shot/artifacts/README.md
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-09T06:06:24.528536+09:00

원본 파일 직접 관찰: 18개 실행, 732개 코드·의존성 파일. 이전 commit: e7ae862df4d3804e26f144354adf405de15f961f.

추가 46 / 변경 3 / 현재 원본에서 사라짐 29. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/path_mass_core.py
- code/experiments/zero-shot/_lib/path_mass_inputs.py
- code/experiments/zero-shot/_lib/path_mass_report.py
- code/experiments/zero-shot/_lib/path_mass_runtime.py
- code/experiments/zero-shot/_lib/path_mass_validate.py
- code/experiments/zero-shot/_lib/path_mass_viewer.js
- code/experiments/zero-shot/_lib/probability_budget_backend.py
- code/experiments/zero-shot/_lib/probability_budget_checks.py
- code/experiments/zero-shot/_lib/probability_budget_core.py
- code/experiments/zero-shot/_lib/probability_budget_inputs.py
- code/experiments/zero-shot/_lib/probability_budget_manage.py
- code/experiments/zero-shot/_lib/probability_budget_report.py
- code/experiments/zero-shot/_lib/probability_budget_runtime.py
- code/experiments/zero-shot/_lib/probability_budget_search.py
- code/experiments/zero-shot/_lib/probability_budget_view_check.py
- code/experiments/zero-shot/_lib/probability_budget_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/code/path_mass_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/code/path_mass_inputs.py
- code/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/code/path_mass_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/code/path_mass_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/code/path_mass_validate.py
- code/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/code/path_mass_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/web/viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/300/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_backend.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_checks.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_inputs.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_manage.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_search.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_view_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/web/viewer.js
- reports/experiments/zero-shot/results/rollout/path_mass_constraints/pilot/3/REPORT.md
- reports/experiments/zero-shot/results/rollout/path_mass_constraints/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/SPEC.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/overview/REPORT.md
- reports/experiments/zero-shot/README.md
- reports/experiments/zero-shot/artifacts/README.md
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md
- 원본 부재: code/experiments/zero-shot/_lib/interval_distribution_check.py
- 원본 부재: code/experiments/zero-shot/_lib/interval_distribution_core.py
- 원본 부재: code/experiments/zero-shot/_lib/interval_distribution_launch.py
- 원본 부재: code/experiments/zero-shot/_lib/interval_distribution_prepare.py
- 원본 부재: code/experiments/zero-shot/_lib/interval_distribution_report.py
- 원본 부재: code/experiments/zero-shot/_lib/interval_distribution_runtime.py
- 원본 부재: code/experiments/zero-shot/_lib/interval_distribution_semantic.py
- 원본 부재: code/experiments/zero-shot/_lib/interval_distribution_verify.py
- 원본 부재: code/experiments/zero-shot/_lib/interval_distribution_view_check.py
- 원본 부재: code/experiments/zero-shot/_lib/interval_distribution_viewer.js
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/300/metadata/status.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_core.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_launch.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_prepare.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_semantic.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_verify.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_view_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/code/interval_distribution_viewer.js
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/metadata/manifest.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/web/summary.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/interval_distribution/pilot/900/web/viewer.js
- 원본 부재: reports/experiments/zero-shot/results/rollout/interval_distribution/pilot/300/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/interval_distribution/pilot/300/SPEC.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/interval_distribution/pilot/overview/REPORT.md

## 2026-11-09T09:00:00.002266+09:00

원본 파일 직접 관찰: 18개 실행, 732개 코드·의존성 파일. 이전 commit: ec0bfd2cde688906c654c6b73a1274ce27dec2a6.

추가 0 / 변경 3 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/300/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/status.json
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/REPORT.md

## 2026-11-09T11:30:51.211277+09:00

원본 파일 직접 관찰: 18개 실행, 740개 코드·의존성 파일. 이전 commit: 358f3d97d61e9288bee2c5490849b1d38802a951.

추가 8 / 변경 16 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/probability_budget_capture.py
- code/experiments/zero-shot/_lib/probability_budget_recording_handoff.py
- code/experiments/zero-shot/_lib/probability_budget_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_capture.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_recording_handoff.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/validation/search_before_recording.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/web/viewer.css
- code/experiments/zero-shot/_lib/probability_budget_report.py
- code/experiments/zero-shot/_lib/probability_budget_runtime.py
- code/experiments/zero-shot/_lib/probability_budget_search.py
- code/experiments/zero-shot/_lib/probability_budget_view_check.py
- code/experiments/zero-shot/_lib/probability_budget_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/300/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_search.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_view_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/web/viewer.js
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/REPORT.md
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-09T12:00:00.002277+09:00

원본 파일 직접 관찰: 18개 실행, 740개 코드·의존성 파일. 이전 commit: bed7c977f1fc0a4b973d1ddee530ea2510b5f525.

추가 0 / 변경 3 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/300/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/status.json
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/REPORT.md

## 2026-11-09T15:00:00.001307+09:00

원본 파일 직접 관찰: 18개 실행, 740개 코드·의존성 파일. 이전 commit: 206978979ef24134d721979889ca58ffbbbc84f4.

추가 2 / 변경 4 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/SPEC.md
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/300/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/status.json
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/overview/REPORT.md

## 2026-11-09T18:00:00.001301+09:00

원본 파일 직접 관찰: 18개 실행, 740개 코드·의존성 파일. 이전 commit: 6ca23fbad0a7d0acf0bc33031502b252b0e40247.

추가 0 / 변경 5 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/300/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/status.json
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/overview/REPORT.md

## 2026-11-09T21:00:00.000876+09:00

원본 파일 직접 관찰: 18개 실행, 730개 코드·의존성 파일. 이전 commit: fc331427a0788ab41bb8136fdb6e9805daa4f42c.

추가 4 / 변경 17 / 현재 원본에서 사라짐 18. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/probability_completion_core.py
- code/experiments/zero-shot/_lib/probability_completion_models.py
- code/experiments/zero-shot/_lib/probability_completion_runtime.py
- conversations/01a1b790-f2cb-7ce0-a157-efb9097a01e1.md
- reports/experiments/zero-shot/README.md
- code/experiments/zero-shot/_lib/probability_budget_report.py
- code/experiments/zero-shot/_lib/probability_budget_viewer.js
- reports/experiments/zero-shot/artifacts/README.md
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/300/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/web/viewer.js
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/SPEC.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/SPEC.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/overview/REPORT.md
- code/experiments/_lib/build_index.py
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md
- 원본 부재: code/experiments/zero-shot/_lib/path_mass_core.py
- 원본 부재: code/experiments/zero-shot/_lib/path_mass_inputs.py
- 원본 부재: code/experiments/zero-shot/_lib/path_mass_report.py
- 원본 부재: code/experiments/zero-shot/_lib/path_mass_runtime.py
- 원본 부재: code/experiments/zero-shot/_lib/path_mass_validate.py
- 원본 부재: code/experiments/zero-shot/_lib/path_mass_viewer.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/code/path_mass_core.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/code/path_mass_inputs.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/code/path_mass_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/code/path_mass_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/code/path_mass_validate.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/code/path_mass_viewer.js
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/metadata/manifest.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/metadata/status.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/path_mass_constraints/pilot/3/web/viewer.js
- 원본 부재: reports/experiments/zero-shot/results/rollout/path_mass_constraints/pilot/3/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/path_mass_constraints/pilot/overview/REPORT.md

## 2026-11-10T00:00:00.000316+09:00

원본 파일 직접 관찰: 18개 실행, 745개 코드·의존성 파일. 이전 commit: 8bceb0326735478aab4d706183a0f16721f30c5b.

추가 20 / 변경 18 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/probability_completion_manage.py
- code/experiments/zero-shot/_lib/probability_completion_report.py
- code/experiments/zero-shot/_lib/probability_completion_view_check.py
- code/experiments/zero-shot/_lib/probability_completion_viewer.css
- code/experiments/zero-shot/_lib/probability_completion_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_manage.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_models.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_view_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/web/viewer.js
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/end_to_end/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/end_to_end/SPEC.md
- reports/experiments/zero-shot/README.md
- code/experiments/zero-shot/_lib/probability_budget_report.py
- code/experiments/zero-shot/_lib/probability_budget_viewer.js
- code/experiments/zero-shot/_lib/probability_completion_models.py
- code/experiments/zero-shot/_lib/probability_completion_runtime.py
- reports/experiments/zero-shot/artifacts/README.md
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/300/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/web/viewer.js
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/SPEC.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/SPEC.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/overview/REPORT.md
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-10T00:46:34.383952+09:00

원본 파일 직접 관찰: 18개 실행, 745개 코드·의존성 파일. 이전 commit: c7e48ad62d7f502ea3982e219ebc672759d3268f.

추가 0 / 변경 20 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/probability_completion_core.py
- code/experiments/zero-shot/_lib/probability_completion_models.py
- code/experiments/zero-shot/_lib/probability_completion_report.py
- code/experiments/zero-shot/_lib/probability_completion_runtime.py
- code/experiments/zero-shot/_lib/probability_completion_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/300/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_models.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/web/viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/status.json
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/end_to_end/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/end_to_end/SPEC.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/overview/REPORT.md
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-10T09:00:00.004296+09:00

원본 파일 직접 관찰: 18개 실행, 745개 코드·의존성 파일. 이전 commit: a7f8f22b13160d9c30f5dc98adec0a44ae3d0024.

추가 2 / 변경 6 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/SPEC.md
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/300/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/status.json
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/end_to_end/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/overview/REPORT.md

## 2026-11-10T12:00:00.001288+09:00

원본 파일 직접 관찰: 18개 실행, 745개 코드·의존성 파일. 이전 commit: b42acfc5de78c0fd553c9fa8b8e77657c66a4b0c.

추가 0 / 변경 2 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/status.json
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/REPORT.md

## 2026-11-10T13:14:24.927025+09:00

원본 파일 직접 관찰: 18개 실행, 745개 코드·의존성 파일. 이전 commit: 0fd3195d636fd833de0f74572b6483d66839dffe.

추가 0 / 변경 7 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/probability_completion_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_report.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/status.json
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/end_to_end/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/REPORT.md
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-10T15:00:00.004726+09:00

원본 파일 직접 관찰: 18개 실행, 745개 코드·의존성 파일. 이전 commit: 84b5c0b0b58f7d8f449b1a695e7b3653efdd7a65.

추가 0 / 변경 2 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/status.json
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/REPORT.md

## 2026-11-10T17:08:47.486511+09:00

원본 파일 직접 관찰: 18개 실행, 749개 코드·의존성 파일. 이전 commit: ea23ed6a36b6076db0856fd541d7970662b0aa2c.

추가 45 / 변경 49 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/probability_compute_appendix.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/300/compute_cost/statistics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/compute_cost/statistics/summary.json
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_compute_appendix.py
- reports/experiments/zero-shot/results/baseline/all_zeroshot/overview/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/conditional_budget/pilot/30/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/oracle_diversity/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/reconsideration/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/oracle_diversity/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/reconsideration/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/oracle_diversity/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/reconsideration/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/APPENDIX_COMPUTE.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/end_to_end/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/APPENDIX_COMPUTE.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/stochastic/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/300/capped_rollouts/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/shared/design_principles/APPENDIX.md
- reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/span_head/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/APPENDIX.md
- reports/experiments/attention/results/token_attention/mtla/pilot/300/generation/head_analysis/APPENDIX.md
- reports/experiments/analysis/failure_mode_timestamp/failure_cases/results/failure_modes/input_settings/pilot/200/APPENDIX.md
- reports/experiments/similarity/results/compute_cost/embedding_vs_generation_16fps/pilot/300/APPENDIX.md
- reports/experiments/similarity/results/frame_query/cosine_2fps/full/9404/APPENDIX.md
- reports/experiments/similarity/results/frame_query/cosine_2fps/pilot/300/APPENDIX.md
- code/experiments/_lib/check_report_appendices.py
- code/experiments/_lib/report_appendices.py
- code/experiments/zero-shot/_lib/probability_budget_report.py
- code/experiments/zero-shot/_lib/probability_completion_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_report.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/manifest.json
- reports/experiments/zero-shot/results/baseline/all_zeroshot/overview/REPORT.md
- reports/experiments/zero-shot/results/rollout/conditional_budget/pilot/30/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/oracle_diversity/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/reconsideration/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/oracle_diversity/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/reconsideration/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/oracle_diversity/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/reconsideration/REPORT.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/end_to_end/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/REPORT.md
- reports/experiments/zero-shot/results/rollout/stochastic/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/300/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/shared/design_principles/REPORT.md
- reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/span_head/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/REPORT.md
- reports/experiments/attention/results/token_attention/mtla/pilot/300/generation/head_analysis/REPORT.md
- reports/experiments/analysis/failure_mode_timestamp/failure_cases/results/failure_modes/input_settings/pilot/200/REPORT.md
- reports/experiments/similarity/results/compute_cost/embedding_vs_generation_16fps/pilot/300/REPORT.md
- reports/experiments/similarity/results/frame_query/cosine_2fps/full/9404/REPORT.md
- reports/experiments/similarity/results/frame_query/cosine_2fps/pilot/300/REPORT.md
- reports/experiments/_lib/README.md
- code/experiments/_lib/build_index.py
- code/experiments/_lib/family_catalog.py
- code/experiments/_lib/family_view.js
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-10T18:00:00.004562+09:00

원본 파일 직접 관찰: 18개 실행, 749개 코드·의존성 파일. 이전 commit: 0f5331fec5dd50b54da022ca1d9f74dcc37f33e2.

추가 0 / 변경 3 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/status.json
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/REPORT.md

## 2026-11-10T19:41:58.329071+09:00

원본 파일 직접 관찰: 18개 실행, 744개 코드·의존성 파일. 이전 commit: 1600526368cafe4f9f9e572a5eaab1810380642c.

추가 1 / 변경 14 / 현재 원본에서 사라짐 16. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/rollout_cache.py
- reports/experiments/zero-shot/README.md
- code/experiments/zero-shot/_lib/deterministic_rollout300.py
- code/experiments/zero-shot/_lib/rollout_method_docs.py
- code/experiments/zero-shot/_lib/rollout_reconsideration.py
- code/experiments/zero-shot/_lib/rollout_token_distributions.py
- reports/experiments/zero-shot/artifacts/README.md
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/status.json
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/REPORT.md
- code/experiments/_lib/build_index.py
- code/experiments/_lib/family_catalog.py
- code/experiments/_lib/organize_completed_rollouts.py
- code/experiments/_lib/report_appendices.py
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md
- 원본 부재: code/experiments/zero-shot/_lib/conditional_rollout_analysis.py
- 원본 부재: code/experiments/zero-shot/_lib/conditional_rollout_budget.py
- 원본 부재: code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/conditional_rollout_budget.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/conditional_budget/pilot/30/code/conditional_rollout_analysis.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/conditional_budget/pilot/30/code/conditional_rollout_budget.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/conditional_budget/pilot/30/code/fps_spatial_control.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/conditional_budget/pilot/30/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/conditional_budget/pilot/30/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/conditional_budget/pilot/30/metrics/budget.csv
- 원본 부재: reports/experiments/zero-shot/results/rollout/conditional_budget/pilot/30/ANALYSIS.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/conditional_budget/pilot/30/APPENDIX.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/conditional_budget/pilot/30/NEXT_EXPERIMENT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/conditional_budget/pilot/30/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/conditional_budget/pilot/30/SPEC.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/conditional_budget/pilot/30/STRATA.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/conditional_budget/pilot/overview/REPORT.md

## 2026-11-10T21:00:00.002321+09:00

원본 파일 직접 관찰: 18개 실행, 744개 코드·의존성 파일. 이전 commit: 13c0b3367b790be5e049709e6c940f71ef3f6c0a.

추가 0 / 변경 3 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/status.json
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/REPORT.md

## 2026-11-11T00:00:00.004269+09:00

원본 파일 직접 관찰: 18개 실행, 744개 코드·의존성 파일. 이전 commit: 266ddc72da4fcbe92f0103e9b7378b2174b52c1c.

추가 0 / 변경 3 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/status.json
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/REPORT.md

## 2026-11-11T09:00:00.004628+09:00

원본 파일 직접 관찰: 18개 실행, 744개 코드·의존성 파일. 이전 commit: e167228bb56f02cc3cde2d972bf19e5cf5e8349d.

추가 0 / 변경 3 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/status.json
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/REPORT.md

## 2026-11-11T12:00:00.004284+09:00

원본 파일 직접 관찰: 18개 실행, 744개 코드·의존성 파일. 이전 commit: 542c88b9a28b64cdf524126f78694e3fe32d08b2.

추가 0 / 변경 5 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/compute_cost/statistics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/status.json
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/APPENDIX_COMPUTE.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/REPORT.md

## 2026-11-11T18:38:02.933370+09:00

원본 파일 직접 관찰: 18개 실행, 744개 코드·의존성 파일. 이전 commit: 790425e476960b4e206d1f34aca8da88af7b0293.

추가 0 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md

## 2026-11-11T19:26:04.795226+09:00

원본 파일 직접 관찰: 18개 실행, 744개 코드·의존성 파일. 이전 commit: 5c5eebce4ecdefe4fda73d6dbb6f98168d9763b8.

추가 1 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- conversations/01a1ca09-315f-7fe3-a6a1-d5da9cceb03c.md

## 2026-11-11T20:21:11.660038+09:00

원본 파일 직접 관찰: 18개 실행, 744개 코드·의존성 파일. 이전 commit: c138959a3ee6f17272a65e827d627c69f79d7cd2.

추가 1 / 변경 2 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- conversations/01a1ca28-fb9b-73d3-8293-5878047c938e.md
- conversations/01a1af6d-1894-79e1-9d9c-9a38a6397610.md
- conversations/01a1ca09-315f-7fe3-a6a1-d5da9cceb03c.md

## 2026-11-11T22:18:17.083406+09:00

원본 파일 직접 관찰: 18개 실행, 769개 코드·의존성 파일. 이전 commit: a3c83b065b8c65892895a8ed2304573424b8dc26.

추가 34 / 변경 3 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/check_shared_frame_alias.py
- code/experiments/zero-shot/_lib/deduplicate_selected_frames.py
- code/experiments/zero-shot/_lib/greedy_attribution_cache.py
- code/experiments/zero-shot/_lib/greedy_attribution_check.py
- code/experiments/zero-shot/_lib/greedy_attribution_core.py
- code/experiments/zero-shot/_lib/greedy_attribution_hooks.py
- code/experiments/zero-shot/_lib/greedy_attribution_manage.py
- code/experiments/zero-shot/_lib/greedy_attribution_messages.py
- code/experiments/zero-shot/_lib/greedy_attribution_report.py
- code/experiments/zero-shot/_lib/greedy_attribution_runtime.py
- code/experiments/zero-shot/_lib/greedy_attribution_viewer.css
- code/experiments/zero-shot/_lib/greedy_attribution_viewer.js
- code/experiments/zero-shot/_lib/validate_common_storage_cleanup.py
- evidence/experiments/zero-shot/artifacts/maintenance/common_storage_cleanup/summary.json
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_cache.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_hooks.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_manage.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_messages.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/web/viewer.js
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/overview/REPORT.md
- conversations/01a1caa6-29cd-7a50-a0b6-863ac4bfaaf2.md
- conversations/01a1caa6-bf85-7fd1-86e6-49d6a7cb90d6.md
- conversations/01a1caa6-e004-7bc0-ba47-bfb591c282b5.md
- reports/experiments/zero-shot/README.md
- code/experiments/zero-shot/_lib/shared_selected_frames.py
- reports/experiments/zero-shot/artifacts/README.md

## 2026-11-12T00:00:00.002985+09:00

원본 파일 직접 관찰: 18개 실행, 769개 코드·의존성 파일. 이전 commit: 9941be100803c22f3075dd0a70fef74ff387534d.

추가 0 / 변경 12 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/greedy_attribution_check.py
- code/experiments/zero-shot/_lib/greedy_attribution_messages.py
- code/experiments/zero-shot/_lib/greedy_attribution_runtime.py
- code/experiments/zero-shot/_lib/greedy_attribution_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_messages.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_viewer.css
- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/web/viewer.css
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/300/REPORT.md

## 2026-11-12T09:00:00.007575+09:00

원본 파일 직접 관찰: 18개 실행, 771개 코드·의존성 파일. 이전 commit: 4ede147dbd2307c953a62b422c0f1cca17f5acaf.

추가 2 / 변경 16 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/greedy_attribution_interpretation.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_interpretation.py
- code/experiments/zero-shot/_lib/greedy_attribution_check.py
- code/experiments/zero-shot/_lib/greedy_attribution_report.py
- code/experiments/zero-shot/_lib/greedy_attribution_runtime.py
- code/experiments/zero-shot/_lib/greedy_attribution_viewer.css
- code/experiments/zero-shot/_lib/greedy_attribution_viewer.js
- reports/experiments/zero-shot/artifacts/README.md
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/web/viewer.js
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/300/REPORT.md

## 2026-11-12T15:00:00.000355+09:00

원본 파일 직접 관찰: 18개 실행, 777개 코드·의존성 파일. 이전 commit: 1050e23e9244ff004890e50c0827e87fc58ad4c8.

추가 21 / 변경 11 / 현재 원본에서 사라짐 13. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/greedy_attribution_pixel_audit.py
- code/experiments/zero-shot/_lib/greedy_attribution_resume.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_cache.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_hooks.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_interpretation.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_manage.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_messages.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_pixel_audit.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_resume.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/web/viewer.js
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/600/REPORT.md
- code/experiments/zero-shot/_lib/greedy_attribution_check.py
- code/experiments/zero-shot/_lib/greedy_attribution_report.py
- code/experiments/zero-shot/_lib/greedy_attribution_runtime.py
- code/experiments/zero-shot/_lib/greedy_attribution_viewer.css
- code/experiments/zero-shot/_lib/greedy_attribution_viewer.js
- reports/experiments/zero-shot/artifacts/README.md
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/web/viewer.js
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/overview/REPORT.md
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_cache.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_core.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_hooks.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_interpretation.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_manage.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_messages.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/code/greedy_attribution_viewer.js
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/metadata/status.json

## 2026-11-12T18:00:00.001493+09:00

원본 파일 직접 관찰: 18개 실행, 777개 코드·의존성 파일. 이전 commit: bf600dd7dfd9c5cfa35dbabaf303ccd4c165369f.

추가 0 / 변경 15 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/greedy_attribution_check.py
- code/experiments/zero-shot/_lib/greedy_attribution_report.py
- code/experiments/zero-shot/_lib/greedy_attribution_viewer.css
- code/experiments/zero-shot/_lib/greedy_attribution_viewer.js
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/web/viewer.js
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/overview/REPORT.md

## 2026-11-12T21:00:00.000247+09:00

원본 파일 직접 관찰: 18개 실행, 777개 코드·의존성 파일. 이전 commit: 446ac1fa7bfec78a53f88239a3ad55666e12f010.

추가 0 / 변경 4 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/metadata/status.json
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/overview/REPORT.md

## 2026-11-13T00:00:00.004258+09:00

원본 파일 직접 관찰: 18개 실행, 779개 코드·의존성 파일. 이전 commit: 1d88c238766e29cb2ad2d64b0f77116b80613e7d.

추가 19 / 변경 4 / 현재 원본에서 사라짐 15. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_cache.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_hooks.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_interpretation.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_manage.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_messages.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_pixel_audit.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_resume.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/web/viewer.js
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/overview/REPORT.md
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_cache.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_core.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_hooks.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_interpretation.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_manage.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_messages.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_pixel_audit.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_resume.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/code/greedy_attribution_viewer.js
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/metadata/status.json

## 2026-11-13T09:00:00.000569+09:00

원본 파일 직접 관찰: 18개 실행, 779개 코드·의존성 파일. 이전 commit: 84b56f2100828d22d7dc1e1e12d94618f5e6d4cd.

추가 0 / 변경 4 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/metadata/status.json
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/overview/REPORT.md

## 2026-11-13T18:00:00.002346+09:00

원본 파일 직접 관찰: 18개 실행, 784개 코드·의존성 파일. 이전 commit: 5c1dc97561f5dcc97fecd5cd4f5dc83aff740a65.

추가 6 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/oracle_switch_core.py
- code/experiments/zero-shot/_lib/oracle_switch_report.py
- code/experiments/zero-shot/_lib/oracle_switch_runtime.py
- code/experiments/zero-shot/_lib/oracle_switch_select.py
- code/experiments/zero-shot/_lib/oracle_switch_visual.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/metadata/selection.json

## 2026-11-13T21:00:00.002428+09:00

원본 파일 직접 관찰: 18개 실행, 822개 코드·의존성 파일. 이전 commit: 1a760e195e67e26c9803420a9f38fab7227e66c9.

추가 47 / 변경 3 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/oracle_switch_check.py
- code/experiments/zero-shot/_lib/oracle_switch_controls_check.py
- code/experiments/zero-shot/_lib/oracle_switch_controls_core.py
- code/experiments/zero-shot/_lib/oracle_switch_controls_report.py
- code/experiments/zero-shot/_lib/oracle_switch_controls_runtime.py
- code/experiments/zero-shot/_lib/oracle_switch_controls_select.py
- code/experiments/zero-shot/_lib/oracle_switch_precision.py
- code/experiments/zero-shot/_lib/oracle_switch_previews.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/greedy_attribution_cache.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/greedy_attribution_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/greedy_attribution_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/oracle_switch_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/oracle_switch_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/oracle_switch_previews.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/oracle_switch_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/oracle_switch_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/oracle_switch_select.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/oracle_switch_visual.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/probability_budget_inputs.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/probability_budget_runtime.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/greedy_attribution_cache.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/greedy_attribution_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/greedy_attribution_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_controls_check.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_controls_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_controls_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_controls_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_controls_select.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_precision.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_previews.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_select.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_visual.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/probability_budget_inputs.py
- code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/probability_budget_runtime.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/metadata/selection.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/metadata/status.json
- reports/experiments/zero-shot/results/rollout/oracle_switch/pilot/3/REPORT.md
- reports/experiments/zero-shot/results/rollout/oracle_switch/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/rollout/oracle_switch_controls/pilot/60/REPORT.md
- reports/experiments/zero-shot/results/rollout/oracle_switch_controls/pilot/overview/REPORT.md
- code/experiments/zero-shot/_lib/oracle_switch_report.py
- code/experiments/zero-shot/_lib/oracle_switch_runtime.py
- reports/experiments/zero-shot/artifacts/README.md

## 2026-11-16T18:00:00.001470+09:00

원본 파일 직접 관찰: 18개 실행, 841개 코드·의존성 파일. 이전 commit: c72e2f138f18ddb0d678692e36f7edfc64a62b89.

추가 24 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/chefer_lrp_engine.py
- code/experiments/zero-shot/_lib/chefer_lrp_rules.py
- code/experiments/zero-shot/_lib/chefer_maps_core.py
- code/experiments/zero-shot/_lib/chefer_maps_report.py
- code/experiments/zero-shot/_lib/chefer_maps_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/chefer_lrp_engine.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/chefer_lrp_rules.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/chefer_maps_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/chefer_maps_report.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/chefer_maps_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/greedy_attribution_cache.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/greedy_attribution_core.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/greedy_attribution_runtime.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/probability_budget_inputs.py
- code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/probability_budget_runtime.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/metadata/selection.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/metadata/status.json
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/3/chefer_maps/REPORT.md
- code/experiments/_shared/transformer_explainability/LICENSE
- evidence/experiments/_shared/transformer_explainability/manifest.json
- code/experiments/_shared/transformer_explainability/baselines/ViT/ViT_LRP.py
- code/experiments/_shared/transformer_explainability/baselines/ViT/ViT_explanation_generator.py
- code/experiments/_shared/transformer_explainability/modules/layers_ours.py
- reports/experiments/zero-shot/artifacts/README.md

## 2026-11-16T21:00:00.000466+09:00

원본 파일 직접 관찰: 18개 실행, 843개 코드·의존성 파일. 이전 commit: d693f6c5e25f174efb55b33f25bc0298ea7d31ee.

추가 10 / 변경 4 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/probability_budget_overlap.py
- code/experiments/zero-shot/_lib/timelens_top30_renormalized.py
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/top30_renormalized/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/top30_renormalized/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/top30_renormalized/metrics/per_query.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/top30_renormalized/metrics/summary.json
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/APPENDIX_OVERLAP.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/APPENDIX_OVERLAP.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/top30_renormalized/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/top30_renormalized/REPORT.md
- code/experiments/zero-shot/_lib/probability_budget_report.py
- reports/experiments/zero-shot/artifacts/README.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/REPORT.md

## 2026-11-17T00:00:00.003440+09:00

원본 파일 직접 관찰: 18개 실행, 858개 코드·의존성 파일. 이전 commit: 364b8cb53d2697d138dd1d1f044cd1f757f00b02.

추가 28 / 변경 89 / 현재 원본에서 사라짐 3. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/publish_token_viewer.py
- code/experiments/zero-shot/_lib/timelens_uncertainty_refresh.py
- code/experiments/zero-shot/_lib/timelens_within_path.py
- code/experiments/zero-shot/_lib/token_uncertainty_metrics.py
- code/experiments/zero-shot/_lib/token_uncertainty_output.py
- code/experiments/zero-shot/_lib/verify_token_viewer.py
- code/experiments/zero-shot/_lib/verify_within_path_viewer.py
- code/experiments/zero-shot/_lib/within_path_explanation.py
- code/experiments/zero-shot/_lib/digit_correctness_viewer/step_view.js
- code/experiments/zero-shot/_lib/token_viewer/style.css
- code/experiments/zero-shot/_lib/token_viewer/viewer.js
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/within_path/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/within_path/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/web/token_viewer.css
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/web/token_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/within_path/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/web/token_viewer.css
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/web/token_viewer.js
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/within_path/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/within_path/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/TOKEN_DISTRIBUTION.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/digit_correctness/within_path/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/digit_correctness/within_path/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/integrated/digit_role_entropy/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/integrated/endpoint_gt_entropy/REPORT.md
- code/experiments/zero-shot/_lib/artifact_store.py
- code/experiments/zero-shot/_lib/timelens_blue_analysis.py
- code/experiments/zero-shot/_lib/timelens_digit_correctness.py
- code/experiments/zero-shot/_lib/timelens_digit_correctness_browser.py
- code/experiments/zero-shot/_lib/timelens_digit_role_entropy.py
- code/experiments/zero-shot/_lib/timelens_endpoint_gt_entropy.py
- code/experiments/zero-shot/_lib/timelens_entropy_integrated.py
- code/experiments/zero-shot/_lib/timelens_entropy_integrated_browser.py
- code/experiments/zero-shot/_lib/timelens_entropy_iou.py
- code/experiments/zero-shot/_lib/timelens_first_error_distance.py
- code/experiments/zero-shot/_lib/timelens_full_blue_impl.py
- code/experiments/zero-shot/_lib/timelens_full_digit_browser.py
- code/experiments/zero-shot/_lib/timelens_full_digit_impl.py
- code/experiments/zero-shot/_lib/timelens_full_digit_prepare.py
- code/experiments/zero-shot/_lib/timelens_numeric_uncertainty.py
- code/experiments/zero-shot/_lib/timelens_prefix_entropy.py
- code/experiments/zero-shot/_lib/timelens_top30_report.py
- code/experiments/zero-shot/_lib/digit_correctness_viewer/viewer.js
- reports/experiments/zero-shot/artifacts/README.md
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/candidate_axis.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/candidate_future.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/future_axis.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/length_control.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/position_axis.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/three_axis_cross.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/first_error_distance/metrics/group_statistics.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/first_error_distance/metrics/role_statistics.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metrics/conditions.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metrics/digit_stratified.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metrics/position_conditional_accuracy.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metrics/role_conditions.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/web/viewer.js
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/candidate_axis.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/candidate_future.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/future_axis.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/length_control.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/per_blue_step.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/position_axis.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metrics/three_axis_cross.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/conditions.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/digit_stratified.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/position_conditional_accuracy.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/role_conditions.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/web/manifest.js
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/web/viewer.js
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/entropy_iou/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/entropy_iou/metrics/per_query.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/entropy_iou/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/digit_role_entropy/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/digit_role_entropy/summary.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/endpoint_gt_entropy/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/endpoint_gt_entropy/summary.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/prefix_entropy/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/prefix_entropy/summary.json
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/web/manifest.js
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/web/viewer.js
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/numeric_uncertainty/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/numeric_uncertainty/metrics/category_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/numeric_uncertainty/metrics/digit_stratified_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/numeric_uncertainty/metrics/endpoint_role_summary.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/numeric_uncertainty/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/prefix_entropy/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/prefix_entropy/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/web/viewer.js
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/first_error_distance/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/digit_correctness/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/entropy_iou/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/integrated/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/numeric_uncertainty/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/prefix_entropy/REPORT.md
- code/experiments/_lib/build_index.py
- code/experiments/_lib/family_catalog.py
- code/experiments/_lib/family_view.js
- 원본 부재: reports/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/digit_role_entropy/REPORT.md
- 원본 부재: reports/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/endpoint_gt_entropy/REPORT.md
- 원본 부재: reports/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/prefix_entropy/REPORT.md

## 2026-11-17T09:00:00.001419+09:00

원본 파일 직접 관찰: 18개 실행, 864개 코드·의존성 파일. 이전 commit: 4f79deb99a5e63b19b2dc091186e737b80e0b2ad.

추가 12 / 변경 14 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/entropy_error_appendix.py
- code/experiments/zero-shot/_lib/entropy_evidence_design.py
- code/experiments/zero-shot/_lib/rollout_entropy_appendix.py
- code/experiments/zero-shot/_lib/saved_decoding_entropy_links.py
- code/experiments/zero-shot/_lib/verify_entropy_error_appendix.py
- code/experiments/zero-shot/_lib/video_probe_entropy_appendix.py
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/entropy_error/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/entropy_error/metrics/summary.json
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/APPENDIX_ENTROPY.md
- reports/experiments/zero-shot/results/rollout/oracle_switch_controls/pilot/60/APPENDIX_ENTROPY.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/entropy_error/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/entropy_error/REPORT.md
- code/experiments/zero-shot/_lib/publish_token_viewer.py
- code/experiments/zero-shot/_lib/timelens_within_path.py
- code/experiments/zero-shot/_lib/verify_token_viewer.py
- code/experiments/zero-shot/_lib/token_viewer/style.css
- code/experiments/zero-shot/_lib/token_viewer/viewer.js
- reports/experiments/zero-shot/artifacts/README.md
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/web/token_viewer.css
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/web/token_viewer.js
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/web/token_viewer.css
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/web/token_viewer.js
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/REPORT.md

## 2026-11-17T15:00:00.003398+09:00

원본 파일 직접 관찰: 18개 실행, 872개 코드·의존성 파일. 이전 commit: e0203ae6d5ffd352b7c03256800e5fdd6108d426.

추가 12 / 변경 12 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/token_viewer_paths.py
- code/experiments/zero-shot/_lib/verify_token_paths.py
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/600/web/manifest.js
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/600/web/token_viewer.css
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/600/web/token_viewer.js
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/900/web/manifest.js
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/900/web/token_viewer.css
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/900/web/token_viewer.js
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/900/REPORT.md
- code/experiments/zero-shot/_lib/publish_token_viewer.py
- code/experiments/zero-shot/_lib/verify_token_viewer.py
- code/experiments/zero-shot/_lib/token_viewer/style.css
- code/experiments/zero-shot/_lib/token_viewer/viewer.js
- reports/experiments/zero-shot/artifacts/README.md
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/web/token_viewer.css
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/web/token_viewer.js
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/web/token_viewer.css
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/web/token_viewer.js
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/overview/REPORT.md

## 2026-12-03T12:44:11.565259+09:00

원본 파일 직접 관찰: 19개 실행, 889개 코드·의존성 파일. 이전 commit: 66b37943e263bb8894ab37969166110ebe95a257.

추가 27 / 변경 3 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/semantic_branch_check.py
- code/experiments/zero-shot/_lib/semantic_branch_core.py
- code/experiments/zero-shot/_lib/semantic_branch_report.py
- code/experiments/zero-shot/_lib/semantic_branch_runtime.py
- code/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/adaptive_temporal_sampling.py
- code/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/fps_spatial_control.py
- code/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/probability_budget_core.py
- code/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/probability_budget_inputs.py
- code/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/result_layout.py
- code/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/semantic_branch_check.py
- code/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/semantic_branch_core.py
- code/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/semantic_branch_report.py
- code/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/semantic_branch_runtime.py
- code/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/shared_selected_frames.py
- code/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/timelens_evaluation_utils.py
- code/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/before_query_normalization/semantic_branch_core.py
- code/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/before_query_normalization/semantic_branch_runtime.py
- evidence/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/metadata/selection.json
- evidence/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/metrics/summary.json
- reports/experiments/zero-shot/results/query/semantic_branch_consistency/pilot/30/APPENDIX.md
- reports/experiments/zero-shot/results/query/semantic_branch_consistency/pilot/30/REPORT.md
- reports/experiments/zero-shot/results/query/semantic_branch_consistency/pilot/overview/REPORT.md
- conversations/01a239e4-2eb0-7541-8725-fb40c335414e.md
- conversations/01a239e4-a7bb-7372-a104-c107e5aef542.md
- conversations/01a239e5-3145-70a2-9558-62b27bb559ef.md
- reports/experiments/zero-shot/README.md
- reports/experiments/zero-shot/artifacts/README.md
- code/experiments/_lib/family_catalog.py

## 2026-12-03T15:00:00.004361+09:00

원본 파일 직접 관찰: 19개 실행, 894개 코드·의존성 파일. 이전 commit: c043d2c7a71c4151f6394b61bb166a312e6fa5c3.

추가 5 / 변경 2 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/semantic_branch_detail_check.py
- code/experiments/zero-shot/_lib/semantic_branch_publish.py
- code/experiments/zero-shot/_lib/semantic_branch_view.py
- code/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/web/detail.css
- code/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/web/detail.js
- reports/experiments/zero-shot/README.md
- reports/experiments/zero-shot/artifacts/README.md

## 2026-12-21T18:00:00.000456+09:00

원본 파일 직접 관찰: 19개 실행, 895개 코드·의존성 파일. 이전 commit: 5c0dc7ec5bd30b36453e20de5aa0adf4cdeb954e.

추가 1 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/self_rollout_replay.py

## 2026-12-21T20:32:19.354200+09:00

원본 파일 직접 관찰: 20개 실행, 977개 코드·의존성 파일. 이전 commit: faf54f72bf21f2d4abafd390c23662fd2a44862d.

추가 1495 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/common/configs/provenance.json
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/common/inputs/provenance.json
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/overview/web/view_manifest.json
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/figures/baseline_comparison.png
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/figures/duration_calibration.png
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/figures/failure_transitions.png
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/figures/summary.png
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/metrics/baseline_paired_cases.json
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/metrics/case_metrics.json
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/metrics/setting_case_metrics.json
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/metrics/setting_summary.json
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/validation/validation.json
- code/experiments/analysis/failure_mode_timestamp/failure_cases/results/failure_modes/input_settings/viewer.html
- code/experiments/analysis/failure_mode_timestamp/failure_cases/results/failure_modes/input_settings/pilot/200/report.html
- evidence/experiments/attention/artifacts/runs/input_order/timelens_instruct/full/9404/figures/final_comparison.png
- evidence/experiments/attention/artifacts/runs/input_order/timelens_instruct/full/9404/figures/final_comparison.svg
- evidence/experiments/attention/artifacts/runs/input_order/timelens_instruct/full/9404/metrics/final_results.json
- evidence/experiments/attention/artifacts/runs/input_order/timelens_instruct/overview/web/view_manifest.json
- evidence/experiments/attention/artifacts/runs/input_order/timelens_thinking/overview/web/view_manifest.json
- evidence/experiments/attention/artifacts/runs/input_order/timelens_thinking/pilot/300/metadata/provenance.json
- evidence/experiments/attention/artifacts/runs/input_order/timelens_thinking/pilot/300/metrics/FINAL_SUMMARY.json
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/overview/web/view_manifest.json
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/figures/summary.png
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_01/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_02/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_03/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_04/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_05/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_06/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_07/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_08/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_09/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_10/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_100/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_11/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_12/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_13/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_14/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_15/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_16/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_17/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_18/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_19/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_20/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_21/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_22/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_23/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_24/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_25/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_26/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_27/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_28/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_29/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_30/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_31/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_32/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_33/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_34/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_35/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_36/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_37/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_38/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_39/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_40/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_41/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_42/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_43/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_44/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_45/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_46/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_47/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_48/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_49/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_50/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_51/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_52/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_53/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_54/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_55/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_56/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_57/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_58/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_59/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_60/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_61/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_62/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_63/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_64/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_65/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_66/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_67/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_68/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_69/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_70/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_71/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_72/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_73/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_74/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_75/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_76/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_77/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_78/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_79/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_80/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_81/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_82/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_83/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_84/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_85/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_86/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_87/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_88/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_89/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_90/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_91/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_92/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_93/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_94/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_95/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_96/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_97/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_98/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/ActivityNet-Captions/ActivityNet-Captions_99/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_01/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_02/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_03/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_04/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_05/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_06/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_07/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_08/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_09/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_10/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_100/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_11/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_12/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_13/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_14/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_15/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_16/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_17/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_18/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_19/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_20/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_21/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_22/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_23/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_24/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_25/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_26/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_27/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_28/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_29/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_30/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_31/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_32/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_33/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_34/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_35/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_36/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_37/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_38/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_39/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_40/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_41/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_42/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_43/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_44/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_45/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_46/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_47/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_48/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_49/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_50/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_51/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_52/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_53/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_54/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_55/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_56/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_57/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_58/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_59/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_60/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_61/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_62/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_63/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_64/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_65/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_66/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_67/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_68/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_69/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_70/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_71/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_72/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_73/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_74/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_75/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_76/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_77/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_78/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_79/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_80/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_81/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_82/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_83/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_84/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_85/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_86/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_87/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_88/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_89/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_90/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_91/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_92/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_93/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_94/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_95/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_96/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_97/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_98/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/Charades-STA/Charades-STA_99/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_01/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_02/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_03/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_04/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_05/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_06/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_07/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_08/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_09/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_10/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_100/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_11/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_12/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_13/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_14/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_15/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_16/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_17/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_18/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_19/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_20/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_21/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_22/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_23/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_24/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_25/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_26/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_27/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_28/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_29/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_30/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_31/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_32/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_33/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_34/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_35/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_36/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_37/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_38/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_39/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_40/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_41/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_42/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_43/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_44/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_45/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_46/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_47/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_48/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_49/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_50/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_51/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_52/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_53/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_54/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_55/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_56/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_57/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_58/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_59/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_60/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_61/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_62/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_63/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_64/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_65/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_66/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_67/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_68/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_69/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_70/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_71/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_72/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_73/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_74/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_75/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_76/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_77/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_78/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_79/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_80/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_81/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_82/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_83/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_84/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_85/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_86/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_87/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_88/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_89/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_90/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_91/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_92/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_93/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_94/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_95/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_96/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_97/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_98/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/samples/QVHighlights/QVHighlights_99/token_metrics.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/validation/validation.json
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/distribution_analysis/figures/distribution_summary.png
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/distribution_analysis/figures/relative_time_profiles.png
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/figures/layer_comparison.png
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/figures/summary.png
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/head_analysis/figures/bias_heatmap.png
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/head_analysis/figures/top_heads.png
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/head_analysis/samples/ActivityNet-Captions/rankings.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/head_analysis/samples/Charades-STA/rankings.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/head_analysis/samples/QVHighlights/rankings.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/head_analysis/validation/validation.json
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_01/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_02/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_03/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_04/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_05/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_06/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_07/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_08/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_09/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_10/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_100/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_11/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_12/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_13/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_14/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_15/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_16/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_17/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_18/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_19/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_20/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_21/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_22/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_23/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_24/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_25/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_26/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_27/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_28/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_29/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_30/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_31/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_32/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_33/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_34/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_35/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_36/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_37/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_38/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_39/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_40/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_41/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_42/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_43/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_44/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_45/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_46/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_47/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_48/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_49/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_50/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_51/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_52/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_53/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_54/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_55/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_56/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_57/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_58/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_59/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_60/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_61/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_62/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_63/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_64/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_65/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_66/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_67/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_68/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_69/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_70/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_71/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_72/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_73/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_74/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_75/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_76/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_77/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_78/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_79/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_80/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_81/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_82/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_83/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_84/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_85/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_86/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_87/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_88/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_89/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_90/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_91/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_92/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_93/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_94/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_95/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_96/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_97/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_98/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/ActivityNet-Captions/ActivityNet-Captions_99/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_01/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_02/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_03/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_04/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_05/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_06/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_07/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_08/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_09/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_10/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_100/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_11/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_12/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_13/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_14/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_15/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_16/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_17/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_18/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_19/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_20/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_21/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_22/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_23/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_24/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_25/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_26/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_27/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_28/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_29/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_30/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_31/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_32/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_33/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_34/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_35/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_36/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_37/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_38/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_39/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_40/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_41/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_42/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_43/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_44/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_45/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_46/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_47/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_48/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_49/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_50/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_51/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_52/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_53/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_54/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_55/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_56/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_57/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_58/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_59/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_60/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_61/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_62/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_63/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_64/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_65/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_66/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_67/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_68/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_69/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_70/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_71/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_72/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_73/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_74/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_75/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_76/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_77/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_78/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_79/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_80/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_81/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_82/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_83/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_84/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_85/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_86/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_87/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_88/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_89/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_90/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_91/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_92/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_93/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_94/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_95/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_96/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_97/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_98/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/Charades-STA/Charades-STA_99/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_01/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_02/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_03/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_04/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_05/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_06/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_07/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_08/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_09/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_10/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_100/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_11/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_12/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_13/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_14/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_15/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_16/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_17/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_18/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_19/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_20/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_21/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_22/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_23/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_24/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_25/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_26/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_27/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_28/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_29/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_30/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_31/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_32/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_33/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_34/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_35/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_36/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_37/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_38/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_39/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_40/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_41/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_42/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_43/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_44/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_45/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_46/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_47/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_48/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_49/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_50/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_51/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_52/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_53/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_54/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_55/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_56/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_57/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_58/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_59/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_60/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_61/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_62/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_63/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_64/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_65/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_66/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_67/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_68/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_69/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_70/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_71/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_72/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_73/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_74/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_75/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_76/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_77/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_78/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_79/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_80/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_81/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_82/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_83/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_84/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_85/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_86/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_87/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_88/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_89/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_90/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_91/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_92/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_93/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_94/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_95/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_96/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_97/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_98/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/samples/QVHighlights/QVHighlights_99/temporal_comparison.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/figures/layers.png
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/figures/summary.png
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_01/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_02/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_03/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_04/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_05/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_06/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_07/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_08/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_09/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_10/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_100/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_11/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_12/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_13/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_14/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_15/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_16/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_17/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_18/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_19/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_20/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_21/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_22/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_23/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_24/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_25/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_26/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_27/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_28/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_29/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_30/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_31/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_32/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_33/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_34/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_35/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_36/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_37/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_38/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_39/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_40/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_41/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_42/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_43/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_44/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_45/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_46/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_47/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_48/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_49/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_50/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_51/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_52/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_53/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_54/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_55/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_56/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_57/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_58/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_59/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_60/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_61/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_62/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_63/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_64/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_65/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_66/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_67/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_68/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_69/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_70/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_71/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_72/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_73/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_74/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_75/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_76/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_77/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_78/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_79/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_80/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_81/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_82/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_83/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_84/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_85/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_86/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_87/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_88/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_89/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_90/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_91/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_92/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_93/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_94/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_95/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_96/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_97/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_98/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/ActivityNet-Captions/ActivityNet-Captions_99/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_01/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_02/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_03/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_04/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_05/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_06/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_07/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_08/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_09/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_10/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_100/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_11/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_12/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_13/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_14/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_15/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_16/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_17/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_18/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_19/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_20/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_21/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_22/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_23/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_24/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_25/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_26/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_27/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_28/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_29/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_30/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_31/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_32/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_33/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_34/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_35/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_36/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_37/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_38/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_39/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_40/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_41/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_42/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_43/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_44/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_45/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_46/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_47/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_48/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_49/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_50/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_51/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_52/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_53/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_54/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_55/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_56/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_57/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_58/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_59/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_60/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_61/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_62/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_63/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_64/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_65/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_66/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_67/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_68/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_69/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_70/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_71/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_72/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_73/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_74/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_75/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_76/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_77/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_78/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_79/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_80/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_81/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_82/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_83/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_84/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_85/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_86/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_87/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_88/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_89/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_90/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_91/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_92/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_93/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_94/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_95/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_96/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_97/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_98/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/Charades-STA/Charades-STA_99/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_01/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_02/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_03/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_04/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_05/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_06/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_07/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_08/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_09/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_10/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_100/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_11/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_12/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_13/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_14/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_15/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_16/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_17/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_18/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_19/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_20/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_21/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_22/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_23/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_24/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_25/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_26/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_27/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_28/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_29/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_30/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_31/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_32/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_33/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_34/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_35/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_36/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_37/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_38/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_39/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_40/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_41/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_42/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_43/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_44/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_45/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_46/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_47/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_48/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_49/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_50/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_51/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_52/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_53/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_54/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_55/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_56/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_57/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_58/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_59/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_60/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_61/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_62/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_63/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_64/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_65/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_66/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_67/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_68/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_69/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_70/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_71/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_72/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_73/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_74/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_75/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_76/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_77/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_78/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_79/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_80/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_81/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_82/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_83/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_84/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_85/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_86/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_87/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_88/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_89/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_90/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_91/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_92/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_93/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_94/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_95/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_96/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_97/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_98/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/samples/QVHighlights/QVHighlights_99/curves.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/figures/relative_time_summary.png
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/figures/summary.png
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_01/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_02/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_03/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_04/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_05/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_06/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_07/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_08/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_09/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_10/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_100/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_11/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_12/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_13/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_14/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_15/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_16/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_17/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_18/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_19/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_20/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_21/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_22/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_23/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_24/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_25/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_26/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_27/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_28/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_29/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_30/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_31/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_32/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_33/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_34/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_35/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_36/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_37/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_38/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_39/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_40/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_41/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_42/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_43/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_44/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_45/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_46/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_47/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_48/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_49/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_50/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_51/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_52/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_53/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_54/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_55/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_56/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_57/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_58/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_59/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_60/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_61/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_62/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_63/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_64/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_65/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_66/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_67/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_68/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_69/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_70/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_71/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_72/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_73/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_74/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_75/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_76/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_77/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_78/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_79/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_80/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_81/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_82/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_83/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_84/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_85/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_86/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_87/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_88/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_89/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_90/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_91/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_92/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_93/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_94/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_95/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_96/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_97/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_98/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/ActivityNet-Captions/ActivityNet-Captions_99/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_01/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_02/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_03/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_04/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_05/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_06/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_07/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_08/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_09/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_10/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_100/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_11/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_12/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_13/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_14/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_15/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_16/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_17/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_18/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_19/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_20/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_21/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_22/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_23/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_24/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_25/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_26/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_27/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_28/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_29/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_30/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_31/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_32/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_33/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_34/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_35/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_36/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_37/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_38/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_39/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_40/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_41/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_42/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_43/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_44/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_45/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_46/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_47/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_48/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_49/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_50/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_51/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_52/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_53/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_54/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_55/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_56/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_57/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_58/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_59/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_60/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_61/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_62/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_63/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_64/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_65/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_66/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_67/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_68/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_69/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_70/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_71/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_72/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_73/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_74/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_75/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_76/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_77/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_78/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_79/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_80/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_81/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_82/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_83/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_84/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_85/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_86/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_87/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_88/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_89/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_90/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_91/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_92/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_93/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_94/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_95/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_96/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_97/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_98/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/Charades-STA/Charades-STA_99/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_01/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_02/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_03/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_04/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_05/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_06/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_07/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_08/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_09/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_10/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_100/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_11/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_12/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_13/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_14/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_15/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_16/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_17/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_18/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_19/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_20/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_21/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_22/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_23/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_24/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_25/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_26/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_27/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_28/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_29/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_30/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_31/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_32/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_33/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_34/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_35/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_36/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_37/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_38/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_39/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_40/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_41/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_42/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_43/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_44/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_45/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_46/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_47/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_48/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_49/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_50/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_51/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_52/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_53/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_54/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_55/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_56/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_57/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_58/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_59/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_60/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_61/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_62/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_63/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_64/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_65/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_66/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_67/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_68/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_69/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_70/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_71/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_72/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_73/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_74/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_75/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_76/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_77/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_78/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_79/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_80/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_81/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_82/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_83/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_84/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_85/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_86/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_87/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_88/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_89/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_90/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_91/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_92/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_93/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_94/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_95/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_96/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_97/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_98/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/query/samples/QVHighlights/QVHighlights_99/temporal_attention.csv
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/spatial/inputs/cohort.json
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/spatial/metrics/counterfactual_summary.json
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/spatial/validation/validation.json
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/validation/validation.json
- code/experiments/attention/results/input_order/timelens_instruct/viewer.html
- code/experiments/attention/results/input_order/timelens_instruct/full/9404/report.html
- code/experiments/attention/results/input_order/timelens_thinking/viewer.html
- code/experiments/attention/results/token_attention/mtla/viewer.html
- code/experiments/attention/results/token_attention/mtla/pilot/300/report.html
- code/experiments/attention/results/token_attention/mtla/pilot/300/generation/report.html
- code/experiments/attention/results/token_attention/mtla/pilot/300/hidden/report.html
- code/experiments/attention/results/token_attention/mtla/pilot/300/query/report.html
- code/experiments/attention/results/token_attention/mtla/pilot/300/spatial/report.html
- evidence/experiments/similarity/artifacts/runs/compute_cost/embedding_vs_generation_16fps/overview/web/view_manifest.json
- evidence/experiments/similarity/artifacts/runs/compute_cost/embedding_vs_generation_16fps/pilot/300/measurements/browser_validation.json
- evidence/experiments/similarity/artifacts/runs/compute_cost/embedding_vs_generation_16fps/pilot/300/measurements/clip_stage.json
- evidence/experiments/similarity/artifacts/runs/compute_cost/embedding_vs_generation_16fps/pilot/300/measurements/instruct_stage.json
- evidence/experiments/similarity/artifacts/runs/compute_cost/embedding_vs_generation_16fps/pilot/300/measurements/qwen_stage.json
- evidence/experiments/similarity/artifacts/runs/compute_cost/embedding_vs_generation_16fps/pilot/300/measurements/validation.json
- evidence/experiments/similarity/artifacts/runs/frame_query/cosine_2fps/full/9404/validation.json
- evidence/experiments/similarity/artifacts/runs/frame_query/cosine_2fps/overview/web/view_manifest.json
- evidence/experiments/similarity/artifacts/runs/frame_query/cosine_2fps/pilot/300/sample_metrics.csv
- evidence/experiments/similarity/artifacts/runs/frame_query/cosine_2fps/pilot/300/validation.json
- code/experiments/similarity/results/compute_cost/embedding_vs_generation_16fps/viewer.html
- code/experiments/similarity/results/frame_query/cosine_2fps/viewer.html
- reports/experiments/vtg-branch/README.md
- code/experiments/vtg-branch/run.sh
- code/experiments/vtg-branch/_lib/audit.py
- code/experiments/vtg-branch/_lib/comparison.py
- code/experiments/vtg-branch/_lib/core.py
- code/experiments/vtg-branch/_lib/data.py
- code/experiments/vtg-branch/_lib/detail.py
- code/experiments/vtg-branch/_lib/experiment.py
- code/experiments/vtg-branch/_lib/input_checks.py
- code/experiments/vtg-branch/_lib/mechanism.py
- code/experiments/vtg-branch/_lib/pilot.py
- code/experiments/vtg-branch/_lib/publish.py
- code/experiments/vtg-branch/_lib/report.py
- code/experiments/vtg-branch/_lib/serve_index.py
- code/experiments/vtg-branch/_lib/specification.py
- code/experiments/vtg-branch/_lib/stages.py
- code/experiments/vtg-branch/_lib/verify.py
- reports/experiments/vtg-branch/artifacts/README.md
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/overview/web/catalog_entry.json
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/overview/web/view_manifest.json
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/evaluation/Base.jsonl
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/evaluation/Branch-RFT.jsonl
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/evaluation/Branch-SFT.jsonl
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/evaluation/GT-SFT.jsonl
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/mechanism/Base.jsonl
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/mechanism/Branch-RFT.jsonl
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/mechanism/Branch-SFT.jsonl
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/mechanism/GT-SFT.jsonl
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metadata/config.json
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metadata/status.json
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/argmax_ties.csv
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/branch.csv
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/branch_contrast.csv
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/forced.csv
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/forced_paired.csv
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/free.csv
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/mechanism.csv
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/paired.csv
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/patch.csv
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/rollout.csv
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/timing.csv
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/training.csv
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/rollouts/eval.jsonl
- code/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/web/detail.js
- evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/web/sources.json
- code/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/web/style.css
- code/experiments/vtg-branch/results/grounding/start_branch/viewer.html
- reports/experiments/vtg-branch/results/grounding/start_branch/pilot/96/APPENDIX.md
- reports/experiments/vtg-branch/results/grounding/start_branch/pilot/96/REPORT.md
- reports/experiments/vtg-branch/results/grounding/start_branch/pilot/96/SPECIFICATION.md
- code/experiments/vtg-branch/results/grounding/start_branch/pilot/96/detail.html
- evidence/experiments/vtg-branch/results/grounding/start_branch/pilot/96/preview_desktop.png
- evidence/experiments/vtg-branch/results/grounding/start_branch/pilot/96/preview_mobile.png
- evidence/experiments/zero-shot/artifacts/runs/baseline/all_zeroshot/overview/validation/validation.json
- evidence/experiments/zero-shot/artifacts/runs/baseline/all_zeroshot/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency/validation/validation.json
- evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/baseline/thinking_vs_instruct/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/baseline/thinking_vs_instruct/pilot/300/metrics/paired_records.json
- evidence/experiments/zero-shot/artifacts/runs/operations/inference_performance/full/9404/metrics/bottleneck_after_summary.json
- evidence/experiments/zero-shot/artifacts/runs/operations/inference_performance/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/operations/mmco_diagnosis/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/operations/mmco_diagnosis/pilot/300/metrics/results.json
- evidence/experiments/zero-shot/artifacts/runs/operations/selected_frame_cache_migration/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/metadata/provenance.json
- evidence/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/metrics/per_query.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metadata/cohort.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metadata/provenance.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/additional_diagnostics.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/digit_roles.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/end_decimal_cases.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/paired_video_bootstrap.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/reconsideration/metrics/paired_video_bootstrap.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metadata/cohort.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/additional_diagnostics.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/digit_roles.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/end_decimal_cases.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/paired_video_bootstrap.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/metadata/cohort.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/metadata/provenance.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/metrics/paired_video_bootstrap.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/figures/entropy_saved_paths.svg
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metadata/cohort.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/additional_diagnostics.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/digit_roles.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/end_decimal_cases.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/entropy_summary.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/paired_video_bootstrap.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/boundary_clipping/oracle_overlap.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/metadata/cohort.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/metadata/provenance.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/metrics/paired_video_bootstrap.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/300/metrics/analytic_audit.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/300/metrics/paired_video_bootstrap.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/300/metrics/proposals.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/600/metrics/analytic_audit.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/600/metrics/paired_video_bootstrap.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/600/metrics/proposals.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/metrics/analytic_audit.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/metrics/failure_analysis.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/metrics/failure_analysis_per_query.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/metrics/paired_video_bootstrap.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/metrics/proposals.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/metadata/provenance.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/metadata/cohort.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/metadata/provenance.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/validation/cohort.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/metadata/provenance.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/figures/entropy_gain_iou.svg
- evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/metadata/provenance.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/metrics/entropy_summary.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/validation/cohort.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/stochastic/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/stochastic/pilot/300/validation/validation.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/metrics/costs.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/metrics/zero_shot_comparison.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metrics/costs.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metrics/zero_shot_comparison.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/metrics/execution_scope.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/metrics/per_query.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metrics/costs.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metrics/zero_shot_comparison.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metadata/cohort.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/metadata/cohort.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/metrics/paired.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/metadata/cohort.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/metrics/comparisons.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/figures/comparison.png
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/metrics/paired.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/reports/paired.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/figures/safe_mass_vs_entropy.png
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metadata/provenance.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/validation/validation.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/figures/end_roles.png
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/figures/start_roles.png
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/first_error_distance/figures/end_entropy_vs_distance.png
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/first_error_distance/figures/start_entropy_vs_distance.png
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/validation/validation.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/within_path/figures/paired_entropy.svg
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/within_path/metadata/provenance.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/entropy_error/figures/within_path_delta_contrast.svg
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/entropy_error/metadata/sources.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/figures/safe_mass_vs_entropy.png
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/metadata/provenance.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/validation/validation.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/figures/end_roles.png
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/figures/start_roles.png
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/validation/validation.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/within_path/figures/paired_entropy.svg
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/within_path/metadata/provenance.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/within_path/metrics/per_path.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/entropy_error/figures/within_path_delta_contrast.svg
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/entropy_error/metadata/sources.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/entropy_iou/figures/entropy_vs_iou.png
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/entropy_iou/figures/entropy_vs_iou.svg
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/digit_role_entropy/first_loss_vs_retained.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/digit_role_entropy/per_endpoint_digits.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/digit_role_entropy/role_statistics.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/endpoint_gt_entropy/excluded.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/endpoint_gt_entropy/per_endpoint.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/prefix_entropy/excluded.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/validation/validation.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/metrics/viewer_catalog.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/numeric_uncertainty/figures/numeric_vs_other.png
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/numeric_uncertainty/figures/uncertainty_by_role.png
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/numeric_uncertainty/figures/uncertainty_by_role.svg
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/prefix_entropy/figures/prefix_entropy.png
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/prefix_entropy/figures/step_entropy_aligned.png
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/top30_renormalized/metadata/sources.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/validation/validation.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/600/metrics/viewer_catalog.json
- code/experiments/zero-shot/results/baseline/all_zeroshot/viewer.html
- code/experiments/zero-shot/results/baseline/input_order/viewer.html
- code/experiments/zero-shot/results/baseline/input_order/overview/consistency/report.html
- code/experiments/zero-shot/results/baseline/thinking_vs_instruct/viewer.html
- code/experiments/zero-shot/results/operations/inference_performance/viewer.html
- code/experiments/zero-shot/results/operations/mmco_diagnosis/viewer.html
- code/experiments/zero-shot/results/operations/selected_frame_cache_migration/viewer.html
- code/experiments/zero-shot/results/query/semantic_branch_consistency/viewer.html
- code/experiments/zero-shot/results/query/semantic_branch_consistency/pilot/30/detail.html
- code/experiments/zero-shot/results/rollout/deterministic/viewer.html
- code/experiments/zero-shot/results/rollout/deterministic/pilot/300/viewer.html
- code/experiments/zero-shot/results/rollout/deterministic/pilot/300/reconsideration/viewer.html
- code/experiments/zero-shot/results/rollout/deterministic/pilot/600/viewer.html
- code/experiments/zero-shot/results/rollout/deterministic/pilot/600/reconsideration/viewer.html
- code/experiments/zero-shot/results/rollout/deterministic/pilot/900/viewer.html
- code/experiments/zero-shot/results/rollout/deterministic/pilot/900/reconsideration/viewer.html
- code/experiments/zero-shot/results/rollout/event_tree_search/viewer.html
- code/experiments/zero-shot/results/rollout/event_tree_search/pilot/300/viewer.html
- code/experiments/zero-shot/results/rollout/event_tree_search/pilot/600/viewer.html
- code/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/viewer.html
- code/experiments/zero-shot/results/rollout/greedy_attribution/viewer.html
- code/experiments/zero-shot/results/rollout/greedy_attribution/pilot/3/chefer_maps/detail.html
- code/experiments/zero-shot/results/rollout/greedy_attribution/pilot/300/detail.html
- code/experiments/zero-shot/results/rollout/greedy_attribution/pilot/600/detail.html
- code/experiments/zero-shot/results/rollout/greedy_attribution/pilot/900/detail.html
- code/experiments/zero-shot/results/rollout/oracle_switch/viewer.html
- code/experiments/zero-shot/results/rollout/oracle_switch/pilot/3/detail.html
- code/experiments/zero-shot/results/rollout/oracle_switch_controls/viewer.html
- code/experiments/zero-shot/results/rollout/oracle_switch_controls/pilot/60/detail.html
- code/experiments/zero-shot/results/rollout/probability_budget/viewer.html
- code/experiments/zero-shot/results/rollout/probability_budget/pilot/300/detail.html
- code/experiments/zero-shot/results/rollout/probability_budget/pilot/300/end_to_end/detail.html
- code/experiments/zero-shot/results/rollout/probability_budget/pilot/900/detail.html
- code/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/detail.html
- code/experiments/zero-shot/results/rollout/stochastic/viewer.html
- code/experiments/zero-shot/results/rollout/stochastic/pilot/300/report.html
- code/experiments/zero-shot/results/rollout/temporal_mode_search/viewer.html
- code/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/300/capped_rollouts/detail.html
- code/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/detail.html
- code/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/detail.html
- code/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/detail.html
- code/experiments/zero-shot/results/sampling/fps_spatial_control/viewer.html
- code/experiments/zero-shot/results/sampling/spatial_allocation/viewer.html
- code/experiments/zero-shot/results/uncertainty/span_head/viewer.html
- code/experiments/zero-shot/results/uncertainty/token_analysis/viewer.html
- code/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/report.html
- code/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/report.html
- code/experiments/zero-shot/results/uncertainty/token_analysis/pilot/600/report.html
- code/experiments/zero-shot/results/uncertainty/token_analysis/pilot/900/report.html
- code/experiments/similarity/_lib/vendor/Qwen3-VL-Embedding/src/evaluation/mmeb_v2/models.py

결과표 1301개 · 압축 CSV 38개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-22T00:00:00.005088+09:00

원본 파일 직접 관찰: 21개 실행, 993개 코드·의존성 파일. 이전 commit: 4a01c180ece6b2964a98131c362285409c024fab.

추가 34 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/vtg-baselines/run.sh
- code/experiments/vtg-baselines/_lib/baseline_core.py
- code/experiments/vtg-baselines/_lib/baseline_data.py
- code/experiments/vtg-baselines/_lib/baseline_dev.py
- code/experiments/vtg-baselines/_lib/baseline_publish.py
- code/experiments/vtg-baselines/_lib/baseline_report.py
- code/experiments/vtg-baselines/_lib/baseline_validate.py
- code/experiments/vtg-baselines/_lib/baseline_view.py
- code/experiments/vtg-baselines/_lib/eval_baselines.py
- code/experiments/vtg-baselines/_lib/finish.py
- code/experiments/vtg-baselines/_lib/serve_index.py
- code/experiments/vtg-baselines/_lib/train_gt.py
- evidence/experiments/vtg-baselines/artifacts/common/charades_pilot/evaluation.json
- evidence/experiments/vtg-baselines/artifacts/common/charades_pilot/protocol.json
- evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/overview/web/catalog_entry.json
- evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/overview/web/view_manifest.json
- evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/metadata/config.json
- evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/metadata/status.json
- evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/metrics/dev.csv
- evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/metrics/free.csv
- evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/metrics/paired.csv
- evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/metrics/thresholds.csv
- evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/metrics/training.csv
- code/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/web/baseline.css
- code/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/web/baseline.js
- evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/web/sources.json
- evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft_cosine/pilot/96/metadata/config.json
- evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft_cosine/pilot/96/metadata/status.json
- evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft_cosine/pilot/96/protocol/protocol.json
- code/experiments/vtg-baselines/results/grounding/gt_sft/viewer.html
- reports/experiments/vtg-baselines/results/grounding/gt_sft/pilot/96/APPENDIX.md
- reports/experiments/vtg-baselines/results/grounding/gt_sft/pilot/96/REPORT.md
- reports/experiments/vtg-baselines/results/grounding/gt_sft/pilot/96/SPECIFICATION.md
- code/experiments/vtg-baselines/results/grounding/gt_sft/pilot/96/detail.html

결과표 1306개 · 압축 CSV 38개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-22T09:00:00.000651+09:00

원본 파일 직접 관찰: 21개 실행, 1030개 코드·의존성 파일. 이전 commit: be0182f8a24617c90f6e6b978226e2b02e5f8dad.

추가 54 / 변경 67 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- reports/experiments/vtg-baselines/README.md
- code/experiments/vtg-baselines/_lib/baseline_pairs.py
- code/experiments/vtg-baselines/_lib/baseline_view.css
- code/experiments/vtg-baselines/_lib/baseline_view.js
- code/experiments/vtg-baselines/_lib/test_baseline_pairs.py
- reports/experiments/vtg-baselines/artifacts/README.md
- code/experiments/vtg-timelens/env.sh
- code/experiments/vtg-timelens/launch.py
- code/experiments/vtg-timelens/run.sh
- code/experiments/vtg-timelens/_lib/ablation_report.py
- code/experiments/vtg-timelens/_lib/cohort.py
- code/experiments/vtg-timelens/_lib/compare.css
- code/experiments/vtg-timelens/_lib/compare.js
- code/experiments/vtg-timelens/_lib/confidence_analysis.py
- code/experiments/vtg-timelens/_lib/confidence_figures.py
- code/experiments/vtg-timelens/_lib/confidence_text.py
- code/experiments/vtg-timelens/_lib/decoding.py
- code/experiments/vtg-timelens/_lib/documentation.py
- code/experiments/vtg-timelens/_lib/experiment.py
- code/experiments/vtg-timelens/_lib/historical.py
- code/experiments/vtg-timelens/_lib/inputs.py
- code/experiments/vtg-timelens/_lib/policy.py
- code/experiments/vtg-timelens/_lib/provenance.py
- code/experiments/vtg-timelens/_lib/publish.py
- code/experiments/vtg-timelens/_lib/runtime.py
- code/experiments/vtg-timelens/_lib/sampling.py
- code/experiments/vtg-timelens/_lib/selected.py
- code/experiments/vtg-timelens/_lib/sft_report.py
- code/experiments/vtg-timelens/_lib/start_base.py
- code/experiments/vtg-timelens/_lib/start_base.sh
- code/experiments/vtg-timelens/_lib/test_policy_chain.py
- code/experiments/vtg-timelens/_lib/train_sft.py
- code/experiments/vtg-timelens/_lib/validate_pipeline.py
- code/experiments/vtg-timelens/_lib/validate_view.py
- code/experiments/vtg-timelens/_lib/warm_frames.py
- evidence/experiments/vtg-timelens/artifacts/common/charades_timelens/protocol.json
- evidence/experiments/vtg-timelens/artifacts/runs/grounding/gt_sft/pilot/256/metadata/config.json
- evidence/experiments/vtg-timelens/artifacts/runs/grounding/gt_sft/pilot/256/metadata/status.json
- code/experiments/zero-shot/_lib/confidence_overlap.py
- code/experiments/zero-shot/_lib/confidence_overlap_plot.py
- code/experiments/zero-shot/_lib/token_viewer/confidence.css
- code/experiments/zero-shot/_lib/token_viewer/confidence.js
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/confidence_error/figures/qwen25_confidence_overlap.png
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/confidence_error/figures/qwen3_confidence_overlap.png
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/confidence_error/metadata/sources.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/confidence_error/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/900/confidence_error/figures/qwen3_confidence_overlap.png
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/900/confidence_error/metadata/sources.json
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/900/confidence_error/metrics/per_query.csv
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/900/confidence_error/metrics/summary.json
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/confidence_error/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/confidence_error/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/900/confidence_error/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/900/confidence_error/REPORT.md
- code/experiments/_lib/build_index.py
- code/experiments/_lib/check_bookmark_refresh.py
- code/experiments/_lib/check_comparison.py
- code/experiments/_lib/check_family_views.py
- code/experiments/_lib/check_index_preferences.py
- code/experiments/_lib/check_report_appendices.py
- code/experiments/_lib/experiment_theme.css
- code/experiments/_lib/family_bookmarks.js
- code/experiments/_lib/family_catalog.py
- code/experiments/_lib/family_view.css
- code/experiments/_lib/family_view.js
- code/experiments/_lib/history_controls.js
- code/experiments/_lib/index_catalog.css
- code/experiments/_lib/index_catalog.js
- code/experiments/_lib/index_compare.css
- code/experiments/_lib/index_compare.js
- code/experiments/analysis/failure_mode_timestamp/failure_cases/results/failure_modes/input_settings/viewer.html
- code/experiments/attention/results/input_order/timelens_instruct/viewer.html
- code/experiments/attention/results/input_order/timelens_thinking/viewer.html
- code/experiments/attention/results/token_attention/mtla/viewer.html
- code/experiments/similarity/results/compute_cost/embedding_vs_generation_16fps/viewer.html
- code/experiments/similarity/results/frame_query/cosine_2fps/viewer.html
- code/experiments/vtg-baselines/_lib/baseline_publish.py
- code/experiments/vtg-baselines/_lib/baseline_report.py
- code/experiments/vtg-baselines/_lib/baseline_validate.py
- code/experiments/vtg-baselines/_lib/baseline_view.py
- code/experiments/vtg-baselines/_lib/serve_index.py
- evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/overview/web/catalog_entry.json
- evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/overview/web/view_manifest.json
- code/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/web/baseline.css
- code/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/web/baseline.js
- evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/web/sources.json
- code/experiments/vtg-baselines/results/grounding/gt_sft/viewer.html
- reports/experiments/vtg-baselines/results/grounding/gt_sft/pilot/96/REPORT.md
- code/experiments/vtg-baselines/results/grounding/gt_sft/pilot/96/detail.html
- code/experiments/zero-shot/_lib/publish_token_viewer.py
- code/experiments/zero-shot/_lib/token_viewer/viewer.js
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/web/token_viewer.css
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/web/token_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/overview/web/view_manifest.json
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/web/token_viewer.js
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/600/web/token_viewer.js
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/900/web/token_viewer.css
- code/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/900/web/token_viewer.js
- code/experiments/zero-shot/results/baseline/all_zeroshot/viewer.html
- code/experiments/zero-shot/results/baseline/input_order/viewer.html
- code/experiments/zero-shot/results/baseline/thinking_vs_instruct/viewer.html
- code/experiments/zero-shot/results/operations/inference_performance/viewer.html
- code/experiments/zero-shot/results/operations/mmco_diagnosis/viewer.html
- code/experiments/zero-shot/results/operations/selected_frame_cache_migration/viewer.html
- code/experiments/zero-shot/results/query/semantic_branch_consistency/viewer.html
- code/experiments/zero-shot/results/rollout/deterministic/viewer.html
- code/experiments/zero-shot/results/rollout/event_tree_search/viewer.html
- code/experiments/zero-shot/results/rollout/greedy_attribution/viewer.html
- code/experiments/zero-shot/results/rollout/oracle_switch/viewer.html
- code/experiments/zero-shot/results/rollout/oracle_switch_controls/viewer.html
- code/experiments/zero-shot/results/rollout/probability_budget/viewer.html
- code/experiments/zero-shot/results/rollout/stochastic/viewer.html
- code/experiments/zero-shot/results/rollout/temporal_mode_search/viewer.html
- code/experiments/zero-shot/results/sampling/fps_spatial_control/viewer.html
- code/experiments/zero-shot/results/sampling/spatial_allocation/viewer.html
- code/experiments/zero-shot/results/uncertainty/span_head/viewer.html
- code/experiments/zero-shot/results/uncertainty/token_analysis/viewer.html
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/APPENDIX.md
- code/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/report.html
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/900/APPENDIX.md
- code/experiments/zero-shot/results/uncertainty/token_analysis/pilot/900/report.html

결과표 1307개 · 압축 CSV 39개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-22T15:00:00.001444+09:00

원본 파일 직접 관찰: 21개 실행, 1031개 코드·의존성 파일. 이전 commit: 7f8b1872bf5f21f6d192a6fa21434076b9cf4e86.

추가 1 / 변경 9 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/_lib/report_downloads.py
- code/experiments/_lib/build_index.py
- code/experiments/_lib/family_bookmarks.js
- code/experiments/_lib/family_catalog.py
- code/experiments/_lib/family_view.css
- code/experiments/_lib/family_view.js
- code/experiments/_lib/index_catalog.js
- code/experiments/vtg-baselines/_lib/baseline_publish.py
- evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/overview/web/view_manifest.json
- code/experiments/vtg-baselines/results/grounding/gt_sft/viewer.html

결과표 1307개 · 압축 CSV 39개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-22T21:00:00.001512+09:00

원본 파일 직접 관찰: 19개 실행, 968개 코드·의존성 파일. 이전 commit: 742b0f2e5c77fed57c5505eef08e7a8df266791d.

추가 6 / 변경 11 / 현재 원본에서 사라짐 125. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/_shared/timelens/_lib/baseline_core.py
- code/experiments/_shared/timelens/_lib/baseline_validate.py
- code/experiments/_shared/timelens/_lib/baseline_view.css
- code/experiments/_shared/timelens/_lib/baseline_view.js
- code/experiments/_shared/timelens/_lib/baseline_view.py
- code/experiments/_shared/timelens/_lib/train_gt.py
- code/experiments/_lib/build_index.py
- code/experiments/_lib/check_bookmark_refresh.py
- code/experiments/_lib/check_comparison.py
- code/experiments/_lib/check_family_views.py
- code/experiments/_lib/check_index_preferences.py
- code/experiments/_lib/family_bookmarks.js
- code/experiments/_lib/family_catalog.py
- code/experiments/_lib/index_catalog.css
- code/experiments/_lib/index_catalog.js
- code/experiments/_lib/index_compare.js
- code/experiments/similarity/_lib/check_viewer.py
- 원본 부재: reports/experiments/vtg-baselines/README.md
- 원본 부재: code/experiments/vtg-baselines/run.sh
- 원본 부재: code/experiments/vtg-baselines/_lib/baseline_core.py
- 원본 부재: code/experiments/vtg-baselines/_lib/baseline_data.py
- 원본 부재: code/experiments/vtg-baselines/_lib/baseline_dev.py
- 원본 부재: code/experiments/vtg-baselines/_lib/baseline_pairs.py
- 원본 부재: code/experiments/vtg-baselines/_lib/baseline_publish.py
- 원본 부재: code/experiments/vtg-baselines/_lib/baseline_report.py
- 원본 부재: code/experiments/vtg-baselines/_lib/baseline_validate.py
- 원본 부재: code/experiments/vtg-baselines/_lib/baseline_view.css
- 원본 부재: code/experiments/vtg-baselines/_lib/baseline_view.js
- 원본 부재: code/experiments/vtg-baselines/_lib/baseline_view.py
- 원본 부재: code/experiments/vtg-baselines/_lib/eval_baselines.py
- 원본 부재: code/experiments/vtg-baselines/_lib/finish.py
- 원본 부재: code/experiments/vtg-baselines/_lib/serve_index.py
- 원본 부재: code/experiments/vtg-baselines/_lib/test_baseline_pairs.py
- 원본 부재: code/experiments/vtg-baselines/_lib/train_gt.py
- 원본 부재: reports/experiments/vtg-baselines/artifacts/README.md
- 원본 부재: evidence/experiments/vtg-baselines/artifacts/common/charades_pilot/evaluation.json
- 원본 부재: evidence/experiments/vtg-baselines/artifacts/common/charades_pilot/protocol.json
- 원본 부재: evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/overview/web/catalog_entry.json
- 원본 부재: evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/overview/web/view_manifest.json
- 원본 부재: evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/metadata/config.json
- 원본 부재: evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/metadata/status.json
- 원본 부재: evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/metrics/dev.csv
- 원본 부재: evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/metrics/free.csv
- 원본 부재: evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/metrics/paired.csv
- 원본 부재: evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/metrics/thresholds.csv
- 원본 부재: evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/metrics/training.csv
- 원본 부재: code/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/web/baseline.css
- 원본 부재: code/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/web/baseline.js
- 원본 부재: evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/web/sources.json
- 원본 부재: evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft_cosine/pilot/96/metadata/config.json
- 원본 부재: evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft_cosine/pilot/96/metadata/status.json
- 원본 부재: evidence/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft_cosine/pilot/96/protocol/protocol.json
- 원본 부재: code/experiments/vtg-baselines/results/grounding/gt_sft/viewer.html
- 원본 부재: reports/experiments/vtg-baselines/results/grounding/gt_sft/pilot/96/APPENDIX.md
- 원본 부재: reports/experiments/vtg-baselines/results/grounding/gt_sft/pilot/96/REPORT.md
- 원본 부재: reports/experiments/vtg-baselines/results/grounding/gt_sft/pilot/96/SPECIFICATION.md
- 원본 부재: code/experiments/vtg-baselines/results/grounding/gt_sft/pilot/96/detail.html
- 원본 부재: reports/experiments/vtg-branch/README.md
- 원본 부재: code/experiments/vtg-branch/run.sh
- 원본 부재: code/experiments/vtg-branch/_lib/audit.py
- 원본 부재: code/experiments/vtg-branch/_lib/comparison.py
- 원본 부재: code/experiments/vtg-branch/_lib/core.py
- 원본 부재: code/experiments/vtg-branch/_lib/data.py
- 원본 부재: code/experiments/vtg-branch/_lib/detail.py
- 원본 부재: code/experiments/vtg-branch/_lib/experiment.py
- 원본 부재: code/experiments/vtg-branch/_lib/input_checks.py
- 원본 부재: code/experiments/vtg-branch/_lib/mechanism.py
- 원본 부재: code/experiments/vtg-branch/_lib/pilot.py
- 원본 부재: code/experiments/vtg-branch/_lib/publish.py
- 원본 부재: code/experiments/vtg-branch/_lib/report.py
- 원본 부재: code/experiments/vtg-branch/_lib/serve_index.py
- 원본 부재: code/experiments/vtg-branch/_lib/specification.py
- 원본 부재: code/experiments/vtg-branch/_lib/stages.py
- 원본 부재: code/experiments/vtg-branch/_lib/verify.py
- 원본 부재: reports/experiments/vtg-branch/artifacts/README.md
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/overview/web/catalog_entry.json
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/overview/web/view_manifest.json
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/evaluation/Base.jsonl
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/evaluation/Branch-RFT.jsonl
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/evaluation/Branch-SFT.jsonl
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/evaluation/GT-SFT.jsonl
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/mechanism/Base.jsonl
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/mechanism/Branch-RFT.jsonl
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/mechanism/Branch-SFT.jsonl
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/mechanism/GT-SFT.jsonl
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metadata/config.json
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metadata/status.json
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/argmax_ties.csv
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/branch.csv
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/branch_contrast.csv
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/forced.csv
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/forced_paired.csv
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/free.csv
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/mechanism.csv
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/paired.csv
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/patch.csv
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/rollout.csv
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/timing.csv
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/metrics/training.csv
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/rollouts/eval.jsonl
- 원본 부재: code/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/web/detail.js
- 원본 부재: evidence/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/web/sources.json
- 원본 부재: code/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/web/style.css
- 원본 부재: code/experiments/vtg-branch/results/grounding/start_branch/viewer.html
- 원본 부재: reports/experiments/vtg-branch/results/grounding/start_branch/pilot/96/APPENDIX.md
- 원본 부재: reports/experiments/vtg-branch/results/grounding/start_branch/pilot/96/REPORT.md
- 원본 부재: reports/experiments/vtg-branch/results/grounding/start_branch/pilot/96/SPECIFICATION.md
- 원본 부재: code/experiments/vtg-branch/results/grounding/start_branch/pilot/96/detail.html
- 원본 부재: evidence/experiments/vtg-branch/results/grounding/start_branch/pilot/96/preview_desktop.png
- 원본 부재: evidence/experiments/vtg-branch/results/grounding/start_branch/pilot/96/preview_mobile.png
- 원본 부재: code/experiments/vtg-timelens/env.sh
- 원본 부재: code/experiments/vtg-timelens/launch.py
- 원본 부재: code/experiments/vtg-timelens/run.sh
- 원본 부재: code/experiments/vtg-timelens/_lib/ablation_report.py
- 원본 부재: code/experiments/vtg-timelens/_lib/cohort.py
- 원본 부재: code/experiments/vtg-timelens/_lib/compare.css
- 원본 부재: code/experiments/vtg-timelens/_lib/compare.js
- 원본 부재: code/experiments/vtg-timelens/_lib/confidence_analysis.py
- 원본 부재: code/experiments/vtg-timelens/_lib/confidence_figures.py
- 원본 부재: code/experiments/vtg-timelens/_lib/confidence_text.py
- 원본 부재: code/experiments/vtg-timelens/_lib/decoding.py
- 원본 부재: code/experiments/vtg-timelens/_lib/documentation.py
- 원본 부재: code/experiments/vtg-timelens/_lib/experiment.py
- 원본 부재: code/experiments/vtg-timelens/_lib/historical.py
- 원본 부재: code/experiments/vtg-timelens/_lib/inputs.py
- 원본 부재: code/experiments/vtg-timelens/_lib/policy.py
- 원본 부재: code/experiments/vtg-timelens/_lib/provenance.py
- 원본 부재: code/experiments/vtg-timelens/_lib/publish.py
- 원본 부재: code/experiments/vtg-timelens/_lib/runtime.py
- 원본 부재: code/experiments/vtg-timelens/_lib/sampling.py
- 원본 부재: code/experiments/vtg-timelens/_lib/selected.py
- 원본 부재: code/experiments/vtg-timelens/_lib/sft_report.py
- 원본 부재: code/experiments/vtg-timelens/_lib/start_base.py
- 원본 부재: code/experiments/vtg-timelens/_lib/start_base.sh
- 원본 부재: code/experiments/vtg-timelens/_lib/test_policy_chain.py
- 원본 부재: code/experiments/vtg-timelens/_lib/train_sft.py
- 원본 부재: code/experiments/vtg-timelens/_lib/validate_pipeline.py
- 원본 부재: code/experiments/vtg-timelens/_lib/validate_view.py
- 원본 부재: code/experiments/vtg-timelens/_lib/warm_frames.py
- 원본 부재: evidence/experiments/vtg-timelens/artifacts/common/charades_timelens/protocol.json
- 원본 부재: evidence/experiments/vtg-timelens/artifacts/runs/grounding/gt_sft/pilot/256/metadata/config.json
- 원본 부재: evidence/experiments/vtg-timelens/artifacts/runs/grounding/gt_sft/pilot/256/metadata/status.json

결과표 1290개 · 압축 CSV 39개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-22T21:40:41.424088+09:00

원본 파일 직접 관찰: 21개 실행, 1046개 코드·의존성 파일. 이전 commit: af258bb66378d8edbc41474d1524a2eab629dbf2.

추가 177 / 변경 220 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/_lib/reader_rollouts.py
- code/experiments/_lib/reader_search.py
- code/experiments/_lib/reader_studies.py
- code/experiments/_lib/reader_uncertainty.py
- code/experiments/_lib/reviewed_reports.py
- reports/experiments/fine-tuning/README.md
- code/experiments/fine-tuning/env.sh
- code/experiments/fine-tuning/launch.py
- code/experiments/fine-tuning/run.sh
- code/experiments/fine-tuning/_lib/ablation_report.py
- code/experiments/fine-tuning/_lib/audit_split.py
- code/experiments/fine-tuning/_lib/cohort.py
- code/experiments/fine-tuning/_lib/compare.css
- code/experiments/fine-tuning/_lib/compare.js
- code/experiments/fine-tuning/_lib/confidence_analysis.py
- code/experiments/fine-tuning/_lib/confidence_figures.py
- code/experiments/fine-tuning/_lib/confidence_text.py
- code/experiments/fine-tuning/_lib/decoding.py
- code/experiments/fine-tuning/_lib/deliver.py
- code/experiments/fine-tuning/_lib/develop.py
- code/experiments/fine-tuning/_lib/documentation.py
- code/experiments/fine-tuning/_lib/final.py
- code/experiments/fine-tuning/_lib/first.py
- code/experiments/fine-tuning/_lib/holdout_text.py
- code/experiments/fine-tuning/_lib/inputs.py
- code/experiments/fine-tuning/_lib/policy.py
- code/experiments/fine-tuning/_lib/provenance.py
- code/experiments/fine-tuning/_lib/publish.py
- code/experiments/fine-tuning/_lib/reuse.py
- code/experiments/fine-tuning/_lib/runtime.py
- code/experiments/fine-tuning/_lib/sampling.py
- code/experiments/fine-tuning/_lib/selected.py
- code/experiments/fine-tuning/_lib/study.py
- code/experiments/fine-tuning/_lib/train_sft.py
- code/experiments/fine-tuning/_lib/unified_report.py
- code/experiments/fine-tuning/_lib/validate_view.py
- code/experiments/fine-tuning/_lib/verify_flow.py
- code/experiments/fine-tuning/_lib/warm_frames.py
- code/experiments/fine-tuning/_lib/observation_bias/__init__.py
- code/experiments/fine-tuning/_lib/observation_bias/analysis.py
- code/experiments/fine-tuning/_lib/observation_bias/common.py
- code/experiments/fine-tuning/_lib/observation_bias/figures.py
- code/experiments/fine-tuning/_lib/observation_bias/generate.py
- code/experiments/fine-tuning/_lib/observation_bias/intervene.py
- code/experiments/fine-tuning/_lib/observation_bias/launch.py
- code/experiments/fine-tuning/_lib/observation_bias/report.py
- code/experiments/fine-tuning/_lib/observation_bias/run.sh
- code/experiments/fine-tuning/_lib/observation_bias/view.py
- code/experiments/fine-tuning/_lib/presentation/__init__.py
- code/experiments/fine-tuning/_lib/presentation/baseline.py
- code/experiments/fine-tuning/_lib/presentation/frames.css
- code/experiments/fine-tuning/_lib/presentation/frames.js
- code/experiments/fine-tuning/_lib/presentation/gt_focus.py
- code/experiments/fine-tuning/_lib/presentation/player.py
- code/experiments/fine-tuning/_lib/presentation/report.py
- code/experiments/fine-tuning/_lib/presentation/sampling_report.py
- code/experiments/fine-tuning/_lib/presentation/wording.py
- code/experiments/fine-tuning/_lib/voi/__init__.py
- code/experiments/fine-tuning/_lib/voi/answers.py
- code/experiments/fine-tuning/_lib/voi/campaign.py
- code/experiments/fine-tuning/_lib/voi/core.py
- code/experiments/fine-tuning/_lib/voi/engine.py
- code/experiments/fine-tuning/_lib/voi/evaluate.py
- code/experiments/fine-tuning/_lib/voi/launch.py
- code/experiments/fine-tuning/_lib/voi/policy.py
- code/experiments/fine-tuning/_lib/voi/policy_test.py
- code/experiments/fine-tuning/_lib/voi/report.py
- code/experiments/fine-tuning/_lib/voi/train.py
- code/experiments/fine-tuning/_lib/voi/video.py
- code/experiments/fine-tuning/_lib/voi/video_test.py
- code/experiments/fine-tuning/_lib/voi/view.css
- code/experiments/fine-tuning/_lib/voi/view.js
- code/experiments/fine-tuning/_lib/voi/view.py
- evidence/experiments/fine-tuning/artifacts/common/charades_timelens/exposure.csv
- evidence/experiments/fine-tuning/artifacts/common/charades_timelens/protocol.json
- evidence/experiments/fine-tuning/artifacts/common/split_sources/charades-sta/metadata/config.json
- evidence/experiments/fine-tuning/artifacts/common/split_sources/charades-sta/metadata/status.json
- evidence/experiments/fine-tuning/artifacts/common/split_sources/charades-sta/metrics/argmax_ties.csv
- evidence/experiments/fine-tuning/artifacts/common/split_sources/charades-sta/metrics/branch.csv
- evidence/experiments/fine-tuning/artifacts/common/split_sources/charades-sta/metrics/branch_contrast.csv
- evidence/experiments/fine-tuning/artifacts/common/split_sources/charades-sta/metrics/forced.csv
- evidence/experiments/fine-tuning/artifacts/common/split_sources/charades-sta/metrics/forced_paired.csv
- evidence/experiments/fine-tuning/artifacts/common/split_sources/charades-sta/metrics/free.csv
- evidence/experiments/fine-tuning/artifacts/common/split_sources/charades-sta/metrics/mechanism.csv
- evidence/experiments/fine-tuning/artifacts/common/split_sources/charades-sta/metrics/paired.csv
- evidence/experiments/fine-tuning/artifacts/common/split_sources/charades-sta/metrics/patch.csv
- evidence/experiments/fine-tuning/artifacts/common/split_sources/charades-sta/metrics/rollout.csv
- evidence/experiments/fine-tuning/artifacts/common/split_sources/charades-sta/metrics/timing.csv
- evidence/experiments/fine-tuning/artifacts/common/split_sources/charades-sta/metrics/training.csv
- evidence/experiments/fine-tuning/artifacts/common/split_sources/prior-timelens/protocol.json
- evidence/experiments/fine-tuning/artifacts/common/split_sources/prior-timelens/gt-sft/metadata/config.json
- evidence/experiments/fine-tuning/artifacts/common/split_sources/prior-timelens/gt-sft/metadata/status.json
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metrics/paired.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metrics/queries.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metrics/sampling_queries.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metrics/sampling_summary.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metrics/test.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metrics/training.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metrics/val.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/observation-bias/pilot/96/metrics/conditions.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/observation-bias/pilot/96/metrics/contrasts.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/observation-bias/pilot/96/metrics/distribution.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/observation-bias/pilot/96/metrics/diversity.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/observation-bias/pilot/96/metrics/grounding.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/observation-bias/pilot/96/metrics/ordinal.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/observation-bias/pilot/96/metrics/per_video.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/observation-bias/pilot/96/metrics/performance.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/observation-bias/pilot/96/metrics/raw_lists.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/observation-bias/pilot/96/metrics/scores.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/observation-bias/pilot/96/metrics/summary.json
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metadata/config.json
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metadata/status.json
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/generation_cost.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/greedy_totals.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/gt_focus_contrasts.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/gt_focus_matrix.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/gt_focus_queries.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/gt_quarters.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/sampling_queries.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/sampling_summary.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/actions.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/cost.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/decisions.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/paired.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/performance.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/wide.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/baseline/cost.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/baseline/paired.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/baseline/performance.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/baseline/wide.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/confidence/cells.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/confidence/conditional_effects.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/confidence/models.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/confidence/overall.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/confidence/performance.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/confidence/quintile_contrast.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/confidence/quintiles.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/confidence/transitions.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/test/confidence/wide.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/actions.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/cost.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/curves.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/decisions.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/gt_sft_training.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/paired.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/performance.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/policy_training.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/wide.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/baseline/cost.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/baseline/curves.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/baseline/paired.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/baseline/performance.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/baseline/wide.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/confidence/cells.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/confidence/conditional_effects.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/confidence/models.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/confidence/overall.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/confidence/performance.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/confidence/quintile_contrast.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/confidence/quintiles.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/confidence/transitions.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metrics/val/confidence/wide.csv
- code/experiments/fine-tuning/results/charades-timelens/entropy-rl-tiou-rl/viewer.html
- reports/experiments/fine-tuning/results/charades-timelens/entropy-rl-tiou-rl/pilot/256/APPENDIX.md
- reports/experiments/fine-tuning/results/charades-timelens/entropy-rl-tiou-rl/pilot/256/REPORT.md
- code/experiments/fine-tuning/results/charades-timelens/entropy-rl-tiou-rl/pilot/256/detail.html
- code/experiments/fine-tuning/results/charades-timelens/observation-bias/viewer.html
- reports/experiments/fine-tuning/results/charades-timelens/observation-bias/pilot/96/APPENDIX.md
- reports/experiments/fine-tuning/results/charades-timelens/observation-bias/pilot/96/REPORT.md
- code/experiments/fine-tuning/results/charades-timelens/observation-bias/pilot/96/detail.html
- code/experiments/fine-tuning/results/charades-timelens/zero-shot-gt-sft/viewer.html
- reports/experiments/fine-tuning/results/charades-timelens/zero-shot-gt-sft/pilot/256/APPENDIX.md
- reports/experiments/fine-tuning/results/charades-timelens/zero-shot-gt-sft/pilot/256/REPORT.md
- reports/experiments/fine-tuning/results/charades-timelens/zero-shot-gt-sft/pilot/256/SPECIFICATION.md
- code/experiments/fine-tuning/results/charades-timelens/zero-shot-gt-sft/pilot/256/detail.html
- reports/experiments/dataset_metadata/results/datasets/source_statistics/full/all_sources/20261101/APPENDIX.md
- reports/experiments/dataset_metadata/results/datasets/source_statistics/full/all_sources/20261101/REPORT.md
- code/experiments/_lib/family_catalog.py
- code/experiments/_lib/family_view.css
- code/experiments/_lib/family_view.js
- code/experiments/_lib/report_appendices.py
- code/experiments/_lib/report_downloads.py
- evidence/experiments/analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/overview/web/view_manifest.json
- reports/experiments/analysis/failure_mode_timestamp/failure_cases/results/failure_modes/input_settings/pilot/200/APPENDIX.md
- reports/experiments/analysis/failure_mode_timestamp/failure_cases/results/failure_modes/input_settings/pilot/200/REPORT.md
- reports/experiments/analysis/failure_mode_timestamp/failure_cases/results/failure_modes/input_settings/pilot/overview/REPORT.md
- evidence/experiments/attention/artifacts/runs/input_order/timelens_instruct/overview/web/view_manifest.json
- evidence/experiments/attention/artifacts/runs/input_order/timelens_thinking/overview/web/view_manifest.json
- evidence/experiments/attention/artifacts/runs/token_attention/mtla/overview/web/view_manifest.json
- reports/experiments/attention/results/input_order/timelens_instruct/full/9404/final_report.md
- reports/experiments/attention/results/input_order/timelens_thinking/pilot/300/FINAL_REPORT.md
- reports/experiments/attention/results/input_order/timelens_thinking/pilot/300/REPORT.md
- reports/experiments/attention/results/input_order/timelens_thinking/pilot/300/SCHEMA.md
- reports/experiments/attention/results/input_order/timelens_thinking/pilot/overview/REPORT.md
- reports/experiments/attention/results/token_attention/mtla/pilot/300/REPORT.md
- reports/experiments/attention/results/token_attention/mtla/pilot/300/dynamics/FINDINGS.md
- reports/experiments/attention/results/token_attention/mtla/pilot/300/generation/FINDINGS.md
- reports/experiments/attention/results/token_attention/mtla/pilot/300/generation/distribution_analysis/REPORT.md
- reports/experiments/attention/results/token_attention/mtla/pilot/300/generation/head_analysis/APPENDIX.md
- reports/experiments/attention/results/token_attention/mtla/pilot/300/generation/head_analysis/REPORT.md
- reports/experiments/attention/results/token_attention/mtla/pilot/300/query/FINDINGS.md
- reports/experiments/attention/results/token_attention/mtla/pilot/overview/REPORT.md
- evidence/experiments/similarity/artifacts/runs/compute_cost/embedding_vs_generation_16fps/overview/web/view_manifest.json
- evidence/experiments/similarity/artifacts/runs/frame_query/cosine_2fps/overview/web/view_manifest.json
- reports/experiments/similarity/results/compute_cost/embedding_vs_generation_16fps/pilot/300/APPENDIX.md
- reports/experiments/similarity/results/compute_cost/embedding_vs_generation_16fps/pilot/300/REPORT.md
- reports/experiments/similarity/results/compute_cost/embedding_vs_generation_16fps/pilot/overview/REPORT.md
- reports/experiments/similarity/results/frame_query/cosine_2fps/full/9404/APPENDIX.md
- reports/experiments/similarity/results/frame_query/cosine_2fps/full/9404/REPORT.md
- reports/experiments/similarity/results/frame_query/cosine_2fps/pilot/300/APPENDIX.md
- reports/experiments/similarity/results/frame_query/cosine_2fps/pilot/300/REPORT.md
- reports/experiments/similarity/results/frame_query/cosine_2fps/pilot/overview/REPORT.md
- evidence/experiments/zero-shot/artifacts/runs/baseline/all_zeroshot/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/baseline/thinking_vs_instruct/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/operations/inference_performance/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/operations/mmco_diagnosis/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/operations/selected_frame_cache_migration/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/deterministic/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/stochastic/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/overview/web/view_manifest.json
- reports/experiments/zero-shot/results/baseline/all_zeroshot/overview/APPENDIX.md
- reports/experiments/zero-shot/results/baseline/all_zeroshot/overview/REPORT.md
- reports/experiments/zero-shot/results/baseline/input_order/overview/REPORT.md
- reports/experiments/zero-shot/results/baseline/input_order/overview/consistency/REPORT.md
- reports/experiments/zero-shot/results/baseline/thinking_vs_instruct/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/baseline/thinking_vs_instruct/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/operations/inference_performance/full/9404/CACHE_REPORT.md
- reports/experiments/zero-shot/results/operations/inference_performance/full/9404/PIPELINE_REVIEW.md
- reports/experiments/zero-shot/results/operations/inference_performance/full/9404/REPORT.md
- reports/experiments/zero-shot/results/operations/mmco_diagnosis/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/operations/mmco_diagnosis/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/operations/selected_frame_cache_migration/shared/REPORT.md
- reports/experiments/zero-shot/results/query/semantic_branch_consistency/pilot/30/APPENDIX.md
- reports/experiments/zero-shot/results/query/semantic_branch_consistency/pilot/30/REPORT.md
- reports/experiments/zero-shot/results/query/semantic_branch_consistency/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/END_DECIMAL_CASES.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/SPEC.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/oracle_diversity/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/oracle_diversity/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/oracle_diversity/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/reconsideration/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/reconsideration/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/300/reconsideration/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/END_DECIMAL_CASES.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/oracle_diversity/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/oracle_diversity/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/oracle_diversity/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/reconsideration/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/reconsideration/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/reconsideration/SPEC.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/600/reconsideration/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/APPENDIX_ENTROPY.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/END_DECIMAL_CASES.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/oracle_diversity/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/oracle_diversity/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/oracle_diversity/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/reconsideration/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/reconsideration/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/reconsideration/SPEC.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/900/reconsideration/STRATA.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/pilot/overview/reconsideration/REPORT.md
- reports/experiments/zero-shot/results/rollout/deterministic/shared/reconsideration/NEXT_EXPERIMENT.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/300/STRATA.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/600/STRATA.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/FINDINGS.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/SPEC.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/STRATA.md
- reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/3/chefer_maps/REPORT.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/rollout/oracle_switch/pilot/3/REPORT.md
- reports/experiments/zero-shot/results/rollout/oracle_switch/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/rollout/oracle_switch_controls/pilot/60/APPENDIX_ENTROPY.md
- reports/experiments/zero-shot/results/rollout/oracle_switch_controls/pilot/60/REPORT.md
- reports/experiments/zero-shot/results/rollout/oracle_switch_controls/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/APPENDIX_COMPUTE.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/APPENDIX_OVERLAP.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/SPEC.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/end_to_end/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/end_to_end/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/end_to_end/SPEC.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/APPENDIX_COMPUTE.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/APPENDIX_OVERLAP.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/SPEC.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/REPORT.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/SPEC.md
- reports/experiments/zero-shot/results/rollout/probability_budget/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/rollout/stochastic/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/stochastic/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/rollout/stochastic/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/300/capped_rollouts/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/300/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/300/capped_rollouts/SPEC.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/SPEC.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/SPEC.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/SPEC.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/overview/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/shared/design_principles/APPENDIX.md
- reports/experiments/zero-shot/results/rollout/temporal_mode_search/shared/design_principles/REPORT.md
- reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/AXES.md
- reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/SPATIAL_AUDIT.md
- reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/SPEC.md
- reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/A_high.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/A_low.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/B_high.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/B_low.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/SPEC.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/900/SPEC.md
- reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/span_head/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/span_head/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/span_head/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/confidence_error/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/confidence_error/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/first_error_distance/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/within_path/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/digit_correctness/within_path/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/entropy_error/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/top30_renormalized/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/TOKEN_DISTRIBUTION.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/digit_correctness/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/digit_correctness/blue_analysis/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/digit_correctness/within_path/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/digit_correctness/within_path/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/entropy_error/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/entropy_iou/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/integrated/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/integrated/digit_role_entropy/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/integrated/endpoint_gt_entropy/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/numeric_uncertainty/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/prefix_entropy/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/top30_renormalized/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/900/confidence_error/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/900/confidence_error/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/overview/REPORT.md

결과표 1370개 · 압축 CSV 40개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-23T00:00:00.001615+09:00

원본 파일 직접 관찰: 21개 실행, 1063개 코드·의존성 파일. 이전 commit: f22f2d9fbc881b9781d4d8116e5eaa9e4355cd16.

추가 17 / 변경 5 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/fine-tuning/_lib/image_reasoning/__init__.py
- code/experiments/fine-tuning/_lib/image_reasoning/audit.py
- code/experiments/fine-tuning/_lib/image_reasoning/campaign.py
- code/experiments/fine-tuning/_lib/image_reasoning/core.py
- code/experiments/fine-tuning/_lib/image_reasoning/engine.py
- code/experiments/fine-tuning/_lib/image_reasoning/frames.py
- code/experiments/fine-tuning/_lib/image_reasoning/launch.py
- code/experiments/fine-tuning/_lib/image_reasoning/policy.py
- code/experiments/fine-tuning/_lib/image_reasoning/report.py
- code/experiments/fine-tuning/_lib/image_reasoning/report_figures.py
- code/experiments/fine-tuning/_lib/image_reasoning/smoke.py
- code/experiments/fine-tuning/_lib/image_reasoning/statistics_report.py
- code/experiments/fine-tuning/_lib/image_reasoning/train.py
- code/experiments/fine-tuning/_lib/image_reasoning/view.css
- code/experiments/fine-tuning/_lib/image_reasoning/view.js
- code/experiments/fine-tuning/_lib/image_reasoning/view.py
- code/experiments/fine-tuning/_lib/image_reasoning/view_smoke.py
- code/experiments/_lib/family_catalog.py
- reports/experiments/fine-tuning/README.md
- code/experiments/fine-tuning/_lib/publish.py
- code/experiments/fine-tuning/_lib/validate_view.py
- code/experiments/fine-tuning/_lib/presentation/frames.js

결과표 1370개 · 압축 CSV 40개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-23T00:39:09.907315+09:00

원본 파일 직접 관찰: 21개 실행, 1066개 코드·의존성 파일. 이전 commit: 0d99d4b998466ce0f3ef4208ed9094967a095b6e.

추가 11 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/fine-tuning/_lib/profile_frame_cost.py
- code/experiments/fine-tuning/_lib/profile_training_cost.py
- code/experiments/fine-tuning/_lib/summarize_training_cost.py
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning/pilot/256/training_profile/metrics/replay.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning/pilot/256/training_profile/metrics/summary.json
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning/pilot/256/training_profile/metrics/training.csv
- conversations/01a29e47-b2fb-7d03-abdf-7a991f62921d.md
- conversations/01a29e48-466e-7fb2-b532-802c23bde3cc.md
- conversations/01a29e4c-8318-74f1-814d-185a6862494f.md
- conversations/01a29e4c-8e92-7841-891f-9e51250728ad.md
- conversations/01a29e4c-9955-75f1-8930-fccfbe30e6ed.md

결과표 1372개 · 압축 CSV 40개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-23T00:59:56.956253+09:00

원본 파일 직접 관찰: 21개 실행, 1081개 코드·의존성 파일. 이전 commit: 4178f47f0c02cd7f83b66dd4a4db5273016391b9.

추가 15 / 변경 2 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/fine-tuning/_lib/image_reasoning_frozen/__init__.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/audit.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/campaign.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/core.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/engine.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/launch.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/policy.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/report.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/smoke.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/train.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/view.css
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/view.js
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/view.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/view_smoke.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/vision.py
- code/experiments/_lib/family_catalog.py
- code/experiments/fine-tuning/_lib/publish.py

결과표 1372개 · 압축 CSV 40개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-23T09:00:00.001114+09:00

원본 파일 직접 관찰: 21개 실행, 1114개 코드·의존성 파일. 이전 commit: eda3cf1dcf937757afef148eedc2ad72402a394a.

추가 54 / 변경 9 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/fine-tuning/_lib/image_reasoning_frozen/interim.css
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/interim.js
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/interim.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/interim_board.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/interim_figures.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/interim_view.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/__init__.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/benchmark.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/board.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/branch.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/branch_report.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/campaign.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/core.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/engine.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/launch.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/outcomes.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/pipeline.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/policy.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/proposals.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/publisher.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/qa.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/report.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/smoke.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/train.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/view.css
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/view.js
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/view.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/view_smoke.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/vision.py
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/behavior.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/cost.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/paired.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/performance.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/positions.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/samples.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/train.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/turns.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/profile.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/throughput.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/train_proposal_performance.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/train_proposal_samples.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/train_proposal_strata.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/training.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/val_proposal_performance.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/val_proposal_samples.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/val_proposal_strata.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/validation.csv
- code/experiments/fine-tuning/results/charades-timelens/image-reasoning-frozen/viewer.html
- reports/experiments/fine-tuning/results/charades-timelens/image-reasoning-frozen/pilot/96/APPENDIX.md
- reports/experiments/fine-tuning/results/charades-timelens/image-reasoning-frozen/pilot/96/REPORT.md
- code/experiments/fine-tuning/results/charades-timelens/image-reasoning-frozen/pilot/96/detail.html
- code/experiments/fine-tuning/results/charades-timelens/proposal-guided-image-reasoning/viewer.html
- reports/experiments/fine-tuning/results/charades-timelens/proposal-guided-image-reasoning/pilot/256/REPORT.md
- code/experiments/fine-tuning/results/charades-timelens/proposal-guided-image-reasoning/pilot/256/detail.html
- code/experiments/_lib/build_index.py
- code/experiments/_lib/family_catalog.py
- code/experiments/_lib/index_compare.js
- reports/experiments/fine-tuning/README.md
- code/experiments/fine-tuning/_lib/publish.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/report.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/view.css
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/view.js
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/view.py

결과표 1390개 · 압축 CSV 40개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-23T12:00:00.002724+09:00

원본 파일 직접 관찰: 21개 실행, 1114개 코드·의존성 파일. 이전 commit: 6104f9df623c08174071a45d25ec97b2b6e276b9.

추가 9 / 변경 4 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metadata/selection.json
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/test_behavior.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/test_latency.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/test_observation.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/test_paired.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/test_samples.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/test_scores.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/test_strata.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/validation_km.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/training.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metrics/validation.csv
- reports/experiments/fine-tuning/results/charades-timelens/proposal-guided-image-reasoning/pilot/256/REPORT.md
- code/experiments/fine-tuning/results/charades-timelens/zero-shot-gt-sft/pilot/256/detail.html

결과표 1398개 · 압축 CSV 40개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-23T17:11:52.225422+09:00

원본 파일 직접 관찰: 21개 실행, 1148개 코드·의존성 파일. 이전 commit: 3c05beaf9c3f9ebf5d594aa6584073b08417f9e6.

추가 43 / 변경 63 / 현재 원본에서 사라짐 3. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/fine-tuning/_lib/baseline_detail.js
- code/experiments/fine-tuning/_lib/board_details.js
- code/experiments/fine-tuning/_lib/comparison_report.py
- code/experiments/fine-tuning/_lib/sample_pane.css
- code/experiments/fine-tuning/_lib/sample_pane.js
- code/experiments/fine-tuning/_lib/free_single_grid/__init__.py
- code/experiments/fine-tuning/_lib/free_single_grid/board.py
- code/experiments/fine-tuning/_lib/free_single_grid/campaign.py
- code/experiments/fine-tuning/_lib/free_single_grid/core.py
- code/experiments/fine-tuning/_lib/free_single_grid/dialogue.css
- code/experiments/fine-tuning/_lib/free_single_grid/dialogue.js
- code/experiments/fine-tuning/_lib/free_single_grid/engine.py
- code/experiments/fine-tuning/_lib/free_single_grid/features.py
- code/experiments/fine-tuning/_lib/free_single_grid/launch.py
- code/experiments/fine-tuning/_lib/free_single_grid/metrics.py
- code/experiments/fine-tuning/_lib/free_single_grid/policy.py
- code/experiments/fine-tuning/_lib/free_single_grid/publisher.py
- code/experiments/fine-tuning/_lib/free_single_grid/qa.py
- code/experiments/fine-tuning/_lib/free_single_grid/report.py
- code/experiments/fine-tuning/_lib/free_single_grid/smoke.py
- code/experiments/fine-tuning/_lib/free_single_grid/train.py
- code/experiments/fine-tuning/_lib/free_single_grid/verify_state.py
- code/experiments/fine-tuning/_lib/free_single_grid/view.css
- code/experiments/fine-tuning/_lib/free_single_grid/view.js
- code/experiments/fine-tuning/_lib/free_single_grid/view.py
- code/experiments/fine-tuning/_lib/free_single_grid/vision.py
- code/experiments/fine-tuning/_lib/free_single_grid/vision_check.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/branch_ui.css
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/branch_ui.js
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/dialogue.css
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/dialogue.js
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/free-single-grid/pilot/256/metadata/selection.json
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/free-single-grid/pilot/256/metrics/paired.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/free-single-grid/pilot/256/metrics/samples.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/free-single-grid/pilot/256/metrics/summary.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/free-single-grid/pilot/256/metrics/training.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/free-single-grid/pilot/256/metrics/zero_shot.csv
- code/experiments/fine-tuning/results/charades-timelens/free-single-grid/viewer.html
- reports/experiments/fine-tuning/results/charades-timelens/free-single-grid/pilot/256/REPORT.md
- code/experiments/fine-tuning/results/charades-timelens/free-single-grid/pilot/256/detail.html
- code/experiments/fine-tuning/results/charades-timelens/method-comparison/viewer.html
- reports/experiments/fine-tuning/results/charades-timelens/method-comparison/pilot/256/REPORT.md
- code/experiments/fine-tuning/results/charades-timelens/method-comparison/pilot/256/detail.html
- code/experiments/_lib/build_index.py
- code/experiments/_lib/family_catalog.py
- code/experiments/_lib/index_catalog.css
- code/experiments/_lib/index_catalog.js
- reports/experiments/fine-tuning/README.md
- code/experiments/fine-tuning/_lib/compare.css
- code/experiments/fine-tuning/_lib/compare.js
- code/experiments/fine-tuning/_lib/confidence_text.py
- code/experiments/fine-tuning/_lib/documentation.py
- code/experiments/fine-tuning/_lib/holdout_text.py
- code/experiments/fine-tuning/_lib/publish.py
- code/experiments/fine-tuning/_lib/validate_view.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/interim.js
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/interim.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/interim_board.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/interim_view.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/report.py
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/view.js
- code/experiments/fine-tuning/_lib/image_reasoning_frozen/view.py
- code/experiments/fine-tuning/_lib/observation_bias/figures.py
- code/experiments/fine-tuning/_lib/observation_bias/report.py
- code/experiments/fine-tuning/_lib/presentation/baseline.py
- code/experiments/fine-tuning/_lib/presentation/frames.js
- code/experiments/fine-tuning/_lib/presentation/gt_focus.py
- code/experiments/fine-tuning/_lib/presentation/report.py
- code/experiments/fine-tuning/_lib/presentation/sampling_report.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/board.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/branch_report.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/outcomes.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/report.py
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/view.css
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/view.js
- code/experiments/fine-tuning/_lib/proposal_guided_image_reasoning/view.py
- code/experiments/fine-tuning/_lib/voi/report.py
- code/experiments/fine-tuning/_lib/voi/view.css
- code/experiments/fine-tuning/_lib/voi/view.js
- code/experiments/fine-tuning/_lib/voi/view.py
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/behavior.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/cost.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/paired.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/performance.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/positions.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/samples.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/turns.csv
- code/experiments/fine-tuning/results/charades-timelens/entropy-rl-tiou-rl/viewer.html
- reports/experiments/fine-tuning/results/charades-timelens/entropy-rl-tiou-rl/pilot/256/APPENDIX.md
- reports/experiments/fine-tuning/results/charades-timelens/entropy-rl-tiou-rl/pilot/256/REPORT.md
- code/experiments/fine-tuning/results/charades-timelens/entropy-rl-tiou-rl/pilot/256/detail.html
- code/experiments/fine-tuning/results/charades-timelens/image-reasoning-frozen/viewer.html
- reports/experiments/fine-tuning/results/charades-timelens/image-reasoning-frozen/pilot/96/REPORT.md
- code/experiments/fine-tuning/results/charades-timelens/image-reasoning-frozen/pilot/96/detail.html
- code/experiments/fine-tuning/results/charades-timelens/observation-bias/viewer.html
- reports/experiments/fine-tuning/results/charades-timelens/observation-bias/pilot/96/APPENDIX.md
- reports/experiments/fine-tuning/results/charades-timelens/observation-bias/pilot/96/REPORT.md
- code/experiments/fine-tuning/results/charades-timelens/observation-bias/pilot/96/detail.html
- code/experiments/fine-tuning/results/charades-timelens/proposal-guided-image-reasoning/viewer.html
- reports/experiments/fine-tuning/results/charades-timelens/proposal-guided-image-reasoning/pilot/256/REPORT.md
- code/experiments/fine-tuning/results/charades-timelens/proposal-guided-image-reasoning/pilot/256/detail.html
- code/experiments/fine-tuning/results/charades-timelens/zero-shot-gt-sft/viewer.html
- reports/experiments/fine-tuning/results/charades-timelens/zero-shot-gt-sft/pilot/256/APPENDIX.md
- reports/experiments/fine-tuning/results/charades-timelens/zero-shot-gt-sft/pilot/256/REPORT.md
- reports/experiments/fine-tuning/results/charades-timelens/zero-shot-gt-sft/pilot/256/SPECIFICATION.md
- code/experiments/fine-tuning/results/charades-timelens/zero-shot-gt-sft/pilot/256/detail.html
- 원본 부재: code/experiments/fine-tuning/_lib/image_reasoning_frozen/interim_figures.py
- 원본 부재: evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/train.csv
- 원본 부재: reports/experiments/fine-tuning/results/charades-timelens/image-reasoning-frozen/pilot/96/APPENDIX.md

결과표 1402개 · 압축 CSV 40개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-24T00:00:00.002849+09:00

원본 파일 직접 관찰: 21개 실행, 1148개 코드·의존성 파일. 이전 commit: 0db3968ea13152be199bc51ae8f6d529d2e7a5e0.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1402개 · 압축 CSV 40개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-24T10:41:55.505432+09:00

원본 파일 직접 관찰: 21개 실행, 1170개 코드·의존성 파일. 이전 commit: 7392a21208a612748b77d422a5923b53680da0fa.

추가 31 / 변경 9 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/fine-tuning/_lib/belief_update/__init__.py
- code/experiments/fine-tuning/_lib/belief_update/board.py
- code/experiments/fine-tuning/_lib/belief_update/campaign.py
- code/experiments/fine-tuning/_lib/belief_update/core.py
- code/experiments/fine-tuning/_lib/belief_update/dialogue.js
- code/experiments/fine-tuning/_lib/belief_update/engine.py
- code/experiments/fine-tuning/_lib/belief_update/launch.py
- code/experiments/fine-tuning/_lib/belief_update/metrics.py
- code/experiments/fine-tuning/_lib/belief_update/policy.py
- code/experiments/fine-tuning/_lib/belief_update/publisher.py
- code/experiments/fine-tuning/_lib/belief_update/report.py
- code/experiments/fine-tuning/_lib/belief_update/rewards.py
- code/experiments/fine-tuning/_lib/belief_update/scoring.py
- code/experiments/fine-tuning/_lib/belief_update/smoke.py
- code/experiments/fine-tuning/_lib/belief_update/test_rewards.py
- code/experiments/fine-tuning/_lib/belief_update/train.py
- code/experiments/fine-tuning/_lib/belief_update/verify_state.py
- code/experiments/fine-tuning/_lib/belief_update/view.css
- code/experiments/fine-tuning/_lib/belief_update/view.js
- code/experiments/fine-tuning/_lib/belief_update/view.py
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/finetuning-cha-timelens-256-beliefupdate/pilot/256/metadata/selection.json
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/finetuning-cha-timelens-256-beliefupdate/pilot/256/metrics/candidates.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/finetuning-cha-timelens-256-beliefupdate/pilot/256/metrics/nodes.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/finetuning-cha-timelens-256-beliefupdate/pilot/256/metrics/steps.csv
- evidence/experiments/fine-tuning/artifacts/runs/charades-timelens/finetuning-cha-timelens-256-beliefupdate/pilot/256/metrics/summary.csv
- code/experiments/fine-tuning/results/charades-timelens/finetuning-cha-timelens-256-beliefupdate/viewer.html
- reports/experiments/fine-tuning/results/charades-timelens/finetuning-cha-timelens-256-beliefupdate/pilot/256/REPORT.md
- code/experiments/fine-tuning/results/charades-timelens/finetuning-cha-timelens-256-beliefupdate/pilot/256/detail.html
- conversations/01a2a525-c972-7300-8723-7ab118a73eb5.md
- conversations/01a2a525-d5b1-7680-9962-05c2d4bf09f9.md
- conversations/01a2a525-e4d2-7913-bd97-a01be61073a6.md
- code/experiments/_lib/build_index.py
- code/experiments/_lib/family_catalog.py
- code/experiments/_lib/family_view.js
- reports/experiments/fine-tuning/README.md
- code/experiments/fine-tuning/_lib/board_details.js
- code/experiments/fine-tuning/_lib/comparison_report.py
- code/experiments/fine-tuning/_lib/publish.py
- reports/experiments/fine-tuning/results/charades-timelens/method-comparison/pilot/256/REPORT.md
- code/experiments/fine-tuning/results/charades-timelens/method-comparison/pilot/256/detail.html

결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-24T15:00:00.001214+09:00

원본 파일 직접 관찰: 21개 실행, 1170개 코드·의존성 파일. 이전 commit: 3f4076e47bb53e4d29686cadb114235876b8e3ee.

추가 1 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- conversations/01a2a525-52f6-7720-81b9-894a9b136c97.md

결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-25T00:00:00.001717+09:00

원본 파일 직접 관찰: 21개 실행, 1170개 코드·의존성 파일. 이전 commit: ab04b72c9fdd271cf9b108d470990e969ec88354.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-26T00:00:00.004431+09:00

원본 파일 직접 관찰: 21개 실행, 1170개 코드·의존성 파일. 이전 commit: 8d70421e9d78e8403bbb7f828cb41668468ee234.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-27T00:00:00.001074+09:00

원본 파일 직접 관찰: 21개 실행, 1170개 코드·의존성 파일. 이전 commit: 7f7afef2549570f742ce9b5057889291c414ffb5.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-28T00:00:00.001758+09:00

원본 파일 직접 관찰: 21개 실행, 1170개 코드·의존성 파일. 이전 commit: 4ba123636dd19d517b1d6f402a118e241fa85a84.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-28T19:16:26.601087+09:00

원본 파일 직접 관찰: 21개 실행, 1170개 코드·의존성 파일. 이전 commit: 703f786b7bb91e8df167cca149823141d7761e6b.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-28T21:00:00.003669+09:00

원본 파일 직접 관찰: 21개 실행, 1170개 코드·의존성 파일. 이전 commit: 68abf7be77140415faeef83c6a988d3b99c10a24.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-29T00:00:00.004306+09:00

원본 파일 직접 관찰: 21개 실행, 1182개 코드·의존성 파일. 이전 commit: e5fb9c3cf8fe00ac5ab38e40b02452e854aadd3a.

추가 17 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/pointwise_probe_analysis.py
- code/experiments/zero-shot/_lib/pointwise_probe_core.py
- code/experiments/zero-shot/_lib/pointwise_probe_diagnostic.py
- code/experiments/zero-shot/_lib/pointwise_probe_frames.py
- code/experiments/zero-shot/_lib/pointwise_probe_manage.py
- code/experiments/zero-shot/_lib/pointwise_probe_runtime.py
- code/experiments/zero-shot/_lib/pointwise_probe_smoke.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/code/pointwise_probe_core.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/code/pointwise_probe_frames.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/code/pointwise_probe_manage.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/code/pointwise_probe_runtime.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/code/pointwise_probe_smoke.py
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/validation/cohort.json
- reports/experiments/zero-shot/results/query/pointwise_probe/pilot/900/SPEC.md

결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-29T03:38:14.914081+09:00

원본 파일 직접 관찰: 21개 실행, 1190개 코드·의존성 파일. 이전 commit: affaecdc8787747e6e7c4a6c4bf57da3b04591e4.

추가 22 / 변경 12 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/pointwise_probe_equality.py
- code/experiments/zero-shot/_lib/pointwise_probe_figures.py
- code/experiments/zero-shot/_lib/pointwise_probe_report.py
- code/experiments/zero-shot/_lib/pointwise_probe_view.py
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_probe/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/compute_cost/statistics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/figures/answer_changes.png
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/figures/paired.png
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/figures/performance.png
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/figures/probe_count.png
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/figures/rules.png
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/figures/samples.png
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/figures/stages.png
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/figures/yes_by_position.png
- code/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/web/view.css
- code/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/web/view.js
- code/experiments/zero-shot/results/query/pointwise_probe/viewer.html
- reports/experiments/zero-shot/results/query/pointwise_probe/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/query/pointwise_probe/pilot/900/APPENDIX_COMPUTE.md
- reports/experiments/zero-shot/results/query/pointwise_probe/pilot/900/REPORT.md
- code/experiments/zero-shot/results/query/pointwise_probe/pilot/900/detail.html
- reports/experiments/zero-shot/results/query/pointwise_probe/pilot/overview/REPORT.md
- code/experiments/_lib/family_catalog.py
- reports/experiments/zero-shot/README.md
- code/experiments/zero-shot/_lib/pointwise_probe_analysis.py
- code/experiments/zero-shot/_lib/pointwise_probe_runtime.py
- reports/experiments/zero-shot/artifacts/README.md
- code/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/code/pointwise_probe_manage.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/code/pointwise_probe_runtime.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/code/pointwise_probe_smoke.py
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_probe/pilot/900/validation/cohort.json
- reports/experiments/zero-shot/results/query/pointwise_probe/pilot/900/SPEC.md

결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-29T09:00:00.000872+09:00

원본 파일 직접 관찰: 21개 실행, 1207개 코드·의존성 파일. 이전 commit: 26c26f1642805dfe11192eeaca203916f07856a3.

추가 25 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/analysis.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/check_export.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/check_view.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/detail.css
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/detail.js
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/inference.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/plots.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/preflight.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/publish.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/reporting.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/run.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/start.sh
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/study.py
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/web/detail.css
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/web/detail.js
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/web/view_manifest.json
- code/experiments/zero-shot/results/query/pointwise_integration/viewer.html
- reports/experiments/zero-shot/results/query/pointwise_integration/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/query/pointwise_integration/pilot/900/DEVIATIONS.md
- reports/experiments/zero-shot/results/query/pointwise_integration/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/query/pointwise_integration/pilot/900/SPEC.md
- code/experiments/zero-shot/results/query/pointwise_integration/pilot/900/detail.html

결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-29T12:00:00.004839+09:00

원본 파일 직접 관찰: 21개 실행, 1215개 코드·의존성 파일. 이전 commit: 5d7f1e5edda0898ec116069e1a4c8d16bf96caee.

추가 8 / 변경 11 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/check_acceleration.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/decode_graph.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/graph_runtime.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/resume_graph.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/scoring.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/text_batch.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/throughput.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/verify_graph.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/analysis.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/detail.js
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/publish.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/reporting.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/start.sh
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/web/detail.js
- reports/experiments/zero-shot/results/query/pointwise_integration/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/query/pointwise_integration/pilot/900/DEVIATIONS.md
- reports/experiments/zero-shot/results/query/pointwise_integration/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/query/pointwise_integration/pilot/900/SPEC.md

결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-29T14:27:29.976450+09:00

원본 파일 직접 관찰: 21개 실행, 1215개 코드·의존성 파일. 이전 commit: 29311a93cd785c1642f0c4e71d85b47889d759a6.

추가 9 / 변경 5 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/analyses/summary.json
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/compute_cost/summary.json
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/figures/conditions.png
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/figures/decoy.png
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/figures/flip_curve.png
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/figures/timeline_decoy.png
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/figures/timeline_gain.png
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/figures/timeline_loss.png
- conversations/01a2be09-e069-7272-9caa-89cc18199e43.md
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/web/view_manifest.json
- reports/experiments/zero-shot/results/query/pointwise_integration/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/query/pointwise_integration/pilot/900/DEVIATIONS.md
- reports/experiments/zero-shot/results/query/pointwise_integration/pilot/900/REPORT.md

결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-29T15:09:36.717976+09:00

원본 파일 직접 관찰: 21개 실행, 1232개 코드·의존성 파일. 이전 commit: 05b219067ea5abfffbe5ec2e97987f29472fde30.

추가 18 / 변경 31 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/_lib/check_result_rows.py
- code/experiments/_lib/result_rows.css
- code/experiments/_lib/result_rows.js
- code/experiments/attention/_lib/attention_reports.py
- code/experiments/similarity/_lib/adjacent_report.py
- code/experiments/zero-shot/_lib/gt_density_pilot_report.py
- code/experiments/zero-shot/_lib/pointwise_integration/detail.css
- code/experiments/zero-shot/_lib/pointwise_integration/detail.js
- code/experiments/zero-shot/_lib/pointwise_integration/first_stage.css
- code/experiments/zero-shot/_lib/pointwise_integration/first_stage.js
- code/experiments/zero-shot/_lib/pointwise_integration/guide.css
- code/experiments/zero-shot/_lib/pointwise_integration/guide.py
- code/experiments/zero-shot/_lib/pointwise_integration/plots.py
- code/experiments/zero-shot/_lib/pointwise_integration/refresh.py
- code/experiments/zero-shot/_lib/pointwise_integration/report_methods.py
- code/experiments/zero-shot/_lib/pointwise_integration/reporting.py
- code/experiments/zero-shot/_lib/pointwise_integration/validate.py
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/overview/web/view_manifest.json
- reports/experiments/_lib/README.md
- code/experiments/_lib/build_index.py
- code/experiments/_lib/check_comparison.py
- code/experiments/_lib/check_family_views.py
- code/experiments/_lib/family_catalog.py
- code/experiments/_lib/history_controls.js
- code/experiments/_lib/index_compare.js
- code/experiments/_lib/refresh_result_servers.py
- code/experiments/attention/_lib/thinking_live_benchmark.py
- code/experiments/attention/_lib/thinking_pilot.py
- code/experiments/attention/_lib/thinking_pilot_live.py
- code/experiments/attention/_lib/timelens_order.py
- code/experiments/similarity/_lib/adjacent_similarity.py
- code/experiments/zero-shot/_lib/gt_density_pilot.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/analysis.py
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/code/publish.py
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/figures/conditions.png
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/figures/decoy.png
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/figures/flip_curve.png
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/figures/timeline_decoy.png
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/figures/timeline_gain.png
- evidence/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/figures/timeline_loss.png
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/web/detail.css
- code/experiments/zero-shot/artifacts/runs/query/pointwise_integration/pilot/900/web/detail.js
- code/experiments/zero-shot/results/query/pointwise_integration/viewer.html
- reports/experiments/zero-shot/results/query/pointwise_integration/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/query/pointwise_integration/pilot/900/DEVIATIONS.md
- reports/experiments/zero-shot/results/query/pointwise_integration/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/query/pointwise_integration/pilot/900/SPEC.md
- code/experiments/zero-shot/results/query/pointwise_integration/pilot/900/detail.html
- conversations/01a2be09-e069-7272-9caa-89cc18199e43.md

결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-29T15:28:03.948242+09:00

원본 파일 직접 관찰: 21개 실행, 1232개 코드·의존성 파일. 이전 commit: 94856cc21b4b22bf079647e96f7f4b5e1b4b69fb.

추가 1 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- reports/experiments/_shared/video-inputs.md
- conversations/01a2be09-e069-7272-9caa-89cc18199e43.md

결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-29T15:33:09.411073+09:00

원본 파일 직접 관찰: 21개 실행, 1232개 코드·의존성 파일. 이전 commit: 4d7bca057714df3cfaeb4a9067abf25f97179d6b.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-29T15:38:19.448763+09:00

원본 파일 직접 관찰: 21개 실행, 1232개 코드·의존성 파일. 이전 commit: a6215d7a474d7e31be4d69bf37c60c03cc1a66a4.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-29T15:43:27.146794+09:00

원본 파일 직접 관찰: 21개 실행, 1232개 코드·의존성 파일. 이전 commit: 4e89511d6140dbea387b23a883f2f09b05f5d5fc.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-29T18:00:00.002799+09:00

원본 파일 직접 관찰: 21개 실행, 1232개 코드·의존성 파일. 이전 commit: e569b34bdf2d007c27321fdbee1c08245908bdc8.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-29T21:00:00.003895+09:00

원본 파일 직접 관찰: 21개 실행, 1232개 코드·의존성 파일. 이전 commit: 56b828d5e053f1a0ec1d6f51c98cf70e48dc5193.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1406개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-29T22:08:32.831597+09:00

원본 파일 직접 관찰: 21개 실행, 1241개 코드·의존성 파일. 이전 commit: 46655249bf29d92c69d634487d63e7962ebda59d.

추가 18 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/rollout_tree.py
- code/experiments/zero-shot/_lib/rollout_tree_build.py
- code/experiments/zero-shot/_lib/rollout_tree_example.py
- code/experiments/zero-shot/_lib/rollout_tree_expand.py
- code/experiments/zero-shot/_lib/rollout_tree_gpu.py
- code/experiments/zero-shot/_lib/rollout_tree_run.py
- code/experiments/zero-shot/_lib/rollout_tree_sources.py
- code/experiments/zero-shot/_lib/rollout_tree_time.py
- code/experiments/zero-shot/_lib/test_rollout_tree_time.py
- evidence/experiments/zero-shot/artifacts/common/rollout_tree/qwen3vl8b-instruct_fps2_px100352_video-query/history.csv
- evidence/experiments/zero-shot/artifacts/common/rollout_tree/qwen3vl8b-instruct_fps2_px100352_video-query/queries.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metrics/merge.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metrics/merge_below_99.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metrics/merge_coverage.csv
- conversations/01a2c1e5-1e93-7ce0-9d3e-64867c4c2cdb.md
- conversations/01a2c1e5-2fd7-7b73-8e15-bda9bb2e18d6.md
- conversations/01a2c1e5-4448-7da1-9d8e-ae77a2911d8a.md

결과표 1410개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-29T22:13:28.429896+09:00

원본 파일 직접 관찰: 21개 실행, 1243개 코드·의존성 파일. 이전 commit: 987a07443a97e5a19da62d5b813cc6500341908f.

추가 3 / 변경 9 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/test_rollout_tree.py
- code/experiments/zero-shot/_lib/test_rollout_tree_expand.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metrics/merge_iou.csv
- code/experiments/zero-shot/_lib/rollout_tree.py
- code/experiments/zero-shot/_lib/rollout_tree_build.py
- code/experiments/zero-shot/_lib/rollout_tree_expand.py
- code/experiments/zero-shot/_lib/rollout_tree_gpu.py
- code/experiments/zero-shot/_lib/rollout_tree_run.py
- reports/experiments/zero-shot/artifacts/README.md
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metadata/status.json
- conversations/01a2c1e5-1e93-7ce0-9d3e-64867c4c2cdb.md
- conversations/01a2c1e5-2fd7-7b73-8e15-bda9bb2e18d6.md

결과표 1411개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-29T22:18:56.709202+09:00

원본 파일 직접 관찰: 21개 실행, 1243개 코드·의존성 파일. 이전 commit: 2b871454b75f31f533aaea01697857ea71accf4f.

추가 0 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metadata/status.json

결과표 1411개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-29T22:24:14.517939+09:00

원본 파일 직접 관찰: 21개 실행, 1243개 코드·의존성 파일. 이전 commit: 55820ebd435f1cff5bbc10212d14048a6a9be241.

추가 0 / 변경 1 / 현재 원본에서 사라짐 2. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/common/rollout_tree/qwen3vl8b-instruct_fps2_px100352_video-query/history.csv
- 원본 부재: evidence/experiments/zero-shot/artifacts/common/rollout_tree/qwen3vl8b-instruct_fps2_px100352_video-query/queries.csv

결과표 1409개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-29T22:29:19.434190+09:00

원본 파일 직접 관찰: 21개 실행, 1243개 코드·의존성 파일. 이전 commit: ed29c8cebecf3edb864e787da56cbbe867c7cf31.

추가 0 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metadata/status.json

결과표 1409개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-30T00:00:00.003334+09:00

원본 파일 직접 관찰: 21개 실행, 1243개 코드·의존성 파일. 이전 commit: 7a2fed3449f05a8d0c85eed659c2ff9d62de7ca9.

추가 0 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metadata/status.json

결과표 1409개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-30T06:42:40.067376+09:00

원본 파일 직접 관찰: 21개 실행, 1243개 코드·의존성 파일. 이전 commit: 62bcea6d7a23d31664efa9fd5898b018c558a2ec.

추가 0 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metadata/status.json

결과표 1409개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-30T06:47:42.871679+09:00

원본 파일 직접 관찰: 21개 실행, 1243개 코드·의존성 파일. 이전 commit: b7755a2c9bb7db9276921ac5d3df85f185d470f5.

추가 4 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/compute_cost/queries.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metrics/expand.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metrics/expand_below_99.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metrics/expand_coverage.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metadata/status.json

결과표 1412개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-30T06:52:30.689972+09:00

원본 파일 직접 관찰: 21개 실행, 1243개 코드·의존성 파일. 이전 commit: 1cbd28fbf3239d0744f922e24bf1bff99e028582.

추가 0 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metadata/status.json

결과표 1412개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-30T16:26:24.557538+09:00

원본 파일 직접 관찰: 21개 실행, 1243개 코드·의존성 파일. 이전 commit: 5a19d0a3c409f0eb2efb43afc906c8682e056289.

추가 1 / 변경 3 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metrics/expand_iou.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metadata/status.json
- conversations/01a2c1e5-1e93-7ce0-9d3e-64867c4c2cdb.md
- conversations/01a2c1e5-4448-7da1-9d8e-ae77a2911d8a.md

결과표 1413개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-30T16:36:54.231027+09:00

원본 파일 직접 관찰: 21개 실행, 1247개 코드·의존성 파일. 이전 commit: 5ed6b347a681a75cd4ec3ad1c5ceb536619b65ac.

추가 4 / 변경 8 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/rollout_tree_precision.py
- code/experiments/zero-shot/_lib/rollout_tree_precision_gpu.py
- code/experiments/zero-shot/_lib/rollout_tree_precision_other.py
- code/experiments/zero-shot/_lib/rollout_tree_precision_sources.py
- code/experiments/zero-shot/_lib/rollout_tree.py
- code/experiments/zero-shot/_lib/rollout_tree_build.py
- code/experiments/zero-shot/_lib/rollout_tree_run.py
- code/experiments/zero-shot/_lib/test_rollout_tree.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metadata/status.json
- conversations/01a2c1e5-1e93-7ce0-9d3e-64867c4c2cdb.md
- conversations/01a2c1e5-2fd7-7b73-8e15-bda9bb2e18d6.md
- conversations/01a2c1e5-4448-7da1-9d8e-ae77a2911d8a.md

결과표 1413개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-30T16:41:51.742576+09:00

원본 파일 직접 관찰: 21개 실행, 1250개 코드·의존성 파일. 이전 commit: 3d5c61d54b2973a7bae26fd4e991000223da16ad.

추가 3 / 변경 10 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/rollout_tree_precision_publish.py
- code/experiments/zero-shot/_lib/test_rollout_tree_precision.py
- code/experiments/zero-shot/_lib/test_rollout_tree_shards.py
- code/experiments/zero-shot/_lib/rollout_tree.py
- code/experiments/zero-shot/_lib/rollout_tree_build.py
- code/experiments/zero-shot/_lib/rollout_tree_precision.py
- code/experiments/zero-shot/_lib/rollout_tree_precision_gpu.py
- code/experiments/zero-shot/_lib/rollout_tree_run.py
- reports/experiments/zero-shot/artifacts/README.md
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metadata/status.json
- conversations/01a2c1e5-1e93-7ce0-9d3e-64867c4c2cdb.md
- conversations/01a2c1e5-2fd7-7b73-8e15-bda9bb2e18d6.md
- conversations/01a2c1e5-4448-7da1-9d8e-ae77a2911d8a.md

결과표 1413개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-30T18:00:00.002227+09:00

원본 파일 직접 관찰: 21개 실행, 1250개 코드·의존성 파일. 이전 commit: 3ad609670072fb13ae9d8d9aa96b319de2222c8b.

추가 0 / 변경 3 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/rollout_tree_precision.py
- code/experiments/zero-shot/_lib/rollout_tree_precision_other.py
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metadata/status.json

결과표 1413개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-30T20:24:12.784804+09:00

원본 파일 직접 관찰: 21개 실행, 1250개 코드·의존성 파일. 이전 commit: 7866848aa94df3c664a7c85fac60370136499b34.

추가 0 / 변경 4 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metadata/status.json
- conversations/01a2c1e5-1e93-7ce0-9d3e-64867c4c2cdb.md
- conversations/01a2c1e5-2fd7-7b73-8e15-bda9bb2e18d6.md
- conversations/01a2c1e5-4448-7da1-9d8e-ae77a2911d8a.md

결과표 1413개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-30T21:00:00.003084+09:00

원본 파일 직접 관찰: 21개 실행, 1250개 코드·의존성 파일. 이전 commit: 6db9528a31989e2aa98749f562876a2db33de671.

추가 0 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metadata/status.json

결과표 1413개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-31T00:00:00.003283+09:00

원본 파일 직접 관찰: 21개 실행, 1250개 코드·의존성 파일. 이전 commit: 1e9cf3e6367b5d3af988277bfddff0bd7a454bfa.

추가 0 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metadata/status.json

결과표 1413개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-31T00:46:14.146502+09:00

원본 파일 직접 관찰: 21개 실행, 1250개 코드·의존성 파일. 이전 commit: d296cf6f5d8b4cd3c6505b1f6d8382d96389ab42.

추가 3 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/compute_cost/precision.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metrics/precision_below_99.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metrics/precision_coverage.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metadata/status.json

결과표 1416개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-31T00:51:02.671957+09:00

원본 파일 직접 관찰: 21개 실행, 1250개 코드·의존성 파일. 이전 commit: 373bf8a7272716937e4a94673b8de8db81bef458.

추가 2 / 변경 1 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metrics/precision.json
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metrics/precision_iou.csv
- evidence/experiments/zero-shot/artifacts/runs/rollout/rollout_tree/pilot/900/metadata/status.json

결과표 1417개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-31T00:55:55.659122+09:00

원본 파일 직접 관찰: 21개 실행, 1250개 코드·의존성 파일. 이전 commit: e57e165aa2acde68a3641a8637bf3db498254735.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1417개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-31T03:12:30.803537+09:00

원본 파일 직접 관찰: 21개 실행, 1250개 코드·의존성 파일. 이전 commit: d563545f10fd589f5d8a9626ee7b3e51a8849fca.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1417개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-31T03:21:45.963739+09:00

원본 파일 직접 관찰: 21개 실행, 1250개 코드·의존성 파일. 이전 commit: 1c3a28bbf9916d92d8d41d34a8143d5b27d12c0b.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1417개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-31T03:31:50.913434+09:00

원본 파일 직접 관찰: 21개 실행, 1251개 코드·의존성 파일. 이전 commit: f51ef86fd5a6e7cdae98a192a3f3bf12c675fe86.

추가 19 / 변경 1 / 현재 원본에서 사라짐 18. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/rollout_tree/__init__.py
- code/experiments/zero-shot/_lib/rollout_tree/__main__.py
- code/experiments/zero-shot/_lib/rollout_tree/build.py
- code/experiments/zero-shot/_lib/rollout_tree/example.py
- code/experiments/zero-shot/_lib/rollout_tree/expand.py
- code/experiments/zero-shot/_lib/rollout_tree/gpu.py
- code/experiments/zero-shot/_lib/rollout_tree/precision.py
- code/experiments/zero-shot/_lib/rollout_tree/precision_gpu.py
- code/experiments/zero-shot/_lib/rollout_tree/precision_other.py
- code/experiments/zero-shot/_lib/rollout_tree/precision_publish.py
- code/experiments/zero-shot/_lib/rollout_tree/precision_sources.py
- code/experiments/zero-shot/_lib/rollout_tree/sources.py
- code/experiments/zero-shot/_lib/rollout_tree/time.py
- code/experiments/zero-shot/_lib/rollout_tree/tests/__init__.py
- code/experiments/zero-shot/_lib/rollout_tree/tests/test_api.py
- code/experiments/zero-shot/_lib/rollout_tree/tests/test_expand.py
- code/experiments/zero-shot/_lib/rollout_tree/tests/test_precision.py
- code/experiments/zero-shot/_lib/rollout_tree/tests/test_shards.py
- code/experiments/zero-shot/_lib/rollout_tree/tests/test_time.py
- conversations/01a2c1e5-4448-7da1-9d8e-ae77a2911d8a.md
- 원본 부재: code/experiments/zero-shot/_lib/rollout_tree.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_tree_build.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_tree_example.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_tree_expand.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_tree_gpu.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_tree_precision.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_tree_precision_gpu.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_tree_precision_other.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_tree_precision_publish.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_tree_precision_sources.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_tree_run.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_tree_sources.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_tree_time.py
- 원본 부재: code/experiments/zero-shot/_lib/test_rollout_tree.py
- 원본 부재: code/experiments/zero-shot/_lib/test_rollout_tree_expand.py
- 원본 부재: code/experiments/zero-shot/_lib/test_rollout_tree_precision.py
- 원본 부재: code/experiments/zero-shot/_lib/test_rollout_tree_shards.py
- 원본 부재: code/experiments/zero-shot/_lib/test_rollout_tree_time.py

결과표 1417개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-31T04:14:52.374549+09:00

원본 파일 직접 관찰: 24개 실행, 1260개 코드·의존성 파일. 이전 commit: 4ce344b3dd819ef124c2e7b08fd4d0f19b92d841.

추가 385 / 변경 77 / 현재 원본에서 사라짐 376. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/audit_compact_rollouts.py
- code/experiments/zero-shot/_lib/compact_rollouts.py
- code/experiments/zero-shot/_lib/experiment_paths.py
- code/experiments/zero-shot/_lib/publish_compact_rollouts.py
- code/experiments/zero-shot/_lib/rollout_storage.py
- code/experiments/zero-shot/_lib/attribution/__init__.py
- code/experiments/zero-shot/_lib/attribution/chefer_lrp_engine.py
- code/experiments/zero-shot/_lib/attribution/chefer_lrp_rules.py
- code/experiments/zero-shot/_lib/attribution/chefer_maps_core.py
- code/experiments/zero-shot/_lib/attribution/chefer_maps_runtime.py
- code/experiments/zero-shot/_lib/attribution/greedy_attribution_cache.py
- code/experiments/zero-shot/_lib/attribution/greedy_attribution_check.py
- code/experiments/zero-shot/_lib/attribution/greedy_attribution_core.py
- code/experiments/zero-shot/_lib/attribution/greedy_attribution_hooks.py
- code/experiments/zero-shot/_lib/attribution/greedy_attribution_interpretation.py
- code/experiments/zero-shot/_lib/attribution/greedy_attribution_manage.py
- code/experiments/zero-shot/_lib/attribution/greedy_attribution_messages.py
- code/experiments/zero-shot/_lib/attribution/greedy_attribution_pixel_audit.py
- code/experiments/zero-shot/_lib/attribution/greedy_attribution_resume.py
- code/experiments/zero-shot/_lib/attribution/greedy_attribution_runtime.py
- code/experiments/zero-shot/_lib/intervention/__init__.py
- code/experiments/zero-shot/_lib/intervention/oracle_switch_check.py
- code/experiments/zero-shot/_lib/intervention/oracle_switch_controls_check.py
- code/experiments/zero-shot/_lib/intervention/oracle_switch_controls_core.py
- code/experiments/zero-shot/_lib/intervention/oracle_switch_controls_runtime.py
- code/experiments/zero-shot/_lib/intervention/oracle_switch_controls_select.py
- code/experiments/zero-shot/_lib/intervention/oracle_switch_core.py
- code/experiments/zero-shot/_lib/intervention/oracle_switch_precision.py
- code/experiments/zero-shot/_lib/intervention/oracle_switch_runtime.py
- code/experiments/zero-shot/_lib/intervention/oracle_switch_select.py
- code/experiments/zero-shot/_lib/intervention/oracle_switch_visual.py
- code/experiments/zero-shot/_lib/rollout/__init__.py
- code/experiments/zero-shot/_lib/rollout/deterministic_rollout300.py
- code/experiments/zero-shot/_lib/rollout/deterministic_rollout900.py
- code/experiments/zero-shot/_lib/rollout/deterministic_rollout_diagnostics.py
- code/experiments/zero-shot/_lib/rollout/rollout_boundary_clipping.py
- code/experiments/zero-shot/_lib/rollout/rollout_cache.py
- code/experiments/zero-shot/_lib/rollout/rollout_distribution_integrate.py
- code/experiments/zero-shot/_lib/rollout/rollout_distribution_parallel.py
- code/experiments/zero-shot/_lib/rollout/rollout_method_docs.py
- code/experiments/zero-shot/_lib/rollout/rollout_pilot_html_watch.py
- code/experiments/zero-shot/_lib/rollout/rollout_reconsideration.py
- code/experiments/zero-shot/_lib/rollout/rollout_reconsideration_check.py
- code/experiments/zero-shot/_lib/rollout/rollout_reconsideration_runtime.py
- code/experiments/zero-shot/_lib/rollout/rollout_token_distributions.py
- code/experiments/zero-shot/_lib/rollout/timelens_rollout.py
- code/experiments/zero-shot/_lib/rollout/timelens_rollout_browser.py
- code/experiments/zero-shot/_lib/rollout/timelens_rollout_manage.py
- code/experiments/zero-shot/_lib/rollout/timelens_rollout_serve.py
- code/experiments/zero-shot/_lib/search/__init__.py
- code/experiments/zero-shot/_lib/search/event_tree_check.py
- code/experiments/zero-shot/_lib/search/event_tree_core.py
- code/experiments/zero-shot/_lib/search/event_tree_runtime.py
- code/experiments/zero-shot/_lib/search/probability_budget_backend.py
- code/experiments/zero-shot/_lib/search/probability_budget_capture.py
- code/experiments/zero-shot/_lib/search/probability_budget_checks.py
- code/experiments/zero-shot/_lib/search/probability_budget_core.py
- code/experiments/zero-shot/_lib/search/probability_budget_inputs.py
- code/experiments/zero-shot/_lib/search/probability_budget_manage.py
- code/experiments/zero-shot/_lib/search/probability_budget_recording_handoff.py
- code/experiments/zero-shot/_lib/search/probability_budget_runtime.py
- code/experiments/zero-shot/_lib/search/probability_budget_search.py
- code/experiments/zero-shot/_lib/search/probability_completion_core.py
- code/experiments/zero-shot/_lib/search/probability_completion_manage.py
- code/experiments/zero-shot/_lib/search/probability_completion_models.py
- code/experiments/zero-shot/_lib/search/probability_completion_runtime.py
- code/experiments/zero-shot/_lib/search/temporal_mode_capped_check.py
- code/experiments/zero-shot/_lib/search/temporal_mode_capped_core.py
- code/experiments/zero-shot/_lib/search/temporal_mode_capped_cost.py
- code/experiments/zero-shot/_lib/search/temporal_mode_capped_cost_check.py
- code/experiments/zero-shot/_lib/search/temporal_mode_capped_cost_runtime.py
- code/experiments/zero-shot/_lib/search/temporal_mode_capped_cost_smoke.py
- code/experiments/zero-shot/_lib/search/temporal_mode_capped_runtime.py
- code/experiments/zero-shot/_lib/search/temporal_mode_capped_smoke.py
- code/experiments/zero-shot/_lib/search/temporal_mode_check.py
- code/experiments/zero-shot/_lib/search/temporal_mode_continue_pilot.py
- code/experiments/zero-shot/_lib/search/temporal_mode_core.py
- code/experiments/zero-shot/_lib/search/temporal_mode_cumulative_check.py
- code/experiments/zero-shot/_lib/search/temporal_mode_cumulative_runtime.py
- code/experiments/zero-shot/_lib/search/temporal_mode_cumulative_scope.py
- code/experiments/zero-shot/_lib/search/temporal_mode_ground_truth_check.py
- code/experiments/zero-shot/_lib/search/temporal_mode_mps_benchmark.py
- code/experiments/zero-shot/_lib/search/temporal_mode_mps_check.py
- code/experiments/zero-shot/_lib/search/temporal_mode_parallel.py
- code/experiments/zero-shot/_lib/search/temporal_mode_parallel_check.py
- code/experiments/zero-shot/_lib/search/temporal_mode_prefix_cache.py
- code/experiments/zero-shot/_lib/search/temporal_mode_prefix_cache_check.py
- code/experiments/zero-shot/_lib/search/temporal_mode_prefix_cache_runtime.py
- code/experiments/zero-shot/_lib/search/temporal_mode_runtime.py
- code/experiments/zero-shot/_lib/search/temporal_mode_scope.py
- code/experiments/zero-shot/_lib/search/temporal_mode_smoke.py
- code/experiments/zero-shot/_lib/search/temporal_mode_switch.py
- evidence/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/overview/web/view_manifest.json
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/3/chefer_maps/code/chefer_lrp_engine.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/3/chefer_maps/code/chefer_lrp_rules.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/3/chefer_maps/code/chefer_maps_core.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/3/chefer_maps/code/chefer_maps_report.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/3/chefer_maps/code/chefer_maps_runtime.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/3/chefer_maps/code/greedy_attribution_cache.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/3/chefer_maps/code/greedy_attribution_core.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/3/chefer_maps/code/greedy_attribution_runtime.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/3/chefer_maps/code/probability_budget_inputs.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/3/chefer_maps/code/probability_budget_runtime.py
- evidence/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/3/chefer_maps/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/3/chefer_maps/metadata/provenance.json
- evidence/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/3/chefer_maps/metadata/selection.json
- evidence/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/3/chefer_maps/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/300/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/300/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/600/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/600/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/code/greedy_attribution_cache.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/code/greedy_attribution_check.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/code/greedy_attribution_core.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/code/greedy_attribution_hooks.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/code/greedy_attribution_interpretation.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/code/greedy_attribution_manage.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/code/greedy_attribution_messages.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/code/greedy_attribution_pixel_audit.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/code/greedy_attribution_report.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/code/greedy_attribution_resume.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/code/greedy_attribution_runtime.py
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/code/greedy_attribution_viewer.css
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/code/greedy_attribution_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/metadata/cohort.json
- evidence/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/metadata/provenance.json
- evidence/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/validation/cohort.json
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/attribution/greedy_attribution/pilot/900/web/viewer.js
- evidence/experiments/zero-shot/artifacts/runs/intervention/oracle_switch/overview/web/view_manifest.json
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch/pilot/3/code/greedy_attribution_cache.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch/pilot/3/code/greedy_attribution_core.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch/pilot/3/code/greedy_attribution_runtime.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch/pilot/3/code/oracle_switch_check.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch/pilot/3/code/oracle_switch_core.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch/pilot/3/code/oracle_switch_previews.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch/pilot/3/code/oracle_switch_report.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch/pilot/3/code/oracle_switch_runtime.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch/pilot/3/code/oracle_switch_select.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch/pilot/3/code/oracle_switch_visual.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch/pilot/3/code/probability_budget_inputs.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch/pilot/3/code/probability_budget_runtime.py
- evidence/experiments/zero-shot/artifacts/runs/intervention/oracle_switch/pilot/3/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/intervention/oracle_switch/pilot/3/metadata/provenance.json
- evidence/experiments/zero-shot/artifacts/runs/intervention/oracle_switch/pilot/3/metadata/selection.json
- evidence/experiments/zero-shot/artifacts/runs/intervention/oracle_switch/pilot/3/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/overview/web/view_manifest.json
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/code/greedy_attribution_cache.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/code/greedy_attribution_core.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/code/greedy_attribution_runtime.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/code/oracle_switch_check.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/code/oracle_switch_controls_check.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/code/oracle_switch_controls_core.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/code/oracle_switch_controls_report.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/code/oracle_switch_controls_runtime.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/code/oracle_switch_controls_select.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/code/oracle_switch_core.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/code/oracle_switch_precision.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/code/oracle_switch_previews.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/code/oracle_switch_report.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/code/oracle_switch_runtime.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/code/oracle_switch_select.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/code/oracle_switch_visual.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/code/probability_budget_inputs.py
- code/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/code/probability_budget_runtime.py
- evidence/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/figures/entropy_gain_iou.svg
- evidence/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/metadata/provenance.json
- evidence/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/metadata/selection.json
- evidence/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/intervention/oracle_switch_controls/pilot/60/metrics/entropy_summary.json
- evidence/experiments/zero-shot/artifacts/runs/search/event_tree_search/overview/web/view_manifest.json
- code/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/300/code/reporting/event_tree_report.py
- evidence/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/300/metrics/analytic_audit.json
- evidence/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/300/metrics/paired_video_bootstrap.json
- evidence/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/300/metrics/proposals.json
- code/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/600/code/reporting/event_tree_report.py
- evidence/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/600/metrics/analytic_audit.json
- evidence/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/600/metrics/paired_video_bootstrap.json
- evidence/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/600/metrics/proposals.json
- code/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/900/code/event_tree_check.py
- code/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/900/code/event_tree_core.py
- code/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/900/code/event_tree_report.py
- code/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/900/code/event_tree_runtime.py
- code/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/900/code/reporting/event_tree_failure_analysis.py
- code/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/900/code/reporting/event_tree_report.py
- evidence/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/900/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/900/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/900/metrics/analytic_audit.json
- evidence/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/900/metrics/failure_analysis.json
- evidence/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/900/metrics/failure_analysis_per_query.json
- evidence/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/900/metrics/paired_video_bootstrap.json
- evidence/experiments/zero-shot/artifacts/runs/search/event_tree_search/pilot/900/metrics/proposals.json
- evidence/experiments/zero-shot/artifacts/runs/search/probability_budget/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/300/compute_cost/statistics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/300/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/code/probability_budget_backend.py
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/code/probability_budget_capture.py
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/code/probability_budget_checks.py
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/code/probability_budget_core.py
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/code/probability_budget_inputs.py
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/code/probability_budget_manage.py
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/code/probability_budget_recording_handoff.py
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/code/probability_budget_report.py
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/code/probability_budget_runtime.py
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/code/probability_budget_search.py
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/code/probability_budget_view_check.py
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/code/probability_budget_viewer.css
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/code/probability_budget_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/compute_cost/statistics/summary.json
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/end_to_end/code/probability_completion_core.py
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/end_to_end/code/probability_completion_manage.py
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/end_to_end/code/probability_completion_models.py
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/end_to_end/code/probability_completion_report.py
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/end_to_end/code/probability_completion_runtime.py
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/end_to_end/code/probability_completion_view_check.py
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/end_to_end/code/probability_completion_viewer.css
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/end_to_end/code/probability_completion_viewer.js
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/end_to_end/code/probability_compute_appendix.py
- evidence/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/end_to_end/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/end_to_end/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/end_to_end/metadata/status.json
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/end_to_end/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/end_to_end/web/viewer.js
- evidence/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/validation/cohort.json
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/validation/search_before_recording.py
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/web/viewer.css
- code/experiments/zero-shot/artifacts/runs/search/probability_budget/pilot/900/web/viewer.js
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/overview/web/view_manifest.json
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/300/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/300/capped_rollouts/metrics/costs.json
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/300/capped_rollouts/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/300/capped_rollouts/metrics/zero_shot_comparison.json
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/300/capped_rollouts/web/case_viewer.css
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/300/capped_rollouts/web/ground_truth.js
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/300/capped_rollouts/web/viewer.js
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/capped_rollouts/metrics/costs.json
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/capped_rollouts/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/capped_rollouts/metrics/zero_shot_comparison.json
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/capped_rollouts/web/case_viewer.css
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/capped_rollouts/web/ground_truth.js
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/capped_rollouts/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/code/temporal_mode_check.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/code/temporal_mode_core.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/code/temporal_mode_parallel.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/code/temporal_mode_parallel_check.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/code/temporal_mode_report.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/code/temporal_mode_runtime.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/code/temporal_mode_scope.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/code/temporal_mode_scope_report.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/code/temporal_mode_smoke.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/code/temporal_mode_view_check.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/code/temporal_mode_viewer.js
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/metrics/execution_scope.json
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/metrics/per_query.json
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/metrics/summary.json
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/600/web/viewer.js
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_check.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_core.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_cost.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_cost_check.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_cost_report.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_cost_runtime.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_cost_smoke.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_report.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_runtime.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_smoke.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_view_check.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_case_presentation.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_case_view_check.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_case_viewer.css
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_case_viewer.js
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_continue_pilot.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_check.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_report.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_runtime.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_scope.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_view_check.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_ground_truth.js
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_ground_truth_check.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_mps_benchmark.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_mps_check.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_prefix_cache.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_prefix_cache_check.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_prefix_cache_report.py
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_prefix_cache_runtime.py
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/metadata/config.json
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/metadata/manifest.json
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/metadata/status.json
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/metrics/costs.json
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/metrics/summary.json
- evidence/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/metrics/zero_shot_comparison.json
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/web/case_viewer.css
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/web/ground_truth.js
- code/experiments/zero-shot/artifacts/runs/search/temporal_mode_search/pilot/900/capped_rollouts/web/viewer.js
- code/experiments/zero-shot/results/attribution/greedy_attribution/viewer.html
- reports/experiments/zero-shot/results/attribution/greedy_attribution/pilot/3/chefer_maps/REPORT.md
- code/experiments/zero-shot/results/attribution/greedy_attribution/pilot/3/chefer_maps/detail.html
- reports/experiments/zero-shot/results/attribution/greedy_attribution/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/attribution/greedy_attribution/pilot/300/REPORT.md
- code/experiments/zero-shot/results/attribution/greedy_attribution/pilot/300/detail.html
- reports/experiments/zero-shot/results/attribution/greedy_attribution/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/attribution/greedy_attribution/pilot/600/REPORT.md
- code/experiments/zero-shot/results/attribution/greedy_attribution/pilot/600/detail.html
- reports/experiments/zero-shot/results/attribution/greedy_attribution/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/attribution/greedy_attribution/pilot/900/REPORT.md
- code/experiments/zero-shot/results/attribution/greedy_attribution/pilot/900/detail.html
- reports/experiments/zero-shot/results/attribution/greedy_attribution/pilot/overview/REPORT.md
- code/experiments/zero-shot/results/intervention/oracle_switch/viewer.html
- reports/experiments/zero-shot/results/intervention/oracle_switch/pilot/3/REPORT.md
- code/experiments/zero-shot/results/intervention/oracle_switch/pilot/3/detail.html
- reports/experiments/zero-shot/results/intervention/oracle_switch/pilot/overview/REPORT.md
- code/experiments/zero-shot/results/intervention/oracle_switch_controls/viewer.html
- reports/experiments/zero-shot/results/intervention/oracle_switch_controls/pilot/60/APPENDIX_ENTROPY.md
- reports/experiments/zero-shot/results/intervention/oracle_switch_controls/pilot/60/REPORT.md
- code/experiments/zero-shot/results/intervention/oracle_switch_controls/pilot/60/detail.html
- reports/experiments/zero-shot/results/intervention/oracle_switch_controls/pilot/overview/REPORT.md
- code/experiments/zero-shot/results/search/event_tree_search/viewer.html
- reports/experiments/zero-shot/results/search/event_tree_search/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/search/event_tree_search/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/search/event_tree_search/pilot/300/STRATA.md
- code/experiments/zero-shot/results/search/event_tree_search/pilot/300/viewer.html
- reports/experiments/zero-shot/results/search/event_tree_search/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/search/event_tree_search/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/search/event_tree_search/pilot/600/STRATA.md
- code/experiments/zero-shot/results/search/event_tree_search/pilot/600/viewer.html
- reports/experiments/zero-shot/results/search/event_tree_search/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/search/event_tree_search/pilot/900/FINDINGS.md
- reports/experiments/zero-shot/results/search/event_tree_search/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/search/event_tree_search/pilot/900/SPEC.md
- reports/experiments/zero-shot/results/search/event_tree_search/pilot/900/STRATA.md
- code/experiments/zero-shot/results/search/event_tree_search/pilot/900/viewer.html
- reports/experiments/zero-shot/results/search/event_tree_search/pilot/overview/REPORT.md
- code/experiments/zero-shot/results/search/probability_budget/viewer.html
- reports/experiments/zero-shot/results/search/probability_budget/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/search/probability_budget/pilot/300/APPENDIX_COMPUTE.md
- reports/experiments/zero-shot/results/search/probability_budget/pilot/300/APPENDIX_OVERLAP.md
- reports/experiments/zero-shot/results/search/probability_budget/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/search/probability_budget/pilot/300/SPEC.md
- code/experiments/zero-shot/results/search/probability_budget/pilot/300/detail.html
- reports/experiments/zero-shot/results/search/probability_budget/pilot/300/end_to_end/APPENDIX.md
- reports/experiments/zero-shot/results/search/probability_budget/pilot/300/end_to_end/REPORT.md
- reports/experiments/zero-shot/results/search/probability_budget/pilot/300/end_to_end/SPEC.md
- code/experiments/zero-shot/results/search/probability_budget/pilot/300/end_to_end/detail.html
- reports/experiments/zero-shot/results/search/probability_budget/pilot/900/APPENDIX.md
- reports/experiments/zero-shot/results/search/probability_budget/pilot/900/APPENDIX_COMPUTE.md
- reports/experiments/zero-shot/results/search/probability_budget/pilot/900/APPENDIX_OVERLAP.md
- reports/experiments/zero-shot/results/search/probability_budget/pilot/900/REPORT.md
- reports/experiments/zero-shot/results/search/probability_budget/pilot/900/SPEC.md
- code/experiments/zero-shot/results/search/probability_budget/pilot/900/detail.html
- reports/experiments/zero-shot/results/search/probability_budget/pilot/900/end_to_end/APPENDIX.md
- reports/experiments/zero-shot/results/search/probability_budget/pilot/900/end_to_end/REPORT.md
- reports/experiments/zero-shot/results/search/probability_budget/pilot/900/end_to_end/SPEC.md
- code/experiments/zero-shot/results/search/probability_budget/pilot/900/end_to_end/detail.html
- reports/experiments/zero-shot/results/search/probability_budget/pilot/overview/REPORT.md
- code/experiments/zero-shot/results/search/temporal_mode_search/viewer.html
- reports/experiments/zero-shot/results/search/temporal_mode_search/pilot/300/capped_rollouts/APPENDIX.md
- reports/experiments/zero-shot/results/search/temporal_mode_search/pilot/300/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/search/temporal_mode_search/pilot/300/capped_rollouts/SPEC.md
- code/experiments/zero-shot/results/search/temporal_mode_search/pilot/300/capped_rollouts/detail.html
- reports/experiments/zero-shot/results/search/temporal_mode_search/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/search/temporal_mode_search/pilot/600/REPORT.md
- reports/experiments/zero-shot/results/search/temporal_mode_search/pilot/600/SPEC.md
- code/experiments/zero-shot/results/search/temporal_mode_search/pilot/600/detail.html
- reports/experiments/zero-shot/results/search/temporal_mode_search/pilot/600/capped_rollouts/APPENDIX.md
- reports/experiments/zero-shot/results/search/temporal_mode_search/pilot/600/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/search/temporal_mode_search/pilot/600/capped_rollouts/SPEC.md
- code/experiments/zero-shot/results/search/temporal_mode_search/pilot/600/capped_rollouts/detail.html
- reports/experiments/zero-shot/results/search/temporal_mode_search/pilot/900/capped_rollouts/APPENDIX.md
- reports/experiments/zero-shot/results/search/temporal_mode_search/pilot/900/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/search/temporal_mode_search/pilot/900/capped_rollouts/SPEC.md
- code/experiments/zero-shot/results/search/temporal_mode_search/pilot/900/capped_rollouts/detail.html
- reports/experiments/zero-shot/results/search/temporal_mode_search/pilot/overview/REPORT.md
- reports/experiments/zero-shot/results/search/temporal_mode_search/pilot/overview/capped_rollouts/REPORT.md
- reports/experiments/zero-shot/results/search/temporal_mode_search/shared/design_principles/APPENDIX.md
- reports/experiments/zero-shot/results/search/temporal_mode_search/shared/design_principles/REPORT.md
- code/experiments/_lib/build_index.py
- code/experiments/_lib/check_result_rows.py
- code/experiments/_lib/family_catalog.py
- code/experiments/_lib/reader_rollouts.py
- code/experiments/_lib/reader_search.py
- code/experiments/_lib/report_appendices.py
- code/experiments/_lib/result_rows.js
- code/experiments/_lib/reviewed_reports.py
- code/experiments/_lib/serve_index.py
- reports/experiments/zero-shot/README.md
- code/experiments/zero-shot/_lib/chefer_maps_report.py
- code/experiments/zero-shot/_lib/deterministic_oracle_diversity.py
- code/experiments/zero-shot/_lib/deterministic_rollout300_report.py
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer.py
- code/experiments/zero-shot/_lib/deterministic_rollout_viewer_check.py
- code/experiments/zero-shot/_lib/event_tree_failure_analysis.py
- code/experiments/zero-shot/_lib/event_tree_report.py
- code/experiments/zero-shot/_lib/greedy_attribution_report.py
- code/experiments/zero-shot/_lib/oracle_switch_controls_report.py
- code/experiments/zero-shot/_lib/oracle_switch_previews.py
- code/experiments/zero-shot/_lib/oracle_switch_report.py
- code/experiments/zero-shot/_lib/pointwise_probe_manage.py
- code/experiments/zero-shot/_lib/pointwise_probe_runtime.py
- code/experiments/zero-shot/_lib/pointwise_probe_smoke.py
- code/experiments/zero-shot/_lib/probability_budget_overlap.py
- code/experiments/zero-shot/_lib/probability_budget_report.py
- code/experiments/zero-shot/_lib/probability_budget_view_check.py
- code/experiments/zero-shot/_lib/probability_completion_report.py
- code/experiments/zero-shot/_lib/probability_completion_view_check.py
- code/experiments/zero-shot/_lib/probability_compute_appendix.py
- code/experiments/zero-shot/_lib/rollout_distribution_viewer.js
- code/experiments/zero-shot/_lib/rollout_distribution_viewer_check.py
- code/experiments/zero-shot/_lib/rollout_reconsideration_report.py
- code/experiments/zero-shot/_lib/rollout_reconsideration_viewer.js
- code/experiments/zero-shot/_lib/rollout_reconsideration_viewer_check.py
- code/experiments/zero-shot/_lib/saved_decoding_entropy_links.py
- code/experiments/zero-shot/_lib/semantic_branch_runtime.py
- code/experiments/zero-shot/_lib/temporal_mode_capped_cost_report.py
- code/experiments/zero-shot/_lib/temporal_mode_capped_report.py
- code/experiments/zero-shot/_lib/temporal_mode_capped_view_check.py
- code/experiments/zero-shot/_lib/temporal_mode_case_presentation.py
- code/experiments/zero-shot/_lib/temporal_mode_case_view_check.py
- code/experiments/zero-shot/_lib/temporal_mode_cumulative_report.py
- code/experiments/zero-shot/_lib/temporal_mode_cumulative_view_check.py
- code/experiments/zero-shot/_lib/temporal_mode_prefix_cache_report.py
- code/experiments/zero-shot/_lib/temporal_mode_report.py
- code/experiments/zero-shot/_lib/temporal_mode_scope_report.py
- code/experiments/zero-shot/_lib/temporal_mode_view_check.py
- code/experiments/zero-shot/_lib/timelens_rollout_report.py
- code/experiments/zero-shot/_lib/verify_entropy_error_appendix.py
- code/experiments/zero-shot/_lib/video_probe_entropy_appendix.py
- code/experiments/zero-shot/_lib/rollout_tree/__init__.py
- code/experiments/zero-shot/_lib/rollout_tree/precision_other.py
- code/experiments/zero-shot/_lib/rollout_tree/precision_sources.py
- reports/experiments/zero-shot/artifacts/README.md
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/reconsideration/web/reconsideration.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/web/distributions.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/web/reconsideration.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/web/distributions.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/web/reconsideration.js
- code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/web/distributions.js
- code/experiments/zero-shot/artifacts/runs/rollout/stochastic/pilot/300/web/viewer.js
- code/experiments/zero-shot/results/rollout/deterministic/pilot/300/viewer.html
- code/experiments/zero-shot/results/rollout/deterministic/pilot/600/viewer.html
- code/experiments/zero-shot/results/rollout/deterministic/pilot/900/viewer.html
- code/experiments/zero-shot/results/rollout/stochastic/pilot/300/report.html
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/full/9404/entropy_error/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/300/entropy_error/REPORT.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/600/APPENDIX.md
- reports/experiments/zero-shot/results/uncertainty/token_analysis/pilot/900/APPENDIX.md
- conversations/01a2c1e5-1e93-7ce0-9d3e-64867c4c2cdb.md
- conversations/01a2c1e5-2fd7-7b73-8e15-bda9bb2e18d6.md
- conversations/01a2c1e5-4448-7da1-9d8e-ae77a2911d8a.md
- 원본 부재: code/experiments/zero-shot/_lib/chefer_lrp_engine.py
- 원본 부재: code/experiments/zero-shot/_lib/chefer_lrp_rules.py
- 원본 부재: code/experiments/zero-shot/_lib/chefer_maps_core.py
- 원본 부재: code/experiments/zero-shot/_lib/chefer_maps_runtime.py
- 원본 부재: code/experiments/zero-shot/_lib/deterministic_rollout300.py
- 원본 부재: code/experiments/zero-shot/_lib/deterministic_rollout900.py
- 원본 부재: code/experiments/zero-shot/_lib/deterministic_rollout_diagnostics.py
- 원본 부재: code/experiments/zero-shot/_lib/event_tree_check.py
- 원본 부재: code/experiments/zero-shot/_lib/event_tree_core.py
- 원본 부재: code/experiments/zero-shot/_lib/event_tree_runtime.py
- 원본 부재: code/experiments/zero-shot/_lib/greedy_attribution_cache.py
- 원본 부재: code/experiments/zero-shot/_lib/greedy_attribution_check.py
- 원본 부재: code/experiments/zero-shot/_lib/greedy_attribution_core.py
- 원본 부재: code/experiments/zero-shot/_lib/greedy_attribution_hooks.py
- 원본 부재: code/experiments/zero-shot/_lib/greedy_attribution_interpretation.py
- 원본 부재: code/experiments/zero-shot/_lib/greedy_attribution_manage.py
- 원본 부재: code/experiments/zero-shot/_lib/greedy_attribution_messages.py
- 원본 부재: code/experiments/zero-shot/_lib/greedy_attribution_pixel_audit.py
- 원본 부재: code/experiments/zero-shot/_lib/greedy_attribution_resume.py
- 원본 부재: code/experiments/zero-shot/_lib/greedy_attribution_runtime.py
- 원본 부재: code/experiments/zero-shot/_lib/oracle_switch_check.py
- 원본 부재: code/experiments/zero-shot/_lib/oracle_switch_controls_check.py
- 원본 부재: code/experiments/zero-shot/_lib/oracle_switch_controls_core.py
- 원본 부재: code/experiments/zero-shot/_lib/oracle_switch_controls_runtime.py
- 원본 부재: code/experiments/zero-shot/_lib/oracle_switch_controls_select.py
- 원본 부재: code/experiments/zero-shot/_lib/oracle_switch_core.py
- 원본 부재: code/experiments/zero-shot/_lib/oracle_switch_precision.py
- 원본 부재: code/experiments/zero-shot/_lib/oracle_switch_runtime.py
- 원본 부재: code/experiments/zero-shot/_lib/oracle_switch_select.py
- 원본 부재: code/experiments/zero-shot/_lib/oracle_switch_visual.py
- 원본 부재: code/experiments/zero-shot/_lib/probability_budget_backend.py
- 원본 부재: code/experiments/zero-shot/_lib/probability_budget_capture.py
- 원본 부재: code/experiments/zero-shot/_lib/probability_budget_checks.py
- 원본 부재: code/experiments/zero-shot/_lib/probability_budget_core.py
- 원본 부재: code/experiments/zero-shot/_lib/probability_budget_inputs.py
- 원본 부재: code/experiments/zero-shot/_lib/probability_budget_manage.py
- 원본 부재: code/experiments/zero-shot/_lib/probability_budget_recording_handoff.py
- 원본 부재: code/experiments/zero-shot/_lib/probability_budget_runtime.py
- 원본 부재: code/experiments/zero-shot/_lib/probability_budget_search.py
- 원본 부재: code/experiments/zero-shot/_lib/probability_completion_core.py
- 원본 부재: code/experiments/zero-shot/_lib/probability_completion_manage.py
- 원본 부재: code/experiments/zero-shot/_lib/probability_completion_models.py
- 원본 부재: code/experiments/zero-shot/_lib/probability_completion_runtime.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_boundary_clipping.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_cache.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_distribution_integrate.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_distribution_parallel.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_method_docs.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_pilot_html_watch.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_reconsideration.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_reconsideration_check.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_reconsideration_runtime.py
- 원본 부재: code/experiments/zero-shot/_lib/rollout_token_distributions.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_capped_check.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_capped_core.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_capped_cost.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_capped_cost_check.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_capped_cost_runtime.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_capped_cost_smoke.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_capped_runtime.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_capped_smoke.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_check.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_continue_pilot.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_core.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_cumulative_check.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_cumulative_runtime.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_cumulative_scope.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_ground_truth_check.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_mps_benchmark.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_mps_check.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_parallel.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_parallel_check.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_prefix_cache.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_prefix_cache_check.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_prefix_cache_runtime.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_runtime.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_scope.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_smoke.py
- 원본 부재: code/experiments/zero-shot/_lib/temporal_mode_switch.py
- 원본 부재: code/experiments/zero-shot/_lib/timelens_rollout.py
- 원본 부재: code/experiments/zero-shot/_lib/timelens_rollout_browser.py
- 원본 부재: code/experiments/zero-shot/_lib/timelens_rollout_manage.py
- 원본 부재: code/experiments/zero-shot/_lib/timelens_rollout_serve.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/overview/web/view_manifest.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/300/code/reporting/event_tree_report.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/300/metrics/analytic_audit.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/300/metrics/paired_video_bootstrap.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/300/metrics/proposals.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/600/code/reporting/event_tree_report.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/600/metrics/analytic_audit.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/600/metrics/paired_video_bootstrap.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/600/metrics/proposals.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/code/event_tree_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/code/event_tree_core.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/code/event_tree_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/code/event_tree_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/code/reporting/event_tree_failure_analysis.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/code/reporting/event_tree_report.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/metrics/analytic_audit.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/metrics/failure_analysis.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/metrics/failure_analysis_per_query.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/metrics/paired_video_bootstrap.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/metrics/proposals.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/overview/web/view_manifest.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/chefer_lrp_engine.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/chefer_lrp_rules.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/chefer_maps_core.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/chefer_maps_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/chefer_maps_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/greedy_attribution_cache.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/greedy_attribution_core.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/greedy_attribution_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/probability_budget_inputs.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/code/probability_budget_runtime.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/metadata/provenance.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/metadata/selection.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/3/chefer_maps/metadata/status.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/web/viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/web/viewer.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/web/viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/web/viewer.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_cache.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_core.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_hooks.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_interpretation.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_manage.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_messages.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_pixel_audit.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_resume.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/code/greedy_attribution_viewer.js
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/metadata/cohort.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/metadata/provenance.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/validation/cohort.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/web/viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/web/viewer.js
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/overview/web/view_manifest.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/greedy_attribution_cache.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/greedy_attribution_core.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/greedy_attribution_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/oracle_switch_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/oracle_switch_core.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/oracle_switch_previews.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/oracle_switch_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/oracle_switch_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/oracle_switch_select.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/oracle_switch_visual.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/probability_budget_inputs.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/code/probability_budget_runtime.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/metadata/provenance.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/metadata/selection.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/overview/web/view_manifest.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/greedy_attribution_cache.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/greedy_attribution_core.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/greedy_attribution_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_controls_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_controls_core.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_controls_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_controls_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_controls_select.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_core.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_precision.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_previews.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_select.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/oracle_switch_visual.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/probability_budget_inputs.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/code/probability_budget_runtime.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/figures/entropy_gain_iou.svg
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/metadata/provenance.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/metadata/selection.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/metrics/entropy_summary.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/overview/web/view_manifest.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/300/compute_cost/statistics/summary.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/300/metadata/status.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_backend.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_capture.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_checks.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_core.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_inputs.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_manage.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_recording_handoff.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_search.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_view_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_viewer.js
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/compute_cost/statistics/summary.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_core.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_manage.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_models.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_view_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_viewer.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_compute_appendix.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/manifest.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/status.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/web/viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/web/viewer.js
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/manifest.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/validation/cohort.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/validation/search_before_recording.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/web/viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/web/viewer.js
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/overview/web/view_manifest.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/metrics/costs.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/metrics/summary.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/metrics/zero_shot_comparison.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/web/case_viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/web/ground_truth.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/300/capped_rollouts/web/viewer.js
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metrics/costs.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metrics/summary.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/metrics/zero_shot_comparison.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/web/case_viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/web/ground_truth.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/capped_rollouts/web/viewer.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_core.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_parallel.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_parallel_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_scope.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_scope_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_smoke.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_view_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/code/temporal_mode_viewer.js
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/metadata/manifest.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/metrics/execution_scope.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/metrics/per_query.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/metrics/summary.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/600/web/viewer.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_core.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_cost.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_cost_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_cost_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_cost_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_cost_smoke.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_smoke.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_capped_view_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_case_presentation.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_case_view_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_case_viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_case_viewer.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_continue_pilot.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_runtime.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_scope.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_cumulative_view_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_ground_truth.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_ground_truth_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_mps_benchmark.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_mps_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_prefix_cache.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_prefix_cache_check.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_prefix_cache_report.py
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/code/temporal_mode_prefix_cache_runtime.py
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metadata/config.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metadata/manifest.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metadata/status.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metrics/costs.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metrics/summary.json
- 원본 부재: evidence/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/metrics/zero_shot_comparison.json
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/web/case_viewer.css
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/web/ground_truth.js
- 원본 부재: code/experiments/zero-shot/artifacts/runs/rollout/temporal_mode_search/pilot/900/capped_rollouts/web/viewer.js
- 원본 부재: code/experiments/zero-shot/results/rollout/event_tree_search/viewer.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/300/APPENDIX.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/300/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/300/STRATA.md
- 원본 부재: code/experiments/zero-shot/results/rollout/event_tree_search/pilot/300/viewer.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/600/APPENDIX.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/600/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/600/STRATA.md
- 원본 부재: code/experiments/zero-shot/results/rollout/event_tree_search/pilot/600/viewer.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/APPENDIX.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/FINDINGS.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/SPEC.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/STRATA.md
- 원본 부재: code/experiments/zero-shot/results/rollout/event_tree_search/pilot/900/viewer.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/event_tree_search/pilot/overview/REPORT.md
- 원본 부재: code/experiments/zero-shot/results/rollout/greedy_attribution/viewer.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/3/chefer_maps/REPORT.md
- 원본 부재: code/experiments/zero-shot/results/rollout/greedy_attribution/pilot/3/chefer_maps/detail.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/300/APPENDIX.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/300/REPORT.md
- 원본 부재: code/experiments/zero-shot/results/rollout/greedy_attribution/pilot/300/detail.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/600/APPENDIX.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/600/REPORT.md
- 원본 부재: code/experiments/zero-shot/results/rollout/greedy_attribution/pilot/600/detail.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/900/APPENDIX.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/900/REPORT.md
- 원본 부재: code/experiments/zero-shot/results/rollout/greedy_attribution/pilot/900/detail.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/greedy_attribution/pilot/overview/REPORT.md
- 원본 부재: code/experiments/zero-shot/results/rollout/oracle_switch/viewer.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/oracle_switch/pilot/3/REPORT.md
- 원본 부재: code/experiments/zero-shot/results/rollout/oracle_switch/pilot/3/detail.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/oracle_switch/pilot/overview/REPORT.md
- 원본 부재: code/experiments/zero-shot/results/rollout/oracle_switch_controls/viewer.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/oracle_switch_controls/pilot/60/APPENDIX_ENTROPY.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/oracle_switch_controls/pilot/60/REPORT.md
- 원본 부재: code/experiments/zero-shot/results/rollout/oracle_switch_controls/pilot/60/detail.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/oracle_switch_controls/pilot/overview/REPORT.md
- 원본 부재: code/experiments/zero-shot/results/rollout/probability_budget/viewer.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/APPENDIX.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/APPENDIX_COMPUTE.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/APPENDIX_OVERLAP.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/SPEC.md
- 원본 부재: code/experiments/zero-shot/results/rollout/probability_budget/pilot/300/detail.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/end_to_end/APPENDIX.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/end_to_end/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/probability_budget/pilot/300/end_to_end/SPEC.md
- 원본 부재: code/experiments/zero-shot/results/rollout/probability_budget/pilot/300/end_to_end/detail.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/APPENDIX.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/APPENDIX_COMPUTE.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/APPENDIX_OVERLAP.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/SPEC.md
- 원본 부재: code/experiments/zero-shot/results/rollout/probability_budget/pilot/900/detail.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/APPENDIX.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/SPEC.md
- 원본 부재: code/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/detail.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/probability_budget/pilot/overview/REPORT.md
- 원본 부재: code/experiments/zero-shot/results/rollout/temporal_mode_search/viewer.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/300/capped_rollouts/APPENDIX.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/300/capped_rollouts/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/300/capped_rollouts/SPEC.md
- 원본 부재: code/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/300/capped_rollouts/detail.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/APPENDIX.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/SPEC.md
- 원본 부재: code/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/detail.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/APPENDIX.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/SPEC.md
- 원본 부재: code/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/600/capped_rollouts/detail.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/APPENDIX.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/SPEC.md
- 원본 부재: code/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/900/capped_rollouts/detail.html
- 원본 부재: reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/overview/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/temporal_mode_search/pilot/overview/capped_rollouts/REPORT.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/temporal_mode_search/shared/design_principles/APPENDIX.md
- 원본 부재: reports/experiments/zero-shot/results/rollout/temporal_mode_search/shared/design_principles/REPORT.md

결과표 1417개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-31T04:25:10.881185+09:00

원본 파일 직접 관찰: 24개 실행, 1262개 코드·의존성 파일. 이전 commit: 4d553c55138d51993d38796c558afeeab4606a73.

추가 2 / 변경 12 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.

- code/experiments/zero-shot/_lib/finish_compact_rollouts.py
- code/experiments/zero-shot/_lib/rollout_tree/tests/test_compact_storage.py
- code/experiments/zero-shot/_lib/compact_rollouts.py
- code/experiments/zero-shot/_lib/publish_compact_rollouts.py
- code/experiments/zero-shot/_lib/timelens_rollout_report.py
- code/experiments/zero-shot/_lib/attribution/greedy_attribution_core.py
- code/experiments/zero-shot/_lib/attribution/greedy_attribution_pixel_audit.py
- code/experiments/zero-shot/_lib/intervention/oracle_switch_select.py
- code/experiments/zero-shot/_lib/rollout/rollout_distribution_integrate.py
- code/experiments/zero-shot/_lib/search/event_tree_core.py
- code/experiments/zero-shot/_lib/search/probability_budget_core.py
- code/experiments/zero-shot/_lib/search/temporal_mode_core.py
- code/experiments/zero-shot/_lib/search/temporal_mode_cumulative_scope.py
- reports/experiments/zero-shot/artifacts/README.md

결과표 1417개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-31T04:35:16.565808+09:00

원본 파일 직접 관찰: 24개 실행, 1262개 코드·의존성 파일. 이전 commit: bfd4d7cf634902f68d9835bbc7111225381e2755.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1417개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-31T09:00:00.003217+09:00

원본 파일 직접 관찰: 24개 실행, 1262개 코드·의존성 파일. 이전 commit: 0327883a56b5ebd51e6cc574d44f3f19aab3f2f8.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1417개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-31T12:00:00.002967+09:00

원본 파일 직접 관찰: 24개 실행, 1262개 코드·의존성 파일. 이전 commit: 95598b6585cd1e6474dbe5979ee24d9dc3409507.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1417개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-31T13:09:37.084322+09:00

원본 파일 직접 관찰: 24개 실행, 1262개 코드·의존성 파일. 이전 commit: d6d750a64bfb62a2e448cbf98ffc83860ccbb609.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1417개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-31T13:17:55.254002+09:00

원본 파일 직접 관찰: 24개 실행, 1262개 코드·의존성 파일. 이전 commit: c34bbc7ea1a9675aedb0414187f20c88b27d778d.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1417개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)

## 2026-12-31T15:00:00.002802+09:00

원본 파일 직접 관찰: 24개 실행, 1262개 코드·의존성 파일. 이전 commit: cf5bf9acb08f5ab8597f6d9e564e7ec4e565626f.

추가 0 / 변경 0 / 현재 원본에서 사라짐 0. 원본 보고서의 실험 시각과 이번 수집 시각은 구분한다.


결과표 1417개 · 압축 CSV 41개 · 미확보 표 0개. [결과표 목록](supplement/TABLES.md)
