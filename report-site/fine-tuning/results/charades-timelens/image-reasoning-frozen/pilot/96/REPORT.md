# Image Reasoning · Frozen | Charades-TimeLens pilot · Val 96개 중간 보고서

영상에서 질문에 해당하는 행동의 시작과 끝을 찾는 실험이다. 같은 영상 96개에서 **처음에 초당 두 장씩 보고 답했을 때 평균 구간 겹침 점수는 41.74점**이었다. 모델이 궁금한 점을 스스로 묻고 세 번 더 관찰하는 방식은 가장 높은 검증 점수도 **33.52점**이었다. 처음보다 8.21점 낮았다.

**2026-12-23 03:18 KST까지 완료한 평가**를 담았다. 질문을 만드는 방식(Post-observation, 이하 Post)은 3 epoch 학습과 네 번의 검증을 마쳤다. 가설을 확인하는 방식(Pre-observation, 이하 Pre)은 학습 전 검증만 마쳤다. 두 정책을 모두 학습한 뒤의 비교와 Test 평가는 남아 있다.

## 추가로 본 화면을 어떻게 사용했나

처음에는 영상 전체에서 2 FPS로 고르게 뽑은 화면을 보고 사건 구간을 예측했다. 다음에는 모델이 한 번에 시각 하나를 골랐다. 처음 본 장수의 약 절반을 세 회차로 나눠 매번 그 근처에서 아직 보지 않은 화면을 가져왔다.

Post는 새 화면에서 확인할 질문을 만든다. Pre는 화면으로 확인할 가설을 세운다. 같은 모델이 새 화면과 그 질문 또는 가설만 받아 답한다. 마지막에는 처음과 추가로 본 모든 화면을 시간순으로 합치고 원래 질문과 세 차례의 시각·문답을 함께 읽고 구간을 다시 찾는다. 무엇을 묻고 언제 볼지 정하는 부분만 학습했다.

## 어떤 방법이 구간을 가장 잘 찾았나

정답 구간과 예측 구간이 겹치는 길이를 두 구간의 합집합 길이로 나누면 tIoU다. mIoU는 96개 tIoU 평균을 100점으로 환산한 값이다. R@0.5는 반올림 전 tIoU가 0.5 이상인 영상의 비율이다. 나머지 R도 같은 방식으로 계산하며 모두 높을수록 좋다.

| 방법과 학습 시점 | mIoU (점) | R@0.3 (%) | R@0.5 (%) | R@0.7 (%) |
| --- | ---: | ---: | ---: | ---: |
| Zero-shot · 2 FPS | 41.74 | 63.54 | 38.54 | 19.79 |
| Zero-shot · 약 3 FPS | 46.65 | 67.71 | 48.96 | 23.96 |
| GT-SFT · 2 FPS | 45.66 | 66.67 | 51.04 | 23.96 |
| GT-SFT · 약 3 FPS | 44.96 | 64.58 | 47.92 | 25.00 |
| Entropy RL | 41.06 | 65.62 | 36.46 | 18.75 |
| tIoU RL | 42.18 | 66.67 | 36.46 | 20.83 |
| Post · 학습 전 | 32.53 | 52.08 | 35.42 | 12.50 |
| Post · epoch 1 | 33.52 | 51.04 | 33.33 | 14.58 |
| Post · epoch 2 | 32.56 | 50.00 | 33.33 | 13.54 |
| Post · epoch 3 | 31.76 | 47.92 | 32.29 | 13.54 |
| Pre · 학습 전 | 36.63 | 53.12 | 40.62 | 19.79 |

Zero-shot은 원본 모델, GT-SFT는 정답 구간으로 학습한 모델이다. 두 방법의 약 3 FPS 조건은 영상 전체에 추가 화면을 균등하게 배분했다. Entropy RL과 tIoU RL은 관찰할 시각 목록을 한 번에 생성했다. 기존 방법은 동일한 Val 96개의 저장 결과를 사용했다. GT-SFT와 기존 두 RL은 5 epoch, 이번 Post는 최대 3 epoch다.

같은 예산으로 화면을 고르게 더 본 Zero-shot은 46.65점이었다. 이번 Post의 최고점보다 13.13점 높다. 두 조건은 관찰 위치와 마지막에 제공하는 문답이 함께 다르므로 격차가 어디에서 생겼는지는 구분할 수 없다.

![학습 전과 각 epoch의 Val mIoU](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/figures/learning.png)

[인쇄용 PDF · 학습 전과 각 epoch의 Val mIoU](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/figures/learning.pdf)

