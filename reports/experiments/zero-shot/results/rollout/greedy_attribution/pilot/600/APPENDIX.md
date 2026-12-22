# Greedy attribution · 상세 정의와 층화 결과

학습 전 모델이 한 번에 쓴 답은 데이터셋마다 얼마나 정확했을까? 고정 질문 600개를 세 데이터셋에서 200개씩 가져왔다. 정답 장면과 예측의 평균 겹침(mIoU)은 ActivityNet 0.4746, Charades 0.4629, QVHighlights 0.6095였다. 원래 답을 고정한 채 입력과 답의 관계를 분석했으므로 모든 성능 차이가 0으로 표시된다.


## 세 데이터셋에서 원래 답은 얼마나 정확했나

표에서 정답 구간은 GT라고 쓴다. 예측과 정답이 겹친 시간을 두 구간 중 하나라도 포함한 시간으로 나누면 IoU가 된다. 완전히 겹치면 1, 전혀 겹치지 않으면 0이다. mIoU는 질문별 IoU의 평균이다. R@.5는 IoU가 0.5 이상인 질문의 비율이고, R@.3과 R@.7은 기준만 다르다. 모두 높을수록 좋다. Backward targets는 한 질문 안에서도 여러 번 측정한 점수의 수다.

| 범위 | n | mIoU (Δpp) | R@.3 (Δpp) | R@.5 (Δpp) | R@.7 (Δpp) | Backward targets |
|---|---:|---:|---:|---:|---:|---:|
| activitynet-timelens | 200 | 0.4746 (+0.00) | 0.6250 (+0.00) | 0.5200 (+0.00) | 0.3300 (+0.00) | 4803 |
| charades-timelens | 200 | 0.4629 (+0.00) | 0.6300 (+0.00) | 0.4650 (+0.00) | 0.3150 (+0.00) | 4631 |
| qvhighlights-timelens | 200 | 0.6095 (+0.00) | 0.7800 (+0.00) | 0.6450 (+0.00) | 0.5000 (+0.00) | 4863 |

## 원본 영상 길이별 성능 (초)

각 행은 영상 전체의 길이로 질문을 묶은 결과다. 정답 장면의 길이는 다음 표에서 따로 본다.

| 범위 | n | mIoU (Δpp) | R@.3 (Δpp) | R@.5 (Δpp) | R@.7 (Δpp) | Backward targets |
|---|---:|---:|---:|---:|---:|---:|
| [0, 30) | 100 | 0.4262 (+0.00) | 0.5800 (+0.00) | 0.4100 (+0.00) | 0.2800 (+0.00) | 2305 |
| [30, 60) | 144 | 0.5041 (+0.00) | 0.6806 (+0.00) | 0.5417 (+0.00) | 0.3403 (+0.00) | 3350 |
| [60, 120) | 49 | 0.4798 (+0.00) | 0.5918 (+0.00) | 0.5306 (+0.00) | 0.3673 (+0.00) | 1168 |
| [120, 180) | 256 | 0.5716 (+0.00) | 0.7422 (+0.00) | 0.5977 (+0.00) | 0.4531 (+0.00) | 6211 |
| ≥ 180 | 51 | 0.4772 (+0.00) | 0.6275 (+0.00) | 0.5490 (+0.00) | 0.3529 (+0.00) | 1263 |

## 정답 장면이 영상에서 차지하는 비율

예를 들어 30초 영상에서 정답이 3초간 이어지면 이 비율은 0.10이다. 짧은 장면에서는 1초 차이도 IoU를 크게 떨어뜨릴 수 있다.

| 범위 | n | mIoU (Δpp) | R@.3 (Δpp) | R@.5 (Δpp) | R@.7 (Δpp) | Backward targets |
|---|---:|---:|---:|---:|---:|---:|
| [0, 0.05) | 138 | 0.2871 (+0.00) | 0.4058 (+0.00) | 0.2971 (+0.00) | 0.1304 (+0.00) | 3298 |
| [0.05, 0.1) | 117 | 0.5066 (+0.00) | 0.7436 (+0.00) | 0.5214 (+0.00) | 0.3248 (+0.00) | 2784 |
| [0.1, 0.2) | 116 | 0.5739 (+0.00) | 0.7414 (+0.00) | 0.6379 (+0.00) | 0.4655 (+0.00) | 2776 |
| [0.2, 0.4) | 115 | 0.6623 (+0.00) | 0.8609 (+0.00) | 0.7304 (+0.00) | 0.5217 (+0.00) | 2745 |
| ≥ 0.4 | 114 | 0.5943 (+0.00) | 0.6930 (+0.00) | 0.5789 (+0.00) | 0.5175 (+0.00) | 2694 |

