# VTG Adaptive Temporal Sampling Pilot — 실행 명세 v1

작성일: 2026-10-30 (Asia/Seoul)  
상태: **명세 완료 / 서버 구현·실험 미실행**  
제안 run ID: `adaptive_temporal_sampling_pilot_v1`  
근거 저장소: `iamigm/vtg-research-context`, `main`의 `a0824288d3fab917db04d016eeb32d32e170f3c1`.

## 1. 목적과 이번 pilot의 범위

**Qwen3-VL-8B-Instruct에서 동일한 프레임 수·공간 grid·visual-token 수를 유지한 채, 시간축의 관찰 위치만 재배치하면 localization이 좋아지는지 확인한다.** 기존 seed-42 pilot의 Charades-TimeLens 100 query를 그대로 사용한다. 추가 학습, LoRA, flow matching/OT, attention 기반 선택기, Thinking 및 stochastic 답변 생성은 이번 실행에 포함하지 않는다.

핵심 비교는 Uniform / Random-guided / GT-guided / Pred-guided 네 가지다. GT-guided는 위치 정보를 제공한 진단용 oracle reference이며, 실용 방법이나 수학적으로 보장된 상한이 아니다. 한 가지 고정 sampler에서 GT-guided가 실패해도 temporal adaptation 전체가 불가능하다고 결론내리지 않는다.

검증 질문은 다음 세 가지다.

1. **위치 재배치의 가능성:** GT-guided가 Uniform과 Random보다 나은가?
2. **GT 없는 선택의 가능성:** 최초 uniform 예측만 이용하는 Pred-guided가 Uniform·Random보다 나은가?
3. **병목의 구분:** 샘플링한 프레임의 GT/경계 coverage가 좋아져도 답변이 개선되지 않는가? 이것만으로 모델의 이해 또는 decoding 실패를 인과적으로 확정하지 않는다.

## 2. 직접 확인한 근거와 정합성 판정

아래는 GitHub 원문을 직접 읽어 확인한 **저장소 snapshot의 내용**이다. 서버의 현재 파일 존재 여부나 GPU 상태를 실시간 확인한 결과는 아니다. 원문 사본은 `evidence/`, 고정 commit 링크와 해시는 `SOURCES.md` 및 `source_manifest.json`에 둔다.

| 항목 | 확인 내용 | 명세에 적용 |
|---|---|---|
| 현재 상태 | CURRENT/STATUS 관찰 2026-10-29 21:00 KST. full 보관 완료 18,808/18,808. 모델별 Charades 3,363, ActivityNet 4,500, QVHighlights 1,541 | 전체 완료와 pilot 100개 완전성을 별도로 확인 |
| 문서 수집 시각 | EXPERIMENTS MD/JSON 관찰 2026-10-29 09:00 KST, manifest 84개 파일 | 최신 서버 상태로 간주하지 않음 |
| 기준 서버 경로 | 최근 README와 artifact API가 `./experiments/zero-shot` 사용 | 이 경로를 canonical로 사용. `.`와 동일하다고 가정하지 않음 |
| 공용 입력/환경 | `./experiments/shared/timelens/` 공유 | 기존 prepare_pair·vendor·Python 환경 재사용 |
| 코호트 | `predictions/cohorts/pilot_300/samples.json` 및 `selection.json`. 통합 결과에서 데이터셋마다 random.Random(42).sample(...,100) | 재추출하지 않고 Charades 100 query를 추출. 100 videos로 바꾸지 않음 |
| 모델 | Qwen3-VL-8B-Instruct, full-head greedy, max_new_tokens=512, repetition_penalty=1.0, seed=42, BF16, FlashAttention2 | 동일하게 유지. Thinking·제한 head·rollout 혼합 금지 |
| 영상 전처리 | 기존 2/8fps 모두 min_tokens=64, total_tokens=14,336, 최대 768프레임. 실제 fps는 원본 fps와 cap에 영향받음 | 요청 fps와 실제 timestamps·프레임 수·토큰 수를 모두 보관 |
| 기존 2/8fps 비교 | Charades 100, video_query, raw mIoU 46.90→42.81%, R@.5 48→45%. 8fps 보고서는 1,200개 전체 완료 | 이전 통합 보고서의 89개 8fps 부분 결과보다 완료 보고서를 우선 |
| 평가 규칙 차이 | 과거 span/top30는 Python round 후 채점. 최근 2/8fps는 공통 extract_time 첫 구간, 반올림·clipping 없음, parse fail 0 | raw를 주지표, rounded를 호환성 부지표로 분리 |
| 보관소 버전 | 최신 artifact README는 `artifacts/registry/*.json`, `_lib/artifact_store.py`, `full_benchmark_v1` 및 `legacy.*` | BASELINE의 과거 `reusable/catalog` 구조를 사용하지 않음 |
| 디코딩 재현성 | 기존 292 videos 진단에서 sparse MMCO 55개, sparse/순차 RGB 차이 9개 | sampler별 seek로 픽셀이 달라지는 교란을 별도 차단 |

