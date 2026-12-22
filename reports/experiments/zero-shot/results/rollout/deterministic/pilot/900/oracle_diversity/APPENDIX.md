# Appendix · 첫 답과 가장 정확한 후보의 위치 비교 · pilot 900 query

**정답에 더 가까운 후보는 처음 예측한 구간과 얼마나 자주 겹칠까?** Charades-TimeLens, ActivityNet-TimeLens, QVHighlights-TimeLens에서 각각 300개씩 뽑은 900개 질문으로 비교했다. 각 질문에서 모델은 문장에 나온 행동이 영상의 몇 초부터 몇 초까지인지 답했다. 평균 겹침 점수(mIoU)는 0부터 1까지이고 높을수록 좋다.

질문마다 최대 32개 답 중 정답에 가장 가까운 것을 사후에 골랐다. **첫 답보다 점수가 오른 808개 질문 중 743개는 처음 답한 구간과 일부가 겹쳤고, 65개는 전혀 겹치지 않았다.** 더 나은 후보 대부분이 처음 답한 시간대 근처에 있었다. 시간대가 겹쳐도 두 답이 같은 행동을 가리키는지는 영상으로 확인해야 한다.

처음 답을 greedy, 여러 답 중 정답 구간과 가장 많이 겹친 답을 oracle이라고 부른다. oracle은 채점할 때만 알 수 있다. 두 예측이 같은 시각을 가리키는지를 보려면 서로의 겹침을, 정확도를 보려면 각 예측과 정답의 겹침을 비교해야 한다.

이 부록은 후보를 만드는 과정과 결과를 해석하는 데 필요한 세부 조건을 다룬다. 분모를 전체 900개 질문으로 바꾸면 시작과 끝이 모두 같았던 경우는 92개, 일부 겹친 경우는 743개, 전혀 겹치지 않은 경우는 65개다. 정답과의 평균 겹침 점수는 첫 답 0.5193점에서 사후에 고른 답 0.7347점으로 올랐다.

[핵심 보고서](REPORT.md)

표의 한 행이 질문 한 개에 해당하는지, 같은 질문에서 새로 만든 여러 답에 해당하는지 확인해야 한다. 질문 수와 후보 수는 서로 다른 분모다.

## 시간이 겹친다는 말의 의미

예를 들어 2–5초와 4–8초는 1초를 공유하므로 겹친다. 2–5초와 5–8초는 5초에서 맞닿을 뿐 함께 재생되는 시간이 0초라 겹치지 않는다.

<!-- report-part:2:begin -->
### Oracle와 greedy의 비교

각 query에서 앞선 K개 경로 중 GT IoU 최대 후보가 oracle이다(K=1/4/8/16/32). 동률이면 작은 candidate index를 선택한다. EOS 도달·parsing 성공·0≤start<end를 유효 조건으로 쓰고 duration 초과는 기존 평가와 같이 제외하지 않는다. 유효 후보가 없으면 IoU=0이다.

- Identical interval: oracle와 greedy의 start/end가 정확히 같다.
- Overlapping intervals: interval은 달라졌지만 교집합 길이가 양수다.
- Disjoint intervals: 유효한 두 interval의 교집합 길이가 0이다.
- Invalid greedy/oracle: 유효 interval이 없어 비교할 수 없다.

여기서는 겹치는 변화와 겹치지 않는 이동만 구분하며, action의 실제 의미를 판정하지 않는다. 개선 query는 oracle GT IoU−greedy GT IoU>10⁻¹²인 경우다. 아주 작은 개선의 영향을 확인하도록 ΔIoU>0.01도 병기한다. oracle IoU≥0.5 subset도 따로 표시한다.

mIoU gain contribution은 해당 범주의 (oracle IoU−greedy IoU) 합 / 전체 query 수다. 모든 범주를 더하면 전체 ΔmIoU다. gain share는 해당 범주의 gain 합 / 전체 gain 합이다.

<!-- report-part:2:end -->
<!-- report-part:3:begin -->
### 전체 분기 중 oracle와 겹치는 비율

