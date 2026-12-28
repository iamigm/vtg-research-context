# Appendix · 질문을 다르게 해석했을 때 나온 답으로 첫 예측의 오류를 찾을 수 있을까?

pilot · 30개 질문

세 데이터셋에서 10개씩 뽑은 질문 30개에서 처음 찾은 장면을 바탕으로 문장의 다른 해석을 만들고 각 해석으로 장면을 다시 찾게 했다. 문장의 뜻을 유지하고 말투만 바꾼 경우도 함께 살폈다.

**서로 다른 해석을 두 개 이상 비교할 수 있었던 질문은 30개 중 하나도 없었다. 여기서는 첫 답을 보여 주고 다른 해석을 쓰게 한 조건만 셌다.** 28개에서는 유효한 해석이 하나였고 두 개에서는 없었다. 따라서 일관성으로 오류를 찾을 수 있는지는 판단할 수 없다. 표의 undefined는 계산할 수 없다는 표시다.

예를 들어 “사람이 들어온다”가 어느 출입 장면을 말하는지 여러 해석을 만들어 각 해석에서 시작과 끝을 예측한다. 각각 다른 뜻으로 풀면 해석 분기(branch), 뜻을 유지하고 표현만 바꾸면 바꿔 쓰기(paraphrase)다. 해석별 예측이 서로 비슷한 정도가 일관성이다. 모두 같은 장면을 잘못 골라도 일관성은 높을 수 있다.

[핵심 보고서](REPORT.md)

## 한 질문에서 유효한 답을 몇 개 얻었나

유효 K 분포에서 0은 평가 가능한 답이 없다는 뜻이고 1은 하나만 남았다는 뜻이다. 답끼리 비교하려면 둘 이상이 필요하다.

유효 여부는 형식·EOS·시간 구간 판정이고 의미의 타당성 판정이 아니다. malformed/truncated generation은 원문에 보존되며 자동으로 성공한 것으로 바꾸지 않는다. 원래 질문과 GT, 모델·입력·응답 hash는 cohort와 query JSON이 원본이다.

| 조건 | 생성 grounding | 유효/invalid | 유효 K 분포 | baseline 유지 | 오류군 C | 정답군 C | 오류군 A |
|---|---|---|---|---|---|---|---|
| conditioned_branches | 30 | 28/2 | {0: 2, 1: 28} | 28 | undefined | undefined | 1.00 |
| conditioned_paraphrases | 52 | 48/4 | {0: 2, 1: 17, 2: 2, 3: 9} | 25 | 0.91 | 0.87 | 0.75 |
| unconditioned_branches | 30 | 28/2 | {0: 2, 1: 28} | 28 | undefined | undefined | 0.94 |


| 조건 | generator status | truncated generator 수 | truncated grounding 수 | timestamp 거부 query 수 | 중복 query 수 |
|---|---|---|---|---|---|
| conditioned_branches | {'valid': 30} | 0 | 0 | 0 | 0 |
| conditioned_paraphrases | {'valid': 29, 'valid_filtered': 1} | 0 | 0 | 0 | 2 |
| unconditioned_branches | {'valid': 30} | 0 | 0 | 0 | 0 |


## 해석 개수가 같은 경우만 짝지은 보조 비교

대상 0 query. 세 arm 모두 K≥2이며 query별 minimum K의 원래 순서 첫 K개만 사용한다. baseline은 동일하다. 이 분석에 추가 추론은 없다.

| 조건 | query 수 | mIoU % (Δpp) [95% CI] | R@.3 % (Δpp) [95% CI] | R@.5 % (Δpp) [95% CI] | R@.7 % (Δpp) [95% CI] |
|---|---|---|---|---|---|
| baseline | 0 | undefined | undefined | undefined | undefined |
| conditioned_branches | 0 | undefined (Δ undefined pp) | undefined (Δ undefined pp) | undefined (Δ undefined pp) | undefined (Δ undefined pp) |
| conditioned_paraphrases | 0 | undefined (Δ undefined pp) | undefined (Δ undefined pp) | undefined (Δ undefined pp) | undefined (Δ undefined pp) |
| unconditioned_branches | 0 | undefined (Δ undefined pp) | undefined (Δ undefined pp) | undefined (Δ undefined pp) | undefined (Δ undefined pp) |

| 조건 | C | C 유효/결측 query | A | U 오류 AUROC | 오류/정답 query |
|---|---|---|---|---|---|
| conditioned_branches | undefined | 0/0 | undefined | undefined | 0/0 |
| conditioned_paraphrases | undefined | 0/0 | undefined | undefined | 0/0 |
| unconditioned_branches | undefined | 0/0 | undefined | undefined | 0/0 |


## Dataset별 결과

### activitynet-timelens

| 조건 | query 수 | mIoU % (Δpp) | R@.3 % (Δpp) | R@.5 % (Δpp) | R@.7 % (Δpp) |
|---|---|---|---|---|---|
| baseline | 10 | 47.68 | 50.00 | 50.00 | 40.00 |
| conditioned_branches | 10 | 47.68 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 40.00 (Δ 0.00 pp) |
| conditioned_paraphrases | 10 | 47.68 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 40.00 (Δ 0.00 pp) |
| unconditioned_branches | 10 | 47.68 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 40.00 (Δ 0.00 pp) |


### charades-timelens

| 조건 | query 수 | mIoU % (Δpp) | R@.3 % (Δpp) | R@.5 % (Δpp) | R@.7 % (Δpp) |
|---|---|---|---|---|---|
| baseline | 10 | 39.96 | 60.00 | 50.00 | 20.00 |
| conditioned_branches | 10 | 39.96 (Δ 0.00 pp) | 60.00 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 20.00 (Δ 0.00 pp) |
| conditioned_paraphrases | 10 | 40.14 (Δ 0.18 pp) | 60.00 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 20.00 (Δ 0.00 pp) |
| unconditioned_branches | 10 | 39.96 (Δ 0.00 pp) | 60.00 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 20.00 (Δ 0.00 pp) |


