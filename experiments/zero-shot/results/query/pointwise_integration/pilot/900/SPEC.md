# Pointwise integration · Zero-shot · pilot 900 query

Qwen3-VL-8B-Instruct로 문장 속 사건의 시작과 끝을 찾는다. 1차 Direct span generation(A)은 영상과 query에서 바로 span을 생성한다. Frame-level classification에서는 영상 전체와 시각을 주는 B(full-video context), 한 장을 주는 C-single(single-frame context), 앞뒤 ±0.5초의 3×3 이미지를 주는 C-grid(local-grid context)를 비교했다.

2차에서는 B와 C-single의 frame-level label 또는 C-single의 frame-level score P(yes)를 prompt에 text로 넣는다. C-grid는 1차에서만 비교했다. 영상과 text를 함께 받는 V, 영상 길이와 text만 받는 T가 각각 생성한 span을 모델 없이 temporal grouping(R1)으로 계산한 span과 비교한다. V+none은 별도 label이나 score 없이 A를 재실행한 조건이다. 1차에 저장한 A도 별도로 비교한다. [본문](REPORT.md)에서 네 조건의 입력과 질문 원문, 처리 과정과 예시를 확인할 수 있다.

## 어떤 입력을 쓰는가

Charades-TimeLens, ActivityNet-TimeLens, QVHighlights-TimeLens 각 300 query의 고정 순서로 총 900 query, 892개 영상이다. 모델은 1차의 로컬 가중치, bfloat16, FlashAttention 2와 H200 한 장을 쓴다. 학습과 추가 표본 추출은 없다. V는 A의 약 100,352픽셀 목표 고정 H×W, 목표 2 FPS, 실제 원본 시각에 가장 가까운 중복 없는 frame, 홀수일 때 마지막 frame 한 번 반복, 두 frame씩 시간축 병합을 유지한다. 입력 ID와 pixel tensor, grid, attention mask의 SHA-256을 A와 대조한다. D는 1차에서 사용한 원본 frame 수 ÷ 원본 FPS다.

1차 probe_table.csv.gz에서 sample_key와 probe_index로 대응한다. t는 (i−0.5)D/64를 1차처럼 소수 첫째 자리에서 나타내며 정확한 중간값은 올린다. 64줄 모두 시각 뒤에 s와 콜론, 공백 하나, frame-level label 또는 score와 줄바꿈을 붙인다. 확률은 CSV의 p_yes에 100을 곱한 뒤 소수점 없이 표시한다.

```text
Notes from a separate frame-by-frame check. Each line gives a time and whether the event was judged to be in progress at that time.
{lines}
```

frame-level score를 넣을 때는 다음 문구를 사용한다.

```text
Notes from a separate frame-by-frame check. Each line gives a time and the estimated probability that the event is in progress at that time.
{lines}
```

V는 영상과 아래 질문 사이에 64개 timestamp별 label 또는 score를 text로 삽입한다. V+none의 입력은 A와 같다.

```text
Please find the visual event described by the sentence '{query}', determining its starting and ending times. The format should be: 'The event happens in <start time> - <end time> seconds'.
```

T는 아래 문구의 {block} 자리에 64개 timestamp별 label 또는 score를 마지막 줄바꿈까지 포함해 text로 넣는다. 두 방식 모두 system 메시지 없이 user 한 턴에 generation prompt를 붙인다.

```text
A video is {D:.1f} seconds long.
{block}Based only on these notes, when does the event '{query}' happen? The format should be: 'The event happens in <start time> - <end time> seconds'.
```

| 조건 | prompt에 넣은 64개 label 또는 score의 출처 |
|---|---|
| none | V에서만 적용하며 영상과 query만 사용 |
| truth | 1차 truth. GT 양 끝점 포함 |
| own-single | C-single의 frame-level label |
| own-B | B의 frame-level label |
| own-single-prob | C-single의 frame-level score P(yes)를 정수 %로 표시 |
| decoy | GT 길이를 유지한다. 겹치지 않는 시작점의 합집합에서 길이에 비례해 균등 추출한다. 불가능하면 양 끝에서 겹침이 가장 작은 위치를 택하며 동률은 무작위로 푼다. |
| flip10, flip20, flip30, flip40 | 같은 query에서 시점마다 뽑은 균등난수 하나가 각각 0.1, 0.2, 0.3, 0.4보다 작으면 truth를 뒤집는다. |