**분기**는 실제 EOS까지 생성한 non-greedy 완성 경로다. 미완성 queue prefix는 interval을 알 수 없어 분모에 넣지 않는다. 같은 interval로 이어지는 서로 다른 token 경로는 각각 센다.

| 집계 대상 | 포함·제외 기준 |
|---|---|
| Other candidates | K개에서 oracle 자신 한 경로만 제외한다. greedy는 포함한다. |
| All branches | non-greedy 경로 전체다. oracle가 non-greedy라면 그 경로도 포함한다. |
| Other branches | non-greedy 경로에서 oracle 자신도 제외한다. 주 분기 유사 비율은 이 집계다. |

- **Macro fraction**: query마다 (oracle와 겹치는 경로 수 / 해당 경로 수)를 구한 뒤 query를 동일 가중 평균한다. 분모 0인 query는 평균에서 제외하고 N을 표시한다.
- **Pooled fraction**: 전체 query의 겹치는 경로 수 합 / 전체 경로 수 합이다. macro와 구분한다.
- **Singleton**: oracle 자신을 뺀 나머지 모든 후보 중 oracle와 겹치는 것이 하나도 없는 query다. greedy도 이 비교에 포함한다. 이것이 후보 집합 안에서 oracle가 얼마나 혼자 떨어져 있는지를 나타낸다.
- **Unique interval fraction**: 동일 start/end를 합치고 oracle interval을 제외한 뒤 overlap 비율을 query별 평균한다. 중복 token 경로의 영향을 확인하는 보조 지표다.

invalid 경로는 전체 경로 수 분모에는 포함하되 overlap이나 disjoint로 분류하지 않고 별도 수를 표시한다. deterministic 경로 빈도는 sampling probability가 아니다. oracle 자신의 자명한 일치를 제외한 결과와 포함한 결과를 모두 제공한다.

성능 지표 mIoU는 query별 GT IoU의 동일 가중 평균이며 높을수록 좋다. R@τ는 GT IoU≥τ query 비율(τ=.3/.5/.7)이며 표에서는 %다. Δ는 같은 query의 greedy 대비이며 R의 변화는 pp다. 실패는0점이다.

<!-- report-part:3:end -->
<!-- report-part:5:begin -->
## 최대 8개 중 가장 좋은 답과 첫 답의 관계

구간이 완전히 일치한 경우와 일부만 겹친 경우를 따로 센다. 점수가 오른 경우에 한정한 열은 전체 질문을 분모로 한 열보다 표본이 작다.

| interval relation | 전체 query | 개선 query 중 | ΔIoU>0.01 중 | 개선 & oracle GT IoU≥.5 | ΔmIoU 기여 | 전체 gain 중 비율 |
|---|---:|---:|---:|---:|---:|---:|
| Identical interval · greedy와 같은 구간 | 175/900 (19.44%) | 0/725 (0.00%) | 0/661 (0.00%) | 0 | 0.0000 | 0.00% |
| Overlapping intervals · 구간이 바뀌었지만 겹침 | 664/900 (73.78%) | 664/725 (91.59%) | 600/661 (90.77%) | 495 | 0.1186 | 77.85% |
| Disjoint intervals · 전혀 겹치지 않음 | 61/900 (6.78%) | 61/725 (8.41%) | 61/661 (9.23%) | 31 | 0.0338 | 22.15% |
| Invalid greedy · 비교할 유효 구간 없음 | 0/900 (0.00%) | 0/725 (0.00%) | 0/661 (0.00%) | 0 | 0.0000 | 0.00% |
| Invalid oracle · 유효 후보 없음 | 0/900 (0.00%) | 0/725 (0.00%) | 0/661 (0.00%) | 0 | 0.0000 | 0.00% |

정답을 보고 고른 구간의 IoU가 0.5 이상인 질문 수는 637/900. 그렇게 고른 구간이 영상 길이를 넘은 질문 수는 61/900.
최대 GT IoU에 동률인 경로가 2개 이상인 query는 105/900; oracle IoU≥.5에서는 43/637다. 이 subset에서 동률 선택에 따라 위 interval relation이 달라질 수 있는 query는 6개다. 표는 작은 index tie-break를 고정한 결과다.

