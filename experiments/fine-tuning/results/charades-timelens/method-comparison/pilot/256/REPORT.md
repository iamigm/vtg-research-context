# Method Comparison

Charades-TimeLens에서 같은 영상을 보고 같은 문장이 가리키는 구간을 찾았다. Test 256개 영상에서 아래 그림에 포함된 방법 중 **GT-SFT · uniform 2 FPS**의 평균 점수가 **52.51점**으로 가장 높았다. 점수가 가까운 방법은 표의 차이와 95% 신뢰구간을 함께 확인해야 한다.

![Test 방법별 mIoU](../../../../../artifacts/runs/charades-timelens/method-comparison/pilot/256/web/test-miou.svg)

막대가 길수록 예측 구간과 GT가 많이 겹쳤다. Zero-shot은 학습 전 모델을 사용하고 GT-SFT는 Train 256개에서 GT 구간 예측을 5 epoch 학습했다. Entropy RL과 tIoU RL은 프레임을 더 볼 시각을 학습했다. Free와 Proposal-Guided는 세 번에 걸쳐 시각과 질문을 정했고 Proposal-Guided에만 첫 예측에서 파생한 후보 구간을 제공했다.

결과 탭에서 두 방법과 영상을 고른 뒤 방법 이름 아래의 세부 항목을 펼치면 모델 입력과 출력을 확인할 수 있다. 여러 차례 관측한 방법은 회차별 질문, 요청 시각, 실제 추가 프레임, 답변, 최종 예측을 함께 보여 준다.

Free Single과 Free Grid는 처음 본 영상과 세 번의 관측을 같은 대화에 남긴다. Single은 고른 시각의 한 장을, Grid는 그 전후 0.5초 이내의 장면을 최대 아홉 칸에 배치한 이미지 한 장을 본다. 두 조건 모두 회차마다 쓰는 시각 토큰 수가 같다. 추가 이미지를 영상에 합치지 않는다.

finetuning_Cha-TimeLens_256_BeliefUpdate는 한 대화에서 관측 질문과 시각을 세 차례 고른다. 매번 원본 이미지 한 장에서 얻은 답변과 근거로 현재 판단을 유지·수정·보류한 뒤 사건 구간을 다시 예측한다. 학습 전을 포함해 Val mIoU가 가장 높았던 가중치만 Test에 사용한다.

## 점수 읽는 법

각 영상에 query가 하나씩 있다. 예측 구간과 GT가 겹치는 시간을 두 구간의 합집합 길이로 나눈 값이 tIoU다. mIoU는 전체 평균 tIoU에 100을 곱한 점수다. R@τ는 반올림 전 tIoU가 τ 이상인 query 비율(%)이다. 세 기준 모두 값이 클수록 좋다.

차이는 각 방법의 mIoU에서 같은 분할의 Zero-shot uniform 2 FPS 점수를 뺀 값이다. 95% 신뢰구간은 같은 영상을 묶어 재추출하는 paired bootstrap으로 계산했다. Free Image Reasoning, Proposal-Guided Image Reasoning, Free Single, Free Grid, BeliefUpdate 중 하나라도 포함되면 5,000회, 나머지는 2,000회다. 신뢰구간이 0을 포함하면 개선 또는 하락이라고 단정하기 어렵다.

## Test 256개 영상

같은 Test 영상으로 평가한 조건만 실었다. 각 방법 이름을 누르면 해당 조건의 첫 영상으로 간다.

