# Appendix · VTG 시작 분기와 종료 예측 · pilot96

[핵심 보고서](REPORT.md)

## Base 후보 수집 비용과 실패

시간은 query별 기록을 합한 초, peak는 기록된 최대 GPU 메모리다. decoder tokens는 실제 분기 수를 포함한 합이다. 후보 수는 query 수와 구분한다. 초과는 영상 길이를 넘긴 응답이다. EOS 미도달과 초과는 다른 오류와 겹칠 수 있다. 콜론은 시각을 clock 형식으로 파싱한 응답 수다.

| Split | 후보 수 | 실패 | EOS 미도달 | 길이 초과 | 콜론 | decoder tokens | 시간 s | peak GiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| train | 980 | 0/980 (0.0%) | 0/980 (0.0%) | 67/980 (6.8%) | 0/980 (0.0%) | 12048 | 389.98 | 21.96 |
| eval | 367 | 0/367 (0.0%) | 0/367 (0.0%) | 19/367 (5.2%) | 0/367 (0.0%) | 4460 | 144.25 | 17.97 |

- train 제외 사유별 query 수는 no_alternative 5개 · reward 동률 11개. 후보 응답별 오류는 없음.
- eval 제외 사유별 query 수는 no_alternative 1개 · reward 동률 4개. 후보 응답별 오류는 없음.

## 세 조건의 최적화

모든 조건은 Base에서 독립적으로 출발한다. GT-SFT는 정답 응답과 EOS에만 full-vocabulary CE를 적용한다. Branch-SFT는 같은 prefix에서 π=softmax(z[A])를 계산하고 최고 보상 행동의 −log π를 동률 행동에 걸쳐 평균한다. Branch-RFT는 −Σₐπₐrₐ를 최소화한다. 보상은 Base에서 고정한다. 두 분기 조건의 직접 loss는 선택 직전 logits에만 적용한다.

GT-SFT 정답 문장은 초 단위 소수 한 자리로 직렬화하고 EOS를 붙였다. 원래 연속 GT는 평가에서 그대로 사용한다. 학습은 use_cache=False로 전체 문맥을 다시 계산하며 vision encoder, merger, embedding, lm_head를 고정한다.

LoRA는 언어 decoder 36개 블록의 self-attention q_proj·v_proj에만 적용한다. r=8, α=16, dropout=0이다. 학습 가능한 parameter 수는 36×8×(4,096+4,096+4,096+1,024)=3,833,856개다. A와 B를 FP32로 저장하고 BF16으로 행렬곱을 수행한다. AdamW, lr 2×10⁻⁵ 고정, weight decay 0, gradient clipping 1, microbatch 1, accumulation 4를 사용한다. 최대 2 epoch와 32 step을 적용하고 마지막 불완전한 누적은 실제 수로 나눈다.

loss와 gradient norm 평균은 각 optimizer step에 같은 가중치를 둔다. gradient norm은 clipping 전이며 update norm은 한 step에서의 trainable parameter L2 이동량이다. 누적 이동은 초기값과 마지막 값 사이의 L2 거리다. loss 척도와 부호는 목적함수에 따라 달라지므로 조건 간 크기를 우열로 해석하지 않는다.

| 조건 | 첫 loss | 평균 loss | 마지막 loss | 평균 gradient norm | 마지막 update norm | 누적 이동 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GT-SFT | 0.470221 | 0.542505 | 0.634141 | 0.485256 | 0.032531 | 0.741383 |
| Branch-SFT | 0.788416 | 1.903372 | 1.235451 | 4.931635 | 0.029185 | 0.576188 |
| Branch-RFT | -0.641724 | -0.583253 | -0.568868 | 0.219268 | 0.017056 | 0.351210 |

### Branch-RFT − Branch-SFT 자유 생성 사례

IoU 차이가 양수·음수인 사례를 각각 절댓값 순으로 최대 두 개 선정했다. 구간과 절대오차 변화의 단위는 초다. 오차 변화가 음수이면 해당 경계가 GT에 가까워졌다. 관찰된 예측을 기술하며 영상의 실제 의미를 판정하지 않는다.

| 방향 | video ID | query | GT | Branch-SFT | Branch-RFT | ΔIoU pp | 경계 변화 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 개선 | C46TD | A person squeezed hand soap | 2–3 | 0–1 | 0–3 | +33.33 | 시작 오차 +0.0초, 종료 오차 -2.0초 |
| 개선 | 4PEL7 | A person closes the bathroom door | 10–12 | 9–13 | 9–12 | +16.67 | 시작 오차 +0.0초, 종료 오차 -1.0초 |
| 악화 | RRQEV | A person put away the blanket | 0–10 | 0–7 | 0–1.2 | -58.00 | 시작 오차 +0.0초, 종료 오차 +5.8초 |
| 악화 | WD35N | A person walks to the front of the cabinet | 3–5 | 3–8 | 4–10 | -25.71 | 시작 오차 +1.0초, 종료 오차 +2.0초 |

### Branch-SFT − Base 자유 생성 사례

IoU 차이가 양수·음수인 사례를 각각 절댓값 순으로 최대 두 개 선정했다. 구간과 절대오차 변화의 단위는 초다. 오차 변화가 음수이면 해당 경계가 GT에 가까워졌다. 관찰된 예측을 기술하며 영상의 실제 의미를 판정하지 않는다.

| 방향 | video ID | query | GT | Base | Branch-SFT | ΔIoU pp | 경계 변화 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 개선 | RRQEV | A person put away the blanket | 0–10 | 0–1.2 | 0–7 | +58.00 | 시작 오차 +0.0초, 종료 오차 -5.8초 |
| 개선 | WD35N | A person walks to the front of the cabinet | 3–5 | 4–10 | 3–8 | +25.71 | 시작 오차 -1.0초, 종료 오차 -2.0초 |
| 악화 | C46TD | A person squeezed hand soap | 2–3 | 0–3 | 0–1 | -33.33 | 시작 오차 +0.0초, 종료 오차 +2.0초 |
| 악화 | 4PEL7 | A person closes the bathroom door | 10–12 | 9–12 | 9–13 | -16.67 | 시작 오차 +0.0초, 종료 오차 +1.0초 |

### Branch-RFT − Base 자유 생성 사례

IoU 차이가 양수·음수인 사례를 각각 절댓값 순으로 최대 두 개 선정했다. 구간과 절대오차 변화의 단위는 초다. 오차 변화가 음수이면 해당 경계가 GT에 가까워졌다. 관찰된 예측을 기술하며 영상의 실제 의미를 판정하지 않는다.

