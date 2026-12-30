# 실험 산출물 저장소

## 실험별 경로

`runs/`의 원자료와 `../results/`의 viewer·보고서는 아래 상대 경로를 공유한다. 기존 실험 ID와 pilot 범위는 유지한다.

| 목적 | 실험 경로 | 실행 코드 |
|---|---|---|
| 답변 생성 | [rollout/](runs/rollout/) 아래 `deterministic`, `stochastic` | [rollout/](../_lib/rollout/) |
| 후보 탐색 | [search/](runs/search/) 아래 `event_tree_search`, `probability_budget`, `temporal_mode_search` | [search/](../_lib/search/) |
| 기여도 측정 | [attribution/greedy_attribution/](runs/attribution/greedy_attribution/) | [attribution/](../_lib/attribution/) |
| 개입과 대조 | [intervention/](runs/intervention/) 아래 `oracle_switch`, `oracle_switch_controls` | [intervention/](../_lib/intervention/) |

공용 tree는 [common/rollout_tree/](common/rollout_tree/)에, 구축 과정은 [runs/rollout/rollout_tree/](runs/rollout/rollout_tree/)에 둔다. [rollout_tree 패키지](../_lib/rollout_tree/)에는 CPU 리더와 구축 코드, 테스트가 있다. `_lib/` 바로 아래에는 공용 모듈과 Result Studio가 배포한 보고서·viewer 코드도 있다.

과거 실행의 `code/` 사본과 해시가 고정된 설정·출처는 실행 당시 경로를 유지한다. 예전 경로를 읽는 Python 코드는 `result_layout.relocate_path(Path(path))`를 사용한다. [이동 기록](../../artifacts/maintenance/layout.json)을 통해 기존 viewer 주소도 새 위치로 연결한다.

## Pilot 압축 자료 읽기

[검증 결과](maintenance/rollout_compaction/validation.json)와 자료별 `*.manifest.json.gz`에 원본 및 교체 파일의 SHA-256과 바이트 수를 기록했다. 이 절은 기존 pilot에 적용된다. 실행 당시 보고서와 코드 사본, `file`·`bytes`·`sha256`은 변환 전 자료를 설명한다. 공용 rollout tree 6개 파일의 내용과 확률 정밀도는 그대로다.

- **Search pilot 900**의 probability budget `search/<sample>/<method>.json`, event tree `responses/*.json`, temporal mode `capped_rollouts/responses/*.json`은 원래 JSON 바이트 그대로 gzip으로 압축했다.
- **Deterministic pilot 900**의 `token_traces/<sample>/index.json`에 prefix별 `top` 30개와 `observed`, `top30_mass`, `total_probability`, 전체 어휘 `entropy_nats`, 누적 로그 확률을 보관한다. `token_traces/storage.json`에 index 해시를 둔다. 전체 어휘 배열은 제거했다.
- **Reconsideration**의 `reconsideration/token_traces/<sample>/summary.json.gz`는 예전 `.f32.gz` 파일의 basename을 키로 쓴다. 값은 `top30`의 `[token_id, probability]` 목록, `entropy_nats`, `omitted_mass`, `source_sha256`이다. 원래 `responses/`의 probe별 변화량과 JS divergence는 그대로다.
- **Stochastic pilot 300**의 Qwen2.5 `samples/records/qwen25/<sample>/top_p_*.json.gz`는 raw와 prefilter가 같은 경우만 변환했다. step별로 선택한 토큰·확률과 기존 통계, `top30`, `entropy_nats`, `omitted_mass`를 읽는다. Qwen3와 top-k 기록은 그대로다.
- **Greedy attribution pilot 900**의 `targets/<sample>/*.gattr`는 시각 token의 실제 위치로 context에서 frame map을 복원한다. pixel map은 little-endian FP32로 무손실 압축했다. 복원한 원래 gzip 바이트의 SHA-256을 매번 확인한다. RGB frame과 patch 해상도는 유지했다.

보존한 토큰 확률은 원래 분모를 사용한다. 미저장 토큰의 개별 확률, 임의의 새 전체 어휘 비교값은 복원할 수 없다. 저장 범위 밖의 확률을 0으로 취급하지 않는다. 전체 어휘 entropy는 해당 실험에서 보존한 값이며 공용 tree에서 계산하는 entropy 범위와 구분한다.

`PYTHONPATH=_lib`에서 [rollout_storage](../_lib/rollout_storage.py)의 `ArchivePath(기존_json_경로).read_bytes()`와 `.glob("*.json")`으로 search와 stochastic 자료를 읽는다. 예전 attribution `.json.gz` 경로에 `target_json(path)`을 적용하면 JSON 객체, `read_bytes(path)`를 적용하면 원본 gzip 바이트가 나온다. Result Studio는 같은 논리 경로를 제공한다. 일반 파일 시스템 도구로는 변경된 확장자를 사용한다.

## Rollout tree

