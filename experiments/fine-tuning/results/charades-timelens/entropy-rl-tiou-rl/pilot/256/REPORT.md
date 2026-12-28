# Charades-TimeLens · Entropy RL과 tIoU RL의 프레임 선택 비교 · Test pilot 256 query

영상에서 “사람이 시계를 보는 장면”의 시작과 끝을 찾는다고 하자. 모델은 먼저 영상 전체에서 초당 약 두 장씩 뽑은 이미지(프레임)를 보고 답한다. 그다음 몇 장을 더 볼 수 있다. **어느 시각을 다시 볼지 가르칠 때, GT를 알려 주는 대신 모델 스스로 더 확신한 선택에 보상을 줘도 될까?**

Charades-TimeLens의 같은 Test 영상 256개에서 두 방법을 비교했다. 영상마다 찾을 장면을 설명한 질문이 하나씩 있다. 두 강화학습(RL) 방법은 같은 수의 프레임을 추가하고 같은 모델로 최종 답을 냈다. 학습할 때 어떤 선택을 잘했다고 평가할지 정하는 **보상**만 달랐다.

- **Entropy RL**은 모델이 시작·종료 시각을 답할 때 여러 숫자에 예측 확률이 얼마나 분산됐는지 측정했다. 프레임을 더 본 뒤 불확실성이 줄어든 만큼 보상을 줬다. 학습에 GT 시각이 필요 없다.
- **tIoU RL**은 사람이 표시한 GT 구간과 모델이 예측한 구간이 얼마나 겹치는지 측정했다. 프레임을 더 본 뒤 겹치는 정도가 개선된 만큼 보상을 줬다.

**이 실험에서는 고르게 더 보는 편이 나았다.** 예측과 GT의 겹침을 100점 만점으로 평균한 점수(mIoU)는 영상 전체에 고르게 더했을 때 **49.11점**, Entropy RL이 고른 위치에 더했을 때 **46.23점**, tIoU RL이 고른 위치에 더했을 때 **45.86점**이었다. 세 방법 모두 처음 본 14,432장에 각자 7,340장씩 더했다. 장수는 Test 영상 256개를 합친 값이다.

**두 보상 중 어느 쪽이 더 나은지는 불확실했다.** 같은 영상에서 Entropy RL의 점수가 더 높은 경우가 10개, tIoU RL이 더 높은 경우가 13개, 동점이 233개였다. 평균 차이는 Entropy RL 쪽으로 +0.37점이었지만, 95% 신뢰구간은 -0.59점에서 +1.47점까지였다. 이 범위에는 두 방법의 순위가 뒤집히는 경우도 포함된다. 두 방법의 성능이 같다고 결론 내릴 수도 없다.

## 1. 실제 영상 한 편으로 보는 실험 순서

