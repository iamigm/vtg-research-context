# 추가 보관한 서버 CSV 32개

원본 합계 182,483,223바이트를 gzip으로 압축해 27,029,749바이트로 저장했다. 각 링크에서 압축 파일을 내려받아 풀면 원래 CSV가 복원된다.

## 일괄 복원

저장소 최상위에서 아래 명령을 실행하면 새 폴더에 원래의 디렉터리 구조로 CSV를 푼다. 기존 폴더는 덮어쓰지 않는다. 경로 인수를 생략하면 압축본과 원본의 SHA-256, 바이트 수와 표 크기만 검증한다. Python 3 표준 라이브러리만 사용한다.

```sh
python3 supplement/restore_csv.py restored-tables
```

32개 표의 데이터 행은 합계 734,211개다. 행 수는 헤더와 빈 줄을 제외한 CSV 레코드 수다. 따옴표 안의 줄바꿈은 한 레코드에 포함한다.

기존 [실험 목록](../EXPERIMENTS.json)에 크기 제한으로 빠졌던 32개의 경로와 바이트 수를 대조했다. 당시 목록에는 원본 해시가 없어 당시 내용과의 동일성은 확인할 수 없다. [검증 목록](server-tables.json)에 이전 목록과 이번에 계산한 원본·압축본 SHA-256을 보존했다.