### qvhighlights-timelens

| 조건 | query 수 | mIoU % (Δpp) | R@.3 % (Δpp) | R@.5 % (Δpp) | R@.7 % (Δpp) |
|---|---|---|---|---|---|
| baseline | 10 | 34.91 | 40.00 | 30.00 | 20.00 |
| conditioned_branches | 10 | 34.91 (Δ 0.00 pp) | 40.00 (Δ 0.00 pp) | 30.00 (Δ 0.00 pp) | 20.00 (Δ 0.00 pp) |
| conditioned_paraphrases | 10 | 32.14 (Δ -2.78 pp) | 40.00 (Δ 0.00 pp) | 30.00 (Δ 0.00 pp) | 20.00 (Δ 0.00 pp) |
| unconditioned_branches | 10 | 34.91 (Δ 0.00 pp) | 40.00 (Δ 0.00 pp) | 30.00 (Δ 0.00 pp) | 20.00 (Δ 0.00 pp) |


## 영상 길이별 결과

빈 칸은 n=0, 작은 칸은 1≤n<5. 분모는 해당 칸의 완료 query다. strata의 영상 길이와 GT 비율은 고정 cohort의 duration을 사용하고 prediction 유효 범위 검증은 실제 decoded input duration을 사용한다.

| 구간 | query 수 | 표본 | 조건 | mIoU % (Δpp) | R@.3 % (Δpp) | R@.5 % (Δpp) | R@.7 % (Δpp) |
|---|---|---|---|---|---|---|---|
| [0,30) | 4 | 작은 칸 | baseline | 38.83 | 50.00 | 50.00 | 25.00 |
| [0,30) | 4 | 작은 칸 | conditioned_branches | 38.83 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 25.00 (Δ 0.00 pp) |
| [0,30) | 4 | 작은 칸 | conditioned_paraphrases | 39.29 (Δ 0.45 pp) | 50.00 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 25.00 (Δ 0.00 pp) |
| [0,30) | 4 | 작은 칸 | unconditioned_branches | 38.83 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 25.00 (Δ 0.00 pp) |
| [30,60) | 16 |  | baseline | 45.07 | 56.25 | 50.00 | 31.25 |
| [30,60) | 16 |  | conditioned_branches | 45.07 (Δ 0.00 pp) | 56.25 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 31.25 (Δ 0.00 pp) |
| [30,60) | 16 |  | conditioned_paraphrases | 45.07 (Δ 0.00 pp) | 56.25 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 31.25 (Δ 0.00 pp) |
| [30,60) | 16 |  | unconditioned_branches | 45.07 (Δ 0.00 pp) | 56.25 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 31.25 (Δ 0.00 pp) |
| [60,120) | 0 | 빈 칸 | baseline | undefined | undefined | undefined | undefined |
| [60,120) | 0 | 빈 칸 | conditioned_branches | undefined | undefined | undefined | undefined |
| [60,120) | 0 | 빈 칸 | conditioned_paraphrases | undefined | undefined | undefined | undefined |
| [60,120) | 0 | 빈 칸 | unconditioned_branches | undefined | undefined | undefined | undefined |
| [120,180) | 10 |  | baseline | 34.91 | 40.00 | 30.00 | 20.00 |
| [120,180) | 10 |  | conditioned_branches | 34.91 (Δ 0.00 pp) | 40.00 (Δ 0.00 pp) | 30.00 (Δ 0.00 pp) | 20.00 (Δ 0.00 pp) |
| [120,180) | 10 |  | conditioned_paraphrases | 32.14 (Δ -2.78 pp) | 40.00 (Δ 0.00 pp) | 30.00 (Δ 0.00 pp) | 20.00 (Δ 0.00 pp) |
| [120,180) | 10 |  | unconditioned_branches | 34.91 (Δ 0.00 pp) | 40.00 (Δ 0.00 pp) | 30.00 (Δ 0.00 pp) | 20.00 (Δ 0.00 pp) |
| [180,∞) | 0 | 빈 칸 | baseline | undefined | undefined | undefined | undefined |
| [180,∞) | 0 | 빈 칸 | conditioned_branches | undefined | undefined | undefined | undefined |
| [180,∞) | 0 | 빈 칸 | conditioned_paraphrases | undefined | undefined | undefined | undefined |
| [180,∞) | 0 | 빈 칸 | unconditioned_branches | undefined | undefined | undefined | undefined |


## GT/영상 길이 비율별 결과

빈 칸은 n=0, 작은 칸은 1≤n<5. 분모는 해당 칸의 완료 query다. strata의 영상 길이와 GT 비율은 고정 cohort의 duration을 사용하고 prediction 유효 범위 검증은 실제 decoded input duration을 사용한다.

