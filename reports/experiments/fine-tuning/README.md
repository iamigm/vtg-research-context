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

## Image Reasoning · Charades-TimeLens pilot

영상에서 질문과 일치하는 장면을 더 정확하게 찾으려면 추가로 볼 화면을 어떻게 골라야 하는지 비교한다. 초당 약 두 장만 보는 Zero-shot, 영상 전체에서 고르게 더 보는 Uniform, 모델이 직접 세 번에 걸쳐 확인 시각을 고르는 세 가지 방법을 같은 질문으로 평가한다. 결과와 보고서는 전체 평가와 게시 검증을 마친 뒤 통합 목록에 추가한다.

[실험 명세](artifacts/runs/charades-timelens/image-reasoning/pilot/256/metadata/protocol.md) · [실행 설정](artifacts/runs/charades-timelens/image-reasoning/pilot/256/metadata/run.json) · [현재 단계](artifacts/runs/charades-timelens/image-reasoning/pilot/256/metadata/progress.json) · [실행 로그](artifacts/runs/charades-timelens/image-reasoning/pilot/256/logs/campaign.log)

```bash
cd /home/irteam/experiments/fine-tuning
python3 _lib/image_reasoning/launch.py
tail -f artifacts/runs/charades-timelens/image-reasoning/pilot/256/logs/campaign.log
```

같은 명령으로 중단된 학습과 평가를 재개한다. 이미 실행 중이면 두 번째 작업은 시작하지 않는다. `--smoke-only`는 최초 검증만 수행하고 같은 구현에서 이미 검증을 통과했으면 생략한다. `--report-only`는 채점이 끝난 실행의 보고서와 화면만 다시 만든다. `validation/complete.json`의 `complete=true`가 생성과 검증까지 마쳤음을 나타낸다.