| 원본 경로 · 압축 파일 다운로드 | 행 | 열 | CSV 바이트 | gzip 바이트 |
|---|---:|---:|---:|---:|
| [`experiments/zero-shot/artifacts/runs/baseline/all_zeroshot/overview/metrics/sample_metrics.csv`](server-tables/experiments/zero-shot/artifacts/runs/baseline/all_zeroshot/overview/metrics/sample_metrics.csv.gz) | 39,116 | 17 | 13,152,191 | 498,508 |
| [`experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency/metrics/paired_samples.csv`](server-tables/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/consistency/metrics/paired_samples.csv.gz) | 9,404 | 35 | 4,053,524 | 768,498 |
| [`experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/branch_parent_comparisons.csv`](server-tables/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/branch_parent_comparisons.csv.gz) | 8,868 | 14 | 1,674,004 | 283,245 |
| [`experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/per_query.csv`](server-tables/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/metrics/per_query.csv.gz) | 7,500 | 19 | 1,917,756 | 85,921 |
| [`experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/reconsideration/metrics/per_query.csv`](server-tables/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/300/reconsideration/metrics/per_query.csv.gz) | 5,100 | 24 | 1,523,578 | 167,439 |
| [`experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/branch_parent_comparisons.csv`](server-tables/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/branch_parent_comparisons.csv.gz) | 17,700 | 14 | 3,395,144 | 577,831 |
| [`experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/per_query.csv`](server-tables/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/metrics/per_query.csv.gz) | 15,000 | 19 | 3,852,944 | 173,553 |
| [`experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/metrics/per_query.csv`](server-tables/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/600/reconsideration/metrics/per_query.csv.gz) | 10,200 | 24 | 3,065,762 | 335,678 |
| [`experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/branch_parent_comparisons.csv`](server-tables/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/branch_parent_comparisons.csv.gz) | 26,560 | 14 | 5,107,857 | 871,263 |
| [`experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/per_query.csv`](server-tables/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/metrics/per_query.csv.gz) | 22,500 | 19 | 5,784,107 | 261,748 |
| [`experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/oracle_diversity/metrics/branches.csv`](server-tables/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/oracle_diversity/metrics/branches.csv.gz) | 26,560 | 10 | 2,663,564 | 345,399 |
| [`experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/metrics/per_query.csv`](server-tables/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/reconsideration/metrics/per_query.csv.gz) | 15,300 | 24 | 4,604,181 | 504,394 |
| [`experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/300/metrics/per_query.csv`](server-tables/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/300/metrics/per_query.csv.gz) | 9,900 | 24 | 3,131,026 | 264,603 |
| [`experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/600/metrics/per_query.csv`](server-tables/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/600/metrics/per_query.csv.gz) | 19,800 | 24 | 6,318,400 | 537,516 |
| [`experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/metrics/per_query.csv`](server-tables/experiments/zero-shot/artifacts/runs/rollout/event_tree_search/pilot/900/metrics/per_query.csv.gz) | 29,700 | 24 | 9,499,218 | 814,911 |
| [`experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metrics/per_sample.csv`](server-tables/experiments/zero-shot/artifacts/runs/sampling/fps_spatial_control/pilot/300/metrics/per_sample.csv.gz) | 6,000 | 22 | 1,534,743 | 280,561 |
| [`experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/metrics/compute_cost.csv`](server-tables/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/allocation_sweep/pilot/900/metrics/compute_cost.csv.gz) | 46,800 | 8 | 4,495,923 | 658,556 |
| [`experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/metrics/axes.csv`](server-tables/experiments/zero-shot/artifacts/runs/sampling/spatial_allocation/budget_comparison/pilot/900/metrics/axes.csv.gz) | 12,600 | 12 | 1,188,724 | 114,751 |
| [`experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/per_blue_step.csv`](server-tables/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/blue_analysis/metrics/per_blue_step.csv.gz) | 42,033 | 38 | 18,920,016 | 5,041,485 |
| [`experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/first_error_distance/metrics/per_first_error.csv`](server-tables/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/first_error_distance/metrics/per_first_error.csv.gz) | 29,124 | 13 | 3,362,164 | 594,738 |
| [`experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metrics/per_endpoint.csv`](server-tables/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metrics/per_endpoint.csv.gz) | 37,182 | 15 | 4,267,075 | 435,635 |
| [`experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metrics/per_step.csv`](server-tables/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/digit_correctness/metrics/per_step.csv.gz) | 182,440 | 32 | 49,634,053 | 5,779,712 |
| [`experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/top30_renormalized/metrics/per_query.csv`](server-tables/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/full/9404/top30_renormalized/metrics/per_query.csv.gz) | 18,808 | 18 | 5,590,308 | 1,553,377 |
| [`experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/per_step.csv`](server-tables/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/digit_correctness/metrics/per_step.csv.gz) | 5,905 | 32 | 1,613,724 | 194,177 |
| [`experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/metrics/step_metrics.csv`](server-tables/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/metrics/step_metrics.csv.gz) | 10,775 | 11 | 1,557,377 | 369,659 |
| [`experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/numeric_uncertainty/metrics/per_step.csv`](server-tables/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/numeric_uncertainty/metrics/per_step.csv.gz) | 10,775 | 14 | 1,648,862 | 325,338 |
| [`experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/prefix_entropy/metrics/per_step.csv`](server-tables/experiments/zero-shot/artifacts/runs/uncertainty/token_analysis/pilot/300/prefix_entropy/metrics/per_step.csv.gz) | 10,659 | 20 | 2,530,994 | 368,301 |
| [`experiments/attention/artifacts/runs/input_order/timelens_instruct/full/9404/metrics/sample_metrics.csv`](server-tables/experiments/attention/artifacts/runs/input_order/timelens_instruct/full/9404/metrics/sample_metrics.csv.gz) | 18,808 | 13 | 3,597,344 | 1,027,278 |
| [`experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/metrics/all_token_metrics.csv`](server-tables/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/dynamics/metrics/all_token_metrics.csv.gz) | 8,278 | 25 | 2,724,749 | 630,974 |
| [`experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/head_analysis/metrics/rankings.csv`](server-tables/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/generation/head_analysis/metrics/rankings.csv.gz) | 9,216 | 22 | 2,929,149 | 1,125,661 |
| [`experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/metrics/layer_metrics.csv`](server-tables/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/metrics/layer_metrics.csv.gz) | 10,800 | 18 | 3,206,565 | 1,162,397 |
| [`experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/metrics/metrics.csv`](server-tables/experiments/attention/artifacts/runs/token_attention/mtla/pilot/300/hidden/metrics/metrics.csv.gz) | 10,800 | 24 | 3,938,197 | 876,642 |