아래는 [T9N9R](detail.html#sample=charades-timelens_01191&ref=B&vs=A) 한 편의 기록이다. 두 학습 방법의 차이가 가장 컸던 사례를 골랐다. 전체 영상의 평균은 다음 절에서 비교한다.

1. **첫 답을 낸다.** 30.13초 영상에서 사람이 웃으며 전화하는 장면을 찾는다. 학습 전 Qwen3-VL이 영상 전체에서 일정 간격으로 뽑은 60장을 보고 0.00–29.90초라고 답했다. 사람이 표시한 구간은 2.00–30.00초다.
2. **다시 볼 시각을 고른다.** 모델이 첫 답과 질문, 처음 본 영상, 영상 길이를 바탕으로 시각 15개를 적는다. 이 목록의 각 항목이 ‘요청 시각’이다. 이 사례에서 Entropy RL은 처음 세 시각으로 0.0초, 0.1초, 0.2초를 골랐다.
3. **원본에서 이미지를 가져온다.** 각 시각에 가장 가까운 미사용 프레임 두 장을 고른다. 이렇게 실제로 꺼낸 이미지가 ‘추가 프레임’이다. 이 영상에서는 15개 시각에 대해 30장을 더했다.
4. **처음부터 다시 답한다.** 기존 이미지와 추가 이미지를 시간순으로 합친 90장을 학습 전 모델에 넣었다. Entropy RL이 고른 입력에서는 0.00–29.90초, tIoU RL이 고른 입력에서는 0.00–3.00초라고 답했다.

강화학습으로 바꾼 부분은 2단계다. 첫 답과 최종 답은 모두 같은 학습 전 Qwen3-VL-8B-Instruct가 생성했다. 학습할 때는 한 질문에 시각 목록을 네 개 만들어 비교하고, 각 목록 전체에 보상 하나를 줬다. Test에서는 방법마다 목록을 한 개씩 생성했다.

## 2. 같은 영상에 같은 장수를 더하면 어떤 방식이 유리한가

표의 **Zero-shot**은 추가 학습 없이 원본 모델을 쓴 경우다. **GT-SFT**는 사람이 표시한 GT 시각을 출력하도록 학습용 영상 전체를 다섯 번 반복해 학습한 모델이다. GT-SFT는 답을 쓰는 방법을, 두 RL 방법은 다시 볼 시각을 고르는 방법을 학습했다.

표에서 **uniform 2 FPS**는 영상 전체를 초당 두 장씩 고르게 뽑는 조건이다. **uniform 추가**는 먼저 뽑은 프레임을 유지하면서 영상 전체에 일정한 간격으로 시각을 정해 더 뽑는 조건이다. 모델이 직접 시각을 고르는 세 조건도 uniform 추가와 장수가 같다. 이때 약 3 FPS는 프레임 수를 영상 길이(초)로 나눈 평균이며 짧은 구간에 여러 장이 몰릴 수 있다.

채점할 때는 예측 구간과 GT 구간이 겹친 길이를 두 구간의 합집합 길이로 나눠 **tIoU**를 구했다. 완전히 겹치면 1, 전혀 겹치지 않으면 0이다. **mIoU**는 256개 영상의 평균 tIoU에 100을 곱한 점수다. **R@0.5**는 tIoU가 0.5 이상인 영상 수를 256으로 나눈 백분율이다. R@0.3과 R@0.7도 기준만 다르다. 네 지표 모두 높을수록 좋다.

| 방법과 입력 영상 | mIoU 점 | R@0.3 % | R@0.5 % | R@0.7 % | 무효 답 수 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Zero-shot · uniform 2 FPS | 48.24 | 66.41 | 46.88 | 30.08 | 0 |
| Zero-shot · uniform 추가 (평균 ≈3 FPS) | 49.11 | 68.36 | 48.83 | 31.25 | 0 |
| Zero-shot · 모델이 추가 시각 선택 | 46.03 | 64.45 | 44.92 | 27.73 | 0 |
| GT-SFT · uniform 2 FPS | 52.51 | 73.83 | 58.20 | 34.38 | 0 |
| GT-SFT · uniform 추가 (평균 ≈3 FPS) | 51.20 | 72.66 | 54.69 | 34.38 | 0 |
| Entropy RL | 46.23 | 65.23 | 45.31 | 27.34 | 0 |
| tIoU RL | 45.86 | 64.45 | 44.92 | 27.34 | 0 |

**추가 위치를 고르는 효과**를 보려면 Zero-shot의 uniform 추가 행과 두 RL 행을 비교한다. 같은 장수로 Entropy RL은 84개 영상에서 더 정확했고 111개에서 덜 정확했다. tIoU RL은 각각 87개와 106개였다. 평균 점수 차이는 Entropy RL -2.89 [-5.46, -0.42]점, tIoU RL -3.25 [-5.92, -0.67]점이다.

**시각을 고르는 모델을 학습한 효과**는 학습 전 모델이 직접 고른 경우(46.03점)와 비교한다. Entropy RL은 +0.20 [-0.32, +0.84]점, tIoU RL은 -0.17 [-1.17, +0.60]점 차이다. 두 구간 모두 0을 포함해, 학습이 정확도를 높였다는 근거가 부족하다.

그림에서 한 행은 두 방법의 비교다. 왼쪽에 적힌 방법의 점수에서 오른쪽 방법의 점수를 뺐다. 점이 0보다 왼쪽이면 앞 방법의 평균이 더 낮다. 가로선과 본문의 대괄호는 모두 95% 신뢰구간을 나타낸다.

![같은 Test 영상에서 두 방법의 mIoU 차이](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/figures/paired.png)

[인쇄용 PDF · 같은 Test 영상에서 두 방법의 mIoU 차이](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/figures/paired.pdf)

## 3. 두 정책은 실제로 어느 시각을 더 봤나

두 RL 방법은 256개 중 202개 영상에서 시각 목록이 똑같았다. 실제로 입력한 프레임이 같은 영상은 206개, 최종 예측 구간이 같은 영상은 229개, tIoU가 같은 영상은 233개였다. 시각을 다르게 적어도 가장 가까운 미사용 프레임은 같을 수 있다. 예측이 달라도 GT와 겹치는 비율이 같을 수 있다.

아래 그림은 각 영상을 길이에 따라 10등분한 뒤, 새로 뽑은 이미지가 어느 구간에 속하는지 센 결과다. 예를 들어 30초 영상의 첫 10%는 시작부터 3초 직전까지다. 한 행의 분모는 해당 방법이 Test 전체에서 새로 뽑은 7,340장이다. 처음부터 있던 14,432장은 세지 않았다.

![영상 길이의 10% 구간별 추가 프레임 비율](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/figures/sampling_positions.png)

[인쇄용 PDF · 영상 길이의 10% 구간별 추가 프레임 비율](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/figures/sampling_positions.pdf)

영상의 **첫 10%**에서 뽑은 이미지는 uniform 추가가 731장(10.0%), 학습 전 모델이 시각을 고르면 5,912장(80.5%), Entropy RL이 5,937장(80.9%), tIoU RL이 5,779장(78.7%)이었다. 학습 전부터 초반에 몰렸고, 두 보상으로 학습한 뒤에도 이 경향이 남았다.

### GT 구간을 한 번이라도 더 본 영상은 몇 개인가

Entropy RL이 추가한 이미지 가운데 GT 구간에 들어간 것은 1,625장이다. uniform 추가의 1,543장보다 많다. 하지만 한 장이라도 GT 구간 안에 들어간 **영상 수**는 Entropy RL이 78개, tIoU RL이 77개, uniform 추가가 237개였다. 차이가 난 이유는 일부 영상의 GT 구간을 여러 번 본 데 있다.

![GT 내부 프레임 비율과 GT 포착 영상 비율](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/figures/sampling_coverage.png)

[인쇄용 PDF · GT 내부 프레임 비율과 GT 포착 영상 비율](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/figures/sampling_coverage.pdf)

파란 막대는 **7,340장 중 GT 구간에 들어간 이미지의 비율**, 초록 막대는 **256개 영상 중 이런 이미지가 한 장 이상 있는 영상의 비율**이다. 한 장 이상 들어간 영상만 보면 GT 구간에서 새로 뽑은 이미지가 영상당 평균 uniform 추가 6.5장, Entropy RL 20.8장, tIoU RL 21.2장이었다.

아래 표는 두 가지 방식으로 프레임 비율을 계산했다. ‘전체 기준’은 긴 영상일수록 뽑은 장수가 많아 더 큰 비중을 갖는다. ‘영상별 평균’은 영상마다 비율을 구한 뒤 각 영상에 같은 비중을 준다. GT 포함 여부는 원본 이미지가 표시되는 시각(PTS)이 GT의 시작과 끝 사이에 있는지로 판단했다.

| 방법 | 추가 장수 | GT 구간 안의 장수 (전체 기준) | 영상별 평균 % | 한 장 이상인 영상 / 256 | mIoU 점 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Zero-shot · uniform 추가 (평균 ≈3 FPS) | 7,340 | 1,543 (21.0%) | 22.2 | 237 | 49.11 |
| Zero-shot · 모델이 추가 시각 선택 | 7,340 | 1,603 (21.8%) | 23.1 | 77 | 46.03 |
| GT-SFT · uniform 추가 (평균 ≈3 FPS) | 7,340 | 1,543 (21.0%) | 22.2 | 237 | 51.20 |
| Entropy RL | 7,340 | 1,625 (22.1%) | 23.3 | 78 | 46.23 |
| tIoU RL | 7,340 | 1,631 (22.2%) | 23.4 | 77 | 45.86 |

Zero-shot과 GT-SFT의 uniform 추가는 같은 이미지를 썼다. 두 행의 장수를 합산하지 않는다. GT 구간 안의 이미지가 있는지와 그 장면의 시작·끝을 정확히 예측했는지는 별개다. 초반에 몰린 현상만으로 성능 차이의 원인을 확정할 수 없다.

[조건별 통계 CSV](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metrics/sampling_summary.csv) · [영상별 프레임 수·위치·점수 CSV](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metrics/sampling_queries.csv)

## 4. 모델이 더 확신하면 GT에도 가까워질까

시작과 끝을 초 단위 숫자로 답할 때 모델이 특정 숫자에 얼마나 높은 확률을 주는지 봤다. 후보 사이에서 확률이 많이 갈릴수록 불확실성 지표인 entropy(H)가 크다. H가 낮아지면 모델이 더 확신한다고 해석했다. 이 지표 자체는 답이 맞을 확률을 뜻하지 않는다.

Entropy RL에서는 256개 중 126개 영상에서 불확실성이 줄었다. 그중 35개(27.8%)는 오히려 GT와 덜 겹쳤다. tIoU RL에서는 256개 중 123개 영상에서 불확실성이 줄었다. 그중 33개(26.8%)는 오히려 GT와 덜 겹쳤다.

그림의 점 하나는 영상 하나다. 오른쪽일수록 프레임을 더 본 뒤 불확실성이 줄었고, 위쪽일수록 GT와 더 많이 겹쳤다. 오른쪽 아래 붉은 점에서는 Entropy RL의 보상 기준과 정확도가 반대 방향으로 움직였다.

![프레임을 더 보기 전과 후의 불확실성 및 정확도 변화](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/figures/entropy.png)

[인쇄용 PDF · 프레임을 더 보기 전과 후의 불확실성 및 정확도 변화](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/figures/entropy.pdf)

각 행의 비교 기준은 같은 영상의 Zero-shot uniform 2 FPS 답이다. H의 단위는 nat이며 ‘처음 H − 최종 H’가 양수이면 불확실성이 줄었다. ‘동시 하락’은 H와 tIoU가 함께 낮아진 경우다. 마지막 두 열은 같은 영상 수를 각각 전체 영상 수와 H가 줄어든 영상 수로 나눴다. GT-SFT는 같은 방식으로 H를 계산하지 않아 이 표에서 뺐다.

| 방법 | 최종 H (nat) | 처음 H − 최종 H (nat) | H 감소 영상 수 | 동시 하락 / 전체 | 동시 하락 / H 감소 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Zero-shot · uniform 2 FPS | 0.8794 | +0.0000 | 0 | 0/256 (0.0%) | — |
| Zero-shot · uniform 추가 (평균 ≈3 FPS) | 0.8633 | +0.0161 | 149 | 48/256 (18.8%) | 48/149 (32.2%) |
| Zero-shot · 모델이 추가 시각 선택 | 0.9101 | -0.0307 | 125 | 32/256 (12.5%) | 32/125 (25.6%) |
| Entropy RL | 0.9119 | -0.0325 | 126 | 35/256 (13.7%) | 35/126 (27.8%) |
| tIoU RL | 0.9093 | -0.0299 | 123 | 33/256 (12.9%) | 33/123 (26.8%) |

Entropy RL의 전체 평균 H는 처음 0.8794에서 0.9119로 오히려 커졌다. 일부 영상에서 보상이 원하는 방향으로 바뀌어도 Test 전체에서 불확실성이나 위치 오차가 줄어든다고 보기 어렵다.

## 5. 평균 점수에 가려진 차이

아래 그림은 모두 **Zero-shot uniform 2 FPS**를 기준으로 비교한다. 막대 한 줄이 Test 전체다. 한 영상에서 tIoU가 조금 올라도, 크게 올라도 개선 1건으로 센다. 점수 차이의 크기는 앞의 mIoU 표에서 확인할 수 있다.

![Zero-shot uniform 2 FPS 대비 영상별 tIoU 변화](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/figures/sample_changes.png)

[인쇄용 PDF · Zero-shot uniform 2 FPS 대비 영상별 tIoU 변화](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/figures/sample_changes.pdf)

초당 두 장을 넣었을 때 GT-SFT는 Zero-shot보다 131개 영상에서 개선되고 91개에서 악화됐다. tIoU 0.5 이상을 성공으로 보면 실패에서 성공으로 바뀐 영상이 52개, 반대가 23개다.

학습 전 모델에 프레임만 고르게 더했을 때는 103개 개선, 77개 동점, 76개 악화였다. 0.5 기준으로 실패에서 성공으로 바뀐 영상은 18개, 반대는 13개다. 아래 두 영상은 각각 개선 폭과 하락 폭이 가장 큰 사례다.

[2PZBY · +63.3점](detail.html#ref=initial&vs=uniform&sample=charades-timelens_02393) · A person opens the door

GT는 2.00–6.00초다. 프레임을 더하자 예측이 0.00–4.20초에서 2.00–6.00초로 바뀌었다.

[W5ZY8 · -75.0점](detail.html#ref=initial&vs=uniform&sample=charades-timelens_02126) · person smiling at a camera

GT는 23.00–26.00초다. 프레임을 더하자 예측이 22.00–26.00초에서 12.00–16.00초로 바뀌었다.

### 각각의 RL 방법이 가장 크게 앞선 사례

이번에는 같은 영상에서 Entropy RL의 tIoU에서 tIoU RL의 tIoU를 빼고 100을 곱했다. 양수는 Entropy RL 쪽이 더 정확하다는 뜻이다. 영상 ID를 누르면 두 예측 구간과 입력 시각을 직접 볼 수 있다.

첫 절의 [T9N9R](detail.html#sample=charades-timelens_01191&ref=B&vs=A)에서는 Entropy RL이 +89.67점 앞섰다. 검증 대상 문장은 ‘A person is talking on the phone while laughing’였다.

[LLTBQ](detail.html#sample=charades-timelens_01211&ref=B&vs=A) · A person looked at their watch

GT는 11.00–14.00초다. 처음에는 10.50–13.50초로 예측했다. Entropy RL은 10.00–12.00초, tIoU RL은 10.50–13.00초로 답했다. 두 예측의 점수 차이는 -32.14점이다.

첫 사례 하나가 Test 전체 평균 차이에 기여한 값은 89.67점을 256개 영상으로 나눈 +0.35점이다. 몇몇 큰 변화가 승패 횟수와 평균 점수의 방향을 다르게 만들 수 있다.

### 모델은 더 확신했지만 예측이 크게 빗나간 사례

Entropy RL · tIoU RL에서 H가 줄어든 영상 중 첫 답에 비해 tIoU가 가장 많이 떨어진 사례다.

[YK49T](detail.html#sample=charades-timelens_02058&ref=B&vs=A) · A person picked up their phone

GT는 0.00–2.00초다. 처음에는 0.00–3.00초로 예측했다. Entropy RL은 1.70–3.70초, tIoU RL은 1.70–3.70초로 답했다. 두 예측의 점수 차이는 +0.00점이다.

Entropy RL의 H는 1.035에서 0.974로 내려갔고, tIoU도 0.667에서 0.081로 낮아졌다. tIoU RL의 H는 1.035에서 0.974로 내려갔고, tIoU도 0.667에서 0.081로 낮아졌다.

## 6. 학습할 때 보상은 후보를 얼마나 자주 구별했나

학습 중에는 한 질문마다 다시 볼 시각을 고른 목록 네 개를 비교했다. 네 목록의 보상이 모두 같으면 그 질문에서는 어떤 목록을 더 선호해야 할지 배울 수 없다. 표는 이런 동점이 얼마나 자주 나왔는지 보여 준다.

| 방법 | 후보 4개가 동점인 질문 / 전체 | 학습 시간 (초) | 최대 할당 (GiB) |
| --- | ---: | ---: | ---: |
| Entropy RL | 379/1280 (29.6%) | 4,787.4 | 62.48 |
| tIoU RL | 819/1280 (64.0%) | 4,820.8 | 62.48 |

방법마다 Train 256개 질문을 다섯 번 반복해 총 1,280번 비교했고, 시각 목록을 5,120개씩 생성했다. Entropy RL은 후보를 더 자주 구별했지만 Test 성능에서 뚜렷한 우위로 이어지지 않았다.

그림 왼쪽은 학습을 한 바퀴 마칠 때마다 같은 Val 96개 영상에서 측정한 mIoU다. 오른쪽은 각 바퀴에서 Train 256개 질문 중 후보가 모두 동점인 비율이다. 두 방법 모두 사전에 정한 5 epoch 가중치로 Test를 평가했다.

![학습 경과에 따른 Val 성능과 Train 보상 동점 비율](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/figures/training.png)

[인쇄용 PDF · 학습 경과에 따른 Val 성능과 Train 보상 동점 비율](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/figures/training.pdf)

## 7. 어디까지 해석할 수 있나

Charades-TimeLens에서 고정한 Train 256개, Val 96개, Test 256개의 분할을 사용했다. 영상마다 질문이 하나다. 같은 Test를 이전 실험에도 썼으므로 새 영상에서도 같은 차이가 날지는 따로 확인해야 한다.

두 보상의 차이를 주 비교로 정했다. 나머지는 어떤 현상이 함께 나타났는지 살펴본 비교다. 같은 영상을 두 방법에 묶어 신뢰구간을 구했다. 이 구간은 평가 영상 표본에 따른 차이만 반영한다. 학습을 여러 번 반복했을 때의 변동은 알 수 없다.

[학습 조건·프레임 수·Val 전체 지표·재현 명령](APPENDIX.md) · [Test 전체 지표](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metrics/test.csv) · [방법별 차이](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metrics/paired.csv) · [질문별 CSV](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metrics/queries.csv) · [Val CSV](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metrics/val.csv) · [학습 CSV](../../../../../artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metrics/training.csv)
