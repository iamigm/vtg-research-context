# 보고서에서 바로 열리지 않았던 124개 경로

[대조한 Git 버전](https://github.com/iamigm/vtg-research-context/tree/0022ef1a4df5704c282aa1ead85406042c10b643)의 보고서 링크 중 대상이 비어 있던 고유 경로다. 같은 파일을 여러 번 언급해도 한 번만 센다. 서버에 지금도 존재하거나 모두 무겁다는 뜻은 아니다. [배포 방법](backup.md)에 따라 실행한 뒤 [현재 미연결 경로](http://127.0.0.1:8780/archive/pending.json)를 연다. 원본 보고서와 기존 Git 목록은 바꾸지 않는다.

- 계열별로는 zero-shot 78개 · fine-tuning 16개 · analysis 14개 · attention 6개 · similarity 6개 · dataset_metadata 4개.
- 형식별로는 JSON 102개 · HTML 6개 · JSONL 6개 · MD 2개 · PY 2개 · TXT 2개 · CSV.gz 2개 · CSV 1개 · JS 1개.
- 용량 제한 기록이 있는 파일은 11개다. 나머지는 파일 크기와 원본 존재 여부를 확인해야 한다.
- HTML 6개는 원본 화면 대신 해당 실험 보고서의 표를 검색·정렬할 수 있게 했다. 전체 원본 HTML과 118개 나머지 파일의 확보 여부는 별도다.
- 아래 JSON 11개에는 원본 미연결 표시 옆에 참고 링크를 따로 붙였다. 실패 사례 9건은 같은 이름의 그림, 유사도 실험 2건은 같은 실행의 CSV다. 대체 자료를 JSON 원본으로 계산하지 않는다.
- JSON에는 의미 일관성 실험의 개별 응답 30건, 실패 사례 9건, 실행 설정, 표본 목록, 검증 결과와 지표가 들어 있다. 개별 응답과 전체 데이터셋, 원시 추적 자료는 공개 범위를 구분한다.

아래 경로는 서버 experiments/ 기준이다. 미확인은 파일이 삭제되었다는 뜻이 아니다.

## analysis

| 번호 | 대상 경로 | 크기(바이트) | 이번 반영 |
| ---: | --- | ---: | --- |
| 1 | `analysis/failure_mode_timestamp/failure_cases/artifacts/common/configs/removed_qwen3_variant.json` | 미확인 | 원본 미확인 |
| 2 | `analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/data/cases/charades-timelens__81VSN__0.json` | 미확인 | 그림 연결 · 원본 미확인 |
| 3 | `analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/data/cases/charades-timelens__PRTAJ__3.json` | 미확인 | 그림 연결 · 원본 미확인 |
| 4 | `analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/data/cases/charades-timelens__PZ0ND__0.json` | 미확인 | 그림 연결 · 원본 미확인 |
| 5 | `analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/data/cases/charades-timelens__TCJWE__0.json` | 미확인 | 그림 연결 · 원본 미확인 |
| 6 | `analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/data/cases/charades-timelens__TIWRY__0.json` | 미확인 | 그림 연결 · 원본 미확인 |
| 7 | `analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/data/cases/qvhighlights-timelens__71Fa81Wr-dE_360.0_510.0__0.json` | 미확인 | 그림 연결 · 원본 미확인 |
| 8 | `analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/data/cases/qvhighlights-timelens__A_MFAuOwK5k_360.0_510.0__0.json` | 미확인 | 그림 연결 · 원본 미확인 |
| 9 | `analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/data/cases/qvhighlights-timelens__hm4l6e_V-hQ_360.0_510.0__0.json` | 미확인 | 그림 연결 · 원본 미확인 |
| 10 | `analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/data/cases/qvhighlights-timelens__trcIoufeEgM_210.0_360.0__0.json` | 미확인 | 그림 연결 · 원본 미확인 |
| 11 | `analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/data/cases/report.html` | 미확인 | [대응 보고서](../report-site/analysis/failure_mode_timestamp/failure_cases/results/failure_modes/input_settings/pilot/200/REPORT.md) |
| 12 | `analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/metadata/sampling_analysis.json` | 미확인 | 원본 미확인 |
| 13 | `analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/metadata/stratified_analysis.json` | 미확인 | 원본 미확인 |
| 14 | `analysis/failure_mode_timestamp/failure_cases/artifacts/runs/failure_modes/input_settings/pilot/200/validation/paired_input_validation.json` | 미확인 | 원본 미확인 |

## attention

| 번호 | 대상 경로 | 크기(바이트) | 이번 반영 |
| ---: | --- | ---: | --- |
| 15 | `attention/artifacts/runs/input_order/timelens_instruct/full/9404/validation/final_aggregation_validation.json` | 미확인 | 원본 미확인 |
| 16 | `attention/artifacts/runs/input_order/timelens_thinking/pilot/300/inputs/samples.json` | 미확인 | 원본 미확인 |
| 17 | `attention/artifacts/runs/token_attention/mtla/pilot/300/inputs/samples.json` | 미확인 | 원본 미확인 |
| 18 | `attention/artifacts/runs/token_attention/mtla/pilot/300/query/validation/final_validation.json` | 미확인 | 원본 미확인 |
| 19 | `attention/results/token_attention/mtla/pilot/300/dynamics/report.html` | 14,100,381 | [대응 보고서](../report-site/attention/results/token_attention/mtla/pilot/300/dynamics/FINDINGS.md) |
| 20 | `attention/results/token_attention/mtla/pilot/300/generation/head_analysis/report.html` | 4,831,075 | [대응 보고서](../report-site/attention/results/token_attention/mtla/pilot/300/generation/head_analysis/REPORT.md) |

## dataset_metadata

| 번호 | 대상 경로 | 크기(바이트) | 이번 반영 |
| ---: | --- | ---: | --- |
| 21 | `dataset_metadata/artifacts/runs/datasets/source_statistics/full/all_sources/20261101/sources/manifest.json` | 미확인 | 원본 미확인 |
| 22 | `dataset_metadata/artifacts/runs/datasets/source_statistics/full/all_sources/20261101/statistics/summary.json` | 미확인 | 원본 미확인 |
| 23 | `dataset_metadata/artifacts/runs/datasets/source_statistics/full/all_sources/20261101/statistics/timelens_queries.csv` | 미확인 | 원본 미확인 |
| 24 | `dataset_metadata/artifacts/runs/datasets/source_statistics/full/all_sources/20261101/validation/checks.json` | 미확인 | 원본 미확인 |

## fine-tuning

| 번호 | 대상 경로 | 크기(바이트) | 이번 반영 |
| ---: | --- | ---: | --- |
| 25 | `fine-tuning/artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/evaluation/test/A.jsonl` | 미확인 | 원본 미확인 |
| 26 | `fine-tuning/artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/evaluation/test/B.jsonl` | 미확인 | 원본 미확인 |
| 27 | `fine-tuning/artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/evaluation/test/initial.jsonl` | 미확인 | 원본 미확인 |
| 28 | `fine-tuning/artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/evaluation/test/uniform.jsonl` | 미확인 | 원본 미확인 |
| 29 | `fine-tuning/artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/evaluation/test/untrained.jsonl` | 미확인 | 원본 미확인 |
| 30 | `fine-tuning/artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metadata/TimeLens_VoI.md` | 미확인 | 원본 미확인 |
| 31 | `fine-tuning/artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metadata/run.json` | 미확인 | 원본 미확인 |
| 32 | `fine-tuning/artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metadata/scored.json` | 미확인 | 원본 미확인 |
| 33 | `fine-tuning/artifacts/runs/charades-timelens/observation-bias/pilot/96/metadata/historical_test.json` | 미확인 | 원본 미확인 |
| 34 | `fine-tuning/artifacts/runs/charades-timelens/observation-bias/pilot/96/metadata/run.json` | 미확인 | 원본 미확인 |
| 35 | `fine-tuning/artifacts/runs/charades-timelens/observation-bias/pilot/96/metadata/source/policy.py` | 미확인 | 원본 미확인 |
| 36 | `fine-tuning/artifacts/runs/charades-timelens/observation-bias/pilot/96/metadata/source/select.py` | 미확인 | 원본 미확인 |
| 37 | `fine-tuning/artifacts/runs/charades-timelens/observation-bias/pilot/96/metadata/templates.json` | 미확인 | 원본 미확인 |
| 38 | `fine-tuning/artifacts/runs/charades-timelens/observation-bias/pilot/96/validation/grammar.json` | 미확인 | 원본 미확인 |
| 39 | `fine-tuning/artifacts/runs/charades-timelens/observation-bias/pilot/96/validation/smoke.json` | 미확인 | 원본 미확인 |
| 40 | `fine-tuning/artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/evaluation/test/responses.jsonl` | 미확인 | 원본 미확인 |

## similarity

| 번호 | 대상 경로 | 크기(바이트) | 이번 반영 |
| ---: | --- | ---: | --- |
| 41 | `similarity/artifacts/runs/frame_query/cosine_2fps/full/9404/sample_metrics.json` | 미확인 | CSV 연결 · 원본 미확인 |
| 42 | `similarity/artifacts/runs/frame_query/cosine_2fps/pilot/300/sample_metrics.json` | 미확인 | CSV 연결 · 원본 미확인 |
| 43 | `similarity/artifacts/runs/frame_query/cosine_2fps/pilot/300/samples.json` | 미확인 | 원본 미확인 |
| 44 | `similarity/results/compute_cost/embedding_vs_generation_16fps/pilot/300/report.html` | 47,380,752 | [대응 보고서](../report-site/similarity/results/compute_cost/embedding_vs_generation_16fps/pilot/300/REPORT.md) |
| 45 | `similarity/results/frame_query/cosine_2fps/full/9404/report.html` | 198,674,965 | [대응 보고서](../report-site/similarity/results/frame_query/cosine_2fps/full/9404/REPORT.md) |
| 46 | `similarity/results/frame_query/cosine_2fps/pilot/300/report.html` | 6,562,387 | [대응 보고서](../report-site/similarity/results/frame_query/cosine_2fps/pilot/300/REPORT.md) |

## zero-shot

| 번호 | 대상 경로 | 크기(바이트) | 이번 반영 |
| ---: | --- | ---: | --- |
| 47 | `zero-shot/artifacts/common/predictions/legacy/README.md` | 미확인 | 원본 미확인 |
| 48 | `zero-shot/artifacts/common/predictions/legacy/cohorts/pilot_300/samples.json` | 미확인 | 원본 미확인 |
| 49 | `zero-shot/artifacts/common/predictions/legacy/cohorts/pilot_300/selection.json` | 미확인 | 원본 미확인 |
| 50 | `zero-shot/artifacts/runs/baseline/all_zeroshot/overview/metadata/sources.json` | 10,711,713 | 원본 미확인 |
| 51 | `zero-shot/artifacts/runs/baseline/input_order/overview/consistency/metadata/source_manifest.json` | 미확인 | 원본 미확인 |
| 52 | `zero-shot/artifacts/runs/baseline/input_order/overview/consistency/validation/token_trace_audit.json` | 미확인 | 원본 미확인 |
| 53 | `zero-shot/artifacts/runs/baseline/input_order/overview/consistency/validation/viewer_source_audit.json` | 미확인 | 원본 미확인 |
| 54 | `zero-shot/artifacts/runs/operations/inference_performance/full/9404/metadata/cache_tuning.json` | 미확인 | 원본 미확인 |
| 55 | `zero-shot/artifacts/runs/operations/inference_performance/full/9404/metadata/observation.json` | 미확인 | 원본 미확인 |
| 56 | `zero-shot/artifacts/runs/operations/inference_performance/full/9404/metadata/observation_after.json` | 미확인 | 원본 미확인 |
| 57 | `zero-shot/artifacts/runs/operations/inference_performance/full/9404/metadata/preparation.json` | 미확인 | 원본 미확인 |
| 58 | `zero-shot/artifacts/runs/operations/inference_performance/full/9404/metadata/qwen25_cpu_profile.txt` | 미확인 | 원본 미확인 |
| 59 | `zero-shot/artifacts/runs/operations/inference_performance/full/9404/metadata/qwen3_cpu_profile.txt` | 미확인 | 원본 미확인 |
| 60 | `zero-shot/artifacts/runs/operations/inference_performance/full/9404/metadata/tuning.json` | 미확인 | 원본 미확인 |
| 61 | `zero-shot/artifacts/runs/operations/inference_performance/full/9404/validation/cache_validation.json` | 미확인 | 원본 미확인 |
| 62 | `zero-shot/artifacts/runs/operations/inference_performance/full/9404/validation/ready_order_validation.json` | 미확인 | 원본 미확인 |
| 63 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/metadata/report_provenance.json` | 미확인 | 원본 미확인 |
| 64 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00054.json` | 미확인 | 원본 미확인 |
| 65 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00205.json` | 미확인 | 원본 미확인 |
| 66 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00218.json` | 미확인 | 원본 미확인 |
| 67 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00245.json` | 미확인 | 원본 미확인 |
| 68 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00261.json` | 미확인 | 원본 미확인 |
| 69 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00263.json` | 미확인 | 원본 미확인 |
| 70 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00356.json` | 미확인 | 원본 미확인 |
| 71 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00376.json` | 미확인 | 원본 미확인 |
| 72 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00386.json` | 미확인 | 원본 미확인 |
| 73 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00459.json` | 미확인 | 원본 미확인 |
| 74 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00027.json` | 미확인 | 원본 미확인 |
| 75 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00103.json` | 미확인 | 원본 미확인 |
| 76 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00109.json` | 미확인 | 원본 미확인 |
| 77 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00123.json` | 미확인 | 원본 미확인 |
| 78 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00131.json` | 미확인 | 원본 미확인 |
| 79 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00178.json` | 미확인 | 원본 미확인 |
| 80 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00188.json` | 미확인 | 원본 미확인 |
| 81 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00285.json` | 미확인 | 원본 미확인 |
| 82 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00293.json` | 미확인 | 원본 미확인 |
| 83 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00323.json` | 미확인 | 원본 미확인 |
| 84 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00014.json` | 미확인 | 원본 미확인 |
| 85 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00052.json` | 미확인 | 원본 미확인 |
| 86 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00055.json` | 미확인 | 원본 미확인 |
| 87 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00062.json` | 미확인 | 원본 미확인 |
| 88 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00066.json` | 미확인 | 원본 미확인 |
| 89 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00089.json` | 미확인 | 원본 미확인 |
| 90 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00094.json` | 미확인 | 원본 미확인 |
| 91 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00115.json` | 미확인 | 원본 미확인 |
| 92 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00143.json` | 미확인 | 원본 미확인 |
| 93 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00147.json` | 미확인 | 원본 미확인 |
| 94 | `zero-shot/artifacts/runs/query/semantic_branch_consistency/pilot/30/validation/report.json` | 미확인 | 원본 미확인 |
| 95 | `zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metadata/entropy_sources.json` | 미확인 | 원본 미확인 |
| 96 | `zero-shot/artifacts/runs/rollout/deterministic/pilot/900/oracle_diversity/metrics/per_query.json` | 6,731,074 | 원본 미확인 |
| 97 | `zero-shot/artifacts/runs/rollout/deterministic/pilot/900/validation/entropy_checks.json` | 미확인 | 원본 미확인 |
| 98 | `zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/300/metadata/source_records.json` | 미확인 | 원본 미확인 |
| 99 | `zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/600/metadata/source_records.json` | 미확인 | 원본 미확인 |
| 100 | `zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/metadata/source_records.json` | 미확인 | 원본 미확인 |
| 101 | `zero-shot/artifacts/runs/rollout/greedy_attribution/pilot/900/validation/pixel_sum_audit.json` | 미확인 | 원본 미확인 |
| 102 | `zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/analyses/preview_manifest.json` | 미확인 | 원본 미확인 |
| 103 | `zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/queries/activitynet-timelens_00812.json` | 미확인 | 원본 미확인 |
| 104 | `zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/queries/charades-timelens_00810.json` | 미확인 | 원본 미확인 |
| 105 | `zero-shot/artifacts/runs/rollout/oracle_switch/pilot/3/queries/qvhighlights-timelens_00229.json` | 미확인 | 원본 미확인 |
| 106 | `zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/metadata/entropy_sources.json` | 미확인 | 원본 미확인 |
| 107 | `zero-shot/artifacts/runs/rollout/oracle_switch_controls/pilot/60/validation/entropy_checks.json` | 미확인 | 원본 미확인 |
| 108 | `zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/analyses/interval_overlap.json` | 미확인 | 원본 미확인 |
| 109 | `zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/validation/interval_overlap.json` | 미확인 | 원본 미확인 |
| 110 | `zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/diagnostics/discarded_2fps_8fps_spatial_audit.json` | 미확인 | 원본 미확인 |
| 111 | `zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/validation/final.json` | 미확인 | 원본 미확인 |
| 112 | `zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/validation/recovery_20261103.json` | 미확인 | 원본 미확인 |
| 113 | `zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/web/manifest.js` | 6,471,337 | 원본 미확인 |
| 114 | `zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/within_path/metrics/per_path.json` | 21,073,458 | 원본 미확인 |
| 115 | `zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/entropy_error/validation/checks.json` | 미확인 | 원본 미확인 |
| 116 | `zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/metrics/viewer_catalog.json` | 24,255,904 | 원본 미확인 |
| 117 | `zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/top30_renormalized/metadata/sources.json` | 5,497,387 | 원본 미확인 |
| 118 | `zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/top30_renormalized/metrics/per_step.csv.gz` | 미확인 | 원본 미확인 |
| 119 | `zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/top30_renormalized/validation/numerical.json` | 미확인 | 원본 미확인 |
| 120 | `zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/entropy_error/validation/checks.json` | 미확인 | 원본 미확인 |
| 121 | `zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/integrated/sources/endpoint_gt_entropy/trajectories.json` | 미확인 | 원본 미확인 |
| 122 | `zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/prefix_entropy/metadata/trajectories.json` | 미확인 | 원본 미확인 |
| 123 | `zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/top30_renormalized/metrics/per_step.csv.gz` | 미확인 | 원본 미확인 |
| 124 | `zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/top30_renormalized/validation/numerical.json` | 미확인 | 원본 미확인 |
