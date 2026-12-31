# 실행 원자료

공통 폴더 `common/charades_timelens/`에서 `split_manifest.json`과 SHA-256을 고정한다. `groups.json`, `exposure.csv`, `history.json`은 미사용 질의를 포함한 원본 그룹의 배정과 과거 노출을 기록한다. `ground_truth/`는 분할별 별도 주석이다. Test의 정답은 학습과 선택기에 전달하지 않는다. `plans/`에는 원본 PTS와 시간축 병합 단위(2장) 및 추가 sampling 계획, `pixels/`에는 GT와 무관한 uint8 화상, `inputs/`에는 실제 token·frame과 모델 입력 hash를 둔다. `responses/<tag>/<sample_key>/<condition>.json`은 생성 원문, token별 분포·entropy, log-probability를 담는다. `hidden/`의 B 벡터는 첫 응답 직전 prompt의 마지막 decoder 상태다. 이전 실행의 Train·Val 원본 응답은 새 명단에서 원본 파일, 질의, 모델과 모든 입력 텐서·설정·추론 코드의 일치가 증명된 범위만 가져온다. `validation/reuse.json`에 사용 여부를 기록한다.

실행별 자료는 `runs/charades-timelens/zero-shot-gt-sft/pilot/256/`이다. `metadata/run.json`과 `metadata/config.json`은 환경·학습 설정을 연결한다. `adapters/`와 `policy/`에는 최종·중간 가중치, 사전 처리, 학습과 보상 기록을 저장한다. `training/resume.pt`는 가장 최근 update의 재개 파일이며 완료 후에는 epoch별 재개 상태로 보존한다. `logs/campaign.log`가 자동 단계와 오류를 기록한다. `logs/prefetch.log`는 선택적인 Train·Val CPU 화상 준비 기록이다. 원본 입력의 보존 여부를 검증한 후 상위 단계가 누락 항목을 직접 생성할 수 있다.

`metadata/evaluation_lock.json`은 Test 전 코드·가중치·Val 확인 결과를 고정한다. `validation/test_actions.json`와 `validation/frozen_decisions.json`은 각각 S와 V·E의 선택을 고정한다. 다른 행동과 복제 대조 진단 생성 후 `metadata/predictions_frozen.json`을 만든다. 잠금 및 hash 확인을 거친 후에만 해당 Test GT와 결합한다. `evaluation/`의 JSONL과 `scoring/`의 teacher 기록을 재분석하여 `metrics/`의 표, `figures/`의 PNG와 PDF, 결과 폴더의 한국어 문서를 생성한다. 데이터 변경이 감지되면 중지한다.

## 현재 비교 범위

`metadata/retired_methods.json`에 등록한 관찰 위치 선택과 두 가지 후속 검증 방법 및 이들에 의존한 진단은 폐기했다. 원본 학습·평가 파일과 기존 통합 통계는 재현을 위해 보존한다. 이전 `validation/analysis.json`은 원래 실행의 검산 기록이다. 현재 분석은 `validation/baseline.json`과 `validation/gt_focus.json`을 기준으로 확인한다. 현재 표는 `metrics/{val,test}/baseline/`, `metrics/{val,test}/confidence/` 및 `metrics/gt_*.csv`를 사용한다. 후속 방법은 같은 영상에 대한 원본 입력과 비교한다.

## Fine-tuning 비교표에 후속 결과 등록

[비교 화면](../results/charades-timelens/method-comparison/viewer.html)은 Charades-TimeLens의 고정 Val 96 query와 Test 256 query를 따로 보여 준다. Zero-shot과 GT-SFT baseline을 먼저 표시한다. Zero-shot의 기본 입력과 uniform 추가 다음에 원본 Qwen이 추가 시각을 선택하는 Test 전용 대조군을 둔다. 재사용·사분구간 대조군은 Zero-shot 아래에서 펼쳐 본다. 후속 학습 방법은 최초 등록 순서를 따른다. 목록에서 두 방법을 선택하면 같은 영상에서 지표 차이와 관찰 시각을 대조할 수 있다.

새 학습 결과가 준비되면 [등록 목록](common/charades_timelens/fine_tuning_methods.json)의 `methods` 배열에 관찰 조건별로 한 항목씩 추가한다. 기존 JSONL을 직접 참조하므로 예측을 복제할 필요가 없다.

