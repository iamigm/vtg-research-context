<!-- report-appendix:APPENDIX.md parts=73 -->
<!-- report-part:0:begin -->
# 같은 크기의 화면을 정답 장면에 집중해 뽑으면 얼마나 달라질까?

pilot · 600개 질문

Charades, ActivityNet, QVHighlights에서 각각 200개씩, 총 600개 질문을 사용했다. 정답 구간에서 초당 뽑는 장수를 바깥보다 여덟 배로 설정하고 영상 전체에 고르게 뽑는 방식과 비교했다.

**ActivityNet의 200개 질문에서 화면당 목표가 100,352픽셀일 때** 전체에 고르게 뽑은 평균 점수는 48.64점, 정답 구간에 집중하면 54.21점이었다. 반올림 전 값으로 계산한 차이는 5.58점이다. 세 데이터셋 전체의 평균과 구별해야 한다.

프레임은 동영상에서 뽑은 화면 한 장이다. 여기서 low와 high는 한 장에 쓸 픽셀 수의 목표로 각각 50,176과 100,352다. Uniform은 영상 전체에서 고르게 뽑고, GT는 정답 구간을 미리 알려 주고 그쪽에 집중한다. Random은 대조용으로 위치를 무작위로 정한다. **정답 위치를 알고 골랐을 때의 효과**이므로 모델이 스스로 그 장면을 찾을 수 있다는 뜻은 아니다.

[지표 정의와900개 보고서](../900/REPORT.md)

<!-- report-part:0:end -->
## 핵심 지표 정의

정답 구간(GT)은 사람이 표시한 행동의 시작부터 끝까지다. 예측과 정답이 겹친 시간을 두 구간 중 어느 하나에라도 포함된 시간으로 나누면 IoU가 된다. 예를 들어 정답이 2~6초이고 예측이 4~8초라면 2초가 겹치고 두 구간을 합하면 6초다. 이때 IoU는 2/6로 약 0.33이다. mIoU는 질문마다 계산한 IoU의 평균이다. R@0.5는 IoU가 0.5 이상인 질문의 비율이다. 두 값 모두 높을수록 좋다. 표에서 기준과의 차이는 퍼센트포인트(pp)로 적었다.

## 동일한 화면 크기에서 위치만 바꾼 결과

각 데이터셋의 low 또는 high 안에서 세 조건을 비교한다. 괄호 안은 고르게 뽑은 점수와의 차이다. 반올림하기 전 점수로 계산해 표의 두 값을 빼면 끝자리가 다를 수 있다.

| Dataset | Spatial target | 조건 | mIoU % (Δpp) | R@.3 % (Δpp) | R@.5 % (Δpp) | R@.7 % (Δpp) |
|---|---|---|---:|---:|---:|---:|
| Charades | low | Uniform | 44.59 (+0.00) | 61.50 (+0.00) | 44.00 (+0.00) | 27.00 (+0.00) |
| Charades | low | GT 전체8배 | 47.72 (+3.12) | 66.00 (+4.50) | 46.50 (+2.50) | 31.50 (+4.50) |
| Charades | low | Random 평균 | 40.93 (-3.67) | 54.50 (-7.00) | 40.25 (-3.75) | 21.75 (-5.25) |
| Charades | high | Uniform | 46.88 (+0.00) | 64.00 (+0.00) | 48.50 (+0.00) | 30.00 (+0.00) |
| Charades | high | GT 전체8배 | 47.97 (+1.09) | 65.00 (+1.00) | 48.50 (+0.00) | 32.00 (+2.00) |
| Charades | high | Random 평균 | 42.78 (-4.11) | 58.75 (-5.25) | 43.50 (-5.00) | 24.00 (-6.00) |
| ActivityNet | low | Uniform | 44.88 (+0.00) | 58.00 (+0.00) | 45.50 (+0.00) | 33.00 (+0.00) |
| ActivityNet | low | GT 전체8배 | 52.06 (+7.18) | 67.50 (+9.50) | 55.50 (+10.00) | 39.50 (+6.50) |
| ActivityNet | low | Random 평균 | 42.27 (-2.62) | 57.50 (-0.50) | 42.25 (-3.25) | 29.25 (-3.75) |
| ActivityNet | high | Uniform | 48.64 (+0.00) | 64.50 (+0.00) | 50.50 (+0.00) | 35.00 (+0.00) |
| ActivityNet | high | GT 전체8배 | 54.21 (+5.58) | 72.50 (+8.00) | 57.00 (+6.50) | 39.50 (+4.50) |
| ActivityNet | high | Random 평균 | 45.84 (-2.80) | 61.75 (-2.75) | 48.25 (-2.25) | 33.50 (-1.50) |
| QVHighlights | low | Uniform | 58.48 (+0.00) | 74.00 (+0.00) | 61.00 (+0.00) | 47.00 (+0.00) |
| QVHighlights | low | GT 전체8배 | 62.92 (+4.44) | 80.50 (+6.50) | 69.50 (+8.50) | 51.00 (+4.00) |
| QVHighlights | low | Random 평균 | 57.57 (-0.92) | 74.75 (+0.75) | 62.50 (+1.50) | 45.25 (-1.75) |
| QVHighlights | high | Uniform | 60.05 (+0.00) | 78.50 (+0.00) | 61.50 (+0.00) | 49.50 (+0.00) |
| QVHighlights | high | GT 전체8배 | 64.73 (+4.68) | 82.00 (+3.50) | 71.50 (+10.00) | 53.50 (+4.00) |
| QVHighlights | high | Random 평균 | 58.53 (-1.52) | 76.50 (-2.00) | 62.00 (+0.50) | 47.75 (-1.75) |

## 표본이 바뀌어도 차이의 방향이 유지될까

같은 영상의 질문은 함께 묶어 다시 뽑았다. 괄호 안 구간이 0을 가로지르면 어느 쪽이 더 낫다고 확정하기 어렵다.

| Dataset | Spatial target | 비교 | 지표 | 변화 pp [95% 구간] |
|---|---|---|---|---:|
| Charades | low | gt_whole_r8-uniform | mIoU | +3.12 [+0.26, +5.97] |
| Charades | low | gt_whole_r8-random_mean | mIoU | +6.79 [+4.35, +9.29] |
| Charades | high | gt_whole_r8-uniform | mIoU | +1.09 [-1.34, +3.52] |
| Charades | high | gt_whole_r8-random_mean | mIoU | +5.20 [+2.74, +7.75] |
| ActivityNet | low | gt_whole_r8-uniform | mIoU | +7.18 [+2.60, +11.76] |
| ActivityNet | low | gt_whole_r8-random_mean | mIoU | +9.80 [+6.15, +13.57] |
| ActivityNet | high | gt_whole_r8-uniform | mIoU | +5.58 [+1.46, +9.66] |
| ActivityNet | high | gt_whole_r8-random_mean | mIoU | +8.37 [+4.72, +12.09] |
| QVHighlights | low | gt_whole_r8-uniform | mIoU | +4.44 [+0.02, +8.85] |
| QVHighlights | low | gt_whole_r8-random_mean | mIoU | +5.35 [+1.61, +9.15] |
| QVHighlights | high | gt_whole_r8-uniform | mIoU | +4.68 [+1.18, +8.33] |
| QVHighlights | high | gt_whole_r8-random_mean | mIoU | +6.20 [+2.78, +9.72] |

## Appendix

[상세 방법·조건별 결과·검증](APPENDIX.md)는 상단 `appendix` 메뉴에서도 열 수 있다.