| 방법 | mIoU | 차이(점) | 95% 신뢰구간(점) | R@0.3 | R@0.5 | R@0.7 |
|---|---:|---:|---:|---:|---:|---:|
| [Zero-shot · uniform 2 FPS](detail.html#split=test&ref=GT-SFT-B&vs=B) | 48.24 | — | — | 66.41 | 46.88 | 30.08 |
| [Zero-shot · uniform 추가 (평균 ≈3 FPS)](detail.html#split=test&ref=B&vs=U) | 49.11 | +0.87 | -0.91 ~ 2.68 | 68.36 | 48.83 | 31.25 |
| [Zero-shot · 모델이 추가 시각 선택](detail.html#split=test&ref=B&vs=untrained) | 46.03 | -2.21 | -4.60 ~ 0.03 | 64.45 | 44.92 | 27.73 |
| [Zero-shot · 프레임 재사용](detail.html#split=test&ref=B&vs=P) | 47.95 | -0.29 | -2.10 ~ 1.56 | 65.62 | 49.61 | 30.08 |
| [Zero-shot · 1사분구간에 추가](detail.html#split=test&ref=B&vs=L1) | 47.85 | -0.39 | -2.84 ~ 1.94 | 67.58 | 46.48 | 28.52 |
| [Zero-shot · 2사분구간에 추가](detail.html#split=test&ref=B&vs=L2) | 48.99 | +0.75 | -1.33 ~ 2.93 | 66.80 | 49.61 | 30.86 |
| [Zero-shot · 3사분구간에 추가](detail.html#split=test&ref=B&vs=L3) | 49.56 | +1.32 | -0.76 ~ 3.35 | 67.58 | 50.00 | 31.25 |
| [Zero-shot · 4사분구간에 추가](detail.html#split=test&ref=B&vs=L4) | 47.24 | -1.00 | -2.74 ~ 0.90 | 66.41 | 48.83 | 27.34 |
| [GT-SFT · uniform 2 FPS](detail.html#split=test&ref=B&vs=GT-SFT-B) | 52.51 | +4.27 | 0.83 ~ 7.79 | 73.83 | 58.20 | 34.38 |
| [GT-SFT · uniform 추가 (평균 ≈3 FPS)](detail.html#split=test&ref=B&vs=GT-SFT-U) | 51.20 | +2.96 | -0.72 ~ 6.67 | 72.66 | 54.69 | 34.38 |
| [Entropy RL](detail.html#split=test&ref=B&vs=entropy-rl) | 46.23 | -2.01 | -4.45 ~ 0.18 | 65.23 | 45.31 | 27.34 |
| [tIoU RL](detail.html#split=test&ref=B&vs=tiou-rl) | 45.86 | -2.38 | -4.77 ~ -0.08 | 64.45 | 44.92 | 27.34 |
| [Free Image Reasoning](detail.html#split=test&ref=B&vs=free-image-reasoning) | 30.55 | -17.69 | -21.32 ~ -14.01 | 44.53 | 21.88 | 15.23 |
| [Proposal-Guided Image Reasoning](detail.html#split=test&ref=B&vs=proposal-guided-image-reasoning) | 28.87 | -19.37 | -22.99 ~ -15.70 | 39.84 | 21.48 | 14.06 |
| [Free Single](detail.html#split=test&ref=B&vs=free-single) | 47.16 | -1.08 | -2.37 ~ 0.28 | 66.02 | 44.92 | 30.08 |
| [Free Grid](detail.html#split=test&ref=B&vs=free-grid) | 45.46 | -2.78 | -4.41 ~ -1.22 | 64.84 | 44.14 | 27.73 |
| [finetuning_Cha-TimeLens_256_BeliefUpdate](detail.html#split=test&ref=B&vs=belief-update) | 47.15 | -1.09 | -2.04 ~ -0.19 | 65.23 | 45.70 | 29.69 |

## Val 96개 영상

학습 중 평가한 epoch와 추가 대조군을 포함했다. Val은 설정과 가중치를 선택할 때 사용했으므로 Test와 따로 해석해야 한다.

| 방법 | mIoU | 차이(점) | 95% 신뢰구간(점) | R@0.3 | R@0.5 | R@0.7 |
|---|---:|---:|---:|---:|---:|---:|
| [Zero-shot · uniform 2 FPS](detail.html#split=val&ref=GT-SFT-B&vs=B) | 41.74 | — | — | 63.54 | 38.54 | 19.79 |
| [Zero-shot · uniform 추가 (평균 ≈3 FPS)](detail.html#split=val&ref=B&vs=U) | 46.65 | +4.92 | 1.31 ~ 8.78 | 67.71 | 48.96 | 23.96 |
| [Zero-shot · 프레임 재사용](detail.html#split=val&ref=B&vs=P) | 43.17 | +1.43 | -0.68 ~ 3.61 | 61.46 | 40.62 | 21.88 |
| [Zero-shot · 1사분구간에 추가](detail.html#split=val&ref=B&vs=L1) | 45.61 | +3.88 | 0.90 ~ 7.21 | 71.88 | 41.67 | 22.92 |
| [Zero-shot · 2사분구간에 추가](detail.html#split=val&ref=B&vs=L2) | 43.05 | +1.31 | -2.08 ~ 4.82 | 62.50 | 41.67 | 22.92 |
| [Zero-shot · 3사분구간에 추가](detail.html#split=val&ref=B&vs=L3) | 42.69 | +0.95 | -1.95 ~ 4.02 | 63.54 | 37.50 | 22.92 |
| [Zero-shot · 4사분구간에 추가](detail.html#split=val&ref=B&vs=L4) | 41.27 | -0.46 | -3.10 ~ 1.91 | 61.46 | 37.50 | 17.71 |
| [GT-SFT · uniform 2 FPS](detail.html#split=val&ref=B&vs=GT-SFT-B) | 45.66 | +3.92 | -1.59 ~ 9.51 | 66.67 | 51.04 | 23.96 |
| [GT-SFT · uniform 추가 (평균 ≈3 FPS)](detail.html#split=val&ref=B&vs=GT-SFT-U) | 44.96 | +3.22 | -2.83 ~ 9.88 | 64.58 | 47.92 | 25.00 |
| [GT-SFT · uniform 2 FPS · epoch 1](detail.html#split=val&ref=B&vs=epoch_1-B) | 44.18 | +2.44 | -1.35 ~ 6.14 | 64.58 | 48.96 | 21.88 |
| [GT-SFT · uniform 2 FPS · epoch 2](detail.html#split=val&ref=B&vs=epoch_2-B) | 43.69 | +1.95 | -2.93 ~ 7.12 | 63.54 | 48.96 | 22.92 |
| [GT-SFT · uniform 2 FPS · epoch 3](detail.html#split=val&ref=B&vs=epoch_3-B) | 44.42 | +2.69 | -2.15 ~ 7.81 | 64.58 | 51.04 | 21.88 |
| [GT-SFT · uniform 2 FPS · epoch 4](detail.html#split=val&ref=B&vs=epoch_4-B) | 45.29 | +3.55 | -1.66 ~ 8.65 | 66.67 | 53.12 | 21.88 |
| [Entropy RL](detail.html#split=val&ref=B&vs=entropy-rl) | 41.06 | -0.67 | -4.10 ~ 2.56 | 65.62 | 36.46 | 18.75 |
| [tIoU RL](detail.html#split=val&ref=B&vs=tiou-rl) | 42.18 | +0.44 | -3.16 ~ 4.15 | 66.67 | 36.46 | 20.83 |
| [Pre-observation · 가설 검증 · Val 학습 전](detail.html#split=val&ref=B&vs=frozen-pre-val-epoch-0) | 36.63 | -5.11 | -10.27 ~ 0.45 | 53.12 | 40.62 | 19.79 |
| [Free Image Reasoning](detail.html#split=val&ref=B&vs=free-image-reasoning) | 32.69 | -9.05 | -14.41 ~ -3.57 | 46.88 | 30.21 | 17.71 |
| [Proposal-Guided Image Reasoning](detail.html#split=val&ref=B&vs=proposal-guided-image-reasoning) | 33.57 | -8.17 | -13.57 ~ -2.60 | 47.92 | 33.33 | 16.67 |
| [Free Single](detail.html#split=val&ref=B&vs=free-single) | 41.96 | +0.23 | -1.67 ~ 2.34 | 61.46 | 37.50 | 21.88 |
| [Free Grid](detail.html#split=val&ref=B&vs=free-grid) | 41.29 | -0.45 | -2.37 ~ 1.41 | 61.46 | 38.54 | 21.88 |
| [finetuning_Cha-TimeLens_256_BeliefUpdate](detail.html#split=val&ref=B&vs=belief-update) | 43.10 | +1.37 | 0.25 ~ 2.83 | 63.54 | 42.71 | 21.88 |

