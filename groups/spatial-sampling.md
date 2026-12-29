# 공간 해상도 통제와 Temporal Sampling

Nested300⊂600⊂900, 데이터셋별300 query. 공간통제v1은 두공간목표50,176/100,352픽셀 ×4조건=7,200논리응답. 후속v2는 A/B ×두공간목표 ×19조건 ×900=68,400응답 목표. 완료 전 명세·임시보고서를 최종결과로 간주하지 않는다. 11월2일 폐기된 공간 비통제10실험의 결과는 제외한다. 남은 과거 구현은 보존하되 재실행·결과복원하지 않는다. GT oracle 결과와 실제 추론 알고리즘을 구분한다.

## 실행별 보고서·관련 코드

### zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/fps_spatial_control_pilot300_v1

[SPATIAL_AUDIT.md](../reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/fps_spatial_control_pilot300_v1/SPATIAL_AUDIT.md) · [SPEC.md](../reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/fps_spatial_control_pilot300_v1/SPEC.md)

현재 관련 코드 133개. 정확한 파일목록과 설정·상태 evidence는 [실행별 manifest](../EXPERIMENTS.json)에 연결했다.

### zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/spatial_budget_pilot900_v1

[REPORT.md](../reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/spatial_budget_pilot900_v1/REPORT.md)

현재 관련 코드 133개. 정확한 파일목록과 설정·상태 evidence는 [실행별 manifest](../EXPERIMENTS.json)에 연결했다.

### zero-shot/sampling

[APPENDIX.md](../reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/APPENDIX.md) · [AXES.md](../reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/AXES.md) · [REPORT.md](../reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/REPORT.md) · [SPATIAL_AUDIT.md](../reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/SPATIAL_AUDIT.md) · [SPEC.md](../reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/SPEC.md) · [REPORT.md](../reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/overview/REPORT.md) · [APPENDIX.md](../reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/APPENDIX.md) · [A_high.md](../reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/A_high.md) · [A_low.md](../reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/A_low.md) · [B_high.md](../reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/B_high.md) · [B_low.md](../reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/B_low.md) · [REPORT.md](../reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/REPORT.md) · [SPEC.md](../reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/SPEC.md) · [REPORT.md](../reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/overview/REPORT.md) · [APPENDIX.md](../reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/300/APPENDIX.md) · [REPORT.md](../reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/300/REPORT.md) · [APPENDIX.md](../reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/600/APPENDIX.md) · [REPORT.md](../reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/600/REPORT.md) · [APPENDIX.md](../reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/900/APPENDIX.md) · [REPORT.md](../reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/900/REPORT.md) · [SPEC.md](../reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/900/SPEC.md) · [REPORT.md](../reports/experiments/zero-shot/results/sampling/spatial_allocation/budget_comparison/pilot/overview/REPORT.md)

현재 관련 코드 133개. 정확한 파일목록과 설정·상태 evidence는 [실행별 manifest](../EXPERIMENTS.json)에 연결했다.

## 관련 실험 대화