## 영상 길이 × GT 비율 · mIoU

각 칸은 완료 query 수 n, 해당 범위의 source greedy 값과 동일 source 대비 Δpp다.

| 영상 길이 s | [0, 0.05) | [0.05, 0.1) | [0.1, 0.2) | [0.2, 0.4) | ≥ 0.4 |
|---|---|---|---|---|---|
| [0, 30) | n=20; 0.1467 (+0.00) | n=20; 0.2511 (+0.00) | n=20; 0.4281 (+0.00) | n=20; 0.7022 (+0.00) | n=20; 0.6031 (+0.00) |
| [30, 60) | n=29; 0.1566 (+0.00) | n=29; 0.5033 (+0.00) | n=29; 0.5628 (+0.00) | n=29; 0.6883 (+0.00) | n=28; 0.6134 (+0.00) |
| [60, 120) | n=12; 0.2147 (+0.00) | n=10; 0.4423 (+0.00) | n=9 작은 표본; 0.6487 (+0.00) | n=9 작은 표본; 0.6645 (+0.00) | n=9 작은 표본; 0.5212 (+0.00) |
| [120, 180) | n=60; 0.3843 (+0.00) | n=49; 0.5977 (+0.00) | n=49; 0.6774 (+0.00) | n=49; 0.6229 (+0.00) | n=49; 0.6178 (+0.00) |
| ≥ 180 | n=17; 0.3831 (+0.00) | n=9 작은 표본; 0.6607 (+0.00) | n=9 작은 표본; 0.2954 (+0.00) | n=8 작은 표본; 0.7078 (+0.00) | n=8 작은 표본; 0.4444 (+0.00) |

## 영상 길이 × GT 비율 · R@.3

각 칸은 완료 query 수 n, 해당 범위의 source greedy 값과 동일 source 대비 Δpp다.

| 영상 길이 s | [0, 0.05) | [0.05, 0.1) | [0.1, 0.2) | [0.2, 0.4) | ≥ 0.4 |
|---|---|---|---|---|---|
| [0, 30) | n=20; 0.1000 (+0.00) | n=20; 0.5500 (+0.00) | n=20; 0.6000 (+0.00) | n=20; 0.9500 (+0.00) | n=20; 0.7000 (+0.00) |
| [30, 60) | n=29; 0.1724 (+0.00) | n=29; 0.7586 (+0.00) | n=29; 0.8621 (+0.00) | n=29; 0.8966 (+0.00) | n=28; 0.7143 (+0.00) |
| [60, 120) | n=12; 0.2500 (+0.00) | n=10; 0.6000 (+0.00) | n=9 작은 표본; 0.7778 (+0.00) | n=9 작은 표본; 0.8889 (+0.00) | n=9 작은 표본; 0.5556 (+0.00) |
| [120, 180) | n=60; 0.6000 (+0.00) | n=49; 0.8367 (+0.00) | n=49; 0.7959 (+0.00) | n=49; 0.7755 (+0.00) | n=49; 0.7347 (+0.00) |
| ≥ 180 | n=17; 0.5882 (+0.00) | n=9 작은 표본; 0.7778 (+0.00) | n=9 작은 표본; 0.3333 (+0.00) | n=8 작은 표본; 1.0000 (+0.00) | n=8 작은 표본; 0.5000 (+0.00) |

## 영상 길이 × GT 비율 · R@.5

각 칸은 완료 query 수 n, 해당 범위의 source greedy 값과 동일 source 대비 Δpp다.