## 질문을 고르는 정책이 학습하면서 나아졌나

Post는 학습 전 32.53점에서 첫 epoch에 33.52점으로 올랐지만 3 epoch에는 31.76점으로 내려갔다. 학습 전과 첫 epoch를 영상별로 비교하면 11개에서 좋아지고 6개에서 나빠졌다. 79개는 동점이었다.

| 기준 → 비교 대상 | mIoU 차이와 95% 신뢰구간 (점) | 개선 | 악화 | 동점 |
| --- | ---: | ---: | ---: | ---: |
| Post · 학습 전 → Post · epoch 1 | +1.00 [-2.40, +4.49] | 11 | 6 | 79 |
| Post · 학습 전 → Post · epoch 3 | -0.76 [-3.90, +2.25] | 10 | 7 | 79 |
| Zero-shot · 2 FPS → Post · epoch 1 | -8.21 [-13.50, -2.69] | 24 | 53 | 19 |
| Zero-shot · 2 FPS → Pre · 학습 전 | -5.11 [-10.27, +0.45] | 30 | 48 | 18 |
| Post · 학습 전 → Pre · 학습 전 | +4.10 [-2.38, +10.51] | 30 | 26 | 40 |

학습 전 대비 첫 epoch 차이의 신뢰구간은 -2.40~+4.49점으로 0을 포함한다. 이번 표본에서 학습 효과가 뚜렷하다고 보기 어렵다. Pre는 학습 전부터 Post보다 4.10점 높았지만 이 차이도 0을 포함하는 범위다. 학습을 마친 두 방법의 순위는 아직 알 수 없다.

## 처음에 맞힌 답을 얼마나 지켰나

tIoU 0.5를 기준으로 첫 예측에서 96개 중 37개를 맞혔다. Post 첫 epoch는 처음 틀린 59개 중 9개를 고쳤지만, 처음 맞힌 37개 중 14개를 놓쳤다. 정답은 37개에서 32개로 줄었다.

![첫 예측과 비교한 오답 교정과 정답 훼손](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/figures/corrections.png)

[인쇄용 PDF · 첫 예측과 비교한 오답 교정과 정답 훼손](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/figures/corrections.pdf)

| 방법 · epoch | 오답 → 정답 | 정답 → 오답 | 처음과 같은 구간 | 무효 예측 |
| --- | ---: | ---: | ---: | ---: |
| Post · 학습 전 | 9/59 (15.3%) | 12/37 (32.4%) | 7/96 (7.3%) | 0 |
| Post · 1 | 9/59 (15.3%) | 14/37 (37.8%) | 7/96 (7.3%) | 1 |
| Post · 2 | 8/59 (13.6%) | 13/37 (35.1%) | 5/96 (5.2%) | 1 |
| Post · 3 | 7/59 (11.9%) | 13/37 (35.1%) | 6/96 (6.2%) | 1 |
| Pre · 학습 전 | 12/59 (20.3%) | 10/37 (27.0%) | 7/96 (7.3%) | 0 |

Pre 학습 전에는 정답 수가 2개 늘었지만 mIoU는 첫 예측보다 낮았다. 0.5를 넘은 개수와 전체 구간의 겹침 정도는 서로 다른 지표다. 시작과 끝이 같은 무효 예측도 분모에 포함해 0점으로 처리했다.

## 영상을 더 볼 때 어디에 집중했나

각 영상에서 시각을 세 번씩 골랐으므로 한 조건의 선택은 288번이다. 30초 영상의 첫 10%는 0초 이상 3초 미만이다. 실제로 가져온 화면은 한 번에 여러 장이다. 같은 시각을 다시 골라도 앞서 본 프레임을 제외하므로 선택한 시각과 실제로 본 화면의 분포는 다를 수 있다.

Post 첫 epoch에서 모델이 영상 첫 10%를 고른 횟수는 127/288 (44.1%)였다. 이 조건에서 실제로 추가한 프레임 중 첫 10%에 찍힌 것은 1,116/2,824 (39.5%)였다. 긴 영상은 더 많은 화면을 가져오므로 프레임 비율에 더 큰 영향을 준다.

![선택 시각과 추가 프레임의 상대 위치](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/figures/positions.png)

[인쇄용 PDF · 선택 시각과 추가 프레임의 상대 위치](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/figures/positions.pdf)