| 구간 | query 수 | 표본 | 조건 | mIoU % (Δpp) | R@.3 % (Δpp) | R@.5 % (Δpp) | R@.7 % (Δpp) |
|---|---|---|---|---|---|---|---|
| [0,.05) | 7 |  | baseline | 9.13 | 0.00 | 0.00 | 0.00 |
| [0,.05) | 7 |  | conditioned_branches | 9.13 (Δ 0.00 pp) | 0.00 (Δ 0.00 pp) | 0.00 (Δ 0.00 pp) | 0.00 (Δ 0.00 pp) |
| [0,.05) | 7 |  | conditioned_paraphrases | 9.13 (Δ 0.00 pp) | 0.00 (Δ 0.00 pp) | 0.00 (Δ 0.00 pp) | 0.00 (Δ 0.00 pp) |
| [0,.05) | 7 |  | unconditioned_branches | 9.13 (Δ 0.00 pp) | 0.00 (Δ 0.00 pp) | 0.00 (Δ 0.00 pp) | 0.00 (Δ 0.00 pp) |
| [.05,.10) | 7 |  | baseline | 54.41 | 71.43 | 57.14 | 42.86 |
| [.05,.10) | 7 |  | conditioned_branches | 54.41 (Δ 0.00 pp) | 71.43 (Δ 0.00 pp) | 57.14 (Δ 0.00 pp) | 42.86 (Δ 0.00 pp) |
| [.05,.10) | 7 |  | conditioned_paraphrases | 54.41 (Δ 0.00 pp) | 71.43 (Δ 0.00 pp) | 57.14 (Δ 0.00 pp) | 42.86 (Δ 0.00 pp) |
| [.05,.10) | 7 |  | unconditioned_branches | 54.41 (Δ 0.00 pp) | 71.43 (Δ 0.00 pp) | 57.14 (Δ 0.00 pp) | 42.86 (Δ 0.00 pp) |
| [.10,.20) | 6 |  | baseline | 40.34 | 50.00 | 50.00 | 16.67 |
| [.10,.20) | 6 |  | conditioned_branches | 40.34 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 16.67 (Δ 0.00 pp) |
| [.10,.20) | 6 |  | conditioned_paraphrases | 35.71 (Δ -4.63 pp) | 50.00 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 16.67 (Δ 0.00 pp) |
| [.10,.20) | 6 |  | unconditioned_branches | 40.34 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 50.00 (Δ 0.00 pp) | 16.67 (Δ 0.00 pp) |
| [.20,.40) | 3 | 작은 칸 | baseline | 53.08 | 100.00 | 66.67 | 0.00 |
| [.20,.40) | 3 | 작은 칸 | conditioned_branches | 53.08 (Δ 0.00 pp) | 100.00 (Δ 0.00 pp) | 66.67 (Δ 0.00 pp) | 0.00 (Δ 0.00 pp) |
| [.20,.40) | 3 | 작은 칸 | conditioned_paraphrases | 53.69 (Δ 0.61 pp) | 100.00 (Δ 0.00 pp) | 66.67 (Δ 0.00 pp) | 0.00 (Δ 0.00 pp) |
| [.20,.40) | 3 | 작은 칸 | unconditioned_branches | 53.08 (Δ 0.00 pp) | 100.00 (Δ 0.00 pp) | 66.67 (Δ 0.00 pp) | 0.00 (Δ 0.00 pp) |
| [.40,1] | 7 |  | baseline | 54.22 | 57.14 | 57.14 | 57.14 |
| [.40,1] | 7 |  | conditioned_branches | 54.22 (Δ 0.00 pp) | 57.14 (Δ 0.00 pp) | 57.14 (Δ 0.00 pp) | 57.14 (Δ 0.00 pp) |
| [.40,1] | 7 |  | conditioned_paraphrases | 54.22 (Δ 0.00 pp) | 57.14 (Δ 0.00 pp) | 57.14 (Δ 0.00 pp) | 57.14 (Δ 0.00 pp) |
| [.40,1] | 7 |  | unconditioned_branches | 54.22 (Δ 0.00 pp) | 57.14 (Δ 0.00 pp) | 57.14 (Δ 0.00 pp) | 57.14 (Δ 0.00 pp) |


## 영상 길이 × GT 비율 교차표

셀은 `n: baseline % → 조건 % (Δpp)`다. n<5는 작은 칸이며 반복 응답을 query 수로 세지 않는다.

### mIoU

#### conditioned_branches

| 영상 길이(s)/GT 비율 | [0,.05) | [.05,.10) | [.10,.20) | [.20,.40) | [.40,1] |
|---|---|---|---|---|---|
| [0,30) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=0 빈 칸 | n=1 작은 칸: 58.18 → 58.18 (0.00 pp) | n=1 작은 칸: 97.14 → 97.14 (0.00 pp) |
| [30,60) | n=3 작은 칸: 11.36 → 11.36 (0.00 pp) | n=5: 58.17 → 58.17 (0.00 pp) | n=3 작은 칸: 40.83 → 40.83 (0.00 pp) | n=0 빈 칸 | n=5: 54.73 → 54.73 (0.00 pp) |
| [60,120) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |
| [120,180) | n=3 작은 칸: 9.95 → 9.95 (0.00 pp) | n=1 작은 칸: 90.00 → 90.00 (0.00 pp) | n=3 작은 칸: 39.84 → 39.84 (0.00 pp) | n=2 작은 칸: 50.53 → 50.53 (0.00 pp) | n=1 작은 칸: 8.70 → 8.70 (0.00 pp) |
| [180,∞) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |


#### conditioned_paraphrases

| 영상 길이(s)/GT 비율 | [0,.05) | [.05,.10) | [.10,.20) | [.20,.40) | [.40,1] |
|---|---|---|---|---|---|
| [0,30) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=0 빈 칸 | n=1 작은 칸: 58.18 → 60.00 (1.82 pp) | n=1 작은 칸: 97.14 → 97.14 (0.00 pp) |
| [30,60) | n=3 작은 칸: 11.36 → 11.36 (0.00 pp) | n=5: 58.17 → 58.17 (0.00 pp) | n=3 작은 칸: 40.83 → 40.83 (0.00 pp) | n=0 빈 칸 | n=5: 54.73 → 54.73 (0.00 pp) |
| [60,120) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |
| [120,180) | n=3 작은 칸: 9.95 → 9.95 (0.00 pp) | n=1 작은 칸: 90.00 → 90.00 (0.00 pp) | n=3 작은 칸: 39.84 → 30.58 (-9.26 pp) | n=2 작은 칸: 50.53 → 50.53 (0.00 pp) | n=1 작은 칸: 8.70 → 8.70 (0.00 pp) |
| [180,∞) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |


#### unconditioned_branches

| 영상 길이(s)/GT 비율 | [0,.05) | [.05,.10) | [.10,.20) | [.20,.40) | [.40,1] |
|---|---|---|---|---|---|
| [0,30) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=0 빈 칸 | n=1 작은 칸: 58.18 → 58.18 (0.00 pp) | n=1 작은 칸: 97.14 → 97.14 (0.00 pp) |
| [30,60) | n=3 작은 칸: 11.36 → 11.36 (0.00 pp) | n=5: 58.17 → 58.17 (0.00 pp) | n=3 작은 칸: 40.83 → 40.83 (0.00 pp) | n=0 빈 칸 | n=5: 54.73 → 54.73 (0.00 pp) |
| [60,120) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |
| [120,180) | n=3 작은 칸: 9.95 → 9.95 (0.00 pp) | n=1 작은 칸: 90.00 → 90.00 (0.00 pp) | n=3 작은 칸: 39.84 → 39.84 (0.00 pp) | n=2 작은 칸: 50.53 → 50.53 (0.00 pp) | n=1 작은 칸: 8.70 → 8.70 (0.00 pp) |
| [180,∞) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |


### R@.3

#### conditioned_branches

| 영상 길이(s)/GT 비율 | [0,.05) | [.05,.10) | [.10,.20) | [.20,.40) | [.40,1] |
|---|---|---|---|---|---|
| [0,30) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=0 빈 칸 | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) |
| [30,60) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=5: 80.00 → 80.00 (0.00 pp) | n=3 작은 칸: 66.67 → 66.67 (0.00 pp) | n=0 빈 칸 | n=5: 60.00 → 60.00 (0.00 pp) |
| [60,120) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |
| [120,180) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) | n=3 작은 칸: 33.33 → 33.33 (0.00 pp) | n=2 작은 칸: 100.00 → 100.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) |
| [180,∞) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |


#### conditioned_paraphrases

| 영상 길이(s)/GT 비율 | [0,.05) | [.05,.10) | [.10,.20) | [.20,.40) | [.40,1] |
|---|---|---|---|---|---|
| [0,30) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=0 빈 칸 | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) |
| [30,60) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=5: 80.00 → 80.00 (0.00 pp) | n=3 작은 칸: 66.67 → 66.67 (0.00 pp) | n=0 빈 칸 | n=5: 60.00 → 60.00 (0.00 pp) |
| [60,120) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |
| [120,180) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) | n=3 작은 칸: 33.33 → 33.33 (0.00 pp) | n=2 작은 칸: 100.00 → 100.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) |
| [180,∞) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |


#### unconditioned_branches

| 영상 길이(s)/GT 비율 | [0,.05) | [.05,.10) | [.10,.20) | [.20,.40) | [.40,1] |
|---|---|---|---|---|---|
| [0,30) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=0 빈 칸 | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) |
| [30,60) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=5: 80.00 → 80.00 (0.00 pp) | n=3 작은 칸: 66.67 → 66.67 (0.00 pp) | n=0 빈 칸 | n=5: 60.00 → 60.00 (0.00 pp) |
| [60,120) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |
| [120,180) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) | n=3 작은 칸: 33.33 → 33.33 (0.00 pp) | n=2 작은 칸: 100.00 → 100.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) |
| [180,∞) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |


### R@.5

#### conditioned_branches

| 영상 길이(s)/GT 비율 | [0,.05) | [.05,.10) | [.10,.20) | [.20,.40) | [.40,1] |
|---|---|---|---|---|---|
| [0,30) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=0 빈 칸 | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) |
| [30,60) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=5: 60.00 → 60.00 (0.00 pp) | n=3 작은 칸: 66.67 → 66.67 (0.00 pp) | n=0 빈 칸 | n=5: 60.00 → 60.00 (0.00 pp) |
| [60,120) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |
| [120,180) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) | n=3 작은 칸: 33.33 → 33.33 (0.00 pp) | n=2 작은 칸: 50.00 → 50.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) |
| [180,∞) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |


#### conditioned_paraphrases

| 영상 길이(s)/GT 비율 | [0,.05) | [.05,.10) | [.10,.20) | [.20,.40) | [.40,1] |
|---|---|---|---|---|---|
| [0,30) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=0 빈 칸 | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) |
| [30,60) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=5: 60.00 → 60.00 (0.00 pp) | n=3 작은 칸: 66.67 → 66.67 (0.00 pp) | n=0 빈 칸 | n=5: 60.00 → 60.00 (0.00 pp) |
| [60,120) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |
| [120,180) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) | n=3 작은 칸: 33.33 → 33.33 (0.00 pp) | n=2 작은 칸: 50.00 → 50.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) |
| [180,∞) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |


#### unconditioned_branches

| 영상 길이(s)/GT 비율 | [0,.05) | [.05,.10) | [.10,.20) | [.20,.40) | [.40,1] |
|---|---|---|---|---|---|
| [0,30) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=0 빈 칸 | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) |
| [30,60) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=5: 60.00 → 60.00 (0.00 pp) | n=3 작은 칸: 66.67 → 66.67 (0.00 pp) | n=0 빈 칸 | n=5: 60.00 → 60.00 (0.00 pp) |
| [60,120) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |
| [120,180) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) | n=3 작은 칸: 33.33 → 33.33 (0.00 pp) | n=2 작은 칸: 50.00 → 50.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) |
| [180,∞) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |


### R@.7

#### conditioned_branches