| 방향 | video ID | query | GT | Base | Branch-RFT | ΔIoU pp | 경계 변화 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 개선 | MOTWW | The person puts the sandwich on the plate | 15–17 | 15.2–18.3 | 15–18 | +12.12 | 시작 오차 -0.2초, 종료 오차 -0.3초 |
| 개선 | 9LTZT | A person drank something from a metal cup | 15–16 | 15.5–20 | 15–20 | +10.00 | 시작 오차 -0.5초, 종료 오차 +0.0초 |
| 악화 | OB660 | person throws a blanket off of them | 9–10 | 8–11 | 8–12 | -8.33 | 시작 오차 +0.0초, 종료 오차 +1.0초 |
| 악화 | 358JF | the person drinks some water from a glass | 21–23 | 21–25 | 20.8–25.5 | -7.45 | 시작 오차 +0.2초, 종료 오차 +0.5초 |

### GT-SFT − Base 자유 생성 사례

IoU 차이가 양수·음수인 사례를 각각 절댓값 순으로 최대 두 개 선정했다. 구간과 절대오차 변화의 단위는 초다. 오차 변화가 음수이면 해당 경계가 GT에 가까워졌다. 관찰된 예측을 기술하며 영상의 실제 의미를 판정하지 않는다.

| 방향 | video ID | query | GT | Base | GT-SFT | ΔIoU pp | 경계 변화 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 개선 | CDULZ | A person is carrying a bag of groceries | 16–26 | 0–28.8 | 17–29 | +34.51 | 시작 오차 -15.0초, 종료 오차 +0.2초 |
| 개선 | WD35N | A person walks to the front of the cabinet | 3–5 | 4–10 | 3–8 | +25.71 | 시작 오차 -1.0초, 종료 오차 -2.0초 |
| 악화 | BQZ52 | A person takes clothes out of the wardrobe and puts them on | 3–40 | 0–39.7 | 0–18.2 | -53.75 | 시작 오차 +0.0초, 종료 오차 +21.5초 |
| 악화 | C46TD | A person squeezed hand soap | 2–3 | 0–3 | 0–1 | -33.33 | 시작 오차 +0.0초, 종료 오차 +2.0초 |

## 평가 계산 비용

각 모델의 자유 생성, 고정 분기 및 종료 평가를 합친 query별 시간의 총합과 최대 할당 GPU 메모리다. Base는 앞의 후보 수집에서 저장한 greedy를 재사용한다. 원본 영상을 다시 평가하는 측정으로 해석하면 안 된다.

| 모델 | query | 평가 시간 s | peak GiB |
| --- | ---: | ---: | ---: |
| Base | 96 | 90.37 | 18.00 |
| GT-SFT | 96 | 116.81 | 18.02 |
| Branch-SFT | 96 | 113.20 | 18.02 |
| Branch-RFT | 96 | 114.26 | 18.02 |

## 후보 수에 따른 선택 진단

K=2에서 좋은 행동의 확률을 p, 보상 차이를 Δr로 두면 RFT gradient는 (Δr×p)×Branch-SFT gradient다. K≥3에서는 비최적 행동 사이의 보상 차이도 방향에 영향을 줄 수 있다. 분모가 0인 칸은 —로 둔다.

| 모델 | K | n | A 내 최적 % | 최적 확률합 % | 전 어휘 최적 % | 전 어휘 A 내 % | KL nat | 순위 변화 % | 1위 변화 % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Base | 2 | 3 | 66.67 | 66.66 | 66.67 | 100.00 | 0.000000 | 0.00 | 0.00 |
| Base | ≥3 | 88 | 35.23 | 35.73 | 35.23 | 100.00 | 0.000000 | 0.00 | 0.00 |
| GT-SFT | 2 | 3 | 66.67 | 66.63 | 66.67 | 100.00 | 0.000365 | 0.00 | 0.00 |
| GT-SFT | ≥3 | 88 | 30.68 | 35.57 | 32.95 | 100.00 | 0.023975 | 23.86 | 10.23 |
| Branch-SFT | 2 | 3 | 66.67 | 66.65 | 66.67 | 100.00 | 0.000051 | 0.00 | 0.00 |
| Branch-SFT | ≥3 | 88 | 29.55 | 35.42 | 32.95 | 100.00 | 0.022012 | 27.27 | 10.23 |
| Branch-RFT | 2 | 3 | 66.67 | 66.66 | 66.67 | 100.00 | 0.000009 | 0.00 | 0.00 |
| Branch-RFT | ≥3 | 88 | 35.23 | 35.40 | 32.95 | 100.00 | 0.005698 | 4.55 | 0.00 |

## 동일 시작, 공통 유효 응답의 paired 차이

공통으로 유효한 응답에서만 ΔMAE=모델−기준을 구했다. 음수이면 개선이다. 한쪽이 실패하면 이 비교에서 제외한다.

| 비교 | 시작 | n | ΔMAE s | 개선 / 악화 / 동률 |
| --- | ---: | ---: | ---: | ---: |
| Branch-RFT − Branch-SFT | near | 92 | +0.043 | 11 / 4 / 77 |
| Branch-RFT − Branch-SFT | far | 92 | -0.027 | 10 / 5 / 77 |
| Branch-SFT − Base | near | 92 | -0.002 | 5 / 15 / 72 |
| Branch-SFT − Base | far | 92 | +0.039 | 8 / 8 / 76 |
| Branch-RFT − Base | near | 92 | +0.041 | 4 / 7 / 81 |
| Branch-RFT − Base | far | 92 | +0.012 | 10 / 8 / 74 |
| GT-SFT − Base | near | 92 | +0.130 | 6 / 25 / 61 |
| GT-SFT − Base | far | 92 | +0.246 | 10 / 20 / 62 |

## 시간축 개입의 대상과 네 조건

원본 영상에서 사건을 감싸는 frame들의 이동량 중앙값으로 시각을 옮겼다. 실제 PTS 이동 편차와 토큰 정렬을 검사했다. 원본 위치가 0이면 V0가 원본이고, 1이면 V1이 원본이다. 원본 query와 2 FPS 화면을 대조한 정성 검토는 부록 뒤에 수록했다.

