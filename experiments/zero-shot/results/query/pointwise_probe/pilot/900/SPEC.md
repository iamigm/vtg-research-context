# Pointwise probe · pilot 900 query · 실행 명세

영상에서 문장이 가리키는 사건의 시작과 끝을 찾는 과제다. 기존 방식은 영상 전체를 보여 주고 모델이 구간을 숫자로 직접 쓰게 한다. 이 실험은 "언제 일어나는가"라는 질문 하나를 "이 시각에 일어나고 있는가"라는 예/아니오 질문 64개로 쪼갠다. 모델이 답한 예/아니오를 정해진 규칙으로 이어 붙여 구간 하나를 만들고, 직접 쓴 구간보다 정답에 가까운지 본다.

같은 질문 900개(pilot 900 query, Charades-TimeLens·ActivityNet-TimeLens·QVHighlights-TimeLens 각 300개, 서로 다른 영상 892개)에서 네 가지를 비교한다. 이 문서는 추론을 시작하기 전에 설정값을 고정한 기록이다. 결과는 [REPORT.md](REPORT.md)에 쓴다.

- **A. Greedy**: 영상 전체와 질문을 주고 구간을 쓰게 한 기존 결과다. 새로 추론하지 않는다.
- **B**: A와 같은 영상 전체에, 시각 하나를 지정한 예/아니오 질문을 붙인다.
- **C-single**: 그 시각의 프레임 한 장만 주고 묻는다. 영상도, 시각도 알려 주지 않는다.
- **C-grid**: 그 시각 앞뒤 프레임 9장을 3×3으로 붙인 이미지 한 장을 주고 묻는다. 영상도, 시각도 알려 주지 않는다.

주 비교는 C-single 대 A다. B는 차이가 입력을 한 장으로 줄여서 생기는지, 묻는 방식을 바꿔서 생기는지를 가르는 통제다. C-grid는 한 장으로 부족한지를 보는 비교다. 이 우선순위는 결과를 본 뒤 바꾸지 않는다. 이번 1차에는 모델이 구간을 다시 쓰는 단계가 없다.

## 누구에게 무엇을 묻나

모델은 Qwen3-VL-8B-Instruct다. LoRA를 쓰지 않고 BF16으로 올리며 attention 구현은 flash_attention_2다. seed는 42로 고정하지만 sampling을 하지 않으므로 결과에 영향을 주지 않는다. 대화는 system prompt 없이 user turn 하나이고, 영상이나 이미지를 글보다 앞에 둔다.

표본은 zero-shot의 고정 cohort `nested_pilot_v1/pilot_900`이다(sha256 `e92620e9…124db7`). pilot 300 부분집합은 이 목록의 앞 300개(데이터셋별 100개)이며 보고서에 따로 집계한다. 이 cohort는 영상 길이와 정답 구간 비율의 칸을 고르게 채운 층화 진단 표본이므로, 원래 benchmark의 무작위 평균으로 읽지 않는다.

질문 문장은 조건마다 하나로 고정한다. `{query}`에는 cohort의 문장을 따옴표 처리 없이 그대로 넣는다.

| 조건 | 질문 |
|---|---|
| B | `Is the event described by '{query}' in progress at {t} seconds of the video? Answer with one word: yes, no, or unclear.` |
| C-single | `Is the event described by '{query}' in progress in this image? Answer with one word: yes, no, or unclear.` |
| C-grid | `This image is a 3 by 3 grid of consecutive video frames in time order from top left to bottom right. Is the event described by '{query}' in progress at the moment shown in the center cell? Answer with one word: yes, no, or unclear.` |

B와 C는 시각마다 독립된 대화다. 한 대화에 다른 시각의 질문이나 답을 넣지 않는다.

## 어느 시각을 묻나

질문마다 64개 시각을 묻는다. 영상 길이를 D초라 하면 i번째 시각은 t_i = (i − 0.5) × D / 64 (i = 1…64)이고, 소수 첫째 자리로 반올림한다(5는 올림). 세 조건이 같은 시각을 쓴다. B의 질문에는 `17.6`처럼 소수 한 자리로 적는다.

