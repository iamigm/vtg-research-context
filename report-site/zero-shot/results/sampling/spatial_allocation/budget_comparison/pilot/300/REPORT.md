<!-- report-appendix:APPENDIX.md parts=73 -->
<!-- report-part:0:begin -->
# 같은 크기의 화면을 정답 장면에 집중해 뽑으면 얼마나 달라질까?

pilot · 300개 질문

Charades, ActivityNet, QVHighlights에서 각각 100개씩, 총 300개 질문을 사용했다. 정답 구간에서 초당 뽑는 장수를 바깥보다 여덟 배로 설정하고 영상 전체에 고르게 뽑는 방식과 비교했다.

**ActivityNet의 100개 질문에서 화면당 목표가 100,352픽셀일 때** 전체에 고르게 뽑은 평균 점수는 44.33점, 정답 구간에 집중하면 54.27점이었다. 반올림 전 값으로 계산한 차이는 9.93점이다. 세 데이터셋 전체의 평균과 구별해야 한다.

프레임은 동영상에서 뽑은 화면 한 장이다. 여기서 low와 high는 한 장에 쓸 픽셀 수의 목표로 각각 50,176과 100,352다. Uniform은 영상 전체에서 고르게 뽑고, GT는 정답 구간을 미리 알려 주고 그쪽에 집중한다. Random은 대조용으로 위치를 무작위로 정한다. **정답 위치를 알고 골랐을 때의 효과**이므로 모델이 스스로 그 장면을 찾을 수 있다는 뜻은 아니다.

[지표 정의와900개 보고서](../900/REPORT.md)

<!-- report-part:0:end -->
## 핵심 지표 정의

정답 구간(GT)은 사람이 표시한 행동의 시작부터 끝까지다. 예측과 정답이 겹친 시간을 두 구간 중 어느 하나에라도 포함된 시간으로 나누면 IoU가 된다. 예를 들어 정답이 2~6초이고 예측이 4~8초라면 2초가 겹치고 두 구간을 합하면 6초다. 이때 IoU는 2/6로 약 0.33이다. mIoU는 질문마다 계산한 IoU의 평균이다. R@0.5는 IoU가 0.5 이상인 질문의 비율이다. 두 값 모두 높을수록 좋다. 표에서 기준과의 차이는 퍼센트포인트(pp)로 적었다.

## 동일한 화면 크기에서 위치만 바꾼 결과

각 데이터셋의 low 또는 high 안에서 세 조건을 비교한다. 괄호 안은 고르게 뽑은 점수와의 차이다. 반올림하기 전 점수로 계산해 표의 두 값을 빼면 끝자리가 다를 수 있다.

| Dataset | Spatial target | 조건 | mIoU % (Δpp) | R@.3 % (Δpp) | R@.5 % (Δpp) | R@.7 % (Δpp) |
|---|---|---|---:|---:|---:|---:|
| Charades | low | Uniform | 44.52 (+0.00) | 60.00 (+0.00) | 48.00 (+0.00) | 25.00 (+0.00) |
| Charades | low | GT 전체8배 | 44.91 (+0.38) | 62.00 (+2.00) | 46.00 (-2.00) | 30.00 (+5.00) |
| Charades | low | Random 평균 | 39.34 (-5.19) | 53.50 (-6.50) | 42.50 (-5.50) | 18.00 (-7.00) |
| Charades | high | Uniform | 45.18 (+0.00) | 64.00 (+0.00) | 48.00 (+0.00) | 27.00 (+0.00) |
| Charades | high | GT 전체8배 | 46.64 (+1.46) | 64.00 (+0.00) | 47.00 (-1.00) | 31.00 (+4.00) |
| Charades | high | Random 평균 | 40.54 (-4.64) | 58.50 (-5.50) | 44.50 (-3.50) | 21.50 (-5.50) |
| ActivityNet | low | Uniform | 40.15 (+0.00) | 51.00 (+0.00) | 40.00 (+0.00) | 30.00 (+0.00) |
| ActivityNet | low | GT 전체8배 | 49.83 (+9.68) | 64.00 (+13.00) | 54.00 (+14.00) | 37.00 (+7.00) |
| ActivityNet | low | Random 평균 | 36.65 (-3.50) | 49.00 (-2.00) | 36.50 (-3.50) | 24.50 (-5.50) |
| ActivityNet | high | Uniform | 44.33 (+0.00) | 57.00 (+0.00) | 46.00 (+0.00) | 30.00 (+0.00) |
| ActivityNet | high | GT 전체8배 | 54.27 (+9.93) | 74.00 (+17.00) | 57.00 (+11.00) | 39.00 (+9.00) |
| ActivityNet | high | Random 평균 | 41.12 (-3.22) | 56.00 (-1.00) | 45.50 (-0.50) | 28.50 (-1.50) |
| QVHighlights | low | Uniform | 58.56 (+0.00) | 74.00 (+0.00) | 62.00 (+0.00) | 47.00 (+0.00) |
| QVHighlights | low | GT 전체8배 | 61.93 (+3.36) | 81.00 (+7.00) | 69.00 (+7.00) | 47.00 (+0.00) |
| QVHighlights | low | Random 평균 | 58.80 (+0.24) | 77.00 (+3.00) | 64.50 (+2.50) | 46.00 (-1.00) |
| QVHighlights | high | Uniform | 58.16 (+0.00) | 77.00 (+0.00) | 57.00 (+0.00) | 48.00 (+0.00) |
| QVHighlights | high | GT 전체8배 | 65.49 (+7.33) | 83.00 (+6.00) | 72.00 (+15.00) | 53.00 (+5.00) |
| QVHighlights | high | Random 평균 | 59.25 (+1.09) | 77.50 (+0.50) | 64.00 (+7.00) | 48.00 (+0.00) |

## 표본이 바뀌어도 차이의 방향이 유지될까

같은 영상의 질문은 함께 묶어 다시 뽑았다. 괄호 안 구간이 0을 가로지르면 어느 쪽이 더 낫다고 확정하기 어렵다.

| Dataset | Spatial target | 비교 | 지표 | 변화 pp [95% 구간] |
|---|---|---|---|---:|
| Charades | low | gt_whole_r8-uniform | mIoU | +0.38 [-3.96, +4.75] |
| Charades | low | gt_whole_r8-random_mean | mIoU | +5.57 [+1.76, +9.42] |
| Charades | high | gt_whole_r8-uniform | mIoU | +1.46 [-2.04, +5.07] |
| Charades | high | gt_whole_r8-random_mean | mIoU | +6.10 [+2.08, +10.24] |
| ActivityNet | low | gt_whole_r8-uniform | mIoU | +9.68 [+3.03, +16.51] |
| ActivityNet | low | gt_whole_r8-random_mean | mIoU | +13.18 [+8.08, +18.60] |
| ActivityNet | high | gt_whole_r8-uniform | mIoU | +9.93 [+4.57, +15.37] |
| ActivityNet | high | gt_whole_r8-random_mean | mIoU | +13.15 [+8.30, +18.16] |
| QVHighlights | low | gt_whole_r8-uniform | mIoU | +3.36 [-2.95, +9.78] |
| QVHighlights | low | gt_whole_r8-random_mean | mIoU | +3.12 [-2.43, +8.57] |
| QVHighlights | high | gt_whole_r8-uniform | mIoU | +7.33 [+2.37, +12.72] |
| QVHighlights | high | gt_whole_r8-random_mean | mIoU | +6.24 [+1.93, +11.02] |

## Appendix

[상세 방법·조건별 결과·검증](APPENDIX.md)는 상단 `appendix` 메뉴에서도 열 수 있다.