<!-- report-part:5:end -->
<!-- report-part:6:begin -->
## 최선의 후보와 겹치는 다른 후보 · K=8

전체 후보를 한꺼번에 세면 후보가 많은 질문의 영향이 크다. macro는 질문별 비율을 먼저 계산해 같은 비중으로 평균한다. 첫 답과 최선의 답을 뺀 행을 따로 본다.

| 대상 | 겹치는 경로 / 전체 경로 | 겹치지 않는 유효 경로 | invalid | macro overlap fraction (N) | 평균 겹치는 경로 수/query |
|---|---:|---:|---:|---:|---:|
| Other candidates · greedy 포함, oracle 제외 | 5616/6270 (89.57%) | 651 | 3 | 89.62% (900) | 6.24 |
| All branches · oracle 포함 | 5677/6270 (90.54%) | 590 | 3 | 90.59% (900) | 6.31 |
| Other branches · greedy·oracle 제외 | 4952/5545 (89.31%) | 590 | 3 | 89.30% (898) | 5.50 |

다른 후보가 oracle와 하나도 겹치지 않는 singleton: 19/900 (2.11%). oracle GT IoU≥.5인 경우만 보면 6/637 (0.94%). 동일 interval 경로를 합친 unique interval fraction은 89.52%다.

<!-- report-part:6:end -->
<!-- report-part:8:begin -->
## 최선의 후보와 겹치는 다른 후보 · K=32

전체 후보를 한꺼번에 세면 후보가 많은 질문의 영향이 크다. macro는 질문별 비율을 먼저 계산해 같은 비중으로 평균한다. 첫 답과 최선의 답을 뺀 행을 따로 본다.

| 대상 | 겹치는 경로 / 전체 경로 | 겹치지 않는 유효 경로 | invalid | macro overlap fraction (N) | 평균 겹치는 경로 수/query |
|---|---:|---:|---:|---:|---:|
| Other candidates · greedy 포함, oracle 제외 | 23773/26560 (89.51%) | 2777 | 10 | 90.01% (900) | 26.41 |
| All branches · oracle 포함 | 23838/26560 (89.75%) | 2712 | 10 | 90.24% (900) | 26.49 |
| Other branches · greedy·oracle 제외 | 23030/25752 (89.43%) | 2712 | 10 | 89.93% (898) | 25.59 |

다른 후보가 oracle와 하나도 겹치지 않는 singleton: 1/900 (0.11%). oracle GT IoU≥.5인 경우만 보면 0/700 (0.00%). 동일 interval 경로를 합친 unique interval fraction은 89.93%다.

<!-- report-part:8:end -->
<!-- report-part:9:begin -->
## 첫 답과 전혀 다른 시간대에서 최선의 답을 찾은 질문 · K=32

첫 답과 최선의 답이 떨어져 있는 질문으로 범위를 좁혔다. singleton은 가장 좋은 후보와 겹치는 다른 후보가 없는 경우다.

전체 평균은 greedy 주변 후보가 많은 query의 영향을 받으므로 disjoint subset도 따로 집계한다. 다른 분기에서는 greedy와 oracle 자신을 제외한다.

| subset | query 수 | 다른 분기 overlap macro | pooled 겹치는 수/분기 수 | 다른 겹치는 후보 수 평균 | singleton |
|---|---:|---:|---:|---:|---:|
| 모든 query | 900 | 89.93% | 23030/25752 (89.43%) | 26.41 | 1/900 (0.11%) |
| greedy와 disjoint | 65 | 32.56% | 635/1950 (32.56%) | 9.77 | 1/65 (1.54%) |
| greedy와 disjoint & oracle GT IoU≥.5 | 40 | 36.08% | 433/1200 (36.08%) | 10.82 | 0/40 (0.00%) |

<!-- report-part:9:end -->
<!-- report-part:10:begin -->
## 후보 수와 시간대 겹침의 관계

첫 답과 가장 좋은 답이 떨어져 있는 질문 수, 나머지 후보 중 가장 좋은 답과 시간이 겹친 비율을 구별한다.