| 필드 | 의미 |
| --- | --- |
| `id` | 소문자로 시작하고 소문자, 숫자, 밑줄, 하이픈만 포함하는 고유 식별자 |
| `label` | 학습 방법과 관찰 방식이 드러나는 고유 표시명 |
| `run` | 이 프로젝트 기준으로 `artifacts/runs/` 아래의 실행 디렉터리 상대 경로 |
| `run_id` | 해당 실행의 `metadata/run.json`에 기록된 실행 ID |
| `tag` | 해당 평가 JSONL의 체크포인트 태그 |
| `condition` | uniform 2 FPS는 `B`, uniform 추가(평균 약 3 FPS)은 `U` |
| `splits` | 준비된 `val` 또는 `test`를 키로, 각 `evaluation/<split>/responses.jsonl` 파일의 SHA-256을 값으로 하는 객체 |

현재 실행과 같은 `metadata/run.json` 및 `responses.jsonl` 형식을 쓴다. 분할 hash, 원본 모델과 revision, 영상, query, GT, 길이와 입력 hash를 대조하고 각 예측의 tIoU를 다시 계산한다. 등록한 분할의 해당 조건에는 query마다 응답이 정확히 하나씩 있어야 한다. Val만 등록해도 되며 비어 있는 Test 결과는 표시하지 않는다.

추가 관찰 정책은 동일 등록 목록에서 format을 timestamp_policy로 지정한다. method는 원자료의 정책 ID, files는 분할별 evaluation 하위 상대 경로, splits는 그 파일의 SHA-256이다. 고정 epoch, GT, timestamp 범위, 원본 프레임, 실제 PTS, 최종 평가 기록의 hash를 확인한다. 무학습 대조에만 control을 true로 둔다. Val 결과만 있으면 Val 선택 메뉴에서 비교할 수 있다. Test를 검증한 방법은 실험 목록과 전체 방법 비교표에 함께 표시된다. 보고서는 해당 방법이 속한 계열의 문서로 연결된다.

공통 분할에 남긴 history.json은 데이터 노출 점검용 ID와 출처 hash를 보관한다. 재검증은 고정한 이력과 동일한 Pilot 96 식별자, 원본 영상 hash를 활용한다. source_relocation.json은 기존 평가 때의 코드 hash와 공용 함수 분리 이후의 경로 및 hash를 연결한다. 원본 평가 잠금과 예측은 변경하지 않는다.

프로젝트 루트에서 `python3 launch.py report`를 실행하면 저장된 예측으로 비교표와 샘플별 화면을 다시 만들고 검증한다. 기존 실험의 문서에는 해당 실험에서 평가한 결과만 남는다. 내장 방법 이름은 `_lib/presentation/__init__.py`에서 관리하며 기존 URL과 원자료 ID는 유지한다.

## 관찰 보상 비교 원자료

`runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/`이 실험 경로다. `metadata/run.json`에는 기존 분할과 순서, 학습 전 LoRA의 SHA-256을 기록한다. 공통 경로 `common/charades_timelens/`의 공개 manifest, 프레임 계획과 초기 입력을 사용한다. 기존 holdout의 초기 LoRA와 epoch별 query 순서를 읽기 전용으로 재사용한다. `cache/pixels/`에는 공통 RGB 캐시에 없는 프레임만 추가한다. `cache/grounder/`에는 GT가 없는 초기 응답과 균등 추가 응답을 보관한다.

`training/{A,B}/steps/`의 각 파일에는 4개 query와 query당 4개 목록, 실제 프레임·PTS와 모델 시간 표기, 답 token과 top-30 logits, 보상, advantage 및 목록 log probability가 있다. `resume.pt`는 재개용 상태다. `adapters/{A,B}/epoch_*/`에 epoch별 가중치와 확인용 hash가 저장된다. A는 별도 프로세스에서 정답 파일과 기존 채점 자료의 접근을 차단한다. `validation/access_A.json`과 `training/A/complete.json`에 파일 접근 검증을 남긴다. 학습 검증 자료 `validation/smoke.json`과 `first_*.json`으로 초기 목록·프레임·답의 일치를 확인한다.