| video ID | query | 원본 위치 | GT V0 | GT V1 | 이동량 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| NQMMJ | A person is rummaging through the cabinet | 0 | 0–28 | 4–32 | 4.000 |
| DO48Z | A person tidied up their clothes | 1 | 14.999–16.999 | 16–18 | 1.001 |
| D8FTI | A person is holding a plate | 0 | 0–7 | 3–10 | 3.000 |
| FJYWX | A person takes off clothes | 1 | 21–29 | 25–33 | 4.000 |
| MZZ8Q | A man is taking off his shoes | 1 | 0.997718–8.99772 | 4–12 | 3.002 |
| CH41S | a person is putting a broom in the closet | 0 | 4–8 | 6.01271–10.0127 | 2.013 |
| 9YOI8 | A person opens the window | 0 | 6–8 | 7.0021–9.0021 | 1.002 |
| 358JF | the person drinks some water from a glass | 1 | 20–22 | 21–23 | 1.000 |
| KK7D4 | a person opens a closet door | 0 | 0–3 | 1–4 | 1.000 |
| CLB72 | A person takes down a box | 1 | 2.997–8.997 | 6–12 | 3.003 |
| 3B97C | A person is running into the kitchen with a laptop | 0 | 7–12 | 9–14 | 2.000 |
| HAPCT | A man is sitting on the floor with his legs together watching TV | 1 | 0.998–6.998 | 3–9 | 2.002 |
| RRQEV | A person put away the blanket | 0 | 0–10 | 4–14 | 4.000 |
| MOTWW | The person puts the sandwich on the plate | 1 | 13.9938–15.9938 | 15–17 | 1.006 |
| W5YUE | a person takes a pink blanket off of a chair | 0 | 5–9 | 6.9611–10.9611 | 1.961 |
| LXEPT | A person puts a notebook on the table | 1 | 10–12 | 11–13 | 1.000 |

각 margin의 단위는 logit이다. 마지막 열은 각 영상에서 독립적으로 greedy 생성한 구간과 변환된 GT 기준 IoU(%)다.

