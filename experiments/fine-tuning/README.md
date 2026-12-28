# Fine-tuning

## Charades-TimeLens

### Method Comparison

[방법 비교](results/charades-timelens/method-comparison/viewer.html)에서 같은 영상에 대한 두 방법의 구간 예측을 대조할 수 있다. 영상 아래에서 각 방법의 예측 과정을 펼치면 실제 입력과 중간 출력이 보인다. 왼쪽 샘플 목록의 경계선을 드래그하거나 키보드 방향키로 폭을 조절한다. 경계선을 두 번 클릭하면 기본 너비로 돌아간다.

[Free와 Proposal-Guided 상세](results/charades-timelens/proposal-guided-image-reasoning/viewer.html#split=val)에서 epoch 행을 누르면 해당 실행의 분기와 관측 대화를 읽을 수 있다. Val은 학습 전과 epoch 1~3을 모두 제공한다. Train은 epoch별 네 경로, Test는 방법별로 평가한 한 경로를 제공한다.

### Zero-shot · GT-SFT

Qwen3-VL-8B-Instruct 원본과 GT-SFT를 비교한다. 원본 모델의 사분구간별 프레임 증량, GT 분포 및 confidence 분석을 포함한다. seed 42의 고정 목록은 Train 256개, Val 96개, Test 256개다. 한 영상에 한 질의를 쓴다. 원본 Pilot의 적격 영상 88개와 질의를 Val에 유지했다. Test 256개는 과거 전체 집계에 노출된 새 분할의 holdout이다.

[결과 및 보고서](results/charades-timelens/zero-shot-gt-sft/viewer.html) · [후속 결과 등록](artifacts/README.md#fine-tuning-비교표에-후속-결과-등록) · [실험 명세서](results/charades-timelens/zero-shot-gt-sft/pilot/256/SPECIFICATION.md) · [실행 로그](artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/logs/campaign.log) · [분할 검산](artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/validation/split.json) · [원자료 관리](artifacts/README.md)

```bash
cd /home/irteam/experiments/fine-tuning
source env.sh
"$PY" -B _lib/cohort.py
python3 launch.py report
tail -f artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/logs/campaign.log
```

`report`는 고정된 예측과 기존 통계에서 표·그림·보고서·PDF를 다시 만들고 결과 화면을 검증한다. GPU 추론이나 학습이 발생하지 않는다. 기존 학습과 평가를 재개하는 대신 완료된 실행의 자료를 재사용한다.

현재 분석은 `_lib/presentation/baseline.py`와 `_lib/presentation/gt_focus.py`에서 생성한다. `validation/baseline.json`과 `validation/complete.json`으로 분석과 게시 결과를 검산한다. [폐기된 방법과 종속 진단](artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/metadata/retired_methods.json)은 후속 비교에서 제외한다.

### Entropy RL · tIoU RL

[전체 방법 비교](results/charades-timelens/method-comparison/viewer.html) · [추가 프레임 선택 결과 및 보고서](results/charades-timelens/entropy-rl-tiou-rl/viewer.html)

[실험 명세](artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metadata/TimeLens_VoI.md) · [상태](artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/metadata/progress.json) · [실행 로그](artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/logs/campaign.log) · [Train 2개 검증](artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/validation/smoke.json)

Charades-TimeLens 고정 Train 256, Val 96, Test 256 query를 재사용한다. Qwen3-VL-8B-Instruct의 decoder q/v LoRA가 0.1초 단위의 관찰 시각 목록을 생성한다. Entropy RL은 두 경계의 정수부 token entropy 감소량, tIoU RL은 tIoU 증가량으로 학습한다. 두 조건은 같은 초기 가중치, query 순서, optimizer와 목록 문법을 쓴다. 초기 답과 추가 관찰 후 답은 LoRA를 끈 원본 모델이 각각 greedy로 생성한다.

아래 명령은 새 실행과 재개에 공통으로 사용한다. 이미 실행 중인 경우 두 번째 프로세스는 시작하지 않는다.

```bash
cd /home/irteam/experiments/fine-tuning
python3 _lib/voi/launch.py
tail -f artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/logs/campaign.log
```

`--smoke-only`는 검증까지만 실행한다. 채점이 끝나면 `python3 _lib/voi/launch.py --report-only`로 결과와 PDF를 다시 생성할 수 있다. 명세와 공통 입력, 소프트웨어 버전, 원본 모델을 그대로 두고 기존 실행을 재개한다. 학습은 마지막으로 저장된 optimizer update부터, 평가는 미완료 query부터 이어진다. Val은 두 방법의 모든 epoch 가중치를 사용하며 최종 가중치는 모두 epoch 5로 고정했다. 기존 Test에서 Zero-shot과 GT-SFT의 uniform 2 FPS 및 uniform 추가(평균 약 3 FPS), 원본 Qwen의 추가 시각 선택과 두 RL 정책을 비교한다. mIoU와 R@0.3, R@0.5, R@0.7을 함께 집계한다.

결과는 채점과 게시 검증이 끝나면 `results/charades-timelens/entropy-rl-tiou-rl/pilot/256/REPORT.md`와 계열 대표 뷰에서 확인한다. 완료 기준은 `artifacts/runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/validation/complete.json`의 `complete=true`다.

## Observation Bias · Charades-TimeLens Val pilot 96 query

학습 전 Qwen3-VL-8B-Instruct로 관찰 시각 생성과 원본 프레임 매핑을 구분한다. 고정 split의 Val 96개만 사용한다. Test 256개는 기존 집계 재검산에만 쓰며 별도 Test 추론은 수행하지 않는다.

```bash
cd /home/irteam/experiments/fine-tuning
python3 _lib/observation_bias/launch.py
```

위 명령은 미완료 영상부터 재개한다. 2개 검증과 Val 전체 추론 후에만 GT를 읽어 평가하며, 원자료가 고정된 뒤에는 `python3 _lib/observation_bias/launch.py --report-only`로 보고서와 결과 화면만 다시 생성한다. [실행 로그](artifacts/runs/charades-timelens/observation-bias/pilot/96/logs/campaign.log)에서 진행 상태를 확인한다. 완료 시 `results/charades-timelens/observation-bias/pilot/96/REPORT.md`와 계열 대표 뷰가 생성된다.

## Image Reasoning (중단)

[실행 명세](artifacts/runs/charades-timelens/image-reasoning/pilot/256/metadata/protocol.md)와 [로그](artifacts/runs/charades-timelens/image-reasoning/pilot/256/logs/campaign.log)는 과거 실행 기록입니다. 이 실행은 비교 목록에 포함하지 않습니다.

## Image Reasoning Frozen (중단)

Charades-TimeLens pilot의 Pre-observation 학습 전 Val 96개만 게시합니다. 첫 예측과 가설을 세 번 확인한 후의 예측을 같은 영상에서 비교합니다. Test 결과는 없습니다.

[영상별 결과](results/charades-timelens/image-reasoning-frozen/viewer.html) / [한국어 보고서](results/charades-timelens/image-reasoning-frozen/pilot/96/REPORT.md)

프로젝트 루트에서 아래 명령으로 이미 저장된 Val 결과와 보고서를 재생성합니다.

```bash
source env.sh
CUDA_VISIBLE_DEVICES='' "$PY" -B -m image_reasoning_frozen.interim
```

## Proposal-Guided Image Reasoning

Charades-TimeLens pilot의 Train 256개, Val 96개, Test 256개를 사용합니다. 각 영상의 첫 예측에서 추가 구간을 생성한 뒤 같은 초기 모델에서 Free Image Reasoning과 Proposal-Guided Image Reasoning을 각각 3 epoch 학습합니다. 같은 질문을 어느 시점에서 확인할지 정책이 정합니다. Guided에만 추가 구간을 보여 줍니다.

[샘플별 결과와 보고서](results/charades-timelens/proposal-guided-image-reasoning/viewer.html) · [원본 명세](artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/metadata/spec.md) · [실행 로그](artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/logs/campaign.log) · [게시 로그](artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/logs/publication.log)

프로젝트 루트에서 아래 첫 명령으로 시작하거나 중단 지점에서 재개합니다. 진행 중인 같은 작업이 있으면 중복으로 실행되지 않습니다.

```bash
cd /home/irteam/experiments/fine-tuning
python3 _lib/proposal_guided_image_reasoning/launch.py
tail -f artifacts/runs/charades-timelens/proposal-guided-image-reasoning/pilot/256/logs/campaign.log
```

보고서만 다시 만들려면 실행이 멈춘 상태에서 같은 명령에 `--report-only`를 붙입니다. `--branch-smoke`는 분기 검증과 속도 측정까지, `--phase1-only`는 Train·Val 후보 생성까지, `--smoke-only`는 Phase 2 검증과 batch 측정까지 실행합니다. 각 단계는 원자료의 해시와 진행 기록을 확인하고 완료한 구간은 재사용합니다. 정책 학습 중 중단되면 마지막으로 저장한 optimizer 갱신 이후의 미완료 batch만 같은 seed로 다시 생성합니다.

## Free Single Grid

[샘플별 대화와 한국어 보고서](results/charades-timelens/free-single-grid/viewer.html)를 연 뒤 샘플과 epoch를 선택하면 실제로 입력한 이미지와 모델의 답변을 볼 수 있습니다. 비교 대상은 Single과 Grid입니다. 두 조건 모두 같은 2 FPS 영상과 첫 예측에서 출발해 한 대화 안에서 질문, 시각, 이미지 한 장, 답변을 세 번 누적합니다. Single에는 한 시점의 프레임을, Grid에는 중앙과 주변을 시간순으로 배치한 한 장의 이미지를 줍니다. 동일 영상에서는 두 방법의 이미지 해상도와 토큰 수가 같습니다.

아래 명령은 같은 실행의 마지막으로 완료된 step에서 재개합니다. 실행 중이면 중복 학습을 막습니다. 학습과 별도로 실행되는 CPU 프로세스가 평가 배치가 끝날 때마다 샘플과 지표를 반영합니다. 학습 전 및 매 epoch의 Val이 끝나면 방법별로 가장 높은 Val mIoU의 가중치를 확정합니다. 두 Test 평가가 모두 끝나면 공통 비교 목록에 등록합니다.

```bash
cd /home/irteam/experiments/fine-tuning
python3 _lib/free_single_grid/launch.py
tail -f artifacts/runs/charades-timelens/free-single-grid/pilot/256/logs/campaign.log
```

별도 학습 없이 저장된 실험의 상태를 검사하려면 다음 명령을 실행합니다.

```bash
cd /home/irteam/experiments/fine-tuning
source env.sh
CUDA_VISIBLE_DEVICES="" "$PY" -B -m free_single_grid.verify_state
```

## finetuning_Cha-TimeLens_256_BeliefUpdate

[관측별 결과와 보고서](results/charades-timelens/finetuning-cha-timelens-256-beliefupdate/viewer.html)에서 영상과 초기 예측, 세 번의 관측 및 판단, 각 구간과 GT를 비교합니다. 이 pilot은 기존 Single과 같은 영상당 한 query를 사용합니다. Train 256개와 Val 96개, Test 256개는 서로 겹치지 않습니다. 기존 Zero-shot과 Single은 저장된 결과를 참조합니다.

학습 전과 1·2·3 epoch 직후에 같은 대화 형식으로 Val을 평가합니다. mIoU가 가장 높은 시점을 고정하고 동률이면 이른 시점을 택합니다. 이 선택으로만 Test를 한 번 실행합니다. 결과는 평가 배치와 optimizer step이 저장될 때 갱신됩니다.

아래 명령은 중단된 실행을 같은 run ID에서 재개합니다. 실행 중인 프로세스나 GPU 사용자가 있으면 새로 시작하지 않습니다.

```bash
cd /home/irteam/experiments/fine-tuning
python3 _lib/belief_update/launch.py
tail -f artifacts/runs/charades-timelens/finetuning-cha-timelens-256-beliefupdate/pilot/256/logs/campaign.log
```

저장된 상태의 무결성만 확인하려면 같은 디렉터리에서 다음 명령을 실행합니다.

```bash
source env.sh
CUDA_VISIBLE_DEVICES="" "$PY" -B -m belief_update.verify_state
```

실행이 끝나고 보고서만 다시 만들 때는 같은 환경에서 `CUDA_VISIBLE_DEVICES="" "$PY" -B -m belief_update.publisher --once`를 사용합니다. [원자료 안내](artifacts/README.md)에서 재개와 선택 기록의 위치를 확인할 수 있습니다.