평가 시 `metadata/policies_frozen.json`으로 양쪽 가중치를 고정한다. Val 생성 후 `metadata/evaluation_lock.json`을 만들고 Test를 실행한다. `predictions/`는 정답이 없는 원자료다. 모든 예측을 `metadata/predictions_frozen.json`에 고정한 뒤 별도 프로세스에서 Val과 Test를 채점한다. `evaluation/`에는 채점 JSONL, `metrics/`에는 분할별 CSV, `figures/`에는 PNG와 PDF, `web/`에는 비교 화면 자산과 다운로드 문서가 저장된다.

## 디렉터리와 분할 검증

`results/charades-timelens/`와 `artifacts/runs/charades-timelens/`에서 Zero-shot · GT-SFT는 `zero-shot-gt-sft/`, Entropy RL · tIoU RL은 `entropy-rl-tiou-rl/`을 사용한다. 각 계열의 대표 화면은 `viewer.html`이며 실제 Test 범위는 `pilot/256/`이다.

`common/split_sources/charades-sta/`와 `common/split_sources/prior-timelens/`에는 이전 분할의 노출 이력을 재검증할 원자료와 고유 체크포인트가 있다. 이 자료는 현행 비교에 등록하지 않는다. 보관된 원문과 실행 기록의 당시 경로는 hash 검증용 식별자다. `_lib/cohort.py`의 `history_source`와 `common/charades_timelens/source_relocation.json`으로 실제 위치를 확인한다. 현행 실행에서 쓰지 않는 과거 디코딩 캐시는 원본 영상과 sampling 기록으로 다시 만들 수 있다.

프로젝트에서 `source env.sh`를 실행한 뒤 `"$PY" -B _lib/audit_split.py`로 분할과 과거 노출을 검산한다. 검증에는 GPU가 필요하지 않다.

## Observation Bias · Val pilot 96 query

`runs/charades-timelens/observation-bias/pilot/96/`에서 `metadata/`는 복원한 원본 디코더·대화 템플릿·모델과 split hash·실행 조건, `predictions/`는 영상별 원문과 요청 순서·파싱·실제 PTS·최종 답변, `attention/`은 첫 숫자부터 각 숫자의 블록·head별 구간 attention 질량을 보관한다. `metadata/predictions_frozen.json`을 검증한 뒤에만 Val GT를 읽는다. `metrics/`의 CSV와 `figures/`의 PNG·PDF, `web/`의 샘플 목록과 보고서 PDF는 기존 영상을 복제하지 않고 원자료에서 재생성한다. `validation/complete.json`의 complete 값과 `logs/campaign.log`로 최종 검증 여부를 확인한다.

## Image Reasoning 원자료

`runs/charades-timelens/image-reasoning/pilot/256/` 아래에서 `metadata/run.json`은 고정 모델·분할·초기 가중치·학습 순서와 소스 해시, `metadata/environment.json`은 GPU와 소프트웨어 버전을 기록한다. 원본 split과 RGB는 읽기 전용으로 재사용한다. `cache/grounder`는 처음 2 FPS로 본 답과 Uniform의 답만 입력 해시와 함께 저장한다. 현 정책이 고르는 위치는 매번 새로 생성한다.

- `training/<방법>/epoch_<번호>/groups/<sample_key>.json`에서 질문 하나의 네 경로와 보상, 각 단계의 원문·실제 시각·이미지 경로를 확인한다. `context_ids`는 대화 전체의 토큰 ID다. `actions`의 각 `start`부터 해당 `ids`의 길이만큼이 정책의 손실 대상이다.
- `media/<sample_key>/<원본 프레임 번호>.png`는 모델에 넣은 해상도의 RGB다. 같은 사진은 한 번 저장하고 서로 다른 경로에서 참조한다. 한 경로 안에서는 같은 프레임을 두 번 뽑지 않는다.
- `training/<방법>/steps/`와 `resume.pt`는 반영이 끝난 optimizer update를 식별한다. epoch 가중치는 `adapters/<방법>/epoch_<번호>/`에 둔다.
- `evaluation/val/<방법>/epoch_<번호>/groups/`와 `evaluation/test/<방법>/groups/`는 greedy 결과다. `metadata/selection.json`은 세 방법의 Val 선택을 고정한다. `metadata/scored.json`은 Test 전수 채점 완료, `validation/complete.json`은 보고서와 화면 검증 완료를 나타낸다.
- `metrics/`의 CSV, `figures/`의 PNG·PDF 및 `web/`의 경량 색인은 채점 후 생성한다. 비교표의 `image_reasoning` 항목은 원자료와 대조한 뒤에만 등록한다.