**수치 혼동 방지:** 과거 top30 Charades Qwen3 mIoU 47.53%, R@.5 49%를 최근 raw 기준 46.90%, 48%와 같은 평가값으로 취급하지 않는다. 현재 공식 기준선 후보는 `full_benchmark_v1/qwen3/charades-timelens`의 같은 100 query다. legacy와 full은 다른 실행 버전이다. 통합 보고서에는 Qwen3 전체 9,404쌍 중 raw IoU가 달라진 25개 응답도 보고되어 있다.

### 2.1 직접 검증되지 않은 항목

이 GitHub 저장소는 보고서와 허용된 작은 JSON의 수출본이다. 재귀 tree에서 실제 `prepare_pair`, evaluator Python, `config.json`, cohort JSON, registry, 영상·모델 가중치가 수출되지 않은 것을 확인했다. 따라서 다음은 실행 전 필수 해소 사항이다.

- 실제 checkpoint 로컬 경로·revision, tokenizer/processor revision, 실행 환경 lock 및 GPU.
- 원본 추론 영상 root, annotation 파일·split·duration, 2fps/8fps metadata 및 frame indices의 실제 경로.
- 8fps 원본 응답의 registry ID. 통합 보고서 이름 `pilot_8fps_v1`만으로 등록 ID를 추정하지 않는다.
- evaluator와 extract_time의 실제 파일·함수·hash, prepare_pair의 실제 위치·signature.
- 비균일 timestamps가 Qwen3의 native video 입력에서 정확히 보존되는 전달 경로.

이 항목은 `preflight.json`에 실제 경로와 hash를 채우기 전까지 `unverified`다. 아래에서 새로 제안하는 파일명과 CLI는 기존에 존재한다고 주장하는 명령이 아니다.

## 3. 서버 배치·재사용·버전 관리

기준 root는 `./experiments/zero-shot`이다.

- 새 실행 결과: `./experiments/zero-shot/results/adaptive_temporal_sampling_pilot_v1/`
- 제안 구현 파일: `./experiments/zero-shot/_lib/adaptive_temporal_sampling.py`
- 제안 평가 파일: `./experiments/zero-shot/_lib/adaptive_temporal_report.py`
- 공용 입력은 `../shared/timelens/`를 import한다. zero-shot에서 attention 계측 코드를 import하지 않는 기존 경계를 유지한다.
- 기존 응답은 `_lib/artifact_store.py`의 `iter_records`, `read_record(...,verify=True)`로 읽는다. 기존 인덱스·hard link 파일 제자리 수정 금지.
- 기준선 후보: `artifacts/predictions/full_benchmark_v1/qwen3/charades-timelens/<sample_key>.json`. 실제 entry 경로를 API로 resolve하여 기록한다. 입력·토큰 metadata도 같은 entry와 provenance로 연결한다.
- 새 원본 predictions, manifests, inputs와 파생 analyses를 각각 기존 registry 분류에 등록한다. 제안 ID는 `adaptive_temporal_sampling_pilot_v1.predictions`, `.manifests`, `.inputs`, `.analyses`. 서버의 현재 등록 CLI가 허용하는 ID·dependency 형식을 검사한다.
- 기존 `full_benchmark_v1` ID에 새 비균일 입력을 넣지 않는다. parameter, temporal timestamp 표현, decoder, parser, 모델 또는 cohort를 바꾸면 v2 또는 별도 run ID다.
- 처음 `building`, 검증 후 `complete`로 전환한다. artifacts 전체 `status.json`을 이 pilot의 상태 파일로 덮어쓰지 않는다.

실행 전 read-only 점검:

```bash
cd ./experiments/zero-shot
pwd -P
readlink -f .venv/bin/python
.venv/bin/python _lib/artifact_store.py list
.venv/bin/python _lib/artifact_store.py verify
```

부재한 경로를 자동 생성해 기존 서버 구조인 것처럼 보이게 하지 않는다. 위 Python이 공용 환경으로 연결되어 있는지도 확인한다. Transformers 4.57.1/PyTorch 2.6.0+cu124는 과거 span 보고서의 환경이므로 현재 설치값은 다시 기록한다.

## 4. 코호트 고정과 데이터 누수 차단

