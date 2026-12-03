# Semantic branch consistency · pilot30

상태: **추론·집계 검증 완료 · 전체 후처리 상태는 status.json 참조**. 갱신 2026-12-03T12:32:10+09:00. 완료 query 30/30. 완료 전 수치는 부분 결과다.

## 목적과 비교

최초 grounding을 참고해 query의 서로 다른 plausible interpretation을 만들고 각 interpretation을 fresh context에서 다시 grounding한다. branch disagreement가 baseline 오류와 연결되는지와 GT-free 선택이 original benchmark 성능을 바꾸는지는 별도로 확인한다.

고정 pilot300에서 dataset별 첫 10개를 기존 global 순서대로 선택한 pilot30이다. Charades-TimeLens·ActivityNet-TimeLens·QVHighlights-TimeLens 각 10 query이며 원래 benchmark 분포의 무작위 표본이 아니다. local Qwen3-VL-4B-Instruct로 baseline부터 새로 생성한다.

frame sampling은 2 FPS, 목표 면적 100,352 pixels ±10%, input order는 `video_query`다. 모든 조건에서 같은 source frames·timestamp·실제 H×W·video tensor와 official TimeLens grounding template을 사용하며, 동적 total-token budget으로 입력을 줄이지 않는다. 모델 revision·generation 상한·실제 입력은 동결 설정과 query input metadata를 따른다.

| 조건 | 해석 생성 입력/목적 |
|---|---|
| baseline | 원본 query + 전체 video의 최초 grounding |
| conditioned_branches | 전체 video + 원본 query + fresh baseline 응답; 서로 다른 plausible 의미 |
| conditioned_paraphrases | 동일 정보; 같은 의미를 보존하는 paraphrase |
| unconditioned_branches | 전체 video + 원본 query; baseline 응답 없이 서로 다른 plausible 의미 |


각 조건은 최대 3개를 생성하며, 모호하지 않으면 semantic branch 1개를 허용한다. 각 재-grounding은 전체 video와 해당 rewritten query만 포함한 새 user context이고 이전 답변·다른 branch·KV cache를 재사용하지 않는다. GT는 평가에만 사용한다. 최대 호출 수는 30×(baseline 1 + generator 3 + grounding 9)=390이며 실제 호출 수와 query 수는 구분한다.

## 지표와 사전 고정 선택 규칙

tIoU(a,b)=시간 구간의 교집합 길이/합집합 길이. mIoU=완료 query의 tIoU(prediction,original GT) 평균, R@τ=IoU≥τ인 query 수/완료 query 수(τ=.3/.5/.7). %는 100배이며 높을수록 original benchmark와 잘 일치한다. Δpp=100×(조건−baseline). 완료 query의 invalid/missing prediction은 IoU=0; 미실행 query는 부분 결과 분모에서 제외한다.

branch consistency C=2/[K(K−1)]×Σ(i<j)tIoU(pᵢ,pⱼ), K는 유효 branch 수다. K<2는 undefined다. initial agreement A=ΣᵢtIoU(p₀,pᵢ)/K이며 baseline 또는 모든 branch가 invalid이면 undefined다. C/A는 구간 일치 지표이고 정확성 지표가 아니다. paired ΔC는 해당 branch와 paraphrase의 C가 모두 있는 query만 사용한다.

uncertainty U=1−C의 오류 AUROC=P(U_error>U_correct)+0.5P(tie); baseline 오류는 IoU<.5다. AUROC가 높을수록 baseline 오류를 잘 분리하며 .5는 무작위 수준이다. 오류/정답 한 class가 없으면 undefined로 둔다. 결측 C를 confidence로 임의 대체하지 않는다.

GT-free medoid는 유효 baseline과 해당 조건의 유효 branch 중 다른 후보와의 tIoU 합이 최대인 후보다. 동률이면 baseline, 이후 원래 branch 순서다. 후보 선택·tie-break에 GT를 사용하지 않는다. baseline만 있으면 baseline을 유지하고 유효 후보가 전혀 없으면 실패다. 유효 baseline과 branch 1개만 있으면 두 후보 점수가 항상 같아 baseline을 유지한다. 이 경우 선택 성능이 바뀌지 않는 것은 selector 구조의 결과이기도 하다.

paired 변화의 95% CI는 dataset별 video cluster 복원 추출 2,000회(seed42)의 percentile 구간이다. 같은 video의 query는 함께 움직이며 dataset 가중치는 원래 평가 query 수 비율이다. 작은 탐색적 표본의 구간으로 일반화나 유의성을 확정하지 않는다.

## 현재 성능