| 방법 · epoch | 첫 10% 선택 | 첫 10% 추가 프레임 | 정답 구간 속 추가 프레임 | 하위 문제 반복 |
| --- | ---: | ---: | ---: | ---: |
| Post · 학습 전 | 128/288 (44.4%) | 1,116/2,824 (39.5%) | 842/2,824 (29.8%) | 52/192 (27.1%) |
| Post · 1 | 127/288 (44.1%) | 1,116/2,824 (39.5%) | 786/2,824 (27.8%) | 58/192 (30.2%) |
| Post · 2 | 129/288 (44.8%) | 1,146/2,824 (40.6%) | 815/2,824 (28.9%) | 62/192 (32.3%) |
| Post · 3 | 131/288 (45.5%) | 1,123/2,824 (39.8%) | 828/2,824 (29.3%) | 46/192 (24.0%) |
| Pre · 학습 전 | 80/288 (27.8%) | 765/2,824 (27.1%) | 933/2,824 (33.0%) | 24/192 (12.5%) |

Post에서 첫 10%를 선택한 비율은 학습 전 44.4%에서 마지막 epoch 45.5%로 바뀌었다. 초반에 집중하는 경향은 줄지 않았다. 반복 비율은 2·3회차 총 192번 중 앞에서 쓴 질문이나 가설과 같은 문장을 다시 낸 비율이다.

Pre 학습 전에는 가설 288개 중 모델이 화면이 뒷받침한다고 답한 경우가 129개, 어긋난다고 답한 경우가 128개, 판단하기 어렵다고 답한 경우가 31개였다. 이는 모델의 판단 분포이며 가설 검증의 정확도는 따로 채점하지 않았다.

## 같은 영상에서 직접 확인하기

학습 전 Post와 첫 epoch를 비교했다. 아래 두 영상은 96개 중 tIoU가 가장 크게 오른 사례와 가장 크게 떨어진 사례다. 링크에서 실제 영상, 선택한 시각, 추가한 프레임과 답변 원문을 함께 볼 수 있다.

**[옷을 꺼내 입는 장면 · BQZ52](detail.html#sample=charades-timelens_01330&split=val&left=A0&right=A1)**의 정답은 3~40초다. 학습 전에는 15초를 세 번 고르고 13.5~16.5초로 답했다. 첫 epoch에는 0초를 세 번 고르고 셔츠 색깔을 묻는 같은 질문을 반복했는데도 답이 0~40.1초로 넓어졌다. 점수가 올랐다는 사실만으로 유용한 위치를 찾는 법을 배웠다고 판단하기 어려운 사례다.

**[옷더미를 바닥에 던지는 장면 · LKNZD](detail.html#sample=charades-timelens_00259&split=val&left=A0&right=A1)**의 정답은 2~3초다. 학습 전에는 정확히 맞혔지만 첫 epoch에는 0~0초를 출력해 0점이 됐다. 두 번째 선택이 1초에서 2초로 바뀌었고, 세 회차의 하위 질문과 답변 문장은 같았다.

**[카메라를 들고 들어오는 장면 · D04GX](detail.html#sample=charades-timelens_03167&split=val&left=A0&right=A1)**에서는 학습 전 0초를 세 번 골랐다. 첫 epoch에는 12초를 세 번 고르고 카메라를 들고 있다는 답을 얻었다. 정답 4~13초에 대해 예측은 2~4초에서 0~12.3초로 바뀌었다. [세 번째 epoch와도 비교할 수 있다](detail.html#sample=charades-timelens_03167&split=val&left=A1&right=A3).

## 현재 판단과 다음 확인 사항

Post에서 학습 효과가 지속된다는 근거는 부족하다. 특히 정답을 바꿔 틀린 경우가 교정한 경우보다 많다. 학습된 Pre도 같은 기준으로 평가한 뒤 교정과 훼손이 함께 줄거나 늘었는지 확인해야 한다. 이번 실험은 추가 프레임과 문답을 함께 바꾸므로 둘 중 어느 쪽이 원인인지 단정할 수 없다.

[샘플별 결과](detail.html) · [기존 방법과 같은 영상 비교](../../../zero-shot-gt-sft/viewer.html#split=val&ref=B&vs=GT-SFT-B) · [부록에서 학습 경로·시간·메모리·재현 방법 보기](APPENDIX.md)

[Val 성능과 95% 신뢰구간 CSV](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/performance.csv) · [같은 영상의 성능 변화 CSV](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/paired.csv) · [Val 영상별 예측 CSV](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/samples.csv) · [Val 회차별 선택과 문답 CSV](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/turns.csv) · [관측 위치와 반복 CSV](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/behavior.csv) · [영상 길이 10% 단위 분포 CSV](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/positions.csv) · [Train 학습 통계 CSV](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/train.csv) · [실행 시간과 생성량 CSV](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/cost.csv)