| 모델 | video ID | 이동 s | m00 | m01 | m10 | m11 | V | S | V0 / V1 구간 (IoU %) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Base | NQMMJ | 4.00 | -0.375 | -1.125 | +4.250 | +3.250 | +4.500 | -0.875 | 0–28.7 (97.56) / 0–33.7 (83.09) |
| Base | DO48Z | 1.00 | +0.500 | +1.625 | +0.500 | +1.625 | +0.000 | +1.125 | 0–15 (0.01) / 0–15.8 (0.00) |
| Base | D8FTI | 3.00 | +0.500 | +1.250 | -1.500 | -2.625 | -2.938 | -0.188 | 0–4 (57.14) / 0–7 (40.00) |
| Base | FJYWX | 4.00 | +3.000 | +4.000 | +6.000 | +8.750 | +3.875 | +1.875 | 20–32 (66.67) / 23–37 (57.14) |
| Base | MZZ8Q | 3.00 | +4.000 | +4.625 | +6.375 | +7.000 | +2.375 | +0.625 | 6–12 (27.25) / 10–15 (18.18) |
| Base | CH41S | 2.01 | -0.250 | +3.875 | +0.875 | +3.750 | +0.500 | +3.500 | 0–4 (0.00) / 0–10 (39.82) |
| Base | 9YOI8 | 1.00 | +3.000 | +4.125 | +2.750 | +4.250 | -0.062 | +1.312 | 5.5–12 (30.77) / 7–13 (33.33) |
| Base | 358JF | 1.00 | +4.375 | +4.500 | +4.125 | +5.125 | +0.188 | +0.562 | 19.5–24.5 (40.00) / 21–25 (50.00) |
| Base | KK7D4 | 1.00 | -0.875 | +0.500 | -2.250 | -0.125 | -1.000 | +1.750 | 0–3 (100.00) / 0–2 (25.00) |
| Base | CLB72 | 3.00 | -1.125 | +1.000 | +1.000 | +3.000 | +2.062 | +2.062 | 0–7.5 (50.05) / 0–11.2 (43.33) |
| Base | 3B97C | 2.00 | -0.750 | +0.500 | -1.875 | +0.625 | -0.500 | +1.875 | 4–10 (37.50) / 6–11 (25.00) |
| Base | HAPCT | 2.00 | +0.875 | +0.750 | -0.500 | -0.375 | -1.250 | +0.000 | 0–32.5 (18.46) / 0–10.5 (57.14) |
| Base | RRQEV | 4.00 | -1.750 | -1.750 | +0.250 | -0.250 | +1.750 | -0.250 | 0–1.2 (12.00) / 5.5–12 (65.00) |
| Base | MOTWW | 1.01 | +2.250 | +3.500 | +3.375 | +5.750 | +1.688 | +1.812 | 14–17 (66.32) / 15.2–18.3 (54.55) |
| Base | W5YUE | 1.96 | +5.625 | +8.875 | +6.375 | +11.750 | +1.812 | +4.312 | 5.5–12.5 (46.67) / 8–14 (42.07) |
| Base | LXEPT | 1.00 | +1.125 | +2.750 | +2.125 | +3.875 | +1.062 | +1.688 | 17–21 (0.00) / 17.8–22 (0.00) |
| GT-SFT | NQMMJ | 4.00 | -0.250 | -0.875 | +3.500 | +2.625 | +3.625 | -0.750 | 0–28.7 (97.56) / 0–33.7 (83.09) |
| GT-SFT | DO48Z | 1.00 | +0.750 | +1.750 | +0.750 | +1.750 | +0.000 | +1.000 | 0–15 (0.01) / 0–15.8 (0.00) |
| GT-SFT | D8FTI | 3.00 | +0.375 | +1.500 | -0.875 | -2.000 | -2.375 | +0.000 | 0–4 (57.14) / 0–7.2 (42.00) |
| GT-SFT | FJYWX | 4.00 | +2.875 | +4.125 | +5.625 | +8.375 | +3.500 | +2.000 | 20–32 (66.67) / 23–37 (57.14) |
| GT-SFT | MZZ8Q | 3.00 | +3.875 | +4.625 | +5.750 | +6.750 | +2.000 | +0.875 | 5.5–12 (31.79) / 10–15 (18.18) |
| GT-SFT | CH41S | 2.01 | +0.250 | +4.250 | +1.375 | +4.250 | +0.562 | +3.438 | 0–4.2 (2.50) / 0–10 (39.82) |
| GT-SFT | 9YOI8 | 1.00 | +2.750 | +3.750 | +2.500 | +3.625 | -0.188 | +1.062 | 5.4–13 (26.32) / 6–14 (25.00) |
| GT-SFT | 358JF | 1.00 | +4.000 | +4.250 | +3.750 | +4.500 | +0.000 | +0.500 | 19–25 (33.33) / 20.5–25.5 (40.00) |
| GT-SFT | KK7D4 | 1.00 | -0.500 | +0.875 | -1.750 | +0.250 | -0.938 | +1.688 | 0–3 (100.00) / 0–3 (50.00) |
| GT-SFT | CLB72 | 3.00 | -1.000 | +1.500 | +1.125 | +3.125 | +1.875 | +2.250 | 0–7.5 (50.05) / 0–10.2 (35.00) |
| GT-SFT | 3B97C | 2.00 | -0.375 | +0.750 | -1.375 | +1.125 | -0.312 | +1.812 | 4–10 (37.50) / 6–11 (25.00) |
| GT-SFT | HAPCT | 2.00 | +0.500 | +0.500 | -0.500 | -0.250 | -0.875 | +0.125 | 0–32.5 (18.46) / 0–10.5 (57.14) |
| GT-SFT | RRQEV | 4.00 | -1.875 | -1.750 | +0.125 | -0.125 | +1.812 | -0.062 | 0–1.2 (12.00) / 10–14 (40.00) |
| GT-SFT | MOTWW | 1.01 | +2.500 | +3.375 | +3.375 | +5.375 | +1.438 | +1.438 | 14–17 (66.32) / 15–19 (50.00) |
| GT-SFT | W5YUE | 1.96 | +5.625 | +9.000 | +6.500 | +11.500 | +1.688 | +4.188 | 5.4–13.2 (43.90) / 7.5–14.5 (45.91) |
| GT-SFT | LXEPT | 1.00 | +1.625 | +3.000 | +2.375 | +4.000 | +0.875 | +1.500 | 16.7–21 (0.00) / 17.8–22 (0.00) |
| Branch-SFT | NQMMJ | 4.00 | -0.375 | -1.125 | +3.750 | +2.750 | +4.000 | -0.875 | 0–28.7 (97.56) / 0–33.7 (83.09) |
| Branch-SFT | DO48Z | 1.00 | +0.625 | +1.875 | +0.625 | +1.750 | -0.062 | +1.188 | 0–15 (0.01) / 0–15.7 (0.00) |
| Branch-SFT | D8FTI | 3.00 | +0.500 | +1.375 | -1.375 | -2.250 | -2.750 | +0.000 | 0–4 (57.14) / 0–7.2 (42.00) |
| Branch-SFT | FJYWX | 4.00 | +2.750 | +4.125 | +5.875 | +8.500 | +3.750 | +2.000 | 20–32 (66.67) / 23–37 (57.14) |
| Branch-SFT | MZZ8Q | 3.00 | +3.875 | +4.625 | +6.000 | +7.000 | +2.250 | +0.875 | 5–12 (36.34) / 10–15 (18.18) |
| Branch-SFT | CH41S | 2.01 | +0.000 | +4.125 | +1.125 | +4.125 | +0.562 | +3.562 | 0–4.2 (2.50) / 0–10 (39.82) |
| Branch-SFT | 9YOI8 | 1.00 | +2.750 | +3.875 | +2.500 | +4.000 | -0.062 | +1.312 | 5.4–12.2 (29.41) / 6–13 (28.57) |
| Branch-SFT | 358JF | 1.00 | +4.000 | +4.250 | +4.000 | +4.875 | +0.312 | +0.562 | 19–24 (40.00) / 20.7–25.5 (41.67) |
| Branch-SFT | KK7D4 | 1.00 | -0.750 | +0.750 | -2.125 | -0.125 | -1.125 | +1.750 | 0–3 (100.00) / 0–2 (25.00) |
| Branch-SFT | CLB72 | 3.00 | -1.000 | +1.375 | +1.000 | +3.000 | +1.812 | +2.188 | 0–7.5 (50.05) / 0–10.2 (35.00) |
| Branch-SFT | 3B97C | 2.00 | -0.500 | +0.750 | -1.625 | +0.750 | -0.562 | +1.812 | 4–10 (37.50) / 6–11 (25.00) |
| Branch-SFT | HAPCT | 2.00 | +0.625 | +0.625 | -0.375 | -0.250 | -0.938 | +0.062 | 0–32.6 (18.40) / 0–10.8 (55.56) |
| Branch-SFT | RRQEV | 4.00 | -1.875 | -1.750 | +0.125 | -0.250 | +1.750 | -0.125 | 0–7 (70.00) / 5.5–12 (65.00) |
| Branch-SFT | MOTWW | 1.01 | +2.250 | +3.250 | +3.375 | +5.500 | +1.688 | +1.562 | 14–17 (66.32) / 15–19 (50.00) |
| Branch-SFT | W5YUE | 1.96 | +5.625 | +9.000 | +6.500 | +11.750 | +1.812 | +4.312 | 5.4–13 (45.00) / 7.5–14.5 (45.91) |
| Branch-SFT | LXEPT | 1.00 | +1.375 | +3.000 | +2.125 | +3.750 | +0.750 | +1.625 | 16.7–21 (0.00) / 17.5–22 (0.00) |
| Branch-RFT | NQMMJ | 4.00 | -0.375 | -1.000 | +4.250 | +3.125 | +4.375 | -0.875 | 0–28.7 (97.56) / 0–33.7 (83.09) |
| Branch-RFT | DO48Z | 1.00 | +0.625 | +1.750 | +0.500 | +1.750 | -0.062 | +1.188 | 0–15 (0.01) / 0–15.8 (0.00) |
| Branch-RFT | D8FTI | 3.00 | +0.500 | +1.375 | -1.500 | -2.500 | -2.938 | -0.062 | 0–4 (57.14) / 0–7.2 (42.00) |
| Branch-RFT | FJYWX | 4.00 | +3.000 | +4.125 | +6.000 | +8.750 | +3.812 | +1.938 | 20–32 (66.67) / 23–37 (57.14) |
| Branch-RFT | MZZ8Q | 3.00 | +4.000 | +4.625 | +6.250 | +7.000 | +2.312 | +0.688 | 6–12 (27.25) / 10–15 (18.18) |
| Branch-RFT | CH41S | 2.01 | -0.250 | +4.000 | +1.000 | +3.875 | +0.562 | +3.562 | 0–4.2 (2.50) / 0–10 (39.82) |
| Branch-RFT | 9YOI8 | 1.00 | +2.875 | +4.125 | +2.750 | +4.250 | +0.000 | +1.375 | 5.5–12.5 (28.57) / 7–13 (33.33) |
| Branch-RFT | 358JF | 1.00 | +4.250 | +4.500 | +4.125 | +5.125 | +0.250 | +0.625 | 19.7–24.5 (41.67) / 20.8–25.5 (42.55) |
| Branch-RFT | KK7D4 | 1.00 | -0.750 | +0.500 | -2.250 | -0.125 | -1.062 | +1.688 | 0–3 (100.00) / 0–2 (25.00) |
| Branch-RFT | CLB72 | 3.00 | -1.125 | +1.125 | +1.000 | +3.000 | +2.000 | +2.125 | 0–7.5 (50.05) / 0–10.8 (40.00) |
| Branch-RFT | 3B97C | 2.00 | -0.750 | +0.375 | -1.750 | +0.625 | -0.375 | +1.750 | 4–10 (37.50) / 6–11 (25.00) |
| Branch-RFT | HAPCT | 2.00 | +0.750 | +0.625 | -0.500 | -0.375 | -1.125 | +0.000 | 0–32.6 (18.40) / 0–10.5 (57.14) |
| Branch-RFT | RRQEV | 4.00 | -1.875 | -1.875 | +0.250 | -0.125 | +1.938 | -0.188 | 0–1.2 (12.00) / 5.5–12.5 (70.00) |
| Branch-RFT | MOTWW | 1.01 | +2.250 | +3.500 | +3.500 | +5.750 | +1.750 | +1.750 | 14–17 (66.32) / 15–18 (66.67) |
| Branch-RFT | W5YUE | 1.96 | +5.625 | +9.125 | +6.625 | +11.875 | +1.875 | +4.375 | 5.5–12.5 (46.67) / 7.5–14.5 (45.91) |
| Branch-RFT | LXEPT | 1.00 | +1.250 | +2.875 | +2.125 | +3.875 | +0.938 | +1.688 | 17–21 (0.00) / 17.7–22 (0.00) |