D는 A의 입력을 만들 때 기록한 실제 영상 길이(디코딩한 프레임 수 ÷ 원본 FPS)다. 데이터 주석의 길이와는 Charades와 ActivityNet에서 같고, QVHighlights 7개 질문에서 0.1초 넘게 다르다(최대 1.5초). 주석 길이를 쓰면 영상이 끝난 뒤의 시각을 묻게 되는 질문이 생기므로 실제 길이를 쓴다. 두 길이를 모두 표에 남긴다.

추론을 더 하지 않고, 저장한 64개 답에서 하나 걸러 고른 32개(1, 3, 5, …번째)와 셋 걸러 고른 16개(1, 5, 9, …번째)로도 같은 계산을 해 함께 보고한다.

## 조건별 입력

**A. Greedy.** `artifacts/runs/rollout/deterministic/pilot/900/rollouts/<sample_key>.json`의 첫 후보(매번 가장 확률이 높은 token을 고른 답)를 읽는다. 다른 rollout 보고서가 기준선으로 쓰는 결과다. 입력은 2 FPS, 영상 다음에 질문, 영상마다 고정한 해상도(약 100,352 pixel, 가로·세로 32의 배수)이며 영상 token 수 상한이 없다. TimeLens 공식 평가의 동적 해상도(`min_tokens=64`, `total_tokens=14336`) 입력과는 다른 입력이므로 그 결과와 섞지 않는다.

**B.** A와 같은 프레임 번호, 같은 실제 시각(PTS), 같은 H×W, 같은 pixel tensor를 쓴다. 질문 글만 다르다. 질문마다 A의 저장된 hash와 `pixel_values_videos`·`video_grid_thw`가 일치하는지, 영상이 끝나는 위치까지 token이 같은지 확인한 뒤 추론한다. 영상 안의 시각 표시는 A와 같이 두 프레임을 묶은 단위마다 `<1.3 seconds>` 형태로 들어간다.

**C-single.** fine-tuning의 Single 관측 구현(`fine-tuning/_lib/free_single_grid/vision.py`)을 그대로 호출한다. 원본 영상에서 t_i와 가장 가까운 프레임(앞뒤 0.5초 안, 동률이면 앞 프레임)을 원본 해상도로 꺼내, A의 프레임 크기를 가로·세로 두 배로 키운 canvas에 비율을 유지해 넣고 남는 곳은 회색으로 채운다. 이미지에는 시각이나 번호를 그리지 않는다.

**C-grid.** 같은 모듈의 Grid 관측을 그대로 호출한다. 9칸의 목표 시각은 t_i + (j − 4) / 8초(j = 0…8, 0.125초 간격)이고 왼쪽 위에서 오른쪽 아래로 시간순이다. 가운데 칸은 C-single과 같은 프레임이다. canvas 크기는 C-single과 같고 칸 사이에 8 pixel 간격이 있다. 목표 시각이 영상 밖이거나 이미 다른 칸이 쓴 프레임이면 그 칸은 회색으로 비운다. 더 먼 프레임으로 채우지 않는다. 원본 FPS가 8보다 낮은 영상에서는 빈 칸이 자주 생긴다. 칸별 사용 여부를 기록하고 보고서에 수를 적는다.

C의 질문에는 위 표의 문장만 쓴다. fine-tuning 실험이 이미지 앞에 붙이던 배치 설명 문장은 넣지 않는다. 그 문장은 "요청한 시각"을 언급하기 때문이다.

GT(정답 구간)와 A의 답은 어떤 입력에도 넣지 않는다. 추론 코드는 GT와 A의 답이 없는 공개 목록(`metadata/public_manifest.json`)만 읽는다. 실행 전에 이 목록의 항목, 추론 코드가 여는 파일, 모델에 실제로 넣은 token을 되돌린 글이 위 문장과 일치하는지를 코드로 검증한다.

## 모델 출력에서 무엇을 읽나

답을 생성하지 않는다. 질문 뒤 첫 생성 위치의 token distribution만 계산한다. 호출 하나에 순전파 한 번이다.