## Image Reasoning Frozen

`runs/charades-timelens/image-reasoning-frozen/pilot/96/`에는 Pre-observation 학습 전 Val 96개의 샘플 색인, 비교용 JSONL, CSV, 그림과 PDF를 둡니다. `validation/interim.json`은 검증한 범위와 원자료 해시를 기록합니다.

`pilot/256/evaluation/val/B/epoch_0/`에는 가설 검증 원문과 시각, 예측이 있습니다. 이 실행의 `media/`와 `cache/vision/`은 다른 실험과 공유합니다. 중단된 실험의 전용 기록과 가중치는 실험 서버 밖의 `~/.local/share/retired-experiments/charades-timelens/post-observation/`에 보존했습니다.

## Proposal-Guided Image Reasoning

`runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/`의 고정 분할은 Train 256, Val 96, Test 256입니다. 이 실행에서 A는 Free, B는 Guided입니다.

- `metadata/spec.md`, `phase1.json`, `run.json`, `schedule.json`에 원본 명세, 모델과 입력 해시, 학습 순서 및 영상별 M·CE 측정 회차를 보존합니다. `profile.json`에는 Train 16개에서 측정한 K별 독립 실행과 공통 분기 재사용 비용이 있습니다.
- `proposals/<split>/<sample_key>.json`에 원문, 각 분기와 토큰별 확률, 선택 순서, 시간 구간별 disagreement를 기록합니다. `proposals/logits/`에는 초기 예측의 전체 어휘 logits가 있습니다. K와 M이 바뀌어도 동일 영상·동일 분기는 한 번만 사용합니다.
- `training/`, `evaluation/`, `adapters/`에 query별 경로, 시각과 프레임, 프롬프트, 보상 및 token별 advantage, 평가, optimizer와 가중치를 저장합니다. 원본 영상의 공통 픽셀과 고정 시각 쌍의 기존 visual feature는 해시를 검증한 후 읽기 전용으로 사용합니다. 추가 이미지는 `media/`에 둡니다.
- `logs/campaign.log`, `gpu.csv`, `publication.log`에서 계산과 GPU 장치 표본, 화면 갱신을 확인합니다. `validation/`에는 분기와 정책 검증, batch별 속도, 브라우저 검증을 둡니다. `metadata/selection.json`에서 Val 선택을 고정한 후 Test를 열며 `validation/complete.json`의 final이 참이면 최종 화면과 보고서까지 확인한 상태입니다.

### 방법별 상세 화면과 비교 화면

`runs/charades-timelens/method-comparison/pilot/256/web/`에 비교 화면용 JS, CSS, 그림과 다운로드 파일을 둔다. 방법별 예측은 복사하지 않는다. 비교 및 baseline 상세 화면이 공유하는 기존 등록 목록은 `runs/charades-timelens/zero-shot-gt-sft/pilot/256/web/registry.json`을 계속 사용한다. 각 분할의 sample key와 정확히 일치하는 방법의 기록만 읽는다.

`proposal-guided-image-reasoning/pilot/256/web/sources.json`은 epoch별 구간과 tIoU, 원본 경로를 포함한다. 사용자가 epoch 행을 선택하면 해당 query의 첫 예측과 선택된 실행의 대화만 원자료에서 읽는다. 첫 예측과 분기 설정이 같은 경우에는 동일한 분포가 표시된다.

### Free Single Grid

실행 위치는 `runs/charades-timelens/free-single-grid/pilot/256/`입니다. Train 256, Val 96, Test 256은 같은 manifest를 사용합니다.