배경 대조는 원본의 사건 바깥에서 두 블록을 교환했다. 표의 평균 절대 변화는 두 고정 시작의 |m(교환)−m(원본)| 평균이다. 해당 숫자는 signed V와 척도 해석이 다르며 각 checkpoint에서의 민감도를 보여준다.

| 모델 | 배경 대조 n | 평균 절대 변화 | 개입 전체 s | peak GiB |
| --- | ---: | ---: | ---: | ---: |
| Base | 16 | 0.305 | 105.13 | 17.69 |
| GT-SFT | 16 | 0.305 | 109.39 | 17.71 |
| Branch-SFT | 16 | 0.285 | 109.32 | 17.71 |
| Branch-RFT | 16 | 0.293 | 109.30 | 17.71 |

## Activation patching 방향별 결과

Δ01=m(0←1)−m(0), Δ10=m(1)−m(1←0)이며 각 변화량은 다른 축의 두 조건을 평균한다. 방향별 반전은 patch 전·후 margin의 곱이 음수인 경우다. 각 방향 분모는 2×query 수이며 독립 query 수는 n이다.

| 모델 | 축 | 블록 | n | Δ01 | Δ10 | P | 0←1 반전 | 1←0 반전 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Base | video | 11 | 16 | -0.004 | +0.023 | +0.010 | 0/32 (0.0%) | 0/32 (0.0%) |
| Base | video | 23 | 16 | +0.004 | -0.074 | -0.035 | 1/32 (3.1%) | 2/32 (6.2%) |
| Base | video | 29 | 16 | +0.391 | +0.508 | +0.449 | 6/32 (18.8%) | 4/32 (12.5%) |
| Base | start | 11 | 16 | -0.035 | -0.012 | -0.023 | 0/32 (0.0%) | 0/32 (0.0%) |
| Base | start | 23 | 16 | +0.191 | +0.195 | +0.193 | 1/32 (3.1%) | 0/32 (0.0%) |
| Base | start | 29 | 16 | +0.238 | +0.289 | +0.264 | 1/32 (3.1%) | 0/32 (0.0%) |
| GT-SFT | video | 11 | 16 | -0.023 | +0.016 | -0.004 | 0/32 (0.0%) | 0/32 (0.0%) |
| GT-SFT | video | 23 | 16 | +0.039 | -0.043 | -0.002 | 1/32 (3.1%) | 2/32 (6.2%) |
| GT-SFT | video | 29 | 16 | +0.352 | +0.445 | +0.398 | 4/32 (12.5%) | 3/32 (9.4%) |
| GT-SFT | start | 11 | 16 | -0.012 | +0.023 | +0.006 | 0/32 (0.0%) | 0/32 (0.0%) |
| GT-SFT | start | 23 | 16 | +0.195 | +0.238 | +0.217 | 0/32 (0.0%) | 1/32 (3.1%) |
| GT-SFT | start | 29 | 16 | +0.242 | +0.340 | +0.291 | 0/32 (0.0%) | 1/32 (3.1%) |
| Branch-SFT | video | 11 | 16 | +0.004 | -0.012 | -0.004 | 0/32 (0.0%) | 0/32 (0.0%) |
| Branch-SFT | video | 23 | 16 | +0.027 | -0.066 | -0.020 | 1/32 (3.1%) | 2/32 (6.2%) |
| Branch-SFT | video | 29 | 16 | +0.371 | +0.441 | +0.406 | 5/32 (15.6%) | 4/32 (12.5%) |
| Branch-SFT | start | 11 | 16 | +0.004 | +0.016 | +0.010 | 0/32 (0.0%) | 0/32 (0.0%) |
| Branch-SFT | start | 23 | 16 | +0.211 | +0.227 | +0.219 | 0/32 (0.0%) | 0/32 (0.0%) |
| Branch-SFT | start | 29 | 16 | +0.273 | +0.336 | +0.305 | 0/32 (0.0%) | 0/32 (0.0%) |
| Branch-RFT | video | 11 | 16 | +0.008 | +0.004 | +0.006 | 0/32 (0.0%) | 0/32 (0.0%) |
| Branch-RFT | video | 23 | 16 | +0.043 | -0.062 | -0.010 | 1/32 (3.1%) | 2/32 (6.2%) |
| Branch-RFT | video | 29 | 16 | +0.410 | +0.488 | +0.449 | 6/32 (18.8%) | 4/32 (12.5%) |
| Branch-RFT | start | 11 | 16 | -0.027 | +0.004 | -0.012 | 0/32 (0.0%) | 0/32 (0.0%) |
| Branch-RFT | start | 23 | 16 | +0.203 | +0.211 | +0.207 | 1/32 (3.1%) | 0/32 (0.0%) |
| Branch-RFT | start | 29 | 16 | +0.246 | +0.297 | +0.271 | 1/32 (3.1%) | 0/32 (0.0%) |

## 국소 개입 사례

각 조건과 축에서 |P|가 가장 큰 query와 블록의 조합을 하나씩 골랐다. 축 전체 차이는 영상 축의 V 또는 시작 축의 S다. 극단 사례이므로 대표 효과로 일반화하지 않는다.

| 모델 | 축 | video ID | query | 블록 | 축 전체 차이 | P | V0 / V1 IoU % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Base | video | NQMMJ | A person is rummaging through the cabinet | 29 | +4.500 | +3.562 | 97.56 / 83.09 |
| Base | start | CH41S | a person is putting a broom in the closet | 29 | +3.500 | +1.250 | 0.00 / 39.82 |
| GT-SFT | video | NQMMJ | A person is rummaging through the cabinet | 29 | +3.625 | +2.875 | 97.56 / 83.09 |
| GT-SFT | start | CH41S | a person is putting a broom in the closet | 29 | +3.438 | +1.312 | 2.50 / 39.82 |
| Branch-SFT | video | NQMMJ | A person is rummaging through the cabinet | 29 | +4.000 | +3.156 | 97.56 / 83.09 |
| Branch-SFT | start | CH41S | a person is putting a broom in the closet | 29 | +3.562 | +1.344 | 2.50 / 39.82 |
| Branch-RFT | video | NQMMJ | A person is rummaging through the cabinet | 29 | +4.375 | +3.438 | 97.56 / 83.09 |
| Branch-RFT | start | CH41S | a person is putting a broom in the closet | 29 | +3.562 | +1.344 | 2.50 / 39.82 |