- **답**: 그 위치에서 전체 어휘 중 확률이 가장 큰 token이 아래 묶음 중 어디에 속하는지로 정한다. 어디에도 없으면 파싱 실패다.
- **확률**: BF16 모델이 낸 logit을 float32로 받아 float64 softmax를 전체 어휘에 적용하고, 묶음에 속한 token의 확률을 더한다. p(yes), p(no), p(unclear)는 셋의 합이 1이 되도록 다시 나누지 않은 값이다.
- **묶음**: `yes`, `no`, `unclear` 각각을 소문자, 첫 글자 대문자, 전부 대문자로 쓰고 앞 공백이 없는 경우와 하나 있는 경우를 tokenizer에 넣어 나온 첫 token이다.

| 답 | 합친 token (id) |
|---|---|
| yes | `yes`(9693), ` yes`(9834), `Yes`(9454), ` Yes`(7414), `YES`(14004), ` YES`(14080) |
| no | `no`(2152), ` no`(902), `No`(2753), ` No`(2308), `NO`(8996), ` NO`(5664) |
| unclear | `unc`(1347), ` unclear`(24416), `Unc`(63718), ` Unc`(28779), `UNC`(12633), ` UNC`(75255) |

`unclear`는 앞 공백이 없으면 `Unc`+`lear`처럼 두 token으로 나뉜다. 그래서 첫 token `Unc`, `unc`, `UNC`를 unclear로 센다. 이 token은 "Uncertain" 같은 다른 단어의 시작이기도 하다는 점이 한계다.

조건별 파싱 실패 비율이 2%를 넘으면 실행을 멈추고 보고한다.

## 참 label과 경계 표시

GT 시작 ≤ t_i ≤ GT 종료이면 참 label은 yes, 아니면 no다. t_i가 GT 시작이나 종료에서 0.5초 이내이면 경계 인접으로 표시하고 분석에서 따로 집계한다. 세 조건에 같은 표시를 쓴다. GT는 채점과 분석에만 쓴다.

## 답을 구간 하나로 합치는 규칙

저장한 답과 확률로 추론이 끝난 뒤 계산한다. 이 표본을 보고 설정값을 고르지 않는다.

시각을 시간순으로 놓고 이어진 묶음 하나를 고른다. 구간의 시작은 묶음의 첫 시각과 그 앞 시각의 중간, 종료는 마지막 시각과 그 뒤 시각의 중간이다. 앞이나 뒤에 시각이 없으면 0초 또는 D초다.

- **R1 (주 규칙)**: yes = +1, no = −1, unclear와 파싱 실패 = 0으로 두고 합이 가장 큰 이어진 묶음.
- **R2**: 점수를 log p(yes) − log p(no)로 두고 ±5로 자른 뒤 합이 가장 큰 이어진 묶음.
- **R3**: R2의 점수에서 그 질문의 점수 중앙값을 뺀 뒤 같은 방식. 32개·16개 판에서는 쓰는 시각들의 중앙값을 뺀다.
- **R0 (참고)**: 첫 yes부터 마지막 yes까지.

합이 같으면 더 긴 묶음, 길이도 같으면 더 앞선 묶음을 고른다. 합이 양수인 묶음이 없으면(R0은 yes가 없으면) "구간 없음"이다. 이 경우 (가) IoU 0으로 채점한 값과 (나) A의 Greedy 구간으로 대체한 값을 둘 다 보고한다. "구간 없음"과 "영상 전체가 구간"(64개 시각이 모두 묶음에 들어간 경우)의 비율도 보고한다.

**규칙 상한**: 모델 답 대신 참 label에 R1을 적용한 구간의 점수다. 시각 간격과 규칙 때문에 생기는 한계를 보여 준다. 64·32·16개 각각에 낸다.

## 채점과 지표

구간 점수는 기존 deterministic rollout 보고서와 같은 규칙이다. IoU는 예측 구간과 GT가 겹친 길이를 두 구간을 합친 길이로 나눈 값이고, 반올림하거나 영상 길이로 자르지 않는다. mIoU는 질문별 IoU의 평균, R@0.3·0.5·0.7은 IoU가 그 값 이상인 질문의 비율(%)이다. 모두 높을수록 좋다. A의 답은 문장에서 구간을 읽지 못했거나 시작이 종료보다 늦거나 문장이 끝나지 않았으면 0점이다. 이 규칙에서 A의 기존 보고값은 pilot 900 mIoU 0.5193, R@0.3 67.67, R@0.5 54.56, R@0.7 39.67이고, smoke test에서 원자료로 다시 계산해 일치를 확인한다.