1. 위 `pilot_300/samples.json`에서 dataset=`charades-timelens`인 100개를 ID 순으로 고정한다. `selection.json`과 원본 manifest SHA-256, 원래 query 순서도 보관한다. **seed 42 재실행으로 대체하지 않는다.**
2. 모든 조건에서 sample_key, video ID·영상 hash, query 문자열, GT, annotation duration이 100/100 일치해야 한다. sample key는 유일해야 하며, 같은 video의 여러 query는 보존한다. 고유 video 수도 보고한다.
3. full_benchmark_v1의 2fps, legacy 2fps 및 완료 8fps를 sample ID로 join한다. 100개 교집합을 확인하되, 빠진 항목을 다른 query로 대체하지 않는다. 8fps가 없으면 역사적 비교만 보류하고 원래 100개는 유지한다.
4. inference sampler 입력은 `sample_key,video,query,duration,scout_prediction,seed`로 제한한다. GT는 별도 evaluator 파일에 두고 **GT-guided planner에만** 전달한다.
5. Pred는 이 run의 uniform scout 첫 구간만 사용한다. GT IoU·최초 오류 라벨·GT 고정 endpoint·기존 정답 가능성 분석·성공한 rollout 후보를 선택기로 사용하지 않는다.
6. Random은 GT 위치/길이·기존 성능과 독립적이다. Uniform과 Pred의 계획 파일은 GT를 제거·변조해도 byte-identical이어야 한다. query를 shuffle한 분석은 추후 별도 실험이다.
7. 이미 연구에 사용된 pilot이므로 이 100개를 미관측 test라고 부르지 않는다. 이번 비교는 진단이다. 폭·예산·임계값을 보고 바꾸면 새 run으로 기록하고, 후속 확증은 동일 video가 없는 별도 cohort에서 한다.

## 5. 실험 조건과 예산

### 5.1 모델·프롬프트

모든 scout/final은 동일한 Qwen3-VL-8B-Instruct, full vocabulary LM head, greedy(do_sample=False), max_new_tokens=512, repetition_penalty=1.0, seed=42, BF16·FlashAttention2다. temperature/top-k/top-p를 답변 sampling에 적용하지 않는다. EOS와 기타 generation config는 실제 full_benchmark_v1 설정을 대조·고정한다.

입력 순서는 **video_query** 한 가지다. system prompt·chat template·special token·timestamp 표현까지 기존 metadata와 대조한다. 자연어 지시문은 기존 형식이다.

```text
Please find the visual event described by the sentence '{query}', determining its starting and ending times. The format should be: 'The event happens in <start time> - <end time> seconds'.
```

Pred final에 scout 응답이나 “다시 생각하라” 문구를 넣지 않는다. 최초 답변은 프레임 선택에만 사용한다. crop 길이로 원점을 옮기지 않으며 출력은 항상 원본 영상의 초 단위다.

### 5.2 샘플별 고정 예산

query i의 기존 2fps 준비 결과에서 실제 입력 프레임 수 `F_i`, resize grid `H_i,W_i`, temporal patch/padding, merge 설정 및 실제 visual-token 수 `B_i`를 읽는다. 60장처럼 임의의 공통 프레임 수로 바꾸지 않는다. 샘플별 값은 다를 수 있으나 **같은 query의 모든 조건과 scout는 정확히 같은 F_i, H_i, W_i, B_i**다.

- 총 visual-token 14,336은 기존 전처리의 설정/상한이며 실제 B_i와 같다고 가정하지 않는다.
- 공간 resize를 sampler마다 자동 재계산하지 않는다. 2fps baseline에서 결정한 grid를 고정한다.
- temporal padding으로 복제된 프레임, 유일 source frames, processor 출력 frames를 각각 센다. 프레임을 지워 놓고 padding으로 F_i를 맞추는 것은 금지한다.
- visual-token 수는 실제 grid와 merge 규칙 및 입력 video-token 개수에서 서로 대조한다. timestamp·특수·텍스트 토큰은 별도로 세어 총 입력 비용도 보고한다.
- 모든 조건의 F_i/B_i 차이는 0이어야 한다. 예산 mismatch를 “약 ±5% 동일”로 통과시키지 않는다. min_tokens와 B 상한을 동시에 지킬 수 없으면 임의 축소 대신 preflight 실패다.
- 같은 영상·같은 grid의 RGB 후보 프레임은 공유할 수 있으나, 서로 다른 프레임 집합에 기존 vision feature cache를 재사용하면 안 된다. cache key에는 video hash, ordered frame IDs/PTS, resize 및 processor revision을 포함한다.

### 5.3 두 단계 비용의 공정성

주실험은 **공통 scout 1회 + final 1회**다. 모든 조건은 동일 scout를 의존 자료로 가지며, 조건별 실행 정책의 누적 예산은 `2F_i / 2B_i`, 생성 상한 합계 1,024토큰이다. Uniform·Random·GT final은 scout 답변을 사용하지 않는다. Pred만 위치 선택에 사용한다. 실제 작업에서는 scout를 한 번 계산해 공유하고 이 공유를 비용 장부에 기록한다.

Final 입력 배치 효과는 F_i/B_i가 같은 네 조건끼리 비교한다. 실용 비용 표에는 single-pass Uniform(F_i/B_i)도 반드시 별도 표시한다. Pred를 single-pass Uniform과 “동일 전체 추론 비용”이라고 주장하지 않는다. GT oracle의 annotation 취득 비용은 추론 비용과 별도다.