## 단계별 경과 시간

경과 시간은 단계 시작부터 마지막 기록까지의 벽시계 시간이다. step 및 query별 측정값의 단순 합과 다를 수 있다. GPU 할당 메모리는 torch.cuda.max_memory_allocated를 2³⁰으로 나눈 GiB 단위 최댓값이며 캐시 예약량은 제외한다. train 단계 수는 optimizer step, 그 밖의 수는 query 기준이다.

| 단계 | 건수 | 시간 s | peak GiB |
| --- | ---: | ---: | ---: |
| Base train | 256 | 390.65 | 21.96 |
| Base eval | 96 | 144.84 | 17.97 |
| train GT-SFT | 32 | 58.42 | 45.54 |
| train Branch-SFT | 32 | 58.24 | 45.48 |
| train Branch-RFT | 32 | 58.09 | 45.48 |
| evaluation Base | 96 | 90.96 | 18.00 |
| evaluation GT-SFT | 96 | 117.38 | 18.02 |
| evaluation Branch-SFT | 96 | 113.83 | 18.02 |
| evaluation Branch-RFT | 96 | 114.85 | 18.02 |
| patch Base | 16 | 106.10 | 17.69 |
| patch GT-SFT | 16 | 110.34 | 17.71 |
| patch Branch-SFT | 16 | 110.29 | 17.71 |
| patch Branch-RFT | 16 | 110.28 | 17.71 |

## Branch-RFT와 Branch-SFT의 차이

각 행은 동일 영상에 대한 Branch-RFT−Branch-SFT 차이의 평균과 paired bootstrap 95% 구간이다. 각 query는 서로 다른 영상에서 왔다. seed 42로 영상을 5,000회 복원 추출했다. 선택률과 확률합은 양수, 종료 MAE는 음수가 개선이다. 여러 지표를 탐색한 결과이며 반복 학습의 분산은 포함하지 않는다.

| 지표 | n | 단위 | 평균 차이 | 95% 구간 |
| --- | ---: | ---: | ---: | ---: |
| 후보 내 최적 선택률 | 91 | pp | +5.495 | [+1.099, +9.890] |
| 최적 행동 확률합 | 91 | pp | -0.025 | [-0.937, +0.877] |
| 전 어휘 최적 선택률 | 91 | pp | +0.000 | [-5.495, +5.495] |
| near 종료 MAE | 92 | 초 | +0.043 | [-0.072, +0.211] |
| far 종료 MAE | 92 | 초 | -0.027 | [-0.096, +0.033] |

자유 생성에서 두 모델의 경계가 바뀐 위치별로 나눴다. 각 행의 기여량은 해당 그룹의 ΔIoU 합을 전체 평가 query 수로 나눈 값이다. 마지막 열의 합은 전체 ΔmIoU와 같다. 시작이 달라지면 종료를 생성할 때의 문맥도 달라지므로 이 분해는 인과 효과를 나타내지 않는다.

| 변경 위치 | n | RFT 우세 / 열세 / 동률 | 전체 ΔmIoU 기여 pp |
| --- | ---: | ---: | ---: |
| 동일 구간 | 62 | 0 / 0 / 62 | +0.000 |
| 시작만 변경 | 11 | 6 / 4 / 1 | +0.038 |
| 양쪽 변경 | 7 | 2 / 4 / 1 | -0.371 |
| 종료만 변경 | 16 | 12 / 3 / 1 | +0.299 |

### 고정된 Base 보상이 실제 생성에서도 유지되는가

보상 차이가 있는 평가 query에서 자유 생성이 Base와 같은 분기 직전 token ID에 도달했는지, 이어서 후보 안의 행동을 실제로 냈는지 확인했다. 나머지 세 열의 분모는 그 두 조건을 모두 만족한 건수다. 동일 응답은 EOS까지 전부 같은 경우다. IoU 상승·하락은 같은 행동을 택했던 Base continuation과 비교하므로 동률인 다른 응답도 있을 수 있다.

| 조건 | 분기 평가 | prefix 도달 | 후보 안 행동 | 동일 응답 | IoU 상승 | IoU 하락 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Base | 91 | 91 | 91 | 91 | 0 | 0 |
| GT-SFT | 91 | 91 | 91 | 40 | 15 | 34 |
| Branch-SFT | 91 | 91 | 91 | 56 | 14 | 19 |
| Branch-RFT | 91 | 91 | 91 | 65 | 14 | 11 |

원본 annotation의 종료가 영상 길이를 넘는 사례는 train 34/256개, 실제 학습 18/128개다. 지정된 연속 시간 평가를 유지하기 위해 GT나 예측을 영상 길이에 맞춰 자르지 않았다.

### 영상 의미 검토와 민감도

원본 query와 2 FPS frame을 검토했다. [검토 기록](../../../../../artifacts/runs/grounding/start_branch/pilot/96/validation/semantic_review.json)에 사례별 근거를 남겼다. 반복·순서 변화가 확인된 사례와 판정이 어려운 사례를 구분했다. 주 분석은 정해 둔 전체 표본을 유지한다.

| video ID | 검토가 필요한 이유 |
| --- | ---: |
| DO48Z | 약 5–15초에는 옷장 안을 만지고, 16.5–18.5초에는 몸을 돌려 입은 상의의 밑단을 정돈한다. 문구가 어느 행동을 뜻하는지 중의적이며 같은 사건이 두 번 일어났다고 단정하기 어렵다. |
| MZZ8Q | 약 4초부터 발을 번갈아 움직이고 11–13초에 허리를 숙인다. 발 주변이 밝고 작게 보여 신발이 벗겨지는 경계를 식별하기 어렵다. 별개의 반복은 확인되지 않는다. |
| HAPCT | 영상 전반에 걸쳐 바닥에 앉아 TV를 본다. 양다리를 모으는 전환이 약 2–3초로 2.002초 cut에 가깝고, 10.5초 이후에는 다시 자세를 바꾼다. GT와 따로 다리 자세의 정확한 시작 및 종료를 확정하기 어렵다. |

검토 필요 사례를 제외한 보조 집계다. V, S와 양쪽 성공의 정의는 주 분석과 같다.

| 조건 | n | V | S | 양쪽 성공 수 |
| --- | ---: | ---: | ---: | ---: |
| Base | 13 | +0.995 | +1.495 | 3 |
| GT-SFT | 13 | +0.889 | +1.466 | 4 |
| Branch-SFT | 13 | +0.918 | +1.514 | 4 |
| Branch-RFT | 13 | +1.010 | +1.519 | 3 |