A 대비 차이의 95% 구간은 영상 단위 paired bootstrap 5,000회, seed 42로 낸다. 같은 영상의 질문은 함께 뽑히고, 한 번 뽑은 영상 묶음에 모든 조건·규칙을 함께 계산한다. 전체, 데이터셋별, pilot 300 부분집합에 각각 낸다.

시각 단위 지표는 B, C-single, C-grid 각각에 낸다.

- 민감도: 참 label이 yes인 시각 중 모델 답이 yes인 비율. 특이도: 참 label이 no인 시각 중 모델 답이 no인 비율. 균형 정확도: 둘의 평균. unclear와 파싱 실패는 어느 쪽에서도 맞은 것으로 세지 않는다.
- AUROC: p(yes)가 참 label yes인 시각을 no인 시각보다 높게 매기는 정도. 시각 전체를 모아 계산한다.
- 위 값을 경계 인접 시각을 포함한 판과 제외한 판으로 낸다.
- unclear와 파싱 실패 비율, 질문당 답이 바뀐 횟수(unclear를 뺀 yes/no 열에서 이웃한 답이 다른 횟수)의 분포.
- 이웃 오류: 한 시각이 틀렸을 때 다음 시각도 틀린 비율과 전체 오류율.
- 틀린 yes가 가까운 GT 경계에서 떨어진 거리(시각 간격 D/64 단위)의 분포.

## 계산 방식과 검증

GPU는 H200 한 장이다. 순전파는 묶어서 한다.

- **프레임 준비**: 추론 전에 CPU 작업자 여러 개가 영상별로 C-single·C-grid 이미지를 만들어 PNG로 저장한다. 같은 영상의 프레임은 작업자 안에서 한 번 디코딩한 것을 다시 쓴다.
- **C-single, C-grid**: 한 질문의 64개 호출을 한 번에 순전파한다. 같은 영상이라 canvas 크기가 같고 질문 글이 같아 token 길이가 같으므로 padding이 없다.
- **B**: 한 질문의 64개 prompt에 공통인 앞부분(영상 전체와 질문의 `… in progress at `까지)을 한 번 계산해 key/value를 보관하고, 시각 숫자부터 끝까지 다른 뒷부분만 이어서 계산한다. 뒷부분은 token 길이가 같은 것끼리 padding 없이 묶는다.
- **묶음 크기**: B는 한 번에 보관하는 key/value가 64 GiB를 넘지 않게 행 수를 정한다(행 수 = min(묶음 크기, ⌊64 GiB ÷ ((앞부분+뒷부분 token 수) × 147,456 byte)⌋)). C는 질문 하나의 64행이다. CUDA 메모리 부족이 나면 행 수를 절반으로 줄여 다시 시도하고 사건으로 기록한다.

Smoke test(데이터셋별 2개, 6개 질문)에서 다음을 확인하고, 하나라도 기준을 넘으면 본 실행을 시작하지 않는다.

1. 묶어서 얻은 결과와 같은 호출을 하나씩 돌린 결과: 확률이 가장 큰 token이 같고 p(yes) 차이가 0.01 이내.
2. B에서 앞부분을 다시 쓴 결과와 다시 쓰지 않고 prompt 전체를 한 번에 넣은 결과: 같은 기준.
3. GT와 A의 답이 입력에 없음.
4. A의 재사용 수치가 기존 보고값과 일치.
5. 조건별 처리량과 900개 예상 시간. 전체 예상이 12시간을 넘으면 시작하지 않는다. B만 6시간을 넘으면 B는 pilot 300 부분집합만 실행하고 기록한다.

본 실행 순서는 프레임 준비, C-single, C-grid, B다. 결과는 질문 하나 단위로 저장해 중단 뒤 이어서 실행한다.

## 시간과 자원 기록