기본 조건 네 개 × 100 final = 400회, Random seed 43/44 추가 = 200회, 공통 scout 100회로 **최대 700개 응답**을 계획한다. 기존 scout 재사용은 입력 pixels·IDs·timestamps·grid·모델·generation config가 모두 검증될 때만 허용한다. 재사용이면 GPU 신규 실행 수를 차감하되 논리적 두 단계 비용은 차감하지 않는다. final Uniform은 재실행하여 같은 입력의 반복 안정성도 측정한다.

## 6. 프레임 선택 알고리즘 v1

사전 고정값: global anchor 비율 0.5, focus window 길이 0.4T, random planner seeds 42/43/44. 성능을 본 뒤 이 값을 고르지 않는다.

### 6.1 공통 후보 집합

영상별 원본 PTS(time base 포함)와 source frame ID로 후보 집합 C_i를 만든다. **기존 8fps metadata의 실제 프레임과 기존 2fps baseline 프레임의 합집합**을 사용한다. 서로 같은 source frame은 중복 제거한다. 기존 2fps가 8fps의 부분집합이라고 가정하지 않는다. 후보는 원본 timestamp순이다.

저장된 8fps 실행이 768 cap 때문에 충분하지 않으면 원본 영상에서 8fps 요청 규칙의 후보를 새로 추출한다. 이는 모델 입력 프레임 수를 늘리는 것이 아니라 CPU 후보 준비이며, 이를 source metadata와 구분하고 비용을 기록한다. 원본 fps가 8 미만이면 존재하는 프레임만 사용한다. 보간으로 영상을 만들지 않는다.

공통 decoder·frame map을 먼저 확정한다. 후보 원본 RGB를 한 번 준비해 조건들이 같은 frame ID에 대해 같은 pixel hash를 읽게 한다. sparse seek별 차이가 생기면 전체 조건을 같은 순차 decoding으로 새 run에서 생성하고, 과거 응답은 historical reference로만 둔다. 8fps 응답·trace는 새 샘플 조합의 응답으로 재사용할 수 없다.

### 6.2 조건별 계획

| 조건 | 선택 규칙 | GT 사용 |
|---|---|---|
| Uniform | 기존 2fps ordered frame IDs를 정확히 재현 | 없음 |
| Random-guided | 동일 anchors + 원본 전체에서 무작위 중심인 고정 폭 window에 집중 | 없음 |
| GT-guided | 동일 anchors + GT midpoint 중심의 고정 폭 window | 위치 계획에만 사용 |
| Pred-guided | 동일 anchors + uniform scout 첫 구간 midpoint 중심의 고정 폭 window | 없음 |

알고리즘은 다음과 같다.

1. F_i개 baseline frames에서 `A_i=floor(F_i/2)`개를 고른다. 인덱스 `round(j*(F_i-1)/(A_i-1))`, j=0..A_i-1로 양 끝을 포함하며 ties는 작은 source ID 우선이다. A_i<2 같은 특수 영상은 preflight에서 별도 처리 규칙을 확정한다.
2. GT·Pred의 중심은 각각 첫 유효 구간의 `(s+e)/2`를 [0,T]에 제한한다. **위치 계획에 한해서만** clamp한다. 평가 예측은 clamp하지 않는다.
3. window 폭은 모든 조건에서 `w=0.4T`다. 중심 주변 [c-w/2,c+w/2]가 영상 밖이면 폭을 유지하며 [0,T] 안으로 이동한다. GT와 Pred의 길이를 사용하지 않아 위치 비교에 길이 정보가 추가되지 않게 한다.
4. Random은 `u~Uniform(0,1)`에서 c=uT로 정하고 같은 이동 규칙을 쓴다. seed는 SHA-256(`run_id|sample_key|planner_seed`)의 앞 8 byte를 big-endian 정수로 변환해 독립 RNG를 만든다. Python built-in hash는 사용하지 않는다.
5. anchors를 제외한 C_i의 window 내부 프레임을 시간순으로 배열하고, `K_i=F_i-A_i`개를 균등한 rank quantile로 선택한다. n>=K이면 인덱스 `floor((j+0.5)*n/K)`를 쓴다. n<K면 전부 선택한다.
6. 부족한 수는 아직 선택하지 않은 C_i 중 window까지의 시간 거리가 작은 순서(동률 source ID)로 채운다. fill 수·비율을 기록한다. anchors와 focus를 union하여 실제 source ID 중복 없이 정확히 F_i개를 확보하고 timestamp순으로 정렬한다.
7. 후보가 F_i보다 적으면 중단한다. baseline 원본 자체에 padding/중복이 있는 경우에는 유일 관측과 processor padding을 분리한 예산 정책을 preflight에서 해결해야 하며, 임의로 중복 추가하지 않는다.
8. Pred scout가 parse fail, 비유한 값 또는 s>=e이면 **Uniform으로 fallback**한다. 평가에서 실패 표본을 삭제하거나 GT로 보정하지 않는다. 범위 밖이지만 유효한 구간은 위 중심 clamp를 적용하고 횟수를 별도 보고한다.

