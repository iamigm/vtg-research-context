<!-- report-appendix:APPENDIX.md parts=14 -->
<!-- report-part:0:begin -->
# 첫 답과 가장 정확한 후보의 위치 비교 · pilot 300 query

**정답에 더 가까운 후보는 처음 예측한 구간과 얼마나 자주 겹칠까?** Charades-TimeLens, ActivityNet-TimeLens, QVHighlights-TimeLens에서 각각 100개씩 뽑은 300개 질문으로 비교했다. 각 질문에서 모델은 문장에 나온 행동이 영상의 몇 초부터 몇 초까지인지 답했다. 평균 겹침 점수(mIoU)는 0부터 1까지이고 높을수록 좋다.

질문마다 최대 32개 답 중 정답에 가장 가까운 것을 사후에 골랐다. **첫 답보다 점수가 오른 270개 질문 중 243개는 처음 답한 구간과 일부가 겹쳤고, 27개는 전혀 겹치지 않았다.** 더 나은 후보 대부분이 처음 답한 시간대 근처에 있었다. 시간대가 겹쳐도 두 답이 같은 행동을 가리키는지는 영상으로 확인해야 한다.

처음 답을 greedy, 여러 답 중 정답 구간과 가장 많이 겹친 답을 oracle이라고 부른다. oracle은 채점할 때만 알 수 있다. 두 예측이 같은 시각을 가리키는지를 보려면 서로의 겹침을, 정확도를 보려면 각 예측과 정답의 겹침을 비교해야 한다.

**점수를 읽는 법**　문장에서 설명한 행동의 정답 구간을 GT라고 한다. 예측과 정답이 겹친 시간을 둘 중 하나에라도 속한 시간으로 나누면 IoU다. 예를 들어 정답은 2–6초이고 예측은 2–4초라면 2초가 겹치고 전체는 4초여서 IoU는 0.5다. 질문별 IoU를 평균한 값이 mIoU다. R@0.5는 IoU가 0.5 이상인 질문의 비율이다. R@0.3과 R@0.7도 같은 방식으로 기준만 바꾼다. 모두 높을수록 정확하다.

<!-- report-part:0:end -->
<!-- report-part:1:begin -->
## 시간이 겹친다는 말의 의미

예를 들어 2–5초와 4–8초는 1초를 공유하므로 겹친다. 2–5초와 5–8초는 5초에서 맞닿을 뿐 함께 재생되는 시간이 0초라 겹치지 않는다.

앞서 Qwen3-VL-8B-Instruct가 300개 질문에 만든 답을 CPU로 다시 집계했다. 기존 영상 입력은 초당 두 장(2 FPS), 화면당 목표 면적은 100,352픽셀이었다. 지시문을 바꾸거나 모델을 다시 실행하지 않았다. 300개 표본은 600개의 앞부분이고 600개는 900개의 앞부분이다.

**구간이 실제로 겹치는지만 측정한다.** 두 interval의 교집합 길이가 양수이면 overlapping, 0이면 disjoint다. 끝점만 닿는 것도 disjoint에 포함한다. IoU 0.1·0.5 cutoff나 center distance·semantic identity 판정은 사용하지 않는다.

interval a=[s_a,e_a], b=[s_b,e_b]의 교집합 길이는 max(0, min(e_a,e_b)−max(s_a,s_b))다. 이 값이 양수인지로 아래 모든 overlap 비율을 계산한다. **예측과 oracle의 overlap**과 **예측과 GT의 IoU**는 다른 값이다.

<!-- report-part:1:end -->
<!-- report-part:4:begin -->
## 후보 수에 따라 정답을 보고 고른 점수가 얼마나 올랐나

K는 첫 답을 포함해 살펴본 후보 수의 상한이다. 각 질문에서 정답과 가장 많이 겹치는 후보 하나를 고른 뒤 평균한다. K를 늘리면 이전 후보도 남으므로 이 점수는 내려가지 않는다.

<!-- clipping-exception:begin -->

**범위 초과 예측:** 예측 start/end를 `[0, 영상 길이]`로 clipping하고 길이0이면 IoU=0으로 처리하는 예외를 사후 확인했다. GT는 유지한다. 후보 clipping 후 oracle을 다시 고르면 mIoU는 0.7051→0.7060, greedy와 비겹침인 oracle은 27→26 query다. clipping 후 길이0인 응답 때문에 1 query는 구간 비교가 불가능하며, 기존 표는 clipping 전 기준이다.

<!-- clipping-exception:end -->

