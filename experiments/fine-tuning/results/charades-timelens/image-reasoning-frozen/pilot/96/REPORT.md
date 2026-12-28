# Image Reasoning Frozen / Pre-observation

Charades-TimeLens pilot의 **Val 96개**에서 학습 전 모델이 가설을 세 번 검증한 뒤 mIoU가 **41.74에서 36.63로 낮아졌습니다.** 같은 영상에서 처음 예측한 구간보다 GT에 가까워진 경우는 30개, 멀어진 경우는 48개, 점수가 같은 경우는 18개입니다.

이 실험은 중단됐습니다. 고정 분할은 Train 256개, Val 96개, Test 256개입니다. 이 화면에는 학습 전 Val 결과만 포함됩니다. 학습 효과나 Test 성능은 판단할 수 없습니다.

## 무엇을 비교했나

모델이 2 FPS로 영상을 보고 사건의 시작과 끝을 예측했습니다. 이후 화면에서 확인할 가설과 시각을 세 번 정했습니다. 각 회차에 동결된 모델이 새 화면에서 가설을 검증했습니다. 마지막에는 추가 프레임을 영상에 합치고 세 번의 검증 기록과 함께 구간을 다시 예측했습니다.

![첫 예측과 가설 검증 후 점수](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/figures/pre-observation.png)

| 예측 | mIoU | R@0.3 | R@0.5 | R@0.7 |
| --- | ---: | ---: | ---: | ---: |
| Zero-shot (2 FPS) | 41.74 | 63.54 | 38.54 | 19.79 |
| Pre-observation (학습 전) | 36.63 | 53.12 | 40.62 | 19.79 |
| 최종 − 처음 | -5.11 | -10.42 | +2.08 | +0.00 |

tIoU는 예측과 GT가 겹친 시간을 두 구간의 합집합 길이로 나눈 값입니다. mIoU는 전체 96개의 평균 tIoU에 100을 곱한 값입니다. R@τ는 반올림 전 tIoU가 τ 이상인 query의 비율(%)입니다. 모두 높을수록 좋습니다.

mIoU 차이는 -5.11점이고 영상 단위 paired bootstrap 2,000회의 95% 신뢰구간은 [-10.27, +0.45]점입니다. 추가 영상과 검증 기록을 함께 제공했으므로 각각의 효과를 분리할 수 없습니다.

처음 tIoU가 0.5 미만인 경우 중 12/59 (20.3%)가 0.5 이상으로 올라갔습니다. 처음 0.5 이상인 경우 중 10/37 (27.0%)는 0.5 아래로 떨어졌습니다.

- 가장 크게 개선된 [F3M1Q](../../viewer.html#split=val&sample=charades-timelens_01253) 영상은 첫 예측의 tIoU가 0.000이고 최종 tIoU는 1.000입니다.
- 가장 크게 악화된 [C6N6Y](../../viewer.html#split=val&sample=charades-timelens_03313) 영상은 첫 예측의 tIoU가 0.982이고 최종 tIoU는 0.062입니다.

## 어느 시각을 확인했나

96개 영상에서 모델이 고른 시각은 총 288개입니다. 이 중 80/288 (27.8%)가 각 영상의 첫 10%에 있었습니다. 실제로 추가한 프레임은 총 2,824장입니다. 원본 표시 시각(PTS)이 GT 구간 안에 있는 프레임은 933/2824 (33.0%)입니다.

원본은 평균 26.21 FPS입니다. 초기 uniform sampling의 목표는 2 FPS이고 실제 평균은 1.97 FPS입니다. 각 영상의 프레임 수를 영상 길이로 나눴습니다. 기존 프레임과 겹치지 않게 평균 29.4장을 추가했고, 추가 후 2.97 FPS는 비균일 sampling의 영상 전체 평균입니다. 모델은 인접한 두 장을 시간축에서 묶어 처리했습니다.

가설 검증 결과는 Supported 129건, Contradicted 128건, Unclear 31건입니다. Val 처리 시간의 합은 527.8초이고 최대 GPU 메모리 할당량은 19.06 GiB입니다.

[그림 PDF](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/figures/pre-observation.pdf) / [다른 방법과 비교](../../../method-comparison/viewer.html#split=val&ref=B&vs=frozen-pre-val-epoch-0)

[성능과 95% 신뢰구간 CSV](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/performance.csv) / [첫 예측과 최종 예측 비교 CSV](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/paired.csv) / [영상별 예측 CSV](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/samples.csv) / [회차별 가설과 답변 CSV](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/turns.csv) / [관측 위치와 반복 CSV](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/behavior.csv) / [시각 분포 CSV](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/positions.csv) / [처리 시간과 생성량 CSV](../../../../../artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/96/metrics/cost.csv)