| 영상 길이(s)/GT 비율 | [0,.05) | [.05,.10) | [.10,.20) | [.20,.40) | [.40,1] |
|---|---|---|---|---|---|
| [0,30) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=0 빈 칸 | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) |
| [30,60) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=5: 40.00 → 40.00 (0.00 pp) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=0 빈 칸 | n=5: 60.00 → 60.00 (0.00 pp) |
| [60,120) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |
| [120,180) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) | n=3 작은 칸: 33.33 → 33.33 (0.00 pp) | n=2 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) |
| [180,∞) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |


#### conditioned_paraphrases

| 영상 길이(s)/GT 비율 | [0,.05) | [.05,.10) | [.10,.20) | [.20,.40) | [.40,1] |
|---|---|---|---|---|---|
| [0,30) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=0 빈 칸 | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) |
| [30,60) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=5: 40.00 → 40.00 (0.00 pp) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=0 빈 칸 | n=5: 60.00 → 60.00 (0.00 pp) |
| [60,120) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |
| [120,180) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) | n=3 작은 칸: 33.33 → 33.33 (0.00 pp) | n=2 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) |
| [180,∞) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |


#### unconditioned_branches

| 영상 길이(s)/GT 비율 | [0,.05) | [.05,.10) | [.10,.20) | [.20,.40) | [.40,1] |
|---|---|---|---|---|---|
| [0,30) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=0 빈 칸 | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) |
| [30,60) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=5: 40.00 → 40.00 (0.00 pp) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=0 빈 칸 | n=5: 60.00 → 60.00 (0.00 pp) |
| [60,120) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |
| [120,180) | n=3 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 100.00 → 100.00 (0.00 pp) | n=3 작은 칸: 33.33 → 33.33 (0.00 pp) | n=2 작은 칸: 0.00 → 0.00 (0.00 pp) | n=1 작은 칸: 0.00 → 0.00 (0.00 pp) |
| [180,∞) | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 | n=0 빈 칸 |


## Query별 원자료와 의미 audit

숫자 timestamp 유출의 기계적 검사와 의미 audit은 다르다. 원문에 없던 인물·객체·순서·event phase를 추가했는지, 같은 뜻의 paraphrase를 다른 의미로 잘못 분류했는지는 사람이 검토해야 한다.

### charades-timelens_00027

원본 query: A man is taking some medicine

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00027.json) · SHA-256 `b0fcb00a93c2e3e4819774f8b1130e4be9882839c26832003edae9b79a1d7945` · baseline IoU 0.50.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | A man is taking some medicine | [25.0, 35.0] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | A man is taking medicine from a table | [25.0, 35.0] | baseline | 0.67 | 0.83 |
| conditioned_paraphrases | 1 | The man is consuming medicine while standing near the table | [25.0, 35.0] | baseline | 0.67 | 0.83 |
| conditioned_paraphrases | 2 | The man is taking a pill from the table | [25.0, 30.0] | baseline | 0.67 | 0.83 |
| unconditioned_branches | 0 | A man is taking some medicine | [25.0, 35.0] | baseline | undefined | 1.00 |


### charades-timelens_00103

원본 query: A person took out a broom

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00103.json) · SHA-256 `d3dda8b840fc4fdb26b41bd30aef558a688082f24dea54bbc6a1484180a8ab72` · baseline IoU 0.09.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | A person took out a broom | [28.0, 39.0] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | A person retrieves a broom from a location in the room | [27.7, 39.0] | baseline | undefined | 0.97 |
| unconditioned_branches | 0 | A person took out a broom | [28.0, 39.0] | baseline | undefined | 1.00 |


### charades-timelens_00109

원본 query: A woman puts a cup on the bathroom counter

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00109.json) · SHA-256 `9136061c4afedaf42f9ec06080380c858e92a9ad79092afdf2dcf3281944bd72` · baseline IoU 0.00.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | A woman puts a cup on the bathroom counter | [0.0, 4.0] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | A woman places a cup on the bathroom counter | [0.0, 4.0] | baseline | undefined | 1.00 |
| unconditioned_branches | 0 | A woman puts a cup on the bathroom counter | [0.0, 4.0] | baseline | undefined | 1.00 |


### charades-timelens_00123

원본 query: the person takes a paper towel from the table

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00123.json) · SHA-256 `df231793c07e00815fd49acd1928d3824458bb2090f3354abcac10607571f17e` · baseline IoU 0.00.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | the person takes a paper towel from the table | [20.7, 24.3] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | the person picks up a paper towel from the table | [20.7, 24.0] | baseline | undefined | 0.92 |
| unconditioned_branches | 0 | the person takes a paper towel from the table | [20.7, 24.3] | baseline | undefined | 1.00 |


### charades-timelens_00131

원본 query: person puts the books down

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00131.json) · SHA-256 `93cce68bf6d0a9e4e3deec14d4f51548c3b5dffa421ba2fd72a9cf2322711d2d` · baseline IoU 0.40.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | person puts the books down | [0.0, 5.0] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | person places the books on the table | [0.0, 5.0] | baseline | 1.00 | 1.00 |
| conditioned_paraphrases | 1 | person sets the books down | [0.0, 5.0] | baseline | 1.00 | 1.00 |
| conditioned_paraphrases | 2 | person puts the books on the table | [0.0, 5.0] | baseline | 1.00 | 1.00 |
| unconditioned_branches | 0 | person puts the books down | [0.0, 5.0] | baseline | undefined | 1.00 |


### charades-timelens_00178

원본 query: A person picks up a glass of water from the stairs

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00178.json) · SHA-256 `bc4e642aa1a5686b94b1989414ffa10069af64bd2fb485fbfa5fc6db97f7d619` · baseline IoU 0.00.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | A person picks up a glass of water from the stairs | [0.0, 3.7] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | A person picks up a glass of water from the stairs | [0.0, 3.7] | baseline | undefined | 1.00 |
| unconditioned_branches | 0 | A person picks up a glass of water from the stairs | [0.0, 3.7] | baseline | undefined | 1.00 |