- [# Files pasted by the user:](../conversations/01a18c45-0978-7563-9999-067f29e4426e.md) — deleted
- [주요 데이터셋 메타데이터 통계 정리](../conversations/01a192da-87cd-7582-8f38-d022b7d79a99.md) — deleted
- [Charades-STA, ActivityNet, QVHilights 를 사용하는 기존 코드를 참고하여 fps, 이미지 해상도 등을 어떻게 처리하는지 봐봐. 웬만하면 최신, 검증된 학회 논문에서 공개한 코드로 조사해](../conversations/01a19350-4a1d-7572-b26c-ae796896677a.md) — deleted
- [finetuning_Cha-TimeLens_256_BeliefUpdate — 구현하고 H200 1장에서 지금 파일럿을 시작해. 사용자가 이 Ncloud VS Code Codex에 구현과 파일럿 시작을 승인했다. 계획](../conversations/01a2a525-52f6-7720-81b9-894a9b136c97.md) — active
- [finetuning_Cha-TimeLens_256_BeliefUpdate — 구현하고 H200 1장에서 지금 파일럿을 시작해. 사용자가 이 Ncloud VS Code Codex에 구현과 파일럿 시작을 승인했다. 계획](../conversations/01a2a525-c972-7300-8723-7ab118a73eb5.md) — active
- [finetuning_Cha-TimeLens_256_BeliefUpdate — 구현하고 H200 1장에서 지금 파일럿을 시작해. 사용자가 이 Ncloud VS Code Codex에 구현과 파일럿 시작을 승인했다. 계획](../conversations/01a2a525-d5b1-7680-9962-05c2d4bf09f9.md) — active
- [finetuning_Cha-TimeLens_256_BeliefUpdate — 구현하고 H200 1장에서 지금 파일럿을 시작해. 사용자가 이 Ncloud VS Code Codex에 구현과 파일럿 시작을 승인했다. 계획](../conversations/01a2a525-e4d2-7913-bd97-a01be61073a6.md) — active
- [\# Pointwise 2차: 메모 주입 실험 (pilot 900) — 무인 야간 실행\](../conversations/01a2be09-e069-7272-9caa-89cc18199e43.md) — active
- [# 실험 명세서: zero-shot baseline rollout tree 통합과 확장](../conversations/01a2c1e5-1e93-7ce0-9d3e-64867c4c2cdb.md) — active
- [# 실험 명세서: zero-shot baseline rollout tree 통합과 확장](../conversations/01a2c1e5-2fd7-7b73-8e15-bda9bb2e18d6.md) — active
- [# 실험 명세서: zero-shot baseline rollout tree 통합과 확장](../conversations/01a2c1e5-4448-7da1-9d8e-ae77a2911d8a.md) — active
## 코드 백업

아래는 현재 구현의 연결이다. 역사적 실행 revision의 증명은 아니다. 공용 dependency는 [shared](shared.md)를 참조한다.

- [zero-shot/_lib/adaptive_temporal_finalize.py](../code/experiments/zero-shot/_lib/adaptive_temporal_finalize.py)
- [zero-shot/_lib/adaptive_temporal_prepare.py](../code/experiments/zero-shot/_lib/adaptive_temporal_prepare.py)
- [zero-shot/_lib/adaptive_temporal_provenance.py](../code/experiments/zero-shot/_lib/adaptive_temporal_provenance.py)
- [zero-shot/_lib/adaptive_temporal_report.py](../code/experiments/zero-shot/_lib/adaptive_temporal_report.py)
- [zero-shot/_lib/adaptive_temporal_sampling.py](../code/experiments/zero-shot/_lib/adaptive_temporal_sampling.py)
- [zero-shot/_lib/adaptive_temporal_validate.py](../code/experiments/zero-shot/_lib/adaptive_temporal_validate.py)
- [zero-shot/_lib/boundary_oracle_analysis.py](../code/experiments/zero-shot/_lib/boundary_oracle_analysis.py)
- [zero-shot/_lib/boundary_oracle_inputs.py](../code/experiments/zero-shot/_lib/boundary_oracle_inputs.py)
- [zero-shot/_lib/boundary_oracle_report.py](../code/experiments/zero-shot/_lib/boundary_oracle_report.py)
- [zero-shot/_lib/boundary_oracle_sampling.py](../code/experiments/zero-shot/_lib/boundary_oracle_sampling.py)
- [zero-shot/_lib/build_nested_pilots.py](../code/experiments/zero-shot/_lib/build_nested_pilots.py)
- [zero-shot/_lib/compact_selected_frames.py](../code/experiments/zero-shot/_lib/compact_selected_frames.py)
- [zero-shot/_lib/deduplicate_selected_frames.py](../code/experiments/zero-shot/_lib/deduplicate_selected_frames.py)
- [zero-shot/_lib/fps_spatial_control.py](../code/experiments/zero-shot/_lib/fps_spatial_control.py)
- [zero-shot/_lib/fps_spatial_report.py](../code/experiments/zero-shot/_lib/fps_spatial_report.py)
- [zero-shot/_lib/fps_spatial_smoke.py](../code/experiments/zero-shot/_lib/fps_spatial_smoke.py)
- [zero-shot/_lib/fps_spatial_supervisor.py](../code/experiments/zero-shot/_lib/fps_spatial_supervisor.py)
- [zero-shot/_lib/gt_actual_density.py](../code/experiments/zero-shot/_lib/gt_actual_density.py)
- [zero-shot/_lib/gt_actual_density_report.py](../code/experiments/zero-shot/_lib/gt_actual_density_report.py)
- [zero-shot/_lib/gt_dataset_diagnostics.py](../code/experiments/zero-shot/_lib/gt_dataset_diagnostics.py)
- [zero-shot/_lib/gt_density_batch.py](../code/experiments/zero-shot/_lib/gt_density_batch.py)
- [zero-shot/_lib/gt_density_combined.py](../code/experiments/zero-shot/_lib/gt_density_combined.py)
- [zero-shot/_lib/gt_density_pilot.py](../code/experiments/zero-shot/_lib/gt_density_pilot.py)
- [zero-shot/_lib/gt_density_pilot_report.py](../code/experiments/zero-shot/_lib/gt_density_pilot_report.py)
- [zero-shot/_lib/gt_density_prefetch.py](../code/experiments/zero-shot/_lib/gt_density_prefetch.py)
- [zero-shot/_lib/gt_density_queue.py](../code/experiments/zero-shot/_lib/gt_density_queue.py)
- [zero-shot/_lib/gt_density_sweep.py](../code/experiments/zero-shot/_lib/gt_density_sweep.py)
- [zero-shot/_lib/gt_density_sweep_report.py](../code/experiments/zero-shot/_lib/gt_density_sweep_report.py)
- [zero-shot/_lib/gt_fraction_comparison.py](../code/experiments/zero-shot/_lib/gt_fraction_comparison.py)
- [zero-shot/_lib/gt_threshold_report.py](../code/experiments/zero-shot/_lib/gt_threshold_report.py)
- [zero-shot/_lib/gt_video_fraction_axes.py](../code/experiments/zero-shot/_lib/gt_video_fraction_axes.py)
- [zero-shot/_lib/pilot900_actual.py](../code/experiments/zero-shot/_lib/pilot900_actual.py)
- [zero-shot/_lib/pilot900_density_report.py](../code/experiments/zero-shot/_lib/pilot900_density_report.py)
- [zero-shot/_lib/pilot900_extent.py](../code/experiments/zero-shot/_lib/pilot900_extent.py)
- [zero-shot/_lib/pilot900_inputs.py](../code/experiments/zero-shot/_lib/pilot900_inputs.py)
- [zero-shot/_lib/pilot900_overview.py](../code/experiments/zero-shot/_lib/pilot900_overview.py)
- [zero-shot/_lib/pilot900_prefetch.py](../code/experiments/zero-shot/_lib/pilot900_prefetch.py)
- [zero-shot/_lib/pilot900_report_tables.py](../code/experiments/zero-shot/_lib/pilot900_report_tables.py)
- [zero-shot/_lib/pilot900_supervisor.py](../code/experiments/zero-shot/_lib/pilot900_supervisor.py)
- [zero-shot/_lib/shared_selected_frames.py](../code/experiments/zero-shot/_lib/shared_selected_frames.py)
- [zero-shot/_lib/spatial_budget_pilot900.py](../code/experiments/zero-shot/_lib/spatial_budget_pilot900.py)
- [zero-shot/_lib/spatial_budget_recovery_check.py](../code/experiments/zero-shot/_lib/spatial_budget_recovery_check.py)
- [zero-shot/_lib/spatial_budget_report.py](../code/experiments/zero-shot/_lib/spatial_budget_report.py)
- [zero-shot/_lib/spatial_budget_runtime.py](../code/experiments/zero-shot/_lib/spatial_budget_runtime.py)
- [zero-shot/_lib/spatial_budget_supervisor.py](../code/experiments/zero-shot/_lib/spatial_budget_supervisor.py)
- [zero-shot/_lib/spatial_sweep900.py](../code/experiments/zero-shot/_lib/spatial_sweep900.py)
- [zero-shot/_lib/spatial_sweep_inputs.py](../code/experiments/zero-shot/_lib/spatial_sweep_inputs.py)
- [zero-shot/_lib/spatial_sweep_parallel_supervisor.py](../code/experiments/zero-shot/_lib/spatial_sweep_parallel_supervisor.py)
- [zero-shot/_lib/spatial_sweep_parallel_worker.py](../code/experiments/zero-shot/_lib/spatial_sweep_parallel_worker.py)
- [zero-shot/_lib/spatial_sweep_report.py](../code/experiments/zero-shot/_lib/spatial_sweep_report.py)
- [zero-shot/_lib/spatial_sweep_report_s42.py](../code/experiments/zero-shot/_lib/spatial_sweep_report_s42.py)
- [zero-shot/_lib/spatial_sweep_runtime.py](../code/experiments/zero-shot/_lib/spatial_sweep_runtime.py)
- [zero-shot/_lib/spatial_sweep_supervisor.py](../code/experiments/zero-shot/_lib/spatial_sweep_supervisor.py)
- [zero-shot/_lib/wait_for_cache_cleanup.py](../code/experiments/zero-shot/_lib/wait_for_cache_cleanup.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/adaptive_temporal_sampling.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/adaptive_temporal_sampling.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/boundary_oracle_analysis.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/boundary_oracle_analysis.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/boundary_oracle_inputs.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/boundary_oracle_inputs.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/compact_selected_frames.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/compact_selected_frames.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/fps_spatial_control.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/fps_spatial_control.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/fps_spatial_supervisor.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/fps_spatial_supervisor.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_actual_density.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_actual_density.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_dataset_diagnostics.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_dataset_diagnostics.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_density_combined.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_density_combined.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_density_pilot.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_density_pilot.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_density_prefetch.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_density_prefetch.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_density_queue.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_density_queue.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_density_sweep.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_density_sweep.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_fraction_comparison.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_fraction_comparison.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_threshold_report.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_threshold_report.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_video_fraction_axes.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/gt_video_fraction_axes.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_actual.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_actual.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_extent.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_extent.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_inputs.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_inputs.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_overview.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_overview.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_prefetch.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_prefetch.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_report_tables.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_report_tables.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_supervisor.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/pilot900_supervisor.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/spatial_budget_pilot900.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/spatial_budget_pilot900.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/spatial_budget_report.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/spatial_budget_report.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/spatial_budget_supervisor.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/spatial_budget_supervisor.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/spatial_sweep900.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/spatial_sweep900.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/spatial_sweep_parallel_supervisor.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/spatial_sweep_parallel_supervisor.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/spatial_sweep_supervisor.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/spatial_sweep_supervisor.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/wait_for_cache_cleanup.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/wait_for_cache_cleanup.py)
- [zero-shot/artifacts/runs/operations/selected_frame_cache_migration/shared/code/boundary_oracle_inputs.py](../code/experiments/zero-shot/artifacts/runs/operations/selected_frame_cache_migration/shared/code/boundary_oracle_inputs.py)
- [zero-shot/artifacts/runs/operations/selected_frame_cache_migration/shared/code/pilot900_inputs.py](../code/experiments/zero-shot/artifacts/runs/operations/selected_frame_cache_migration/shared/code/pilot900_inputs.py)
- [zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/adaptive_temporal_sampling.py](../code/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/adaptive_temporal_sampling.py)
- [zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/fps_spatial_control.py](../code/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/fps_spatial_control.py)
- [zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/shared_selected_frames.py](../code/experiments/zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/code/shared_selected_frames.py)
- [zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/fps_spatial_control.py](../code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/code/fps_spatial_control.py)
- [zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/distribution_capture/fps_spatial_control.py](../code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/distribution_capture/fps_spatial_control.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/fps_spatial_control.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/fps_spatial_control.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/fps_spatial_report.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/fps_spatial_report.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/fps_spatial_smoke.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/fps_spatial_smoke.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/fps_spatial_supervisor.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/fps_spatial_supervisor.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/initial/fps_spatial_control.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/initial/fps_spatial_control.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/initial/fps_spatial_report.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/initial/fps_spatial_report.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/initial/fps_spatial_smoke.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/initial/fps_spatial_smoke.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/initial/fps_spatial_supervisor.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/initial/fps_spatial_supervisor.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/support/adaptive_temporal_sampling.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/support/adaptive_temporal_sampling.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_control.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_control.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_report.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_report.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_smoke.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_smoke.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_supervisor.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/0f15c7b68db7490f8359aaeddd30c0c6593a2107e365cae57519d7430e98e659/fps_spatial_supervisor.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_control.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_control.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_report.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_report.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_smoke.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_smoke.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_supervisor.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/543c552cf193d7b1a385cd7926d52e8eed037f7b7e23f7ed39241e8eb66e7bcc/fps_spatial_supervisor.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/a9520c1d4f0e6cfe8672e01ee86097bca6e3be4769356590f673b0053e83051f/fps_spatial_control.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/a9520c1d4f0e6cfe8672e01ee86097bca6e3be4769356590f673b0053e83051f/fps_spatial_control.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/a9520c1d4f0e6cfe8672e01ee86097bca6e3be4769356590f673b0053e83051f/fps_spatial_report.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/a9520c1d4f0e6cfe8672e01ee86097bca6e3be4769356590f673b0053e83051f/fps_spatial_report.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/a9520c1d4f0e6cfe8672e01ee86097bca6e3be4769356590f673b0053e83051f/fps_spatial_smoke.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/a9520c1d4f0e6cfe8672e01ee86097bca6e3be4769356590f673b0053e83051f/fps_spatial_smoke.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/a9520c1d4f0e6cfe8672e01ee86097bca6e3be4769356590f673b0053e83051f/fps_spatial_supervisor.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/a9520c1d4f0e6cfe8672e01ee86097bca6e3be4769356590f673b0053e83051f/fps_spatial_supervisor.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/cf730e867c3033a02d6ba92e542f39c6e29facf3d4bbb6691afea7482d32cd19/fps_spatial_control.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/cf730e867c3033a02d6ba92e542f39c6e29facf3d4bbb6691afea7482d32cd19/fps_spatial_control.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/cf730e867c3033a02d6ba92e542f39c6e29facf3d4bbb6691afea7482d32cd19/fps_spatial_report.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/cf730e867c3033a02d6ba92e542f39c6e29facf3d4bbb6691afea7482d32cd19/fps_spatial_report.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/cf730e867c3033a02d6ba92e542f39c6e29facf3d4bbb6691afea7482d32cd19/fps_spatial_smoke.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/cf730e867c3033a02d6ba92e542f39c6e29facf3d4bbb6691afea7482d32cd19/fps_spatial_smoke.py)
- [zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/cf730e867c3033a02d6ba92e542f39c6e29facf3d4bbb6691afea7482d32cd19/fps_spatial_supervisor.py](../code/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/code/versions/cf730e867c3033a02d6ba92e542f39c6e29facf3d4bbb6691afea7482d32cd19/fps_spatial_supervisor.py)
- [zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/gt_density_batch.py](../code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/gt_density_batch.py)
- [zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/memory_fix_spatial_sweep_runtime.py](../code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/memory_fix_spatial_sweep_runtime.py)
- [zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/memory_fix_spatial_sweep_supervisor.py](../code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/memory_fix_spatial_sweep_supervisor.py)
- [zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/pilot900_inputs.py](../code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/pilot900_inputs.py)
- [zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/runtime_before_memory_fix.py](../code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/runtime_before_memory_fix.py)
- [zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/spatial_sweep900.py](../code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/spatial_sweep900.py)
- [zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/spatial_sweep_inputs.py](../code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/spatial_sweep_inputs.py)
- [zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/spatial_sweep_report.py](../code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/code/spatial_sweep_report.py)
- [zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/code/gt_density_batch.py](../code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/code/gt_density_batch.py)
- [zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/code/pilot900_inputs.py](../code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/code/pilot900_inputs.py)
- [zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/code/shared_selected_frames.py](../code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/code/shared_selected_frames.py)
- [zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/code/spatial_budget_before_overlap.py](../code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/code/spatial_budget_before_overlap.py)
- [zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/code/spatial_budget_pilot900.py](../code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/code/spatial_budget_pilot900.py)
- [zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/code/spatial_budget_report.py](../code/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/code/spatial_budget_report.py)
- [zero-shot/results/operations/selected_frame_cache_migration/viewer.html](../code/experiments/zero-shot/results/operations/selected_frame_cache_migration/viewer.html)
- [zero-shot/results/sampling/fps_spatial_control/viewer.html](../code/experiments/zero-shot/results/sampling/fps_spatial_control/viewer.html)
- [zero-shot/results/sampling/spatial_allocation/viewer.html](../code/experiments/zero-shot/results/sampling/spatial_allocation/viewer.html)