[Zero-shot의 공용 tree 규칙](../AGENTS.md#rollout-tree-재사용)에 따라 먼저 `common/rollout_tree/<입력 조건>/input.json`의 가중치 SHA-256·prompt와 `queries.csv`의 query별 입력 hash를 비교한다. 입력 hash는 input_ids, attention_mask, pixel_values_videos, video_grid_thw의 SHA-256을 키순·공백 없는 JSON으로 직렬화한 뒤 다시 SHA-256을 계산한 값이다. 기존 입력의 frame ID·PTS·padding·H×W는 `input.json`의 frame_plans에서 확인한다.

- 일치하면 forcing·sampling·search 모두 같은 tree를 읽고 비어 있는 경로만 추가한다. 가중치·영상·frame·해상도·prompt·입력 순서 중 하나라도 다르면 다른 폴더에 같은 형식을 쓴다. GT는 확장과 분리한다.
- 실험은 선택 token ID 경로와 순서, 최종 답, 점수와 비용만 보관한다. 확률은 tree에서 읽고 viewer·보고서는 실험마다 따로 둔다. 아래 과거 실행의 저장 규약은 보존된 기존 자료에 해당한다.
- [baseline pilot 900](common/rollout_tree/qwen3vl8b-instruct_fps2_px100352_video-query/)은 데이터셋별 `.jsonl.xz`에 query당 한 줄로 저장한다. 파일이 90,000,000바이트를 넘으면 query 경계에서 `데이터셋.001.jsonl.xz`, `데이터셋.002.jsonl.xz` 순으로 나눈다. JSON의 `q`는 sample_key, `tree`는 첫 답변 token부터의 분포다. 같은 글자라도 ID가 모호하면 `#토큰ID`로 구별한다. 공백도 key의 일부다. 펼친 가지는 `[p, 자식 분포]`, 미확장 가지는 `p`다. 루트와 펼친 가지 하나를 각각 node 하나로 센다.
- T=1 전체 어휘 softmax에서 top 30 중 p ≥ 1e-5 및 펼친 가지를 FP32로 다시 읽으면 원래 값이 복원되는 유효숫자 9자리로 남긴다. 끝의 0은 생략한다. 실제 파일의 정밀도는 `input.json`의 `probability.significant_digits`로 확인한다. 재정규화하지 않는다. 저장하지 않은 질량과 아직 모르는 가지는 `unresolved`에 포함한다. 매 분포에서 반올림으로 1을 넘는 부분의 가중합은 `rounding_excess`다. `resolved + unresolved + invalid = 1 + rounding_excess`다. 시각 두 개를 읽을 수 있으면 순서와 길이 제약 없이 초 단위로 변환하며 소수 첫째 자리에서 자른다. 구간으로 읽을 수 없는 종료나 잘못된 시계 표기는 `invalid`다.

### 모델 없이 읽기와 추가

`experiments/zero-shot`에서 `PYTHONPATH=_lib python3`로 [CPU 도구](../_lib/rollout_tree/__init__.py)를 사용한다. 여러 query를 읽을 때는 `iter_trees()`로 한 번만 순회한다.

```python
from rollout_tree import (load_tree, pair_distribution, probability_sum,
                          end_distribution, next_tokens, branch_distribution)

tree = load_tree("charades-timelens_00027")
pairs = pair_distribution(tree)
mass = probability_sum(tree, lambda start, end: 25 <= start < 30 and end >= 32)
print(mass["probability"], mass["unresolved"])
ends = end_distribution(tree, lambda start: 25 <= start < 30)
prefix = ("The", " event", " happens", " in", " ", "2", "7", ".")
tokens = next_tokens(tree, prefix)
subtree = branch_distribution(tree, prefix)
```

`branch_distribution`은 해당 prefix에 도달했다는 조건 아래의 분포와 도달 확률 `reach`를 반환한다. `end_distribution`은 시작이 확정되어 조건을 만족한 질량을 분모로 쓰며 `joint`는 원래 분모의 질량이다. 시작을 모르는 질량과 조건 내부의 미확정분도 분리한다. `next_tokens`는 저장된 token의 entropy 기여분과 나머지를 한 항에 모으거나 남은 어휘에 균등하게 분배한 entropy 범위(nat)를 준다. 생략된 각 token 확률을 알아야 전체 entropy를 정확히 복원할 수 있다.

새 prefix가 있으면 부모부터 순서대로 `attach(tree, prefix, top30, edge_probability=p)`로 메모리에서 추가하거나, `append_query(key, [(prefix, top30, p)], experiment=name, input_hash=digest)`로 영구 반영한다. `prefix`는 key 튜플, `top30`은 자르기 전 30개 token key와 원확률의 사전이다. 부모에 이미 존재하는 edge는 `p=None`으로 둔다. 생략됐던 edge는 그 부모에서 측정한 확률이 필요하다. 기존 분포는 덮어쓰지 않는다. 영구 추가 시 `queries.csv`와 `history.csv`도 갱신한다.

### Pilot 900 실행과 검증

프로젝트 루트에서 `tmux new-session -d -s rollout-tree 'PYTHONPATH=_lib .venv/bin/python -u -m rollout_tree'`로 시작·재개한다. [실행 기록](runs/rollout/rollout_tree/pilot/900/)에서 `logs/progress.log`와 `metadata/status.json`을 확인한다. 완료된 query는 압축 checkpoint와 SHA-256을 대조해 건너뛴다. 단계별 전체 검증을 마치면 같은 저장소에 게시하고 임시 checkpoint를 정리한다.

1. deterministic → probability_budget(levin, native_mass, numeric_novelty와 보완 분포) → capped_rollouts(main, tail) 순으로 같은 token ID prefix의 첫 top 30을 채택한다. 빈도는 쓰지 않는다. `metrics/merge.json`의 paths는 후보·완성 leaf·종류별 고유 ID 열 수다. token_distributions는 경로를 추가하지 않는 분포 보완 자료다. positions는 물리적으로 저장된 top 30 개수이며 main과 tail의 공통 분포는 한 번만 센다. added는 우선순위 적용 후 처음 추가된 node 수다. 기존 FP32 벡터까지 포함한 원본 크기와 tree 크기를 구분한다.
2. 도달 확률이 큰 미확장 경로부터 전역으로 뽑은 후 같은 깊이끼리 묶는다. 영상과 prompt는 추론이 필요한 query당 한 번 prefill하고 KV를 공유한다. 전체 확정률 ≥99%와 도달 확률 ≥1%인 각 시작 정수부·첫째 자리 prefix 내부 확정률 ≥95%를 모두 통과하거나, 기존 node 포함 32,768개에 도달하면 멈춘다. 종료 시각 첫째 자리가 정해진 경로는 그 아래 기존 분포를 보존하고 추가로 펼치지 않는다.
3. `metrics/{merge,expand}.json`, `*_coverage.csv`, `*_below_99.csv`는 단계별 집계와 잔여 확률이다. `compute_cost/queries.csv`는 새 node 수, CUDA event로 측정한 prefill·decode 시간과 별도 검증 비용이다. `metrics/expand_iou.csv`의 세 열은 greedy IoU 0.5 기준 그룹별 query 평균 원확률이며 미확정분을 제외하고 재정규화하지 않는다. [예시 코드](../_lib/rollout_tree/example.py)는 최종 공개된 tree와 CSV만 읽는다. `validation/complete.json`은 기존 확률 보존, 재독 검증, 예시 계산 및 registry 등록까지 끝난 뒤 기록한다.

### 4자리 pilot의 9자리 교체

`tmux new-session -d -s rollout-tree-precision 'PYTHONPATH=_lib .venv/bin/python -u -m rollout_tree precision'`으로 시작·재개한다. 기존의 `merge`와 `expand` 기록은 4자리 실행 이력으로 보존한다. 원래 FP32 분포가 있으면 동일 우선순위로 복원한다. 나머지 기존 경로는 token ID를 고정해 깊이별로 다시 계산한다. 기존 값과 유효숫자 4자리에서 차이가 나면 같은 prefill에서 원래 탐색 배치와 순서를 복원해 다시 대조한다. 바뀐 정밀도에서 확정률 기준이 부족하면 같은 한도 안에서만 추가로 확장한다.

검증 전에는 기존 tree가 계속 제공된다. 900개 query의 입력, 기존 경로·확률, node 수, 질량, 종료 조건을 전수 대조하고 IoU 예시를 계산한 뒤 로컬 폴더를 한 번에 교체한다. `history.csv`의 `new_nodes`에는 새로 펼친 node만 센다. 복원·재추론·추가 개수와 GPU 시간은 `compute_cost/precision.csv`, 집계는 `metrics/precision.json`, 검증은 `validation/precision.json`에 기록한다. 정밀도 조사 결과는 `validation/precision_{predecessor,sources,other}.json`에 있다.

## Token uncertainty · top-30 renormalized entropy

`entropy_error/`의 appendix는 특수 필터별 최초 오류 기술통계와 오류 이전 risk step의 상승 신호를 구분한다. 같은 model·query·endpoint 안에서 최초 오류의 entropy 차이와 유지 step의 차이를 비교하고, 민감도·오경보율·상승 시 오류 비율 및 role을 통제한 결과를 기록한다. `.venv/bin/python _lib/entropy_error_appendix.py`로 pilot300/full9404의 기존 자료에서 재생성한 뒤 공통 `experiments/_lib/build_index.py`를 실행한다. `timelens_within_path.py run`의 후처리에도 포함한다. 지표·그림·출처·검증은 각 scope의 `artifacts/runs/uncertainty/token_analysis/<scope>/entropy_error/`에 저장한다. 영상 증거 개입과 decoding 정책은 `_lib/entropy_evidence_design.py`의 미실행 설계이며 관측 결과와 구분한다. `_lib/verify_entropy_error_appendix.py`는 통합 viewer의 appendix 진입·그림·scope·모바일·결과 복귀를 검증한다.

다른 저장된 decoding 자료는 원래 실험 scope의 `APPENDIX_ENTROPY.md`에 둔다. `_lib/rollout_entropy_appendix.py`는 deterministic pilot900의 고유 prefix 분포와 후보 참조에서 free suffix 오류·같은 부모의 분기 후 entropy/IoU를 집계한다. `_lib/video_probe_entropy_appendix.py`는 oracle_switch_controls pilot60의 동일 prefix 영상 perturbation과 고정 크기 대조군을 재집계한다. 두 생성기는 새 추론 없이 기존 자료를 읽고 각 원래 scope의 `metrics/entropy_*.json`, `figures/entropy_*.svg`, `metadata/entropy_*.json`, `validation/entropy_*.json`에 파생 자료만 저장한다. 전자는 native top-30 재정규화, 후자는 원본에서 고정한 30개 후보 support 재정규화이므로 직접 같은 지표로 합치지 않는다. `_lib/saved_decoding_entropy_links.py`가 Token uncertainty의 본문·appendix에서 원래 계열의 보고서로 연결하며 sample·분포 원자료를 복제하지 않는다.

`digit_correctness/within_path/`는 동일 query·모델·endpoint 경로의 최초 numeric 오류와 이전 정답 가능 numeric step을 비교한다. `metrics/per_path.json`은 paired 차이·경로 평균 등 파생 지표만 저장하며 viewer는 기존 digit trace를 읽는다. query 단위 bootstrap과 response/endpoint fixed effects 및 role·numeric 순서 통제로 경로 간 baseline 차이를 구분한다. `metadata/provenance.json`에 원본 CSV hash와 기준을 기록한다. `.venv/bin/python _lib/timelens_within_path.py launch`로 실행하면 top-30 보고서 재생성·검증 완료 후 pilot300/full9404 분석, MD·그래프·viewer·검증·통합 index 갱신을 이어서 수행한다. 상태와 로그는 full9404의 같은 analysis 아래 `metadata/status.json`, `logs/run.log`다.

Within-path의 쉬운 해설은 `_lib/within_path_explanation.py`에서 생성한다. `.venv/bin/python _lib/timelens_within_path.py report`는 저장된 집계를 사용해 pilot300/full9404 보고서와 viewer를 재생성하며 원본 CSV 및 지표 JSON hash가 유지되는지 확인한다. 이후 공통 `_lib/build_index.py`로 대표 뷰와 목록을 갱신한다. provenance에는 분석 코드와 해설 코드의 hash를 함께 기록한다.

Token uncertainty의 모든 sample 시각화는 `_lib/token_viewer/`의 공통 양식을 사용하며 각 scope의 `report.html` 하나로 게시한다. 메인은 전체 decoding step의 raw top-30 entropy 변화와 같은 endpoint의 오류 전후 차이이며, 선택한 step의 token distribution·정답 가능성은 보조 패널이다. GT 고정 IoU와 다른 sample의 같은 자릿수 비교는 접힌 보조 분석에 둔다. 좌측 빠른 필터와 정량 범위는 함께 적용하며 sample·model·endpoint·step·필터를 URL에 보존한다.

저장된 deterministic 경로는 Token uncertainty의 pilot300·600·900 화면에서 실제 query 수별로 선택한다. full9404 화면에는 pilot 경로를 합치지 않는다. 세 pilot은 `common/cohorts/nested_pilot_v1/pilot_<N>/samples.json`의 고정 순서를 사용하고 pilot300·600은 canonical900의 정확한 prefix subset이다. `_lib/token_viewer_paths.py`는 canonical deterministic pilot900의 rollout·prefix index를 참조하는 lookup과 후보별 endpoint 판정·강제 위치 등 파생 metadata만 `uncertainty/token_analysis/overview/web/paths/`에 게시한다. 원래 token 확률·후보 응답·전체 vocabulary 배열·영상은 복제하지 않는다. `build_stage()`가 pilot600·900의 cohort 순서 sample manifest와 deterministic greedy(candidate 1) 기준 필터 catalog를 생성하고, pilot300의 기존 두 모델 manifest와 필터 기준은 유지한다. 새 pilot600·900의 cohort hash·입력 참조·경로 수·고유 prefix 수는 각 scope의 `metadata/viewer_stage_sources.json`에 기록하며 세 stage의 범위·수는 공통 lookup에도 보존한다. Qwen3 경로를 고르고 부모 또는 같은 실행의 greedy entropy를 비교하며, 기존 Token uncertainty 입력과 deterministic 입력 조건을 구분한다. 강제·조건화 token을 free suffix의 선택과 구분하고 저장된 경로에는 raw 분포만 사용한다. 선택 경로의 곡선·분포·카드는 그 경로의 자료를 사용하며 좌측 필터의 기준 경로를 화면에 명시한다. 공통 index 생성 시 lookup과 stage catalog를 함께 갱신하고 source 또는 생성기가 바뀌지 않으면 기존 파생 자료를 재사용한다.

최초 오류 위치는 정수부·소수부(tenths)·서식·오류 없음으로 분리한다. 같은 버튼 그룹 안의 복수 선택은 OR, 서로 다른 그룹 및 정량 범위는 AND로 결합한다. 기존 `delta_previous`는 직전 정답 가능 numeric step 대비이며 소수점·서식을 건너뛴다. `delta_previous_token`은 최초 오류(numeric 또는 format) step k의 raw H₃₀ − 바로 직전 decoding step k−1의 raw H₃₀이며, endpoint 밖 token도 포함한다. 두 기준의 상승·감소 버튼과 수치 범위를 구분하고 비교 대상 token을 표시한다. 새 token 기준은 기존 top-30 `per_step.csv.gz`를 참조해 파생하며 원래 paired 통계는 유지한다. 가로축 token 버튼은 entropy 곡선과 같은 좌표·가로 스크롤을 사용하며 영상은 기본으로 펼쳐 표시한다.

`_lib/publish_token_viewer.py`는 공통 `experiments/_lib/build_index.py`가 호출한다. scope의 `metrics/viewer_catalog.json`에는 필터용 파생 scalar와 기존 후보 자료의 byte offsets만 저장한다. 192MB full 후보 파일 전체를 브라우저에 싣지 않고 HTTP Range로 선택 sample의 후보 record만 읽는다. 원본의 SHA-256은 `metadata/viewer_sources.json`에 기록하며 확률·응답·정답 label을 복제하거나 바꾸지 않는다. `overview/web/view_groups.json`은 scope당 하나의 결과·보고서와 appendix 문서 묶음을 정의한다. 세부 MD와 원자료 경로를 보존하고 별도 상세 HTML·preview는 통합한다. `.venv/bin/python _lib/verify_token_viewer.py`로 기존 필터를 원자료와 대조하고 분포·부분 읽기·빈 결과·URL 복원·영상·모바일·보고서 전환을 검증한다. `.venv/bin/python _lib/verify_token_paths.py`는 pilot300·600·900의 고정 범위, full의 pilot 경로 제외, 경로별 원본 H₃₀·확률·강제 위치·부모 곡선, 경로 URL 복원·단계 전환·영상·모바일을 검증하고 `overview/validation/token_paths.json`에 기록한다. preview는 scope 루트의 화면 종류별 최신본만 유지한다.

Token uncertainty의 기본 보고서·자릿수별 정답·prefix 정답 가능성·GT 고정 endpoint·정답 가능 후보 분석·최초 오류 거리 분석은 `_lib/token_uncertainty_metrics.py`의 top-30 재정규화 기준을 사용한다. 후보 표와 정답 가능/불가/미확인 질량도 같은 조건부 확률 q를 사용하며, top-30 밖은 이 분포에서 제외한다. 반올림·IoU 정답 판정과 원본 trace는 유지한다.

전체 보고서 재생성은 `.venv/bin/python _lib/timelens_uncertainty_refresh.py launch`로 실행한다. `full/9404/top30_renormalized/metadata/report_refresh_status.json`과 `logs/report_refresh.log`에 pilot300·full9404의 단계별 진행·오류를 기록한다. 완료 후 기존 보고서·그림·viewer를 대체하고 원본 SHA-256, 정답 판정 불변, step별 entropy, 후보 확률 합, 영상 재생·모바일·통합 index를 검증한다. 실패를 수정한 뒤 같은 명령에 `--resume`를 붙여 완료 단계를 재사용할 수 있다. 비교용 `top30_renormalized` 보고서에는 이전 전체 vocabulary entropy와의 차이를 함께 유지한다.

`runs/uncertainty/token_analysis/{pilot/300,full/9404}/top30_renormalized/`에 저장된 raw·processed top-30을 재정규화한 파생 지표를 둔다. 각 step에서 `M = sum(top30 probability)`, `q = p/M`, `H30 = -sum(q ln q)`를 계산하며 기존 전체 vocabulary entropy와 응답·IoU는 유지한다. `metrics/per_step.csv.gz`와 `per_query.csv`는 파생 scalar이며 원래 token ID·확률은 복제하지 않는다. `metadata/sources.json`의 원본 경로·SHA-256으로 확률과 재정규화된 q를 재구성한다. 수치 검증은 `validation/numerical.json`, 결과 보고서는 같은 상대 경로의 `results/`에 있다.

재생성은 `python3 _lib/timelens_top30_renormalized.py launch`로 detached 실행한다. full 범위의 `logs/run.log`와 `metadata/status.json`에 두 범위의 진행·오류를 기록하며, 완료 후 보고서·공통 index·대표 viewer 갱신과 링크 검증을 자동 실행한다. GPU 추론은 필요하지 않다.

## Probability budget · pilot300 → pilot900

`runs/search/probability_budget/pilot/900/`이 단일 canonical 원자료다. `queries/`는 입력 provenance·greedy baseline·방법별 scalar checkpoint, `search/<query>/<method>.json`은 해당 방법의 token tree·완성 경로를 한 번 저장한다. Budget512·1,024·2,048과 pilot300은 같은 원자료의 prefix 및 checkpoint를 참조한다. `metadata/source_records.json`은 scope별 query 순서·cohort hash를 보존한다.

조건은 `metadata/config.json`,frozen code와 의존 파일 hash는 `metadata/manifest.json`,모델 파일 검증은 `metadata/model.json`에 있다. 진행은 `metadata/status.json`과20초 heartbeat의 `logs/progress.log`,실행·오류는 `logs/supervisor.log`,보고서 생성은 `logs/report.log`를 확인한다. `validation/pilot300.json`은 추론·원자료·MD/HTML·브라우저 검증을 통과한 뒤 생성하며,그 전에는 누적900으로 진행하지 않는다.

KV suffix는 query·방법 단위의 임시 GPU cache이며 영구 vector·frame·영상 사본을 만들지 않는다. 실제 decoder 입력 상한은 query×방법별2,048이고 replay를 포함한다. Video/query prefill·KV 복사·greedy reference 비용은 별도 보존한다. 이 원자료는 후보 생성 단계의 비교이며 numeric novelty는 semantic이나 정답 점수가 아니다.

`runs/search/probability_budget/pilot/900/end_to_end/`는 같은 후보를 재사용하는 후속 처리의 단일 canonical 자료다. Qwen2.5-VL-7B-Instruct가 각 고유 crop을 독립적으로 검증하고, Qwen3-VL-8B-Instruct와 Qwen3-VL-Embedding-8B가 query 없이 semantic을 측정한다. 벡터는 RAM에서 폐기하고 cosine 통계만 남긴다. 후보만 받은 최종 답과 검증 점수도 받은 최종 답을 실제 생성해 비교한다. `metadata/status.json`, `logs/supervisor.log`에서 진행·오류를 확인한다. `validation/pilot300.json`의 전체 계산·보고서·viewer gate 통과 후 나머지600개의 후속 처리로 넘어간다. 재실행은 frozen `code/probability_completion_manage.py launch`를 사용하며, pilot300은 이 원자료를 참조한다.

[기존 pilot 900 실행](runs/search/probability_budget/pilot/900/metadata/status.json)은 완료됐다. 아래 명령은 새 경로에서 생성한 실행의 진입점이다. 과거 `code/` 사본에는 이전 출력 경로가 고정되어 있다. 해당 사본을 그대로 재개하면 경로가 둘로 갈라지므로 실행기가 시작 전에 알려 준다. 기존 원자료가 있으면 `prepare`로 다시 동결하지 않는다.

```bash
.venv/bin/python _lib/search/probability_budget_manage.py launch
```

## Temporal mode search · pilot 300·600·900

[capped rollouts 원자료](runs/search/temporal_mode_search/pilot/900/capped_rollouts/)에는 pilot 900의 5,400개 조건과 21,600개 예산별 선택 결과가 있다. [완료 기록](runs/search/temporal_mode_search/pilot/900/capped_rollouts/metadata/status.json)에서 확인할 수 있다. pilot 300·600은 각 범위의 `metadata/source_records.json`으로 이 원자료를 참조한다.

### 기존 pilot 600 실행 기록

`runs/search/temporal_mode_search/pilot/600/capped_rollouts/`은 pilot 600 범위다. Main/tail 각각16·32·64·128개의 rollout 시도 checkpoint를 한 번의 누적 stream으로 비교한다. 총 예산은32·64·128·256회이며 query당 최대1,536개의 탐색 시도와 별도 greedy baseline1개다. 중복 시도·unique sequence·mode를 구분하고,초기 공통 조사를최대8회로 제한한 뒤 방법별 적응 선택을 실행한다. Seed42·43와 GPU worker3개는 유지한다. 이전 token-budget 원자료·checkpoint는 상위600폴더에 보존하지만 새 조건의 집계에는 포함하지 않는다. 활성 상태와 로그는 capped_rollouts의 `metadata/status.json`과 `logs/progress.log`다.

`runs/search/temporal_mode_search/pilot/600/`은 확률 하한·clipping·main/tail 격리를 적용한 새 stochastic rollout 실험의 단일 원자료 저장소다. `metadata/config.json`과 code snapshot으로 설정을 동결하고, 입력은 기존 deterministic의 tensor hash·frame IDs·PTS·H×W와 대조해 재사용한다. `responses/`의 query별 원자료와 조건별 atomic checkpoint를 사용하며 tail은 진단 전용이다. 상태는 `metadata/status.json`, 진행 로그는 `logs/progress.log`다. `temporal_mode_search.pilot600.responses` registry는 최종 데이터·뷰어 검증까지 `building` 상태를 유지한다.

pilot 600의 실행 범위는 `metadata/execution_scope.json`과 `metadata/effective_config.json`을 따른다. Active seed는42·43,영상 hash로 분할한 GPU worker는3개이며600 query×3조건×2seed=3,600개 선택이 목표다. 최초 설정의 seed44 원자료는 보존하지만 신규 생성·집계·뷰어 선택에서 제외한다. 최초 생성 코드8개는 유지하고 병렬 runtime snapshot과 hash는 `metadata/parallel_manifest.json`에 기록한다. Worker별 로그는 `logs/worker0.log`부터 `worker2.log`이며 공통 진행 로그와 자동 후처리는 supervisor 하나가 담당한다.

실행별 자료는 `runs/<주제>/<실험 계열>/<full|pilot>/<범위>/`(results와 동일 경로), 실행 간 재사용 자료는 `common/`에 둔다. 보고서는 별도의 `../results/<주제>/<실험 계열>/<full|pilot>/<범위>/`에 두며 그 안에 `artifacts/`를 만들지 않는다.

재사용 자료의 기준 목록은 `common/registry/*.json`이다. 파일을 새로 저장할 때 기존 분류에 등록하고, 모델·입력·생성 설정 또는 판정 기준이 바뀌면 새 버전 ID를 부여한다. 같은 ID로 다른 경로를 덮어쓰지 않는다.

## 분류

| 분류 | 저장 내용 | 주의사항 |
|---|---|---|
| `predictions` | 원문 응답, 생성 토큰 ID, 예측 구간, GT, IoU, 입력 해시 | 모델·순서·실행 버전을 명시해 선택 |
| `token_traces` | 매 생성 단계의 raw·processed top-30, 전체 어휘 entropy | top-30은 전체 분포가 아님. 누락 확률을 재정규화하지 않음 |
| `manifests` | 전체·pilot 샘플 목록과 선정 기록 | 모델 비교 시 동일 샘플 사용 |
| `inputs` | 입력 전처리 설정, 확장 프롬프트, 영상 시각 metadata | 입력 재현·동일성 검사에 사용 |
| `media` | 브라우저 재생용 영상과 변환 기록 | 추론 입력 영상과 혼동하지 않음 |
| `rollouts` | 샘플링 응답, seed, 후보 분포, 생성 설정 | deterministic zero-shot 기준선과 분리 |
| `analyses` | CSV 통계, 판정 라벨, MD, HTML | 원자료·분석 코드·판정 기준을 함께 참조 |

## 현재 전체 zero-shot 결과

`full_benchmark_v1`은 Qwen2.5와 Qwen3의 공식 input order `video_query`, full-head greedy 출력이다. 세 벤치마크 9,404개씩 총 18,808개 응답이 대상이다. 먼저 저장된 pilot 600개 응답을 재사용하고 나머지를 같은 조건으로 생성한다. 원래 zero-shot 실행과 이번 계측 실행은 별도 버전으로 유지한다. 기존 기준선과 토큰이 달라지는 사례도 덮어쓰지 않고 기록한다.

- 응답 원본: `common/predictions/full_benchmark_v1/<model>/<dataset>/<sample_key>.json`
- token distribution: `common/token_traces/full_benchmark_v1/<model>/<dataset>/<sample_key>.json`
- 입력 목록: `common/manifests/full_benchmark_v1.json`
- 실행 설정: `common/metadata/full_benchmark_v1/` — pilot과 전체 실행 구분
- 검색·무결성 인덱스: `common/index.sqlite`
- 저장 진행 상태: [common/status.json](common/status.json)
- 저장 진행 로그: [common/sync.log](common/sync.log)

응답 JSON에는 확률 배열을 넣지 않는다. `source_trace`와 해시로 token distribution에 연결한다. 분포 JSON은 추론이 원자적으로 저장한 완성 파일에 별도 hard link를 만들므로 분석 디렉터리의 원래 경로를 삭제해도 보관소 경로는 남는다. 파일 내용의 제자리 수정은 금지한다. 수정된 결과는 새 버전으로 저장한다. 이는 디스크 장애에 대비한 외부 백업은 아니다.

인덱스에는 실제 저장을 끝낸 응답만 들어간다. 실행 중에는 부분 집합이므로 전체 비교 전에 `common/status.json`의 `completed`, `total`, 모델별·데이터셋별 개수를 확인한다. `registry`의 `building`과 `complete`도 구분한다. 범위 밖 응답 형식은 원본 저장에서 제외하지 않으며, 특정 분석에서만 제외 사유를 기록한다.

## 읽기 — GPU나 모델 로드 불필요

```python
import sys
sys.path.insert(0, '/home1/irteam/experiments/zero-shot/_lib')
from artifact_store import iter_records, read_record

for entry in iter_records(run_id='full_benchmark_v1', model='qwen25',
                          dataset='charades-timelens'):
    response = read_record(entry, kind='response', verify=True)
    trace = read_record(entry, kind='trace', verify=True)
    print(response['sample_key'], response['answer'], trace['steps'][0]['raw'])
```

```bash
cd /home1/irteam/experiments/zero-shot
python _lib/artifact_store.py list
python _lib/artifact_store.py verify
# 동기화가 중단되었을 때 재개. 중복 프로세스는 lock으로 차단한다.
nohup python -u _lib/artifact_store.py sync >> artifacts/sync.log 2>&1 &
```

## 새로운 재사용 출력 추가

1. 일곱 분류 중 하나를 선택한다. 원본 응답과 파생 분석을 섞지 않는다.
2. 안정적인 ID와 버전을 정하고, 설정·표본 목록·생성 코드·의존 자료를 기록한다.
3. 기존 자료는 복제하지 않고 경로를 등록한다. 새 원본은 별도 보관 경로를 사용한다.
4. 아래 명령으로 등록한다. 분석 설명은 해당 보고서에만 쓰고 이 문서에 복사하지 않는다.

```bash
python _lib/artifact_store.py register \
  --id my_analysis.v1 --kind analyses \
  --path results/my_analysis \
  --description '정답 가능성에 대한 새 분석' \
  --producer _lib/my_analysis.py --cohort full_benchmark_v1 \
  --depends-on full_benchmark_v1.token_traces \
  --state complete
```

`--path`는 실제 존재하는 경로여야 한다. 처음에는 `building`으로 등록하고 완료·검증 후 같은 ID와 경로로 `complete`를 등록할 수 있다. `analyses`가 원본 token distribution를 수정해서는 안 된다.

## 과거 실행과 분석 문서

기존 Qwen3 기본 순서·역순, Qwen2.5 pilot 기준선은 `legacy.*` ID로 등록되어 있다. 기존 loader는 유지하며, 물리 경로는 `common/predictions/legacy/`로 통일했다. 현재 전체 실행의 Qwen2.5 결과는 위의 새 API로 읽는다. 제한 head 출력은 `analyses`, stochastic 생성은 `rollouts`로 구분한다. 과거 문서의 고정 표본 수는 해당 실행 당시의 범위다.

실험 보고서 목록은 [상위 README](../README.md)에만 유지한다.

## 중복 데이터 방지

확률 뷰어는 HTTP 서버에서 원본 JSON을 직접 읽는다. 동일 응답을 JavaScript 파일로 다시 저장하지 않는다. 공통 영상·폰트·보고서 자산은 필요한 뷰어 경로에서 hard link로 공유한다. 기존 실행 경로는 호환성 참조이며 별도 데이터 사본을 만들지 않는다. 정리 내역은 [common/cleanup.json](common/cleanup.json)에 기록한다.

### Nested diagnostic pilot cohorts (300/600/900)

Frozen samples and per-stage selection records: `common/cohorts/nested_pilot_v1/pilot_<N>/`.
The original300 is preserved as the exact prefix of600 and900. The expansion balances available duration×GT-fraction cells without reading predictions. Hashes/source references/exclusions are in `common/cohorts/nested_pilot_v1/manifest.json`. Registry IDs: `nested_pilot_v1.300.cohort`, `.600.cohort`, `.900.cohort`. Selection policy and execution constraints are in project `AGENTS.md`; do not resample these fixed cohorts.

### Shared selected frame cache

공용 RGB는 `common/selected_frames_v1/frames/`에서 cache key로 찾는다. 전체 timestamp·pixel hash·계획·입력 metadata는 원래 실험 경로에 보존한다. 재실행은 현재 `_lib/shared_selected_frames.py::load_selected`를 사용하며, metadata의 과거 array path를 직접 `np.load`하지 않는다. 필요한 frame이 없으면 같은 원본·decoder로 준비하고 기존 pixel hash와 대조한다. 참조가 불명확한 cache는 보존한다.

같은 원본 영상·spatial resolution의 cache가 다른 cache의 정확한 부분집합이면, manifest의 `canonical_cache_key`가 실제 RGB를 보관하는 cache를 가리킨다. Loader는 잠금 안에서 최신 canonical frame ID와 row를 resolve하고 pixel hash를 검증한다. 새 frame은 canonical에만 추가한다. Alias에 복사된 `path`·`ids`·`rgb_hashes`·`sha256`은 이관 시점의 snapshot이므로 이후 확장 시에는 현재 loader로 읽는다. Frozen code는 당시 실행 출처로 보존하며 현재 storage replay에 사용하지 않는다.

부분집합 정리는 `_lib/deduplicate_selected_frames.py --plan artifacts/maintenance/common_storage_cleanup/frame_subset_plan.json --workers 4`로 실행·재개한다. 삭제 전에 원본 array SHA-256, 보존할 모든 frame의 실제 pixel hash, 공개 loader의 읽기를 검증한다. 원래 metadata와 array hash, canonical 연결, 검증·삭제 기록은 `maintenance/common_storage_cleanup/`에 남긴다. 이전 전체 cache 이관 기록은 `runs/operations/selected_frame_cache_migration/shared/metadata/`에 보존한다.

`common/cache/timelens_video_v1/*.pt`는 `VideoCache`가 cache miss 때 다시 생성하는 임시 decode cache다. 사용하지 않을 때 `eviction.lock`을 잡고 `.pt`만 제거할 수 있으며, lock 파일은 잠금의 동일성을 위해 유지한다. 원본 응답·token distribution·cohort·입력 provenance는 이 임시 cache와 구분해 보존한다.

## 공간 통제 전체 sweep (2026-11-02)

`spatial_sampling_pilot900_v2`가 현재 전체·경계 비교 실행이다. `common/spatial_sampling_sources_v2/`에 독립 코호트 records와 source-frame metadata를 보관하며, 새 RGB는 `common/selected_frames_v1/frames/`에서 cache key로 재사용한다. `runs/sampling/spatial_allocation/allocation_sweep/pilot/900/`에 plans/inputs/responses/metrics/logs를 저장한다. 공간 비통제 이전 실험10개는 사용자 요청으로 삭제됐고, 목록은 `maintenance/spatial_reset_20261102.json`이다. 기존 공간 통제 `spatial_budget_pilot900_v1`의7200응답만 입력 일치 시 재사용한다.

## Pilot300 deterministic rollout

`runs/rollout/deterministic/pilot/300/`에 고정300개 전체의 새 실행을 보존한다. `rollouts/`는 강제 prefix·자릿수·완성 답·raw 경로확률·실제 계산량, `inputs/`는 고정 FPS 입력hash/PTS, `common/metadata/`는 동결 설정·코호트·상태, `metrics/`는 선택기별 성능/비용·bootstrap·자리별 변화, `validation/`는 캐시·합성 분기·보고서 검증, `logs/`는 실행/heartbeat, `code/`는 코드 snapshot이다. 프레임은 FPS 실행의 기존 캐시를 참조하고 복제하지 않는다. 재실행은 `_lib/rollout/deterministic_rollout300.py`, 보고서만 재생성은 동일 명령의 `--report`다. 완료 질문은 재사용하며 기존 v1 결과를 덮어쓰지 않는다.

## Deterministic rollout source store

원본900개 응답과 입력은 `runs/rollout/deterministic/pilot/900/{rollouts,inputs}/`에 통합했다. pilot300·600·900은 각각의 고정 cohort와 source_records.json으로 같은 원자료를 참조한다. 확장 부분만의 집계·보고서·로그·실행 출처는 보관하지 않는다. 보고서 재생성은 `_lib/rollout/deterministic_rollout900.py --report`, 계열 뷰와 전체 목록 갱신은 공통 `build_index.py`를 사용한다.

## deterministic rollout 샘플별 HTML 뷰어

`runs/rollout/deterministic/pilot/900/web/`는900개 샘플의 축약 표시 자료,26,560개 분기 목록,JS/CSS다. 원래 응답은 source_records.json의 참조로 검증하며 복제하지 않는다. 영상은 기존 full.media 캐시, 한국어 폰트는 `_lib/entropy_viewer/NotoSansKR.ttf`를 재사용한다. 종료 소수점84질문/243분기와 최초greedy1초대·백초대GT2질문의 목록은 `metrics/end_decimal_cases.json/csv`에 보존한다. 생성은 `_lib/deterministic_rollout_viewer.py`, 브라우저 검증은 `_lib/deterministic_rollout_viewer_check.py`다. 통합 서버8780을 사용하며 보고서를 재생성해도 HTML과 사례 링크를 갱신한다. 검증은 `validation/viewer_data.json`, `viewer_browser.json`이고 preview는 results의 desktop/mobile 최신본만 유지한다.

## Rollout token distribution와 cumulative path probability

`runs/rollout/deterministic/pilot/900/token_traces/<sample>/index.json`은 저장된 각 후보의 generation step을 정확한 prefix 분포에 연결한다. 같은 prefix는 샘플 내에서 한 번만 저장한다. `<prefix-hash>.f32.gz`는 측정 당시 배열 이름이며, `vocab.json`이 토큰 ID를 설명한다. index의 top30/observed는 표시용 부분집합으로 재정규화하지 않는다. `prefix_log_probability`는 해당 prefix까지 generation step 확률의 로그 합이고 전체 응답은 EOS를 포함한다. 재측정은 `_lib/rollout/rollout_token_distributions.py`, 현재2분할 운영은 `_lib/rollout/rollout_distribution_parallel.py`다. 입력 hash·greedy suffix·강제 토큰 확률·전체 응답 확률 곱을 원자료와 대조한다. 원래 응답/점수는 수정하지 않는다. 상태는 `common/metadata/distribution_status.json`, 로그는 `logs/distribution_capture.log`와 worker별 로그다. HTML은 완료된 샘플부터 자동 표시하며 `_lib/rollout_distribution_viewer_check.py`로 분포와 누적곱·보관한 토큰 검색을 검증한다.

분포 측정 완료 후 `_lib/rollout/rollout_distribution_integrate.py`가 원래900개 REPORT.md와 viewer.html에 검증 결과를 통합한다. 실행 중인 측정에는 `--wait` 후처리를 연결했다. 별도 분포 실험 run이나 페이지를 생성하지 않으며 DISTRIBUTIONS.md가 임시로 생기면 기존 REPORT.md로 통합 후 제거한다. 원자료는 기존 run의 token_traces category에 유지한다. 통합 상태는 기존 common/metadata/status.json의 token_distributions와 common/metadata/distribution_integration.json, 로그는 logs/distribution_integration.log다.

고정 중첩pilot300/600/900별 분포 준비 여부를 `_lib/rollout/rollout_pilot_html_watch.py`가 확인한다. 각 고정 코호트의 분포가 모두 준비되면 해당 기존 results/run의 viewer.html을 게시하고 통합 목록을 갱신한다. 분포와 샘플 payload는900개 실행의 token_traces·web/samples를 공유하고 복제하지 않는다. 진행은900개 실행 common/metadata/pilot_html_progress.json, 로그는 logs/pilot_html.log다.

## 2026-11-04 분류 이력과 누적 pilot

`runs/<주제>/<실험 계열>/full/<질문수>/` 또는 `runs/<주제>/<실험 계열>/pilot/<300|600|900|overview>/`를 results와 동일하게 사용한다. 당시 주제는 baseline/uncertainty/sampling/operations였다. 현재 위치는 [실험별 경로](#실험별-경로)를 따른다. 버전이 다른 공간 배정은 spatial_allocation 아래 budget_v1/sweep_v2로 구분한다. 전체·pilot 혼합 비교는 해당 실험 계열의 overview에 두고 두 범위를 명시한다. 운영 공유 자료는 shared에 둔다.

`pilot_catalog.py`가 각 계열의 pilot/overview/metadata/catalog.json과 표본별 common/metadata/cohort_reference.json을 생성한다. 없는 단계의 결과는 만들지 않으며 원자료·응답을 복제하지 않는다. 공간 예산 pilot300/600은 기존900 응답의 부분집합이다. run_id와 원본 응답·입력 JSON 및 설정 hash는 유지한다. 동결 metadata의 과거 경로는 공통 result_layout.relocate_path로 읽고, 재생성 코드는 새 위치에 쓴다.

rollout도 같은 계층으로 통합했다. 기존 FPS 임시 링크는 제거됐고 공통 path resolver가 고정 입력 metadata의 경로를 해석한다.

뷰어의 기본 흐름은 샘플 선택 → 정답·분기 전후 구간 비교 → 바꾼 토큰과 조건화된 다음 token distribution다. 목록은 분기별 중복 행을 샘플당 카드 하나로 묶으며 각 카드의 대표 변경은 현재 정렬·필터에 따른다. greedy 응답과 분기 직전 부모가 다르면 구분해서 표시한다. 최종 후보 선택기는 접힌 보조 분석이며, 선택기 설정을 바꿔도 확인 중인 분기는 유지한다. 기본 분포는 실제 분기 위치에 자동 정렬되고 두 경로의 전체 응답 확률(EOS 포함)을 함께 표시한다. 분포 위의 디코딩 토큰 버튼으로 위치를 선택하며 분포·후속 경로가 함께 갱신된다. 검색·데이터셋·샘플 정렬은 나란히 표시하고 변화 유형 선택과 독립적으로 유지한다. 초기 화면은 모든 샘플, ID순이다.

Rollout UI는 공통 prefix/분기 이후 경로의 토큰별 확률과 누적곱을 가로 두 줄로 표시한다. top-k/top-p는 원래 전체 어휘 확률 기준이며, top-k는 최대 30개다. top-p가 보관 범위를 넘으면 화면에 표시한다. 경로 토큰을 별도 표시하고 보관한 토큰만 검색한다. 수치 필터는 greedy/부모/분기 IoU와 두 기준 ΔIoU, 분기 토큰 순번, 대체 토큰 확률의 min/max다. 영상·응답 원문 검토를 하나로 합쳤다. 응답 쌍 선택과 디코딩 위치 선택을 구분한다.

## Deterministic rollout / reconsideration

Deterministic rollout의 reconsideration 응답·입력·token distribution·실행 로그는 `runs/rollout/deterministic/pilot/900/reconsideration/`에 한 번 저장한다. pilot300·600·900은 각 scope의 `metadata/source_records.json`으로 같은 원자료를 참조한다. 기존600 응답의 byte hash와 과학적 설정 동등성은 canonical900의 `metadata/reuse.json`에 기록한다. 원래600 응답 내부 config hash는 보존하며, legacy config와900 config의 scope 외 과학적 설정이 같을 때만 재사용한다.

### 이전 pilot 600 실행 기록

`runs/rollout/deterministic/pilot/600/reconsideration/`에 새 model review와 final answer(`responses/`), review-conditioned FP32 token distribution(`token_traces/`), input hash 참조(`inputs/`), metrics·validation·logs·source snapshots를 저장한다. 원래 후보·영상·frame arrays·baseline distribution은 `runs/rollout/deterministic/pilot/900/`를 참조하고 복제하지 않는다. config/cohort/provenance/source_manifest는 metadata에 동결한다. 실행은 `_lib/rollout/rollout_reconsideration.py`, 보고·검증·HTML은 `_lib/rollout_reconsideration_report.py`, `_lib/rollout/rollout_reconsideration_check.py`다. 두 worker의 완료 후 supervisor가 보고서를 자동 생성하며 고정 첫300 query가 준비되면300 보고서를 먼저 생성한다.600 결과와300 결과는 같은 responses를 참조한다. supervisor와 worker의 진행·오류는 `metadata/status.json`, `metadata/worker*.json`, `logs/`에서 확인한다.

Reconsideration 뷰는 같은 cohort manifest와 사례 유형·필터를 재사용하고, trajectory·분기·baseline 분포는 원본 뷰 링크로 연결한다. 본문은 agent action–observation, verifier 점수 순위, TTS 대진과 direct regeneration 대조를 각각의 형태로 보여준다. 최초 실행 당시에는 pilot 300이 600의 responses를 참조했다. frozen config와 과거 source snapshot의 이전 family 값은 원래 실행 출처이며 보존한다. 현재 저장 위치와 재생성 코드는 deterministic 하위 경로를 사용한다. 이동 검증은 `maintenance/reconsideration_nested.json`에 있다.

## Event proposal and tree search

`runs/search/event_tree_search/pilot/900/`에900 query의 원자료를 한 번 저장한다. `responses/`의 query JSON은 모델 기반 proposal, event/boundary tree, 선택·backtracking, context IDs, raw token probability·path probability, model-call 참조 및 비용을 보존한다. `inputs/`는 deterministic rollout의 frame/input hash와 원자료 참조를 보존하며 영상·기존 token trace를 복제하지 않는다. `metadata/`는 동결 설정·cohort/source hash·실행 상태, `logs/`는 통합 실행 로그, `validation/`은 검증, `metrics/`는 파생 지표, `web/`는 조회 자료다. pilot300·600은 같은900 응답의 고정 prefix를 참조하고 MD·viewer만 생성한다. 재실행은 동일 config hash·input hash일 때 checkpoint와 exact model-operation cache를 재사용한다. 새 생성 정책으로 기존 응답을 덮어쓰지 않는다.

## Temporal mode search · pilot600 · capped rollouts

`runs/search/temporal_mode_search/pilot/600/capped_rollouts/`는3방법×seed42/43×main/tail 각각16·32·64·128회 checkpoint를 저장한다. `responses/`의 기존 token IDs·probability·선택은 유지하고 native forward 계측을 추가했다. `metadata/manifest.json`은 생성 정책의 원본 snapshot,`metadata/cost_manifest.json`은 계측 확장 코드·원본 manifest hash다. 계측 전 checkpoint의 시간은 결측으로 남긴다.

`metrics/cost_per_query.json`은 기존 경로로 재구성한 independent-case decoder inputs·forward·attention pairs와 checkpoint별 실측,`metrics/costs.json`은 모든 방법·예산의 공통 query 비교다. 현재 independent trace work는 bounded prefix cache를 적용한 native forward 기준이고 이전 single-KV 연산은 `single_kv_reference`로 보존한다. 실제 시간은 기존 replay와 MPS+prefix cache를 분리한다. Cache 저장·복원 CUDA 시간과 GPU/CPU memory도 따로 기록한다. attention pairs는 context workload proxy이며 FLOPs가 아니다. Tail을 제외한 operational 비용과 tail 포함 research 비용을 모두 보존한다. `responses/*.json`의 `checkpoint.cost`는 main/tail/judge·누적 sweep CUDA stream 시간·wall 시간·memory이고,`measured_actual_cost`는 재개 실행을 포함한 측정 구간의 누적 실제 비용이다.

재개 진입점은 동결된 `code/temporal_mode_prefix_cache_runtime.py`다. 입력·모델·확률·RNG·rollout 상한을 유지하고 최대4,096개 exact prefix의 KV/CPU logits를 재사용한다. `metadata/prefix_cache_manifest.json`은 원본 generation·cost manifest의 hash와 최적화 코드 snapshot을 연결한다. worker3개는 전용 `/tmp/irteam_temporal_mode_mps` pipe의 NVIDIA MPS를 사용하며 supervisor가 시작하고 정상 완료 후 종료한다. 실행 전후 raw token distribution·draw·mode·judge의 일치를 검증했다. 현재 사용하는 Python은 프로젝트 `.venv/bin/python`이고 프로젝트 `_lib`를 PYTHONPATH에 둔다. 보고서·HTML 재생성은 같은 code의 `temporal_mode_prefix_cache_report.py --initialize`,검증은 `temporal_mode_capped_cost_check.py`와 기존 capped 검증을 사용한다. GPU smoke는 입력 hash·greedy·draw stream·선택 보존과 재구성 counter의 native forward 일치를 검사한다. 완료 후 보고서·검증·공통 index 갱신은 supervisor가 자동 수행한다. 상태는 `metadata/status.json`,통합 로그는 `logs/progress.log`,worker 로그는 `logs/worker0.log`–`worker2.log`다.

## Temporal mode search 누적 pilot 900 연결 이력

당시 진행 중이던 pilot 600은 `code/temporal_mode_continue_pilot.py`가 정상 완료와 supervisor 종료를 확인한 뒤 pilot900으로 이어간다. 상태는 현재 run의 `metadata/execution_scope.json`,연결 코드 hash는 `metadata/cumulative_plan.json`이다. seed42·43,동일 token floor·mode·judge·rollout32/64/128/256 및 MPS+prefix KV cache를 유지한다. 900 cohort의 앞600개와 기존600의 정확한 일치,추가300의 deterministic 입력·응답 준비를 preflight로 확인한다.

600 완료 후 active capped_rollouts 원자료·로그·코드를 `runs/search/temporal_mode_search/pilot/900/capped_rollouts/`로 통합한다. `metadata/reuse.json`에 기존600 response의 byte hash와 원래 config/manifest를 보존하며 config 차이는 query scope뿐이다. pilot600의 MD·HTML·파생 지표는 유지하고 source_records 및 viewer가 canonical900의 같은 응답을 참조한다. 원래 config hash를 response에 덮어쓰거나 기존600을 재추론하지 않는다.

통합 이후 실행 진입점은 canonical900 code의 `temporal_mode_cumulative_runtime.py`,보고서·view 갱신은 `temporal_mode_cumulative_report.py --all`,최종 검증은 `temporal_mode_cumulative_check.py`와 `temporal_mode_cumulative_view_check.py`다. 600·900의 zero-shot 대비 성능·계산 비용·GT 표시를 같은 대표 뷰에서 비교한다. 보고서 갱신은 별도 CPU process에서 진행해 GPU supervisor heartbeat를 막지 않는다. 완료 후 보고서·검증·통합 index를 자동 갱신한다.

## Greedy attribution

`runs/attribution/greedy_attribution/pilot/<N>/`에 누적 원자료를 한 번 저장한다. 실제 범위가 300→600→900으로 확장되면 queries·targets·arrays·logs·code·validation·metadata를 새 누적 범위로 이동하고, 앞선 pilot은 source_records.json으로 고정 부분집합을 참조한다. 현재 경로는 `common/registry/greedy_attribution.live.json`에서 확인한다.

Viewer는 상세 계측 분기 → direct conditional rollout의 구간 비교 → 입력 표현의 변화 방향 → 선택한 세부 계측 순으로 읽는다. `web/interpretations/<sample_key>.json`은 query와 기존 deterministic source를 참조해 다시 만들 수 있는 표시용 요약이다. `_lib/attribution/greedy_attribution_interpretation.py`가 실제 prefix와 마지막 강제 token을 검사하여 direct continuation과 이후 추가 강제 분기가 있는 descendant를 구분한다. 원래 mode flag·gradient 배열·응답은 수정하지 않는다. 보고서 재생성 시 이 요약과 MD 정의·viewer를 함께 갱신한다. 장시간 실행의 후처리는 report·browser 검사 모듈을 갱신해 최신 화면에도 동일 검증을 적용한다.

영상 overlay는 기존 영상 URL과 저장된 pixel/visual map을 재사용한다. 재생 시 가장 가까운 실제 source timestamp를 사용하고, visual pair의 두 실제 frame 및 temporal packing의 중복 input slot을 따로 확인할 수 있다. 수치·색상·시간 대응의 정의는 생성되는 MD 보고서를 따른다. `validation/pixel_sum_audit.json`이 있으면 해당 target의 backward 반복 한계를 보고서와 분기 설명에 함께 표시한다. 저장 원자료의 수치 일관성과 backward 반복 재현성을 구분한다. CPU integrity 검사가 별도로 실행 중일 때는 `_lib/attribution/greedy_attribution_resume.py --validator-pid <PID> --scope <N>`를 detached로 실행해 통과 후 보고서·viewer gate와 다음 pilot을 자동으로 이어갈 수 있다.

- `queries/`: 원래 sample·입력 hash·greedy token·고정 top-30·target metadata.
- `targets/<sample>/`: target별 전체 입력·pixel patch gradient와 선택층 message를 `.gattr`로 무손실 보관한다.
- `arrays/`: 고정 top-30 ID·원래 probability·계측 probability·입력 group별 방향 선별값. Top-30 밖은 추적하지 않으며 확률을 재정규화하지 않는다.
- 실행: `.venv/bin/python _lib/attribution/greedy_attribution_manage.py launch`. 보고서 재생성: `.venv/bin/python _lib/greedy_attribution_report.py --allow-partial`. 검증은 `_lib/attribution/greedy_attribution_check.py`를 사용한다. 원래 deterministic input·response·media를 참조하며 복제하지 않는다.

## Visual oracle switch · pilot3

`runs/intervention/oracle_switch/pilot/3/`는 기존 pilot900에서 dataset별 oracle@32−greedy IoU 개선량이 최대인 query 한 개씩을 선택한 별도 진단 실험이다. 원래 nested cohort의 prefix가 아니다. `metadata/selection.json`과 `rankings.json`에 선택 기준·900개 순위·source hash를 기록하고, 원본 영상·응답·입력 배열은 참조로 재사용한다.

`queries/`에는 visual-only RGB perturbation의 fixed-prefix probe, 원래 top30의 probability/logit, native argmax 검증 scalar, free decoding 결과를 저장한다. `arrays/`의 packed sign direction과 source input hash·support·epsilon·processor mean/std로 입력을 재구성한다. `media/`의 PNG는 선택 frame의 원본·변형·확대한 차이 표시용이며 추론은 반올림하지 않은 float RGB를 사용한다. 같은 source frame의 중복 slot에는 동일한 변경을 적용한다.

실행은 `.venv/bin/python _lib/intervention/oracle_switch_runtime.py launch`다. 다른 GPU 작업이 끝나고 여유 메모리를 확인한 뒤 detached로 시작하며, GPU를 기다리는 상태도 `metadata/status.json`과 `logs/run.log`에 기록한다. 완료 후 MD·HTML 생성, 수치와 browser 검증, 공통 index 갱신까지 자동 수행한다. 최신 상태는 `common/registry/oracle_switch.live.json`에서 확인한다. 보고서만 재생성할 때는 `_lib/oracle_switch_report.py`, viewer 검증은 `_lib/intervention/oracle_switch_check.py`를 사용한다.

표시용 PNG는 `_lib/oracle_switch_previews.py`로 저장된 방향·변경량과 exact input을 CPU에서 재구성한다. `analyses/preview_manifest.json`은 원본 ×1·실제 변경 ×1·표시용 차이 확대를 연결하고 확대 배율·8-bit PNG 일치 여부를 기록한다. 원래 query JSON과 방향 배열은 수정하지 않는다. 화면의 변경 범위와 입력 변경 조건은 모두 같은 greedy decoding을 쓰며 입력 범위·변경량만 다르다.

## Oracle switch controls · pilot60

`runs/intervention/oracle_switch_controls/pilot/60/`는 원인 비교 조건을 추가한 별도 실험이다. 원래 극단 사례3개와 중복되지 않는 조건부 모집단805개에서 dataset별 고정 hash 순서로20개씩 선택한다. `metadata/selection.json`의60개 query와20개씩의 순서를 고정하며, 원래 극단 사례의 결과와 합쳐 일반화 비율을 계산하지 않는다. 모집단·선정 기준·제외 대상·source hash·사전 지정 precision subset은 이 파일을 따른다.

`queries/`에는 기존과 같은 visual 변경 범위별 탐색, `analyses/controls/`에는 공통 변경량에서 gradient·반대 방향·무작위3 seed·반복 backward 방향·실제8-bit round trip의 비교를 저장한다. `arrays/`의 첫 번째·두 번째 sign 방향은 원래 입력을 참조한다. Precision control은 첫 영상 projection만 FP32로 계산하고 원래 BF16 가중치를 upcast하여 사용하며, 이후 모델은 BF16으로 유지한다. 전체 모델의 FP32 결과로 해석하지 않는다.

실행은 `.venv/bin/python _lib/intervention/oracle_switch_controls_runtime.py launch`, 상태는 `metadata/status.json`, 로그는 `logs/run.log`이며 `common/registry/oracle_switch_controls.live.json`에서도 확인한다. 실행 중 query를 추가·대체하지 않고 baseline replay 실패도 원인과 함께 남긴다. 후처리에서 `oracle_switch_controls_report.py`와 `oracle_switch_controls_check.py`가 보고서·viewer·수치·링크·모바일 검증을 자동 수행한다.

## Greedy attribution · Chefer maps · pilot3

`runs/attribution/greedy_attribution/pilot/3/chefer_maps/`는 기존 극단 사례3개의 동일 greedy 분기 token logit을 대상으로 attention rollout과 Chefer CVPR2021 final C를 비교한다. 원래 pilot900 입력·영상·prefix를 참조하며 일반화 표본으로 집계하지 않는다. 공식 구현의 고정 revision과 연산별 Qwen 이식 규칙은 `metadata/config.json`, `metadata/provenance.json`에 기록한다. 외부 공식 코드는 `experiments/_shared/transformer_explainability/`에서 재사용한다.

`arrays/`에는 전체 context에서 predictor row의 두 최종 vector와 visual token 위치를 저장한다. `maps/`는 이 vector의 visual token 부분을 원래 temporal/spatial grid로 reshape한 viewer용 gzip JSON이다. 전체 attention 행을 계산하되 행렬곱의 필요한 row를 정확한 vector contraction으로 계산한다. 별도 relevance overlay는 만들지 않는다. Decoder visual-token map이며 vision encoder와 원본 pixel까지의 LRP라고 해석하지 않는다.

실행은 `.venv/bin/python _lib/attribution/chefer_maps_runtime.py launch`다. 다른 GPU 작업·GPU 여유·회수 불가능한 host memory·disk 공간을 확인한 후 detached worker가 시작한다. 최초 실제 입력에서 native replay와 수치 검증을 통과해야 결과를 게시한다. `metadata/status.json`, `logs/run.log`, `common/registry/chefer_maps.live.json`에 상태·오류를 기록한다. `chefer_maps_report.py`로 viewer·보고서를 만들고 완료 후 browser 검증·공통 index·registry를 자동 갱신한다. `temporary/`의 activation capture는 query 성공 시 삭제하고 재현에 필요한 결과 vector·설정·source hash·로그만 보존한다.

## Probability budget · interval overlap appendix

`_lib/probability_budget_overlap.py`는 canonical pilot900 search의 각 budget checkpoint까지 완성된 유효 leaves에서 exact clipped interval을 중복 제거하고, 같은 query 안의 unordered interval pair IoU를 계산한다. `runs/search/probability_budget/pilot/900/analyses/interval_overlap.json`은 query별 지표·분모를 한 번 보존하며 pilot300은 고정 prefix를 참조한다. 출처 hash·검증은 같은 범위의 `validation/interval_overlap.json`, 그림은 각 범위의 `media/interval_overlap_*.svg`다. 결과 MD는 `APPENDIX_OVERLAP.md`이며 main report와 appendix 메뉴에서 연결한다. 재생성은 기존 shared plotting dependency를 재사용하는 zero-shot Python으로 실행하며 모델 추론을 하지 않는다.


## Semantic branch consistency · pilot30

`runs/query/semantic_branch_consistency/pilot/30/`에 query30의 원자료를 보존한다. `metadata/selection.json`은 fixed pilot300의 dataset별 첫10 query를 원래 순서로 참조하며 source hash를 고정한다. 기존 baseline의 frame IDs·PTS·spatial resolution 및 selected-frame cache를 재사용하고 모델 응답은 Qwen3-VL-4B-Instruct로 새로 생성한다. full 실행은 포함하지 않는다.

`responses/`에는 최초 grounding, 3개 조건별 생성 query와 fresh-context grounding 응답, token IDs·input hash·비용을 저장한다. GT는 생성이나 medoid 선택에 쓰지 않고 보고서 평가에만 사용한다. `metadata/`는 설정·출처·상태, `logs/`는 실행과 오류, `validation/`은 수치·viewer 검증, `metrics/`는 원자료에서 재생성한 scalar를 저장한다. `code/`의 snapshot과 dependency hash로 재현하며 영상·frame 배열은 복제하지 않는다. 재사용 registry는 `semantic_branch_consistency.pilot30.responses`다.

보고서는 `_lib/semantic_branch_report.py`, viewer 검증은 `_lib/semantic_branch_check.py`로 재생성한다. branch 간 IoU는 구간 일치도이며 정답률이 아니다. original GT에서의 개선과 semantic ambiguity 해소를 구별하고, 독립 semantic audit이 없으면 해석의 타당성을 확정하지 않는다.


Semantic branch consistency의 query별 결과는 `results/query/semantic_branch_consistency/pilot/30/detail.html`에 있으며, 계열 대표 뷰에서 같은 pilot30의 `결과`/`보고서` 탭으로 전환한다. query·dataset·사례 필터, 영상과 GT/baseline/branch 구간 재생, 조건별 생성 query·선택 결과·원문 응답을 제공한다. `artifacts/runs/query/semantic_branch_consistency/pilot/30/web/`의 자산과 source 참조를 사용하며 기존 media·응답을 복제하지 않는다. 화면 재생성·index·브라우저 검증은 `.venv/bin/python _lib/semantic_branch_publish.py`로 실행한다. 수치 보고서 생성기는 기존 `semantic_branch_report.py`를 유지하며 화면 검증은 `semantic_branch_detail_check.py`에서 수행한다.

## Pointwise probe · pilot 900 query

`runs/query/pointwise_probe/pilot/900/`이 단일 canonical 원자료다. `probes/<조건>/<sample_key>.json`은 query 하나의 64개 호출에서 읽은 첫 위치 확률(yes·no·unclear)과 가장 확률이 큰 token, `observations/<sample_key>.json`은 C-single·C-grid 이미지의 출처(프레임 PTS, canvas 크기, PNG 경로), `media/observations/`는 그 PNG, `compute_cost/`는 query별·조건별 시간과 자원 기록이다. `metadata/public_manifest.json`은 GT와 A의 답을 뺀 추론 입력 목록이고, 추론 코드는 이 파일만 읽는다. GT와 A의 답은 `_lib/pointwise_probe_analysis.py`의 채점에서만 쓴다.

`analyses/probe_table.csv.gz`(호출 단위), `analyses/query_table.csv.gz`(query 단위), `compute_cost/statistics/query_costs.csv.gz`와 `summary.json`은 보고서에서 링크한다. A는 `runs/rollout/deterministic/pilot/900/`의 기존 기록을 읽기만 하며 복제하지 않는다. pilot 300은 같은 원자료의 앞 300개를 참조한다. 검증 기록은 `validation/`(cohort, 입력 누출 정적 검사, A 재사용 수치, smoke test, B 계산 방식 진단)에 있다.

`figures/`는 보고서 그림(PNG·PDF), `analyses/comparisons.json`은 방식 간 paired 비교와 query별 상승·하락·동률 집계, `web/`는 결과 화면이 읽는 `sources.json`·`view.js`·`view.css`와 보고서 PDF·`downloads.json`이다. 모두 `_lib/pointwise_probe_report.py`가 원자료에서 다시 만들며 직접 고치지 않는다. 계열 선택 사항은 `runs/query/pointwise_probe/overview/web/view_groups.json`에 둔다.