| 영상 길이 s | [0, 0.05) | [0.05, 0.1) | [0.1, 0.2) | [0.2, 0.4) | ≥ 0.4 |
|---|---|---|---|---|---|
| [0, 30) | n=20; 0.0500 (+0.00) | n=20; 0.0500 (+0.00) | n=20; 0.4500 (+0.00) | n=20; 0.9000 (+0.00) | n=20; 0.6000 (+0.00) |
| [30, 60) | n=29; 0.0690 (+0.00) | n=29; 0.5517 (+0.00) | n=29; 0.6552 (+0.00) | n=29; 0.7931 (+0.00) | n=28; 0.6429 (+0.00) |
| [60, 120) | n=12; 0.2500 (+0.00) | n=10; 0.6000 (+0.00) | n=9 작은 표본; 0.6667 (+0.00) | n=9 작은 표본; 0.7778 (+0.00) | n=9 작은 표본; 0.4444 (+0.00) |
| [120, 180) | n=60; 0.4500 (+0.00) | n=49; 0.6327 (+0.00) | n=49; 0.7551 (+0.00) | n=49; 0.5918 (+0.00) | n=49; 0.5918 (+0.00) |
| ≥ 180 | n=17; 0.4706 (+0.00) | n=9 작은 표본; 0.7778 (+0.00) | n=9 작은 표본; 0.3333 (+0.00) | n=8 작은 표본; 0.8750 (+0.00) | n=8 작은 표본; 0.3750 (+0.00) |

## 영상 길이 × GT 비율 · R@.7

각 칸은 완료 query 수 n, 해당 범위의 source greedy 값과 동일 source 대비 Δpp다.

| 영상 길이 s | [0, 0.05) | [0.05, 0.1) | [0.1, 0.2) | [0.2, 0.4) | ≥ 0.4 |
|---|---|---|---|---|---|
| [0, 30) | n=20; 0.0000 (+0.00) | n=20; 0.0000 (+0.00) | n=20; 0.2000 (+0.00) | n=20; 0.6000 (+0.00) | n=20; 0.6000 (+0.00) |
| [30, 60) | n=29; 0.0000 (+0.00) | n=29; 0.2069 (+0.00) | n=29; 0.3793 (+0.00) | n=29; 0.5862 (+0.00) | n=28; 0.5357 (+0.00) |
| [60, 120) | n=12; 0.1667 (+0.00) | n=10; 0.3000 (+0.00) | n=9 작은 표본; 0.6667 (+0.00) | n=9 작은 표본; 0.3333 (+0.00) | n=9 작은 표본; 0.4444 (+0.00) |
| [120, 180) | n=60; 0.2000 (+0.00) | n=49; 0.4694 (+0.00) | n=49; 0.6327 (+0.00) | n=49; 0.5102 (+0.00) | n=49; 0.5102 (+0.00) |
| ≥ 180 | n=17; 0.2353 (+0.00) | n=9 작은 표본; 0.6667 (+0.00) | n=9 작은 표본; 0.2222 (+0.00) | n=8 작은 표본; 0.3750 (+0.00) | n=8 작은 표본; 0.3750 (+0.00) |

## 숫자 하나를 선택한 이유를 어떻게 조사했나

원래 답을 앞에서부터 같은 순서로 넣고, 각 자리에서 고른 숫자와 다른 후보의 점수 차이(margin)를 계산했다. 입력을 아주 조금 바꿀 때 이 점수 차이가 얼마나 움직일지 나타내는 값이 gradient다. 값이 커도 그 장면을 바꾸면 실제 답이 꼭 바뀐다고 보장할 수 없다.

원래 입력·frame sampling·spatial resolution·greedy prefix를 고정하고 모든 생성 token의 선택과 선행 입력의 연결을 계측한다. 영상·query·timestamp·instruction·special token·이미 생성된 prefix를 포함한다. GT는 사후 평가에만 사용한다.

- **Chosen log probability**: 각 step t의 Lₜ=log P(yₜ* | V, Q, y*<ₜ). Source greedy의 format·숫자·소수점·EOS를 고정한 계측 replay에서 측정하며 값이 클수록 해당 token의 replay probability가 높다.
- **Endpoint log probability**: 시작 또는 종료 숫자 token들의 Lₜ 합. 종료는 이미 생성된 시작 숫자를 조건으로 한다. 다른 길이의 token열 사이에서는 길이 효과를 포함한다.
- **Logit margin**: mₜ, k=zₜ(g)−zₜ(k)=log(Pₜ(g)/Pₜ(k)). 양수는 source greedy token g의 우세, 작을수록 두 선택이 가깝다. Margin gradient는 계측 replay 계산점에서 이 격차에 대한 민감도다. Source KV margin=log(p_source(g)/p_source(k))를 별도로 기록한다.
- **Input gradient norm**: 입력 위치 i의 ‖∂L/∂xᵢ‖₂. 위치 또는 표시한 입력 group에서의 L2 norm이며 값이 클수록 지정한 표현의 작은 변화에 민감하다. 픽셀·embedding의 단위가 달라 raw 값을 곧바로 의미적 기여 비율로 비교하지 않는다.
- **Signed activation × gradient**: ⟨xᵢ,∂L/∂xᵢ⟩. 해당 표현을 아주 조금 배율 확대하는 방향의 1차 변화량이다. 양수는 목표 증가, 음수는 목표 감소 방향이다. 그 신호의 제거 효과나 인과적 증거량은 아니다.
- **Top30 entropy contribution**: H₃₀=−Σᵥ∈top30 pᵥ log pᵥ, 단위 nats. 계측 replay의 native probability를 사용한 부분합이며 full entropy 또는 top30 내부 재정규화 entropy가 아니다. Top30 mass=Σᵥ∈top30 pᵥ, omitted mass=1−top30 mass다. Omitted mass의 개별 token은 계측하지 않는다.