조건별, 그리고 합계로 다음을 기록한다. 측정하지 못한 항목은 비우고 이유를 적으며 추정값으로 채우지 않는다.

- **시간**: 전체 wall time과 단계별 시간(프레임 디코딩·추출, 이미지 전처리, vision encoder, 언어 모델 순전파, 저장·사후 계산). GPU 구간은 묶음 단위로 CUDA 동기화를 한 뒤 잰다. 모델 로딩과 조건별 첫 묶음의 warm-up은 따로 적고 처리량에서 뺀다. 처리량은 초당 호출 수와 초당 입력 token 수다. 질문당 시간의 평균·중앙값·최댓값을 데이터셋별로도 낸다.
- **메모리**: 조건을 시작할 때 초기화한 GPU 최대 allocated·reserved, B가 보관한 앞부분 key/value 크기(질문당 평균·최대), CPU RAM 최대, 프레임 PNG와 산출물의 디스크 사용량.
- **연산량**: 순전파 횟수, 영상·이미지 token과 글 token으로 나눈 입력 token 수, 실제 묶음 크기의 분포, B에서 앞부분을 다시 써서 줄어든 token 수.
- **A와의 비교**: A의 질문당 입력 token 수와 시간은 A 실행이 남긴 기록(`rollouts/<sample_key>.json`의 `prefill_seconds`, 첫 후보의 `elapsed_seconds`, `inputs/<sample_key>.json`의 token 수)에서 가져온다.
- **사건**: 메모리 부족, 묶음 축소, 재시도, 중단 후 재개의 횟수와 시각. 재개하면 시간과 메모리는 합산하고 세션 수를 적는다.
- **환경**: GPU와 VRAM, 드라이버·CUDA, torch·transformers, attention 구현, CPU 할당량과 작업자 수, RAM 한도.

Smoke test의 시간은 본 실행 합계에 넣지 않고 따로 적는다.

## 산출물

원자료는 `artifacts/runs/query/pointwise_probe/pilot/900/` 아래에 둔다.

| 파일 | 내용 |
|---|---|
| `analyses/probe_table.csv.gz` | 호출 단위 표. `sample_key, dataset, condition, probe_index, t, frame_pts, truth, boundary_adjacent, answer_parsed, top_token, p_yes, p_no, p_unclear, input_tokens, seconds` |
| `analyses/query_table.csv.gz` | 질문 단위 표. `sample_key, dataset, query, duration, gt_start, gt_end, greedy_start, greedy_end, greedy_iou`와 조건 × 규칙 × 시각 수마다 `start, end, iou, no_segment` |
| `compute_cost/statistics/query_costs.csv.gz` | 질문 × 조건 단위 비용 표 |
| `compute_cost/statistics/summary.json` | 조건 단위 비용 요약 |

네 파일은 보고서에서 링크해 외부 미러 저장소에 올라가는 범위에 넣는다. `frame_pts`는 C에서 가운데 프레임의 실제 시각이고 B에서는 비운다. `seconds`는 그 호출이 들어간 순전파 시간을 행 수로 나눈 값이며 B는 앞부분 계산 시간의 1/64을 더한다. `input_tokens`는 그 호출의 prompt 전체 token 수다.

## 저장소 규칙과 지시 사이에서 정한 것

- 실험 계열은 zero-shot의 주제 `query` 아래 `pointwise_probe`로 둔다. 결과 폴더는 `pilot/900` 하나이고 pilot 300 수치는 같은 원자료의 앞 300개로 보고서 안에 낸다.
- 비용 기록은 기존 probability_budget과 같은 위치(`compute_cost/statistics/`)와 파일 이름을 쓴다. 표의 열은 이번 지시대로 질문 × 조건당 한 행으로 둔다. 기존 형식은 지표당 한 행이다.
- zero-shot 보고서 규칙에 따라 영상 길이별, GT 비율별, 두 축 교차표를 [APPENDIX.md](APPENDIX.md)에 낸다.
- 32개·16개 판의 시작 위치(1번째부터), 동점일 때 더 앞선 묶음, D의 정의, unclear의 token 묶음은 지시에 없던 세부여서 여기서 고정했다.