## 영상과 대조한 자유 생성 사례

Branch-RFT−Branch-SFT 차이가 큰 상승·하락 사례와 두 경계가 모두 바뀐 사례를 골랐다. 원 영상의 2 FPS 표본을 이용한 정성 관찰이므로 정답이나 평가를 수정하지 않는다. [프레임 검토 기록](../../../../../artifacts/runs/grounding/start_branch/pilot/96/validation/case_review.json)

### RRQEV · A person put away the blanket

GT [0, 10]초. 0–1초에 몸을 숙이고 1.5–5초에 무늬 있는 담요를 펼쳐 모은다. 6.5–8초에 담요를 선반 높이로 올리고 10초 이후에도 선반 쪽으로 손을 뻗는다. 담요를 집어 접는 과정까지 포함하면 GT 0–10초에 가까워진다. 선반 위에서 손과 물건이 겹쳐 담요를 놓은 순간과 후속 정리의 경계는 불분명하다.

| 모델 | 자유 생성 구간 s | IoU % | near 고정 시작 → 종료 s | far 고정 시작 → 종료 s |
| --- | ---: | ---: | ---: | ---: |
| Base | [0.0, 1.2] | 12.00 | 0.0 → 1.2 | 3.0 → 10.0 |
| GT-SFT | [0.0, 1.2] | 12.00 | 0.0 → 1.2 | 3.0 → 10.0 |
| Branch-SFT | [0.0, 7.0] | 70.00 | 0.0 → 7.0 | 3.0 → 10.0 |
| Branch-RFT | [0.0, 1.2] | 12.00 | 0.0 → 1.2 | 3.0 → 10.0 |

### C46TD · A person squeezed hand soap

GT [2, 3]초. 2–2.5초에는 두 손이 싱크대 쪽에 있고 3–3.5초에는 한 손을 왼쪽 펌프형 용기 위로 뻗는다. 4초 무렵 손을 거두고 7–9초에도 수도꼭지 근처로 팔을 뻗는다. GT 2–3초는 짧고, 용기와 손끝이 작게 보인다. 2 FPS 화면에서 펌프가 눌리거나 비누가 나오는 순간은 확인하기 어렵다. 뒤의 팔 동작도 비누를 다시 짰다고 단정할 수 없다.

| 모델 | 자유 생성 구간 s | IoU % | near 고정 시작 → 종료 s | far 고정 시작 → 종료 s |
| --- | ---: | ---: | ---: | ---: |
| Base | [0.0, 3.0] | 33.33 | 2.0 → 7.0 | 0.0 → 3.0 |
| GT-SFT | [0.0, 1.0] | 0.00 | 2.0 → 7.0 | 0.0 → 1.0 |
| Branch-SFT | [0.0, 1.0] | 0.00 | 2.0 → 7.0 | 0.0 → 1.0 |
| Branch-RFT | [0.0, 3.0] | 33.33 | 2.0 → 7.0 | 0.0 → 3.0 |

### WD35N · A person walks to the front of the cabinet

GT [3, 5]초. 3–3.5초에는 오른쪽 수납장 앞이 비어 있다. 약 4초에 인물이 왼쪽에서 나타나 5초에도 걷고 있으며 5.5–6초에 수납장 앞에 서서 이후 문을 연다. GT 3–5초보다 화면에서 확인되는 접근 동작이 조금 늦다. 화면 밖에서 시작한 걸음은 보이지 않고, 수납장 앞에 도착한 시점과 문을 여는 시점도 구분해야 한다.

| 모델 | 자유 생성 구간 s | IoU % | near 고정 시작 → 종료 s | far 고정 시작 → 종료 s |
| --- | ---: | ---: | ---: | ---: |
| Base | [4.0, 10.0] | 14.29 | 3.5 → 8.0 | 0.0 → 5.0 |
| GT-SFT | [3.0, 8.0] | 40.00 | 3.5 → 8.0 | 0.0 → 5.0 |
| Branch-SFT | [3.0, 8.0] | 40.00 | 3.5 → 8.0 | 0.0 → 5.0 |
| Branch-RFT | [4.0, 10.0] | 14.29 | 3.5 → 8.0 | 0.0 → 5.0 |

### 4PEL7 · A person closes the bathroom door

GT [10, 12]초. 약 9.5초에 욕실 안이 어두워지고 10–10.5초에 인물이 복도로 나온다. 11초에 손잡이를 잡은 채 문틈이 보이고 11.5초에는 문틈이 사라진다. 12초 무렵 손을 놓고 돌아선다. 문틈이 사라져 종료는 비교적 뚜렷하다. GT 10–12초에는 욕실을 나오는 동작도 포함되며, 손잡이에 처음 닿는 순간은 몸과 문틀에 일부 가려진다.

| 모델 | 자유 생성 구간 s | IoU % | near 고정 시작 → 종료 s | far 고정 시작 → 종료 s |
| --- | ---: | ---: | ---: | ---: |
| Base | [9.0, 12.0] | 66.67 | 10.0 → 13.0 | 7.8 → 12.5 |
| GT-SFT | [9.0, 13.0] | 50.00 | 10.0 → 13.0 | 7.8 → 13.0 |
| Branch-SFT | [9.0, 13.0] | 50.00 | 10.0 → 13.0 | 7.8 → 12.5 |
| Branch-RFT | [9.0, 12.0] | 66.67 | 10.0 → 13.0 | 7.8 → 12.5 |

## Split과 입력

Train은 Charades-STA 공식 train, 평가는 Charades-TimeLens test다. 원본 video ID를 기준으로 Charades-TimeLens 전체, Charades-STA test, 기존 pilot900에 속한 영상을 train에서 배제했다. 겹쳐서 제외된 train 영상은 0개였다. seed 42로 정렬한 영상 ID를 섞고 영상마다 query 한 개씩 추출했다.

Train 원자료는 `/data/video/MR/Charades-STA/charades_sta_train.txt`의 12408 query, 평가 원자료는 `/data/video/MR/TimeLens/TimeLens-Bench/charades-timelens.json`의 3363 query다. 평가 영상 중 과거 pilot900과 같은 ID는 23개다. 과거 pilot의 독립 반복으로 간주하지 않는다.

GT 종료가 영상 길이를 넘는 경우는 train 34/256, eval 0/96다. 원래 annotation을 그대로 유지했다.