## 이미 유력한 후보와 입력 변화에 민감한 후보 구분하기

현재 경쟁 candidate는 Source KV에서 고정한 top30 안에서 greedy 외 token 중 계측 replay native probability≥0.01 또는 logit gap≤4.605170인 token이다. 분기 집합 안에서 probability를 재정규화하지 않는다.

Screening은 입력 종류별 표현을 ±3.125% 배율 변경해 source KV에서 고정한 top30 token의 계측 replay logits만 계측한다. 영상은 normalized pixels, 텍스트는 입력 embedding에 대한 내부 진단이다. 변화 이후 top30을 다시 선택하지 않는다. 방향별 중앙 유한차분으로 greedy와 경쟁 token의 gap 감소량을 추정하고, 가장 크게 줄어드는 방향과 부호를 저장한다. Screen gap=계측 replay baseline logit gap−측정 방향의 최대 gap 감소 추정이며, 1 이하인 후보를 잠재 경쟁 대상으로 고려한다. 고정 top30에서 greedy 외 모든 candidate의 screening 수치를 보존하고 query당 최대 4개 분기에 상세 backward를 수행한다. 현재 경쟁 후보와 현재 경쟁 기준을 통과하지 않은 후보의 최소 screen gap을 각각 우선 선택한다. 나머지는 기존 continuation의 시간적 분리와 screen gap 순으로 채우며 가능한 한 다른 step을 조사한다. 따라서 상세 target에는 잠재 경쟁 threshold까지 도달하지 않은 낮은 probability probe도 포함될 수 있다. 낮은 probability를 곱해 민감도를 억제하지 않는다.

이 screening은 source KV의 고정 top30 안의 token과 지정한 유한 개 변화 방향에서의 진단이다. Top30 밖의 분기는 미계측이다. 자연스러운 query 수정·실제 영상 변화나 모든 입력 방향을 포괄하지 않으며, 낮은 sensitivity로도 분기를 영구 제외할 수 없다. 큰 변화의 비선형 급변이나 실제 top1 역전은 별도 재계산 확인이 필요하다.

## Temporal mode 후보

정확히 같은 token prefix와 분기 token을 공유하는 기존 deterministic continuation을 참조한다. Greedy 구간 대비 max(|Δstart|,|Δend|)>max(1s, 0.02×영상 길이)이면 distinct mode candidate로 표시한다. 이 기준은 구간의 시간적 분리를 판정하며 사건 의미의 차이를 확정하지 않는다. 기존 continuation이 없으면 unknown으로 유지한다. 기존 raw mode flag에는 이후 추가 강제 분기를 거친 descendant도 포함될 수 있다. Viewer의 direct conditional rollout은 실제 prefix가 source greedy와 같고, 강제 prefix가 그 prefix와 alternative token으로 정확히 구성되며 마지막 강제 branch 위치가 같은 경우만 표시한다. Parent ID는 별도 provenance로 보존한다. 따라서 기존 broad mode 후보 수와 direct 구간 분리 수를 구분한다. 한 분기의 관측 continuation이나 다음 token probability를 최종 mode probability로 해석하지 않는다.

## 처음 답할 때의 모델 상태를 재현하는 방법

