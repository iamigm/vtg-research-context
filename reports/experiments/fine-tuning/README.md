# Fine-tuning

## Charades-TimeLens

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

[전체 방법 비교](results/charades-timelens/zero-shot-gt-sft/viewer.html) · [추가 프레임 선택 결과 및 보고서](results/charades-timelens/entropy-rl-tiou-rl/viewer.html)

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

## Image Reasoning · Charades-TimeLens pilot (중단)

기존 실험은 중단했다. 아래 명령은 해당 실행의 재현 기록이다. 후속 실험은 Image Reasoning · Frozen을 사용한다.

영상에서 질문과 일치하는 장면을 더 정확하게 찾으려면 추가로 볼 화면을 어떻게 골라야 하는지 비교한다. 초당 약 두 장만 보는 Zero-shot, 영상 전체에서 고르게 더 보는 Uniform, 모델이 직접 세 번에 걸쳐 확인 시각을 고르는 세 가지 방법을 같은 질문으로 평가한다. 결과와 보고서는 전체 평가와 게시 검증을 마친 뒤 통합 목록에 추가한다.

[실험 명세](artifacts/runs/charades-timelens/image-reasoning/pilot/256/metadata/protocol.md) · [실행 설정](artifacts/runs/charades-timelens/image-reasoning/pilot/256/metadata/run.json) · [현재 단계](artifacts/runs/charades-timelens/image-reasoning/pilot/256/metadata/progress.json) · [실행 로그](artifacts/runs/charades-timelens/image-reasoning/pilot/256/logs/campaign.log)

```bash
cd /home/irteam/experiments/fine-tuning
python3 _lib/image_reasoning/launch.py
tail -f artifacts/runs/charades-timelens/image-reasoning/pilot/256/logs/campaign.log
```

같은 명령으로 중단된 학습과 평가를 재개한다. 이미 실행 중이면 두 번째 작업은 시작하지 않는다. `--smoke-only`는 최초 검증만 수행하고 같은 구현에서 이미 검증을 통과했으면 생략한다. `--report-only`는 채점이 끝난 실행의 보고서와 화면만 다시 만든다. `validation/complete.json`의 `complete=true`가 생성과 검증까지 마쳤음을 나타낸다.

## Image Reasoning · Frozen (중단)

Pre-observation 2 epoch의 Val 평가 도중 중단했습니다. 저장된 원자료, 중간 결과와 가중치는 보존합니다. 아래 실행 방법은 이전 실험의 재현 기록입니다.

Charades-TimeLens pilot Train 256 / Val 96 / Test 256에서 무엇을 확인할지와 언제 볼지만 학습한다. Post-observation은 질문에 답을 얻고 Pre-observation은 가설을 검증한다. 두 정책의 Val 선택을 고정한 후 Test를 한 번 평가한다.

[실험 명세](artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/256/metadata/protocol.md) · [실행 로그](artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/256/logs/campaign.log) · [현재 단계](artifacts/runs/charades-timelens/image-reasoning-frozen/pilot/256/metadata/progress.json)

프로젝트 루트에서 `python3 _lib/image_reasoning_frozen/launch.py`로 시작 또는 재개한다. 채점이 끝나면 입력 검증과 통계 분석, 한국어 보고서, 샘플 화면, 기존 방법과의 비교 등록이 자동으로 이어진다.

### Val 96개 중간 결과

[영상별 비교](results/charades-timelens/image-reasoning-frozen/viewer.html?view=pilot%2F96%2Fdetail.html) · [한국어 보고서](results/charades-timelens/image-reasoning-frozen/pilot/96/REPORT.md) · [부록](results/charades-timelens/image-reasoning-frozen/pilot/96/APPENDIX.md)

Post의 학습 전 및 1~3 epoch, Pre의 학습 전 평가를 같은 Val 96개에서 비교한다. Train으로 전환하면 Post 3개 epoch의 경로를 살펴볼 수 있다. 중간 보고서는 해당 시점의 고정 기록이다.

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