- `metadata/run.json`에 모델 revision, split, 초기 LoRA, 순서와 학습 코드의 SHA-256 및 프롬프트를 기록합니다. `schedule.json`에는 각 Train query에서 질문 보상을 계산할 회차를 저장합니다. 첫 영상의 입력 해시와 토큰은 기존 Zero-shot의 Base B와 대조합니다.
- `training/{Single,Grid}/` 아래에 step별 통계, query당 네 경로의 원문과 보상, optimizer 재개 상태를 둡니다. 정상적으로 저장된 마지막 step은 `resume.pt`가 가리킵니다. `adapters/`에는 매 epoch LoRA가 저장됩니다.
- `evaluation/{val,test}/`에 greedy 단일 대화와 GT, tIoU를 저장합니다. 무결성 검증을 통과한 배치는 `metadata/updates.jsonl`에서 확인합니다. `metadata/selection.json`은 Test 직전의 고정 선택, `scored.json`은 최종 평가 완료 기록입니다.
- 실제 이미지 경로는 각 회차의 `observation.image`에 있습니다. `cells`는 빈칸을 포함한 순서, `source_pts`는 유효한 칸의 초 단위 PTS입니다. 같은 원본 프레임을 다시 요청할 수 있습니다. 이미지 수와 사용된 원본 프레임 수를 구분합니다.
- `logs/campaign.log`는 실행 로그이며 `logs/gpu.csv`는 1초마다 시각, GPU와 메모리 사용률(%), 사용량과 전체 용량(MiB), 전력(W)을 담습니다. `logs/publisher.log`는 게시 상태입니다. `validation/`에 smoke와 화면 검증, `metadata/profile.json`에 배치 실측, `metrics/`에 표, `figures/`에 PNG 및 PDF를 둡니다.

### finetuning_Cha-TimeLens_256_BeliefUpdate

이 pilot의 자료는 `runs/charades-timelens/finetuning-cha-timelens-256-beliefupdate/pilot/256/`에 있습니다. Train 256개, Val 96개, Test 256개 모두 `common/charades_timelens/split_manifest.json`에서 지정한 query만 씁니다. 각 영상의 여러 질문이 포함된 공통 정답 파일은 manifest의 sample key로 제한합니다.

- `metadata/run.json`은 분할, 초기 LoRA, 코드 해시와 실행 설정을 담습니다. `schedule.json`에서 query별 회차와 분기 유형, seed, step을 확인합니다. `scoring_prompts.json`의 문구는 동결 모델의 평가 전용입니다.
- `validation/sources.json`은 원본 608개와 모델 파일 및 계획 검증 기록입니다. `cpu.json`, `smoke.json`, `smoke_view.json`은 각각 보상 예제와 마스크, Train 연산·메모리·캐시, 네 경로의 화면 검증을 담습니다. smoke 이미지와 응답은 검사가 끝나면 남기지 않습니다.
- `training/epoch_*/groups/`에는 query당 네 경로, 실제 관측, 공통 후보와 조건부 분포, 분기별 보상이 들어 있습니다. 보상을 계산할 수 없으면 null, 동률의 advantage는 0입니다. `nodes`에서 같은 부모를 한 번만 세며 `rollouts`는 그 ID를 가리킵니다. `training/steps/`의 기록과 `training/resume.pt`의 마지막 완료 step, optimizer와 LoRA를 함께 검사합니다. 각 epoch에서 `adapters/`에 가중치를 보관합니다.
- `evaluation/val/epoch_*/`과 `evaluation/test/`는 분리합니다. 학습 전은 epoch 0입니다. `metadata/selection.json`으로 선택을 확정한 뒤 Test를 실행합니다. `metadata/updates.jsonl`은 발행할 배치의 목록이고 `metadata/scored.json`은 최종 평가 기록입니다.
- `media/observations/`에는 요청한 이미지의 PNG를 내용 해시로 저장합니다. 초기 영상과 예측은 검증한 기존 자료를 읽습니다. 각 회차의 요청 시각과 `observation.source_pts`의 실제 시각을 구분합니다. 검증용 8 FPS는 같은 영상에서 원본 PTS에 가장 가까운 프레임을 2장 단위로 추출하며, 실제 입력 FPS와 프레임 ID는 `candidates.verification_input`에 기록합니다.
- `logs/campaign.log`, `logs/gpu.csv`, `logs/publisher.log`에서 실행, GPU, 발행 상태를 확인합니다. `metrics/`의 CSV와 `web/`의 화면 자료는 완료된 배치에서 만듭니다. `validation/complete.json`의 final이 참이면 최종 보고서와 공통 비교까지 검증된 상태입니다.