Source KV probability는 기존 greedy 실행의 incremental decoding 기록이다. 계측 replay는 같은 원영상 prefill 이후 source token을 한 번에 하나씩 입력하는 계산 순서를 유지한다. KV는 immutable differentiable chunks로 연결해 prefill부터 모든 생성 step까지 gradient가 이어지도록 한다. 기존에 분리 저장한 inference KV를 가져와 gradient graph를 대체하지 않는다. Source KV와 계측 replay probability를 나란히 보존하며 어느 쪽도 top30 내부에서 재정규화하지 않는다. Max top30 |Δp|=query의 모든 step과 고정 top30 token에 대한 |p_replay−p_source|의 최댓값으로 낮을수록 재현 오차가 작다. 이 값은 0.001 이하여야 하며, 모든 step의 전체-vocabulary argmax가 source greedy token과 정확히 일치해야 한다. 이 argmax 검사는 top30 밖 분기의 sensitivity를 계측하는 것이 아니다. 같은 계측 replay의 gradient-enabled forward와 no-grad forward 사이의 top30 logit 차이는 별도로 검사하며 0이어야 한다. Margin 차이 |m_replay−m_source|≥max(|m_replay|,10⁻⁶)이거나 두 margin의 부호가 다르면 재현 오차에 민감한 후보로 표시한다.

## 모델의 어느 부분까지 측정했나

Layers 표는 각 decoder layer의 attention output, MLP output, residual input에서 선택한 prediction receiver의 signed activation × gradient다. Message score=Aᵢⱼ〈∂L/∂oᵢ, vⱼ〉는 o_proj 이전 head 좌표에서 메시지를 미소 강화하는 방향이다. Message 계측은 decoder layer 0·17·35의 prediction receivers에 한정하고 head·receiver·부호별 상위 source edge를 보존한다. Visual-to-visual 및 그 외 간접 receiver의 edge는 미계측이다. Attention row 재구성 오차를 원자료에 남긴다. Visual embedding gradient는 visual replacement 이후, DeepStack 추가 주입 이전의 language-model 입력에서 측정한다. Video pixel gradient는 vision encoder와 DeepStack 경로를 포함하므로 두 지도를 구분한다.

Pixel signed sum은 전체 FP32 product의 CUDA 합과 patch별 FP32 합을 FP64로 더한 값 사이에 합산 순서 차이가 있다. 검증은 D=|전체 합−patch 합|을 고정 상대 오차로만 비교하지 않고, D≤B인 forward-error bound를 사용한다. B=(γ(d)+γ(767))×S_upper+underflow 및 FP64 합산 오차 항이며, γ(k)=ku/(1−ku), u=2⁻²⁴다. d는 고정 PyTorch CUDA reduction 구현의 합산 경로 길이 상한이고, S_upper는 normalized pixel의 |x|≤1과 저장된 patch gradient norm으로 얻은 Σ|g×x|의 Cauchy 상한이다. Norm의 FP32 square·sum·sqrt 오차도 상한에 포함한다. 작은 D와 D/B는 두 집계의 일치 정도를 나타내지만, 저장 요약만으로 계산한 B는 보수적이므로 통과를 bit-exact 일치나 정확한 부호 보존의 증명으로 해석하지 않는다. 검증 기록에 실제 D·B·D/B와 CUDA header·processor hash를 보존한다.

## 해석과 재현 범위

선행 입력 변화 이후에도 원래 prefix를 teacher-force하므로 현재 step에 대한 conditional 분석이다. 실제 입력 변화가 더 앞선 생성부터 바꾸는 효과는 이 기록으로 확정할 수 없다. Gradient가 작다고 영상 근거가 없다고 판단하지 않는다. 이전 생성 위치의 표현에도 영상·query 정보가 들어 있을 수 있고, MLP를 곧바로 language prior로 이름 붙이지 않는다. 층별·경로별 signed 점수를 모두 합쳐 전체 증거량을 만들지 않는다.

모델 파라미터는 고정하고 원영상 prefill부터 gradient 계산 그래프를 다시 구성한다. 기존 inference KV를 독립적인 입력 증거로 사용하지 않는다. 원자료에는 입력 tensor hash, source greedy argmax 일치 여부, source KV와 계측 replay probability drift, 같은 계측 replay 계산의 gradient/no-grad 일치, 연산 시간과 memory를 기록한다. 계측 replay는 모든 source greedy argmax 일치와 top30 probability 최대 절대 오차≤0.001를 요구한다.

참고: [DeepFool의 margin·국소 선형화](https://arxiv.org/html/1511.04599v3). 본 실험의 source-group screening과 attribution 계측은 해당 논문의 VTG 재현 실험이 아니다.