GT-guided가 실제 GT 양 경계를 항상 포함하는 설계는 아니다. 짧은 고정 window의 효과를 보는 위치 oracle이며, 엄밀한 최적 allocation 상한이 아니다. boundary coverage가 낮으면 그 자체를 해석에 반영한다. 추가 GT-boundary sampler나 폭 탐색은 v2로 분리한다.

### 6.3 비균일 시간 표현: 필수 구현 gate

선택된 프레임을 연속된 “가짜 2fps/8fps 영상”처럼 전달하면 프레임 내용과 시간이 뒤틀린다. **원본 source PTS/indices와 video duration이 native processor의 timestamp/temporal position 경로에 반영되는지 코드로 확인해야 한다.**

- prepare_pair에서 frame decode 이후, resize/processor 이전에 ordered frame IDs와 PTS를 주입할 수 있는 최소 adapter를 추가한다.
- installed processor의 실제 metadata contract를 읽는다. `fps=8` 하나로 비균일 배열의 시간을 표현하지 않는다. temporal patch가 복수 프레임을 합치는 경우 그룹별 timestamp 산정도 저장한다.
- 선택 배열과 timestamp block의 대응을 검사하고, text timestamp token IDs·temporal position 관련 값·grid·attention mask를 input.json에 보존한다.
- uniform을 adapter에 통과시켰을 때 기존 경로와 pixels/input IDs/grid/positions가 같은지 먼저 검사한다.
- 같은 pixel 배열에 PTS만 알려진 값으로 바꾼 synthetic probe에서 입력의 시간 표현이 예상대로 바뀌는지 확인한다. 이후 누락·역순·중복 PTS를 거부하는지도 검사한다.
- 설치 버전이 비균일 시각을 안전하게 표현할 수 없으면 본 실험을 중단한다. 임의 metadata key를 만들지 않는다. 명시적 frame timestamp를 넣는 다른 입력 형식을 쓰려면 네 조건과 uniform bridge를 모두 새 run으로 만들고 기존 입력과 달라진 점을 보고한다.

## 7. 구현·실행 순서와 산출 계약

아래 CLI는 **구현해야 할 제안 인터페이스**다. 현존하는 run.py subcommand라고 해석하지 않는다.

```bash
cd ./experiments/zero-shot
.venv/bin/python _lib/adaptive_temporal_sampling.py preflight --config results/adaptive_temporal_sampling_pilot_v1/config.json
.venv/bin/python _lib/adaptive_temporal_sampling.py plan --config results/adaptive_temporal_sampling_pilot_v1/config.json
.venv/bin/python _lib/adaptive_temporal_sampling.py smoke --config results/adaptive_temporal_sampling_pilot_v1/config.json
.venv/bin/python _lib/adaptive_temporal_sampling.py run --config results/adaptive_temporal_sampling_pilot_v1/config.json
.venv/bin/python _lib/adaptive_temporal_report.py --run-dir results/adaptive_temporal_sampling_pilot_v1
```

1. **Preflight:** 서버 경로·환경·evaluator 소스·registry·모델 revisions·100개 mapping·2/8fps 출처·time representation을 검증한다. hash manifest를 원자적으로 확정한다.
2. **Scout:** 기존 동일 입력 예측 재사용 가능성을 확인한다. 불일치면 공통 입력 경로에서 100개를 생성한다. GT는 로드하지 않는다.
3. **Plan:** scout와 고정 seed로 Uniform/Random/Pred 계획을 먼저 저장·hash한다. 격리된 GT planner가 GT 계획을 추가한다. final 답변 생성 전 계획을 freeze한다.
4. **Smoke:** 성능과 무관하게 sample ID 순 첫 5개에서 모든 조건과 반복 Uniform을 실행한다. 시간 표현, RGB/cache, 예산, 저장·resume 검사를 한다. 통과한 정확한 산출물은 본 실행에 재사용할 수 있다.
5. **Run:** 단일 모델·처음에는 batch=1로 실행한다. 조건 순서는 GT와 독립적인 ID 기반 회전으로 교차하여 시간대 영향을 줄인다. GPU 중복 작업을 점검한다. 기존 background 실행·진행 로그 관례를 따른다.
6. **Report:** 모든 primary final 400개 및 random sensitivity 200개를 확인하고 평가한다. 완료 전 일부 표본으로 go/no-go를 바꾸지 않는다.

OOM 때 특정 조건만 grid/F를 줄이지 않는다. batch/worker 등 출력 불변이 입증된 운영 설정만 변경할 수 있고 변경 기록을 남긴다. 입력 또는 generation 설정이 바뀌면 새 run이다.