| 조건 | query 수 | mIoU % (Δpp) [95% CI] | R@.3 % (Δpp) [95% CI] | R@.5 % (Δpp) [95% CI] | R@.7 % (Δpp) [95% CI] |
|---|---|---|---|---|---|
| baseline | 30 | 40.85 | 50.00 | 43.33 | 26.67 |
| conditioned_branches | 30 | 40.85 (Δ 0.00 pp) [0.00, 0.00] | 50.00 (Δ 0.00 pp) [0.00, 0.00] | 43.33 (Δ 0.00 pp) [0.00, 0.00] | 26.67 (Δ 0.00 pp) [0.00, 0.00] |
| conditioned_paraphrases | 30 | 39.99 (Δ -0.87 pp) [-2.78, 0.12] | 50.00 (Δ 0.00 pp) [0.00, 0.00] | 43.33 (Δ 0.00 pp) [0.00, 0.00] | 26.67 (Δ 0.00 pp) [0.00, 0.00] |
| unconditioned_branches | 30 | 40.85 (Δ 0.00 pp) [0.00, 0.00] | 50.00 (Δ 0.00 pp) [0.00, 0.00] | 43.33 (Δ 0.00 pp) [0.00, 0.00] | 26.67 (Δ 0.00 pp) [0.00, 0.00] |


현재 30 query / 고유 video 30개를 집계했다. baseline invalid는 2 query다. 완료 query에서 기록한 실제 model calls=232, generated tokens=5443. 진행 중 query의 호출은 여기 포함되지 않으며 실행 상태와 로그에서 확인한다.

## Consistency와 baseline 오류

| 조건 | C | C 유효/결측 query | A | U 오류 AUROC | 오류/정답 query |
|---|---|---|---|---|---|
| conditioned_branches | undefined | 0/30 | 0.98 | undefined | 0/0 |
| conditioned_paraphrases | 0.88 | 11/19 | 0.85 | 0.38 | 4/7 |
| unconditioned_branches | undefined | 0/30 | 0.95 | undefined | 0/0 |


| 비교 (−conditioned_paraphrases) | paired query 수 | ΔC | 95% CI |
|---|---|---|---|
| conditioned_branches | 0 | undefined | undefined |
| unconditioned_branches | 0 | undefined | undefined |


## 해석 범위

서로 다른 의미가 실제로 다른 사건을 가리키면 낮은 consistency가 정상일 수 있다. original GT는 대안 해석의 유일한 정답이 아니므로 branch별 의미의 진실성을 판정하지 않는다. 높은 C도 anchoring, query insensitivity, 동일한 오류 반복으로 발생할 수 있다. `ambiguous`는 모델 self-report이며 독립적인 ambiguity label이나 사람의 의미 audit이 아니다. branch가 실제로 의미가 다르고 원문에 충실한지는 아직 독립 검증되지 않았다.

조건별 실제 branch 수가 달라 최대 예산만 일치한다. 따라서 기본 비교에는 branch count와 실제 연산량의 차이가 섞인다. appendix의 secondary 분석은 세 조건 모두 유효 branch≥2인 query에 한해 K=min(세 조건의 유효 수)로 맞추고 각 조건의 원래 순서 첫 K개를 사용한다. 이 subset 자체도 선택된 표본이며 전체 효과를 대체하지 않는다.

Count-matched secondary 대상은 0/30 query다. pilot30은 실행 가능성과 효과 방향을 보는 진단이며, 이 결과만으로 ambiguity 검출·성능 개선·신규성을 확정하지 않는다.

## 선행 연구와 좁은 차별점

[On the Consistency of Video Large Language Models in Temporal Comprehension (CVPR 2025)](https://arxiv.org/html/2411.12951v2)은 최초 grounding 뒤 rephrased-query consistency를 이미 평가한다. [Enrich and Detect (ICCV 2025)](https://openaccess.thecvf.com/content/ICCV2025/papers/Pramanick_Enrich_and_Detect_Video_Temporal_Grounding_with_Multimodal_LLMs_ICCV_2025_paper.pdf)는 video-conditioned query enrichment를 grounding에 사용한다. [URPA](https://arxiv.org/html/2508.06317v1)는 여러 stochastic rollout의 boundary 분산을 uncertainty로 사용해 adaptation을 수행한다.

단순 paraphrase 재-grounding, query enrichment, 여러 grounding의 uncertainty 자체는 신규성을 주장하지 않는다. 좁은 차이는 최초 prediction에 조건화한 명시적 의미 분기와 fresh-context 재-grounding을 연결하고, paraphrase·unconditioned branching 대조로 오류 관련 정보를 비교하는 것이다. 조사한 primary papers에서 exact pipeline을 찾지 못했다는 범위이며 최초 제안임을 보장하지 않는다.

## 원자료와 재생성

[상세 결과·사례](APPENDIX.md) · [동결 설정](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/metadata/config.json) · [cohort](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/metadata/selection.json) · [상태](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/metadata/status.json) · [로그](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/logs/run.log) · [수치·schema 검증](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/validation/report.json) · [보고서 source provenance](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/metadata/report_provenance.json) · [파생 집계](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/metrics/summary.json)

재생성: `python experiments/zero-shot/_lib/semantic_branch_report.py`; 완료 gate: 같은 명령에 `--final`. 후처리는 공통 `experiments/_lib/build_index.py`로 대표 viewer·index를 갱신한다.