| K | greedy mIoU | oracle mIoU (Δ) | oracle R@.3 (Δpp) | oracle R@.5 (Δpp) | oracle R@.7 (Δpp) | 개선 query |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 0.4870 | 0.4870 (+0.0000) | 64.67% (+0.00) | 51.33% (+0.00) | 35.00% (+0.00) | 0/300 |
| 4 | 0.4870 | 0.6074 (+0.1205) | 78.33% (+13.67) | 65.67% (+14.33) | 48.67% (+13.67) | 208/300 |
| 8 | 0.4870 | 0.6435 (+0.1565) | 82.67% (+18.00) | 69.33% (+18.00) | 51.33% (+16.33) | 239/300 |
| 16 | 0.4870 | 0.6730 (+0.1860) | 84.33% (+19.67) | 73.00% (+21.67) | 56.67% (+21.67) | 255/300 |
| 32 | 0.4870 | 0.7051 (+0.2182) | 87.33% (+22.67) | 75.00% (+23.67) | 61.00% (+26.00) | 270/300 |

<!-- report-part:4:end -->
<!-- report-part:7:begin -->
## 최대 32개 중 가장 좋은 답과 첫 답의 관계

왼쪽은 전체 질문, 그다음 열은 점수가 오른 질문만 분모로 사용한다. 마지막 열은 모든 질문에서 얻은 점수 상승분 중 해당 유형이 차지한 몫이다.

분모를 전체 300개 질문으로 바꾸면 시작과 끝이 모두 같았던 경우는 30개, 일부 겹친 경우는 243개, 전혀 겹치지 않은 경우는 27개다. 정답과의 평균 겹침 점수는 첫 답 0.4870점에서 사후에 고른 답 0.7051점으로 올랐다.

| interval relation | 전체 query | 개선 query 중 | ΔIoU>0.01 중 | 개선 & oracle GT IoU≥.5 | ΔmIoU 기여 | 전체 gain 중 비율 |
|---|---:|---:|---:|---:|---:|---:|
| Identical interval · greedy와 같은 구간 | 30/300 (10.00%) | 0/270 (0.00%) | 0/257 (0.00%) | 0 | 0.0000 | 0.00% |
| Overlapping intervals · 구간이 바뀌었지만 겹침 | 243/300 (81.00%) | 243/270 (90.00%) | 230/257 (89.49%) | 192 | 0.1689 | 77.42% |
| Disjoint intervals · 전혀 겹치지 않음 | 27/300 (9.00%) | 27/270 (10.00%) | 27/257 (10.51%) | 16 | 0.0493 | 22.58% |
| Invalid greedy · 비교할 유효 구간 없음 | 0/300 (0.00%) | 0/270 (0.00%) | 0/257 (0.00%) | 0 | 0.0000 | 0.00% |
| Invalid oracle · 유효 후보 없음 | 0/300 (0.00%) | 0/270 (0.00%) | 0/257 (0.00%) | 0 | 0.0000 | 0.00% |

정답을 보고 고른 구간의 IoU가 0.5 이상인 질문 수는 225/300. 그렇게 고른 구간이 영상 길이를 넘은 질문 수는 15/300.
최대 GT IoU에 동률인 경로가 2개 이상인 query는 49/300; oracle IoU≥.5에서는 28/225다. 이 subset에서 동률 선택에 따라 위 interval relation이 달라질 수 있는 query는 0개다. 표는 작은 index tie-break를 고정한 결과다.

<!-- report-part:7:end -->
<!-- report-part:13:begin -->
## 조건별 결과와 재현 방법

질문별 자료와 분기별 자료의 행 수가 다르다. 같은 질문에서 여러 후보가 나왔을 때 각 후보를 따로 세는 파일은 분기별 자료다.

[조건별 성능](STRATA.md) · [summary](../../../../../../artifacts/runs/rollout/deterministic/pilot/300/oracle_diversity/metrics/summary.json) · [query별 파생값](../../../../../../artifacts/runs/rollout/deterministic/pilot/900/oracle_diversity/metrics/per_query.json) · [완성 분기별 비교](../../../../../../artifacts/runs/rollout/deterministic/pilot/900/oracle_diversity/metrics/branches.csv)

query별 파생값·source SHA-256·oracle의 parent chain은 canonical900 analysis에 한 번만 저장한다. 작은 cohort는 같은 배열의 앞부분을 참조한다. 원래 응답·GT·frame·token distribution은 복제하거나 변경하지 않았다.

재생성: `python experiments/zero-shot/_lib/deterministic_oracle_diversity.py`.
<!-- report-part:13:end -->
## 상세 설정과 조건별 결과

[상세 방법·조건별 결과·검증](APPENDIX.md)는 상단 `appendix` 메뉴에서도 열 수 있다.