### charades-timelens_00188

원본 query: A person holding a broom

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00188.json) · SHA-256 `df009b2b2227b18d173445e600d672260256bb8ba3225ea03187be4053866731` · baseline IoU 0.75.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | A person holding a broom | [0.0, 30.5] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | A person holding a broom | [0.0, 30.5] | baseline | undefined | 1.00 |
| unconditioned_branches | 0 | A person holding a broom | [0.0, 30.5] | baseline | undefined | 1.00 |


### charades-timelens_00285

원본 query: person take a drink from the cup

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00285.json) · SHA-256 `0db620959c6946ba7fccd0d0b04926cfaf7ae40b85e0e14fb14de79b6191dddc` · baseline IoU 0.70.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | person take a drink from the cup | [15.7, 20.0] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | person drinks from the cup | [16.0, 20.0] | baseline | undefined | 0.93 |
| unconditioned_branches | 0 | person take a drink from the cup | [15.7, 20.0] | baseline | undefined | 1.00 |


### charades-timelens_00293

원본 query: A person sat on the chair

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00293.json) · SHA-256 `04f74d22a81eb7a56c9a3cdf6d2e9f19fec92c82f39dec8e0fdcfc84dccbae6b` · baseline IoU 0.58.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | A person sat on the chair | [17.8, 21.5] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | A person sits on the chair | [17.7, 21.5] | branch_0 | 0.95 | 0.96 |
| conditioned_paraphrases | 1 | The person is seated on the chair | [18.0, 21.5] | branch_0 | 0.95 | 0.96 |
| conditioned_paraphrases | 2 | The person sits down on the chair | [17.7, 21.5] | branch_0 | 0.95 | 0.96 |
| unconditioned_branches | 0 | A person sat on the chair | [17.8, 21.5] | baseline | undefined | 1.00 |


### charades-timelens_00323

원본 query: the person is seated in a chair

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/charades-timelens_00323.json) · SHA-256 `b9f690aecba29ab67eae9c7a3f85a0da6c0add3c111e329b2baa11233ffe393d` · baseline IoU 0.97.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | The person is seated in a chair. | [0.0, 17.5] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | The person is sitting in a chair. | [0.0, 17.5] | baseline | 1.00 | 1.00 |
| conditioned_paraphrases | 1 | The individual is seated in a chair. | [0.0, 17.5] | baseline | 1.00 | 1.00 |
| conditioned_paraphrases | 2 | The person is positioned in a chair. | [0.0, 17.5] | baseline | 1.00 | 1.00 |
| unconditioned_branches | 0 | the person is seated in a chair | [0.0, 17.5] | baseline | undefined | 1.00 |


### activitynet-timelens_00054

원본 query: A person mops the floor while a dog chase the mop

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00054.json) · SHA-256 `6ea59a172bc8626de468adb0097bcf3ef2fa270b7135f7bc8dcc191d00024575` · baseline IoU 0.99.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | A person mops the floor while a dog chases the mop | [0.0, 53.5] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | A person is mopping the floor while a dog chases the mop. | [0.0, 53.5] | baseline | 1.00 | 1.00 |
| conditioned_paraphrases | 1 | While someone mops the floor, a dog runs after the mop. | [0.0, 53.5] | baseline | 1.00 | 1.00 |
| unconditioned_branches | 0 | A person mops the floor while a dog chase the mop | [0.0, 53.5] | baseline | undefined | 1.00 |


### activitynet-timelens_00205

원본 query: Kevin reaches into an envelope and pulls something out

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00205.json) · SHA-256 `db52e8fb79814520eb4ef40c9ad5b2480f32fa60bc5162aab5668609a0a434c1` · baseline IoU 0.25.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | Kevin reaches into an envelope and pulls something out | [9.0, 13.0] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | Kevin takes something from an envelope | [9.0, 13.0] | baseline | 1.00 | 1.00 |
| conditioned_paraphrases | 1 | Kevin pulls an item from an envelope | [9.0, 13.0] | baseline | 1.00 | 1.00 |
| conditioned_paraphrases | 2 | Kevin retrieves something from an envelope | [9.0, 13.0] | baseline | 1.00 | 1.00 |
| unconditioned_branches | 0 | Kevin reaches into an envelope and pulls something out | [9.0, 13.0] | baseline | undefined | 1.00 |


### activitynet-timelens_00218

원본 query: They are having a bicycle race

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00218.json) · SHA-256 `6094fd897593359f4589e20e56a5b79f061526d620aa52fb9bbbb1ccf07dd9c7` · baseline IoU 0.00.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | They are having a bicycle race | None | None | undefined | undefined |
| conditioned_paraphrases | 0 | They are having a bicycle race | None | None | undefined | undefined |
| unconditioned_branches | 0 | They are having a bicycle race | None | None | undefined | undefined |


### activitynet-timelens_00245

원본 query: The woman continues painting and smiling to the camera

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00245.json) · SHA-256 `b87660778dfb0a79d15486db51cb15b4a356f6dbd2434c81b055cc08d72179df` · baseline IoU 1.00.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | The woman continues painting and smiling to the camera | [43.0, 46.0] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | The woman keeps painting and smiles at the camera | [43.0, 46.0] | baseline | 1.00 | 1.00 |
| conditioned_paraphrases | 1 | The woman continues painting while smiling toward the camera | [43.0, 46.0] | baseline | 1.00 | 1.00 |
| conditioned_paraphrases | 2 | The woman paints and then smiles at the camera | [43.0, 46.0] | baseline | 1.00 | 1.00 |
| unconditioned_branches | 0 | The woman continues painting and smiling to the camera | [43.0, 46.0] | baseline | undefined | 1.00 |