난수는 42, 용도, sample_key를 수직선 문자로 연결한 UTF-8 문자열의 SHA-256 정수를 Python Random의 seed로 쓴다. 용도는 flip과 decoy로 분리한다. frame-level score에 R1을 적용할 때만 쓰는 decision threshold(50%)와 그 밖의 선택은 [판단 기록](DEVIATIONS.md)에 남긴다.

## 무엇을 검증하는가

- V 10조건과 T 9조건에 각각 900회로 평가 대상은 17,100개다. 고정 manifest에서 데이터셋별 입력 길이 순으로 최솟값과 최댓값을 포함해 7, 7, 6개를 고른다. smoke 380개 중 361개 이상이 A 파서로 읽히고 오류가 없어야 진행한다. 미달이면 오류를 기록하고 cache를 비운 뒤 단건으로 한 번 재시도한다. 두 번째도 실패하면 중단한다.
- 20개 query에서 V 25개, T 25개를 단건으로 재생성한다. 배치와 같은 영상 prefix를 사용하고 유효 구간 두 끝점이 완전히 같은지 비교한다. 구간이 둘 다 없으면 일치로 센다. 원래 2% 초과 시 단건으로 전환하도록 정했다. 이후 사용자가 속도를 우선하도록 변경해 이 기준은 진단용으로 남겼다. 7,922개를 저장한 뒤 남은 T는 최대 72개씩, V는 단건으로 처리한다. 검증용 smoke는 본 평가에 포함하지 않는다.
- V의 영상 prefix는 query마다 한 번 계산하고 KV cache를 공유한다. 같은 길이끼리 padding 없이 묶고 OOM이면 묶음 크기를 반으로 줄인다. 조건과 query별 JSON 저장이 끝난 응답은 재시작해도 재사용한다.
- A와 같이 매 위치에서 가장 확률이 높은 token을 선택하며, 최대 512 token과 동일한 EOS 및 파서를 사용한다. 시각 표현 두 개를 읽지 못하면 파싱 실패다. 종료 token(EOS)이 없어도 0 ≤ 시작 < 끝인 유한한 구간이 읽히면 그 구간으로 채점한다. A의 파서는 명시한 시간 쌍을 우선하고 없으면 앞의 시각 표현 두 개를 읽는다. 파싱 실패와 무효 구간은 0점이다. 구간을 자르거나 반올림하지 않는다.
- 1차에 저장한 A의 mIoU 0.5193은 표시값이고 실제 비교는 원본 900개 구간에서 다시 계산한다. V+none과의 절대 차이가 1.0 pp를 넘으면 경고한다.

## 어떤 차이를 평가하는가

P1은 V+own-single, P2는 V+truth, P3는 V+decoy에서 V+none을 뺀 mIoU 차이다. 1차에 저장한 A와의 차이도 보고한다. seed 42로 고유 영상 892개를 복원 추출하고 각 영상의 query를 함께 유지하는 대응 bootstrap 10,000회의 2.5·97.5 백분위수를 쓴다. 구간은 비교별이며 다중비교 보정은 없다. 나머지는 보조 분석이다.

- tIoU는 시간 교집합 길이 ÷ 합집합 길이, mIoU는 모든 query의 tIoU 평균이다. R@τ는 반올림 전 tIoU가 τ 이상인 query 수 ÷ 전체 query 수 × 100이다. 모두 높을수록 정답과 잘 맞는다. mIoU 증감은 차이에 100을 곱한 pp이고 R@τ 증감은 두 백분율의 차이(pp)다. ±5 pp 경계를 포함해 개선·악화를 센다.
- temporal grouping(R1)은 yes에 1, no에 −1, unclear에 0을 주고 합이 최대인 연속 구간을 고른다. 동률은 더 긴 구간, 더 이른 구간 순으로 푼다. 가장자리 시각은 인접 시점의 중간 또는 0과 D다. 양의 합이 없으면 구간 없음으로 0점이다. 모델과 R1의 일치도 역시 어느 한쪽이라도 구간이 없으면 0이다.
- decoy는 GT와 가짜 구간 각각에 대한 모델 tIoU를 평균한다. 뒤집기 곡선은 지정 확률의 인접 지점을 선형으로 연결해 V+none과의 교점을 구한다. 관측 범위 밖으로 외삽하지 않는다. B와 C-single은 57,600개 timestamp 중 GT와 다른 label의 비율에 표시하며 unclear도 불일치다.
- V−T는 같은 frame-level label 또는 score를 제공한 V와 T의 mIoU 차이다. 영상 유무와 질문 문구가 함께 바뀐다. truth와 flip은 GT에서 만든 진단 조건이며 실제 추론에서 이용할 수 있는 정보가 아니다.