기존 TimeLens GROUNDER_PROMPT와 fps_spatial_control.prepare_input을 사용했다. 2 FPS로 k/2에 가까운 PTS를 선택하며 동률이면 앞 frame을 쓴다. 종횡비를 고려한 목표 면적 100,352 pixels ±10%, 32 배수 H×W다. 두 frame을 한 단위로 병합하기 위해 홀수인 경우 마지막 frame을 한 번 더 사용했다. Frame ID와 PTS, grid, 실제 크기, hash는 입력별 JSON에 보존했다.

| Split | n | 평균 frame 수 (padding 포함) | 평균 visual tokens | 평균 입력 tokens | 실제 H×W |
| --- | ---: | ---: | ---: | ---: | ---: |
| train | 256 | 64.4 | 3001.0 | 3334.8 | 224×416 · 256×384 · 288×352 · 352×288 · 384×256 · 416×224 |
| eval | 96 | 61.3 | 2860.1 | 3180.1 | 224×416 · 256×384 · 288×352 · 352×288 · 384×256 · 416×224 |

공통 frame 준비 기록은 352개 query, 82.49초다. 기존 cache 재사용은 23건이며 train·eval의 영상 SHA-256 중복은 0건이다.

## Smoke test와 실행 환경

Python `3.10.20` · torch `2.6.0+cu124` · transformers `4.57.1` · flash-attn `2.7.4.post1` · TimeLens commit `5d2110fb3faf74f4b0fc5957cd7ab73bea4763dc`. 프레임 처리와 기존 deterministic rollout의 공통 함수를 사용하되 학습 후보는 시작 시각 한 위치로 제한했다. 환경에 PEFT가 없어 decoder q_proj·v_proj에 PyTorch로 LoRA를 구현했다. adapter의 FP32 가중치를 저장하고 BF16으로 행렬곱을 계산했다.

기존 deterministic rollout pilot900과 같은 평가 query 11개에서 입력 텐서 hash 일치를 확인했다. 다른 annotation의 영상이나 query는 원자료를 섞지 않았다.

Train 8개와 eval 4개로 수행한 smoke test는 49.09초 걸렸다. Base 복구 검증은 통과했다. 검증한 patch 블록은 3개로 self-patch, 시작 전 공통 위치 교체, hook 제거 뒤 복구의 최대 절대 차이는 0.0000000이다. Smoke 업데이트는 본 학습에 이어 쓰지 않았다.

| Smoke 조건 | 학습 query | gradient norm | 한 step의 update norm |
| --- | ---: | ---: | ---: |
| GT-SFT | 4 | 0.266039 | 0.024234 |
| Branch-SFT | 4 | 2.951090 | 0.024264 |
| Branch-RFT | 4 | 0.091078 | 0.024109 |

분기 위치에서 cache와 전체 forward의 top-1은 일치했다. softmax L1 차이는 0.007357, 최대 logit 절대 차이는 0.125000다.

수집 시 숫자와 점만으로 된 token을 열거했다. 최종 선택한 action ID 전체를 확인한 결과 한 자리 숫자와 점 한 개만 포함됐다. 이후 재현 코드에서는 처음부터 한 글자 token으로 제한했다. 선택된 후보와 위치에는 영향이 없다.

**rollouts** · [eval.jsonl](../../../../../artifacts/runs/grounding/start_branch/pilot/96/rollouts/eval.jsonl) · [train.jsonl](../../../../../artifacts/runs/grounding/start_branch/pilot/96/rollouts/train.jsonl)

**training** · [Branch-RFT.jsonl](../../../../../artifacts/runs/grounding/start_branch/pilot/96/training/Branch-RFT.jsonl) · [Branch-SFT.jsonl](../../../../../artifacts/runs/grounding/start_branch/pilot/96/training/Branch-SFT.jsonl) · [GT-SFT.jsonl](../../../../../artifacts/runs/grounding/start_branch/pilot/96/training/GT-SFT.jsonl)

**evaluation** · [Base.jsonl](../../../../../artifacts/runs/grounding/start_branch/pilot/96/evaluation/Base.jsonl) · [Branch-RFT.jsonl](../../../../../artifacts/runs/grounding/start_branch/pilot/96/evaluation/Branch-RFT.jsonl) · [Branch-SFT.jsonl](../../../../../artifacts/runs/grounding/start_branch/pilot/96/evaluation/Branch-SFT.jsonl) · [GT-SFT.jsonl](../../../../../artifacts/runs/grounding/start_branch/pilot/96/evaluation/GT-SFT.jsonl)

**mechanism** · [Base.jsonl](../../../../../artifacts/runs/grounding/start_branch/pilot/96/mechanism/Base.jsonl) · [Branch-RFT.jsonl](../../../../../artifacts/runs/grounding/start_branch/pilot/96/mechanism/Branch-RFT.jsonl) · [Branch-SFT.jsonl](../../../../../artifacts/runs/grounding/start_branch/pilot/96/mechanism/Branch-SFT.jsonl) · [GT-SFT.jsonl](../../../../../artifacts/runs/grounding/start_branch/pilot/96/mechanism/GT-SFT.jsonl)

## 원자료 링크

[config.json](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metadata/config.json) · [environment.json](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metadata/environment.json) · [split_manifest.json](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metadata/split_manifest.json) · [train.json](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metadata/train.json) · [plan.json](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metadata/plan.json) · [smoke.json](../../../../../artifacts/runs/grounding/start_branch/pilot/96/validation/smoke.json) · [frame_check.json](../../../../../artifacts/runs/grounding/start_branch/pilot/96/validation/frame_check.json) · [split_audit.json](../../../../../artifacts/runs/grounding/start_branch/pilot/96/validation/split_audit.json) · [input_equivalence.json](../../../../../artifacts/runs/grounding/start_branch/pilot/96/validation/input_equivalence.json) · [timing_audit.json](../../../../../artifacts/runs/grounding/start_branch/pilot/96/validation/timing_audit.json) · [argmax_ties.csv](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metrics/argmax_ties.csv) · [branch.csv](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metrics/branch.csv) · [branch_contrast.csv](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metrics/branch_contrast.csv) · [forced.csv](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metrics/forced.csv) · [forced_paired.csv](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metrics/forced_paired.csv) · [free.csv](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metrics/free.csv) · [mechanism.csv](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metrics/mechanism.csv) · [paired.csv](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metrics/paired.csv) · [patch.csv](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metrics/patch.csv) · [rollout.csv](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metrics/rollout.csv) · [timing.csv](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metrics/timing.csv) · [training.csv](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metrics/training.csv) · [runtime_sources.json](../../../../../artifacts/runs/grounding/start_branch/pilot/96/metadata/runtime_sources.json) · [semantic_review.json](../../../../../artifacts/runs/grounding/start_branch/pilot/96/validation/semantic_review.json) · [audit.json](../../../../../artifacts/runs/grounding/start_branch/pilot/96/validation/audit.json) · [report.json](../../../../../artifacts/runs/grounding/start_branch/pilot/96/validation/report.json)