### activitynet-timelens_00261

원본 query: The screen goes black and we see the website address

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00261.json) · SHA-256 `3e4ee59a55ae8cde00b030a31c30a9aa1c88dd1aec46dad745ee02fe745a1d9b` · baseline IoU 0.81.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | The screen goes black and we see the website address | [52.8, 56.5] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | The screen turns black and displays the website address | [53.0, 56.0] | baseline | 0.87 | 0.94 |
| conditioned_paraphrases | 1 | The screen goes black, and the website address appears on it | [52.8, 56.5] | baseline | 0.87 | 0.94 |
| conditioned_paraphrases | 2 | The screen turns black, and we see the website address | [52.8, 56.5] | baseline | 0.87 | 0.94 |
| unconditioned_branches | 0 | The screen goes black and we see the website address | [52.8, 56.5] | baseline | undefined | 1.00 |


### activitynet-timelens_00263

원본 query: She swings a ball on a chain around her several times

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00263.json) · SHA-256 `406c3e04150e0d6a4a818f4b810fb09b80d5d16e7efbb7196e6b96bb959016e7` · baseline IoU 0.00.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | She swings a ball on a chain around her several times | [2.0, 10.0] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | She swings a ball on a chain around her several times | [2.0, 10.0] | baseline | undefined | 1.00 |
| unconditioned_branches | 0 | She swings a ball on a chain around her several times | [2.0, 10.0] | baseline | undefined | 1.00 |


### activitynet-timelens_00356

원본 query: People are riding camels in the desert

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00356.json) · SHA-256 `591705f322d4fe90bc080a26fb29519623184840407313f33cdaf8b81d2ffe55` · baseline IoU 0.99.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | People are riding camels in the desert | [0.0, 37.3] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | People are riding camels in the desert | [0.0, 37.3] | baseline | undefined | 1.00 |
| unconditioned_branches | 0 | People are riding camels in the desert | [0.0, 37.3] | baseline | undefined | 1.00 |


### activitynet-timelens_00376

원본 query: The black-haired woman is grinning

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00376.json) · SHA-256 `dd82b0c083a3468d0cba836bb2e0929ab1a9f5493f67127d9316ca7070daed06` · baseline IoU 0.62.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | The black-haired woman is grinning while ironing clothes. | [0.0, 14.0] | baseline | undefined | 0.57 |
| conditioned_paraphrases | 0 | The black-haired woman is smiling | [5.0, 13.0] | baseline | 0.57 | 0.79 |
| conditioned_paraphrases | 1 | The black-haired woman is grinning while ironing | [0.0, 14.0] | baseline | 0.57 | 0.79 |
| unconditioned_branches | 0 | The black-haired woman is grinning while ironing | [0.0, 14.0] | baseline | undefined | 0.57 |


### activitynet-timelens_00386

원본 query: The person holding the rattle starts shaking it

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00386.json) · SHA-256 `01059fceba9f33fa9a6164036753dbdfd4c3dd9be787fb741c0074ce9a4e54bd` · baseline IoU 0.10.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | The person holding the rattle starts shaking it | [37.0, 40.0] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | The individual with the rattle begins to shake it | [37.0, 40.0] | baseline | undefined | 1.00 |
| unconditioned_branches | 0 | The person holding the rattle starts shaking it | [37.0, 40.0] | baseline | undefined | 1.00 |


### activitynet-timelens_00459

원본 query: The boy pointed at the bottle with his finger

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/activitynet-timelens_00459.json) · SHA-256 `0477f32e159e53700e461d08191bd9bf06fb151484162d71622c7bab0a5a3881` · baseline IoU 0.00.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | The boy pointed at the bottle with his finger | [18.7, 22.0] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | The boy indicates the bottle with his finger | [47.0, 50.0] | baseline | undefined | 0.00 |
| unconditioned_branches | 0 | The boy pointed at the bottle with his finger | [18.7, 22.0] | baseline | undefined | 1.00 |


### qvhighlights-timelens_00014

원본 query: A woman wearing glasses eating something at a street market

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00014.json) · SHA-256 `cdacb0df6ba6e2273098a8b3996e670233e327b39af3ecccf3e618287fa04bb9` · baseline IoU 0.00.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | A woman wearing glasses eating something at a street market | [28.7, 31.5] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | A woman with glasses is seen eating food at a street market | [28.3, 32.0] | branch_2 | 0.64 | 0.70 |
| conditioned_paraphrases | 1 | A woman wearing glasses eats something while at a street market | [30.0, 32.0] | branch_2 | 0.64 | 0.70 |
| conditioned_paraphrases | 2 | A woman in glasses is eating food in a street market setting | [28.7, 31.8] | branch_2 | 0.64 | 0.70 |
| unconditioned_branches | 0 | A woman wearing glasses eating a fruit at a street market | [30.0, 61.8] | baseline | undefined | 0.05 |


### qvhighlights-timelens_00052

원본 query: Man in black holds a bouquet next to a purple wall

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00052.json) · SHA-256 `fb06fea1c381c20fc7566a2209a82fd0ee660ca3885614bda7f1f6e0ff4219ff` · baseline IoU 0.63.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | Man in black holds a bouquet next to a purple wall | [0.0, 22.8] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | A man dressed in black is holding a bouquet of flowers while standing beside a purple wall. | [0.0, 22.8] | baseline | undefined | 1.00 |
| unconditioned_branches | 0 | Man in black holds a bouquet next to a purple wall | [0.0, 22.8] | baseline | undefined | 1.00 |


### qvhighlights-timelens_00055