완료 파일은 temp→atomic rename으로 저장한다. 재개 key는 `run_id,config_hash,cohort_hash,sample_key,condition,planner_seed,input_hash`다. 기존 complete hash가 일치하는 항목만 건너뛴다. 응답이 생성됐는데 분석만 실패했으면 원본 응답으로 복구하고 재생성하지 않는다.

## 8. 평가와 통계

### 8.1 기존 평가 코드와의 정합성

공용 TimeLens `extract_time`을 import해 첫 예측 구간과 단일 GT를 채점한다. 실제 함수 위치·소스 hash와 evaluator CLI를 preflight에서 resolve한다. 보고서에 이름만 등장한 Python 구현을 임의로 “공식 코드”라고 복제하지 않는다.

주평가는 **raw seconds, no round, no clipping**이다. 파싱 실패는 IoU=0으로 100개 전체에 포함한다. 정상 구간의 tIoU는 교집합 길이 / 합집합 길이다. 길이 0·역전·비유한 구간은 0점으로 정의하고 개수를 기록한다. 범위 초과 유효 구간은 clipping 없이 채점한다. 여러 예측이면 첫 구간만 사용하며 다중 구간 빈도를 보고한다. EOS 미도달도 자동 제외하지 않고 파싱 가능한 첫 구간은 평가한다.

호환성 표는 기존 Python `round`(ties-to-even)와 기존 parser fallback 규칙을 그대로 적용해 따로 산출한다. raw/rounded 지표·분모·parser 버전을 컬럼으로 명시한다. GT의 원문 값도 보존한다.

출력 문자열 fixture는 소수·정수·음수·HH:MM/MM 지원 형식·다중 구간·빈 응답·역전·범위 초과·파싱 실패·512-token 잘림을 포함한다. 설치된 evaluator와 독립 IoU 계산을 대조한다. 2fps 같은 100개 raw 기준선이 보고서의 46.90%/48%를 반올림 표시 수준에서 재현하는지 확인하고, 다르면 legacy/full/decoder/평가 규칙을 추적한다. 새 입력 경로로 baseline이 달라졌다면 이전 점수를 억지로 맞추지 않고 새 Uniform을 주기준으로 삼는다.

### 8.2 필수 지표

| 종류 | 지표·분모 |
|---|---|
| 주지표 | query별 paired ΔIoU 및 평균 ΔmIoU(pp): GT−Uniform, Pred−Uniform |
| 대조 | Random42−Uniform, GT−Random42, Pred−Random42. Random43/44와 seed 평균은 사전 지정 sensitivity |
| Grounding | raw mIoU, R@1 IoU≥.3/.5/.7, 전체 100개 기준 |
| 변화 | IoU 개선/악화/동일, .5 실패→성공/성공→실패, 예측 구간 동일 비율 |
| 경계 | start/end 절대 오차 평균·중앙값·P90(초), T로 정규화한 오차. 두 조건 모두 유효한 쌍에서 paired 차이를 계산하고 해당 N/실패 수 명시 |
| 실패 | parse fail, s>=e, 비유한, 범위 초과, 다중 구간, EOS 미도달, fallback, infra failure |
| 샘플링 | 실제 frame 수/유일 frames/padding, B, H/W/grid, 실제 간격 min/median/max, window 내 frames, fill 비율, 원본 후보의 fps/cap |
| 비용 | CPU decode/resize/plan, GPU prefill/generate, 총 wall time·peak VRAM, 출력 토큰. scout/final·cold/warm cache·재사용 분리 |

파싱 실패가 경계 오차 표에서 빠지는 선택 효과를 보완하려고 `boundary_within_1s/2s`(양 endpoint 모두 만족)를 전체 100개로 계산하고 실패는 false로 센다. infra failure는 모델 0점으로 숨기지 않으며, 미완료로 남겨 전체 완료 판단을 보류한다.

### 8.3 Evidence coverage 진단

실제 유일 관측 시각 집합 S에 대해 사전 고정 ε=0.5초로 다음을 계산한다. 단순히 GT 안의 프레임 비중이 높다는 것을 사건 coverage와 혼동하지 않는다.

- **GT frame fraction:** GT 안의 유일 frames / 전체 유일 frames.
- **Temporal coverage:** GT와 `union([t−ε,t+ε],t∈S)`의 교집합 길이 / GT 길이.
- **Boundary coverage:** start/end 각각 `min_t |t−boundary|≤ε`, 두 경계 동시 coverage, 최소 거리(초).
- 위 값을 전체 frames와 focus-only frames에서 각각 계산한다. anchors로 이미 관측된 경계와 신규 관측을 구분한다.
- scout IoU별, GT 길이/T별, baseline B_i별, fill/fallback별 breakdown은 사후 진단임을 표시하고 N을 함께 쓴다.