| K | greedy와 disjoint인 oracle | 다른 분기 overlap macro | 다른 분기 overlap pooled | oracle GT IoU≥.5 중 singleton |
|---|---:|---:|---:|---:|
| 4 | 47/900 (5.22%) | 88.83% | 88.71% | 10/607 (1.65%) |
| 8 | 61/900 (6.78%) | 89.30% | 89.31% | 6/637 (0.94%) |
| 16 | 64/900 (7.11%) | 89.80% | 89.66% | 6/677 (0.89%) |
| 32 | 65/900 (7.22%) | 89.93% | 89.43% | 0/700 (0.00%) |

<!-- report-part:10:end -->
<!-- report-part:11:begin -->
## 각 데이터셋에서 최대 32개를 비교한 결과

각 행은 해당 데이터셋의 질문만 포함한다. 질문마다 후보 수가 달라 모든 분기를 합친 비율과 질문별 비율의 평균이 다를 수 있다.

| dataset | N | identical | overlapping change | disjoint | 개선 중 disjoint | 다른 분기 overlap macro |
|---|---:|---:|---:|---:|---:|---:|
| activitynet-timelens | 300 | 33 | 240 | 27 | 27/267 (10.11%) | 86.15% |
| charades-timelens | 300 | 22 | 261 | 17 | 17/278 (6.12%) | 93.08% |
| qvhighlights-timelens | 300 | 37 | 242 | 21 | 21/263 (7.98%) | 90.54% |

<!-- report-part:11:end -->
<!-- report-part:12:begin -->
## 최대 32개를 검토한 실제 사례

아래 예시는 개별 질문의 답이 바뀐 모습을 보여 준다. 사례가 얼마나 흔한지는 위의 전체 질문 표에서 확인한다.

아래는 큰 개선이 있었던 query의 원자료 참조이며 대표성을 보장하는 표본은 아니다.

| sample | relation | greedy GT IoU → oracle GT IoU | oracle candidate | other overlapping candidates |
|---|---|---|---:|---:|
| [activitynet-timelens_00812](../viewer.html#preset=all&sample=activitynet-timelens_00812&candidate=2&panel=distributions) | Disjoint intervals · 전혀 겹치지 않음 | 0.0000 → 1.0000 | 2 | 17 |
| [activitynet-timelens_01906](../viewer.html#preset=all&sample=activitynet-timelens_01906&candidate=2&panel=distributions) | Disjoint intervals · 전혀 겹치지 않음 | 0.0000 → 1.0000 | 2 | 13 |
| [activitynet-timelens_03505](../viewer.html#preset=all&sample=activitynet-timelens_03505&candidate=30&panel=distributions) | Disjoint intervals · 전혀 겹치지 않음 | 0.0000 → 1.0000 | 30 | 14 |
| [charades-timelens_00810](../viewer.html#preset=all&sample=charades-timelens_00810&candidate=4&panel=distributions) | Disjoint intervals · 전혀 겹치지 않음 | 0.0000 → 1.0000 | 4 | 16 |
| [activitynet-timelens_01723](../viewer.html#preset=all&sample=activitynet-timelens_01723&candidate=6&panel=distributions) | Overlapping intervals · 구간이 바뀌었지만 겹침 | 0.0123 → 0.9972 | 6 | 31 |
| [qvhighlights-timelens_00227](../viewer.html#preset=all&sample=qvhighlights-timelens_00227&candidate=3&panel=distributions) | Overlapping intervals · 구간이 바뀌었지만 겹침 | 0.0208 → 1.0000 | 3 | 31 |
| [activitynet-timelens_00313](../viewer.html#preset=all&sample=activitynet-timelens_00313&candidate=15&panel=distributions) | Overlapping intervals · 구간이 바뀌었지만 겹침 | 0.0455 → 1.0000 | 15 | 26 |
| [activitynet-timelens_04235](../viewer.html#preset=all&sample=activitynet-timelens_04235&candidate=15&panel=distributions) | Overlapping intervals · 구간이 바뀌었지만 겹침 | 0.0457 → 0.9982 | 15 | 31 |

<!-- report-part:12:end -->