원본 query: The man took the bottle from the woman’s hand and screwed the cap on

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00055.json) · SHA-256 `595144b0f409d72aaae511067d99beb10e64f1ddcfd0975771e5673323bf43d6` · baseline IoU 0.00.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | The man took the bottle from the woman’s hand and screwed the cap on | [143.0, 146.0] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | The man takes the bottle from the woman's hand and tightens the cap. | [143.0, 145.0] | baseline | undefined | 0.67 |
| unconditioned_branches | 0 | The man took the bottle from the woman’s hand and screwed the cap on | [143.0, 146.0] | baseline | undefined | 1.00 |


### qvhighlights-timelens_00062

원본 query: A man films himself while standing in front of a beach

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00062.json) · SHA-256 `48aad5f10442b91cd9e9637b99f76fda7082b68684ca066fa3fc50cdaaed3b16` · baseline IoU 0.38.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | A man films himself while standing in front of a beach | [90.0, 123.0] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | A man films himself while standing in front of a beach | [90.0, 123.0] | baseline | undefined | 1.00 |
| unconditioned_branches | 0 | A man films himself while standing in front of a beach | [90.0, 123.0] | baseline | undefined | 1.00 |


### qvhighlights-timelens_00066

원본 query: a young woman dances in defferent outfits

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00066.json) · SHA-256 `1b78808b8871c7a9d04f88b483b6cca974bdf5dd130cfe24d660f889bd0431ec` · baseline IoU 0.09.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | A young woman dances in a green shirt and yellow hat. | [15.0, 23.0] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | A young woman dances in various outfits. | [15.0, 108.0] | baseline | undefined | 0.09 |
| unconditioned_branches | 0 | a young woman dances in different outfits | [15.0, 23.0] | baseline | undefined | 1.00 |


### qvhighlights-timelens_00089

원본 query: A group of people pose for group photos

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00089.json) · SHA-256 `55c03ea622fab15148cd23f847ebfabdca0ba5a09ad56662b2d4cc0f55d4ba24` · baseline IoU 0.30.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | A group of people pose for group photos | [33.3, 36.0] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | A group of people stand together for a group photo | None | baseline | undefined | 0.93 |
| conditioned_paraphrases | 1 | The group poses for a group photo together | [33.5, 36.0] | baseline | undefined | 0.93 |
| conditioned_paraphrases | 2 | A group of people pose for a group photo in a line | None | baseline | undefined | 0.93 |
| unconditioned_branches | 0 | A group of people pose for group photos | [33.3, 36.0] | baseline | undefined | 1.00 |


### qvhighlights-timelens_00094

원본 query: Liverpool player is interviewed next to a logo wall

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00094.json) · SHA-256 `f856e2f17b0ebac3e5eaa90d35c9e594eb3fbdca949919be88c109ee8aec35da` · baseline IoU 0.28.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | Liverpool player is interviewed next to a logo wall | [79.0, 102.0] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | Liverpool player is interviewed beside a wall with logos | [1.0, 10.0] | branch_0 | 1.00 | 0.00 |
| conditioned_paraphrases | 1 | Interview of Liverpool player occurs next to a logo-covered wall | [1.0, 10.0] | branch_0 | 1.00 | 0.00 |
| conditioned_paraphrases | 2 | Liverpool player is being interviewed in front of a wall displaying logos | [1.0, 10.0] | branch_0 | 1.00 | 0.00 |
| unconditioned_branches | 0 | Liverpool player is interviewed next to a logo wall | [79.0, 102.0] | baseline | undefined | 1.00 |


### qvhighlights-timelens_00115

원본 query: A woman in a pink swimsuit is taking a selfie in the swimming pool

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00115.json) · SHA-256 `71f6bf3eb833138dd4d66111a1890329238aa16a0e21b9434cbe1e2d1ff4f98d` · baseline IoU 0.92.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | A woman in a pink swimsuit is taking a selfie in the swimming pool | [124.0, 145.8] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | A woman wearing a pink swimsuit is capturing a selfie while in the swimming pool. | [124.0, 145.8] | baseline | undefined | 1.00 |
| unconditioned_branches | 0 | A woman in a pink swimsuit is taking a selfie in the swimming pool | [124.0, 145.8] | baseline | undefined | 1.00 |


### qvhighlights-timelens_00143

원본 query: A toddler is sitting in his car seat

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00143.json) · SHA-256 `7920a6760df0b8dcd207b50f30f3944611c49fe8f0f878e75f7828e9ec8bdcf1` · baseline IoU 0.90.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | A toddler is sitting in his car seat | [110.0, 120.0] | baseline | undefined | 1.00 |
| conditioned_paraphrases | 0 | A toddler is seated in a car seat | [110.0, 120.0] | baseline | undefined | 1.00 |
| unconditioned_branches | 0 | A toddler is sitting in his car seat | [110.0, 120.0] | baseline | undefined | 1.00 |


### qvhighlights-timelens_00147

원본 query: A teacher giving a lecture to a group of children

[응답 원자료](../../../../../artifacts/runs/query/semantic_branch_consistency/pilot/30/responses/qvhighlights-timelens_00147.json) · SHA-256 `c78c728b06eb7f8a1e180569f492b4925d849d02b1421bb166508e3a59a03f7a` · baseline IoU 0.00.

| 조건 | branch | 생성 query | prediction(s) | 선택 | C | A |
|---|---|---|---|---|---|---|
| conditioned_branches | 0 | A teacher giving a lecture to a group of children | None | None | undefined | undefined |
| conditioned_paraphrases | 0 | A teacher is teaching a group of children in a classroom setting. | None | None | undefined | undefined |
| unconditioned_branches | 0 | A teacher giving a lecture to a group of children | None | None | undefined | undefined |