GT coverage 진단은 final 생성이 끝난 뒤 evaluator에서만 계산한다. coverage가 개선되고 답변이 그대로인 것은 “관측 추가가 생성 개선으로 연결되지 않은 사례”이지 이해가 완료되었다는 증명은 아니다.

### 8.4 불확실성

기본 paired bootstrap 20,000회, seed=42, 95% percentile CI. **video ID 단위 cluster resampling**으로 같은 영상의 query를 함께 뽑고 각 replicate에서 query 가중 평균 Δ를 다시 계산한다. 네 조건과 random seeds에 같은 재표집을 적용한다. n_query=100과 n_video를 모두 보고한다. random seed 평균은 query마다 세 결과를 평균한 뒤 집계한다. 300개 random 응답을 독립 query로 세지 않는다.

2개 주비교와 여러 보조비교의 CI는 탐색적이며 다중비교 보정 없는 확증 검정이라고 표시하지 않는다. seed 변동성, 새 영상 일반화 및 다른 모델 일반화를 포함하지 않는다. CI가 0을 포함하면 “차이 없음이 증명됨”이 아니라 불확실로 판단한다.

## 9. 검증·중단·완료 기준

### 9.1 즉시 중단하는 기술적 조건

- cohort/GT/query/video mapping이 1개라도 다름, 해시 검증 실패, 기존 원본 변경 발견.
- 동일 query에서 조건별 F_i/B_i/grid가 다름, 재샘플링으로 frame 수가 다시 바뀜.
- 비균일 원본 시각이 입력에 반영되지 않음, frame/PTS 불일치 또는 무효 temporal position.
- GT 제거/변조가 Uniform·Random·Pred 계획 또는 생성 입력을 바꿈.
- 같은 source frame·resize 조건의 RGB hash가 sampler/cache 상태에 따라 달라짐.
- 저장 key 충돌·부분 JSON을 complete로 읽음·다른 config 응답이 섞임.
- 반복 OOM 또는 디코딩 오류를 해결하려면 조건별 입력을 바꿔야 함.

중단은 `aborted` 상태와 원인·마지막 완료 key·영향 범위를 기록한다. 이전 결과는 provenance에 보존하고 정상 결과와 합치지 않는다. MMCO 경고만으로 중단하지는 않되 pixels 불일치 또는 decode 실패는 위 기준에 따른다.

### 9.2 Smoke 및 full validation

- 첫 5개 모든 조건에서 frame/PTS→processor/grid→video tokens mapping을 확인한다.
- uniform adapter와 기존 prepare_pair를 대조한다. 차이는 key별로 기록하고 미해결이면 본 실행 금지.
- 반복 Uniform의 generated IDs·입력 hash를 대조한다. 차이가 있으면 cache·backend·입력 차이를 조사한다. greedy라는 이유로 재현성을 가정하지 않는다.
- sampler-only 검사는 window clipping, GT가 양끝에 있는 경우, 긴/짧은 사건, 원본 fps<8, 후보 부족, ties, parse fallback을 다룬다.
- 전량 100×조건에서 config/cohort/input hash, 예산·계획 재현성·원본 보존, evaluator 재계산을 확인한다.
- random seeds 42/43/44의 계획 hash 재현과 seed 간 실제 차이를 확인한다.
- viewer를 만들 경우 ID 순 기본 정렬, 실제 원본 시각·GT/scout/final 및 선택 frames를 대조한다. 성능 좋은 사례만 기본 표시하지 않는다.

### 9.3 사전 고정 연구 판단 기준

다음 수치는 이 pilot의 연구비 배분을 위한 **제안 기준**이며 기존 결과에서 추정한 효과 크기가 아니다. 주표 raw 기준이다. 중간 성능으로 조기 종료하지 않는다.

- **위치 oracle 신호:** GT−Uniform ΔmIoU≥+3pp이고 95% CI 하한>0, GT−Random42>0이면 후속 선택기 연구에 강한 근거. Random seed 평균과도 같은 방향인지 점검한다.
- **실용 pred 신호:** Pred−Uniform ΔmIoU≥+2pp, CI 하한>0, Pred−Random42>0, R@.5 하락≤1pp이면 training-free pred-guided 후속 cohort로 진행한다. 비용표를 함께 판단한다.
- 효과가 양수지만 CI가 0을 포함하거나 위 크기에 못 미치면 **불확실**이다. 새 untouched cohort 확대 여부를 검토하며 pilot 안에서 parameter를 맞추지 않는다.
- GT는 좋아지고 Pred는 악화되면 위치 선택/coverage 병목을 우선 조사한다. GT와 Random이 비슷하면 GT 위치 정보의 추가 가치를 주장하지 않는다.
- GT−Uniform 95% CI 상한<+3pp이면 이 고정 배치·모델·예산에서 실용 크기 근거가 약한 것으로 보고 v1 확장을 보류한다. temporal sampling 전체 가설을 폐기하지 않는다.
- GT coverage도 충분하지 않으면 sampler 설계 한계로 기록한다. coverage 향상에도 변화가 없다면 사전 지정 사례 분석 또는 별도 decoding 진단을 설계한다.

완료는 100개 mapping·전체 600 finals(random 3 seeds 포함)·scout provenance·전량 validation·source hashes·REPORT가 모두 갖춰진 상태다. primary 400만 끝나면 `primary_complete/sensitivity_pending`이며 전체 `complete`로 등록하지 않는다.

## 10. 프로비넌스와 출력 구조

서버 제안 출력 root 아래에 다음을 저장한다.

```text
results/adaptive_temporal_sampling_pilot_v1/
  SPEC.md
  config.json
  preflight.json
  cohort.json
  source_manifest.json
  code/                       # 신규 코드 snapshot, git diff, 코드 hashes
  environment/                # package lock, model/processor revision, GPU/backend
  inputs/                     # 입력 metadata·확장 prompt·PTS·grid·input hashes
  plans/{uniform,random_s42,random_s43,random_s44,gt,pred}/
  scouts/<sample_key>.json
  responses/<condition>/<sample_key>.json
  traces/<condition>/<sample_key>.json  # 선택 계측 시에만
  logs/
  status.json
  validation.json
  metrics.csv
  paired_samples.csv
  sampling_diagnostics.csv
  compute_cost.csv
  bootstrap.json
  summary.json
  REPORT.md
  index.html                  # 영상 상호작용이 필요할 때만
```

코호트에는 sample_key, dataset, video ID, 원본 영상 참조와 SHA-256, annotation 참조·hash·duration, query hash, 기존 run IDs/entry hashes를 넣는다. inference용 파일에는 GT를 분리한다. cohort 원본은 추적 가능하게 보존한다.

input/plan에는 ordered source IDs·PTS, requested/effective fps, F/B/grid/padding, anchors/focus/fill, window·seed, scout path/hash, RGB·tensor·input-ID hash, timestamp 표현과 원래 duration을 넣는다. timestamp list 자체가 GT 위치 정보를 전달하는 GT oracle 특성도 보고한다.

응답에는 run/config/cohort/input/plan hash, condition, model revision, generated IDs·EOS·원문 답변·raw parsed interval·parse status·시간/VRAM을 저장한다. GT/IoU는 생성 이후 파생 평가에서 연결하고, 기존 보관소 response schema가 요구하면 export 단계에서 결합한다.

trace는 이번 주질문에 필수가 아니다. 수집하면 네 조건에 동일한 수집기를 사용하고 생성 ID 불변을 smoke에서 확인한다. raw/processed top-30은 전체 확률 분포가 아니며 FP32 full-vocabulary entropy(nats)를 별도 보관한다. GT로 첫 오류를 정하는 digit 분석은 생성 이후 별도 analyses 버전으로만 연결한다. attention replay와 전체 logits 저장은 기본 실행에 포함하지 않는다.

각 파일의 SHA-256·bytes·생성 코드 hash·원본 참조를 source_manifest에 기록한다. 코드/모델/데이터/환경 중 어느 하나라도 미확정이면 complete 금지다. secrets·접속 토큰·모델 weights·영상 원본을 GitHub 문서 export에 포함하지 않는다.

## 11. 최종 REPORT의 최소 구성

1. 데이터셋·N_query/N_video·run/cohort/model/config/evaluator hash 및 성공한 validation 범위.
2. 기존 2/8fps historical 표와 새 equal-budget 네 조건 표를 분리. raw/rounded도 분리.
3. paired ΔIoU 및 video-cluster CI, R@.3/.5/.7, boundary/coverage/failure/fallback 표.
4. random 세 seed와 평균, uniform 반복 불일치, decoder·입력 bridge 결과.
5. final F/B equality와 누적 2F/2B·single-pass Uniform 비용, CPU 후보 준비 비용.
6. 개선·악화·불변 사례를 ID 기준으로 재현 가능하게 참조. GT oracle를 실용 성능 표에서 명확히 표시.
7. 사전 판단 기준에 따른 진행/불확실/보류, 미검증 사항과 다음 cohort. 유리한 subgroup만 전체 결론으로 제시하지 않음.

## 12. 구현자에게 넘길 실행 순서 요약

**서버 preflight로 미확인 경로와 시간 표현을 해소 → 기존 Charades 100개와 2/8fps 출처를 freeze → 샘플별 2fps F/B/grid 고정 → 공통 scout → 네 조건 계획 및 random 3 seeds freeze → 5개 smoke → 최대 700응답 실행/재사용 → 공통 parser raw/rounded 평가 및 video-cluster CI → 검증된 새 artifact 버전 등록.**

이 문서는 실행 명세다. 서버에서 구현·추론을 실행하거나 기존 실험 결과를 변경하지 않았다.

