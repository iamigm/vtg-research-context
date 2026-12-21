# VTG 시작 시각 분기와 종료 예측

Charades-STA train 256 query에서 Base가 제안한 시작 token 하나를 바꿔 해당 행동의 greedy continuation과 tIoU를 저장한다. 같은 후보에서 최고 보상 행동을 모방한 Branch-SFT와 후보별 기대 tIoU를 최대화한 Branch-RFT를 비교한다. Charades-TimeLens pilot 96 query를 평가지로 고정했다. 위 두 조건과 GT-SFT, Base의 일반 추론은 모두 video → query 순서의 단일 greedy decoding이다.

- [실험 명세서](results/grounding/start_branch/pilot/96/SPECIFICATION.md)에서 모델, GPU, 실제 batch size와 epoch, 단계별 시간을 확인할 수 있다. `python3 -B _lib/specification.py`로 저장된 기록에서 재생성한다.
- [한국어 보고서](results/grounding/start_branch/pilot/96/REPORT.md)와 [사례·원점수·검증 부록](results/grounding/start_branch/pilot/96/APPENDIX.md)
- [계열 대표 뷰](results/grounding/start_branch/viewer.html)와 [원자료 구조](artifacts/README.md)
- [최초 실험 설계](../../vtg_h200_codex_pillot.md)와 [실행 설정](artifacts/runs/grounding/start_branch/pilot/96/metadata/config.json)

## 실행

```bash
cd /home/irteam/experiments/vtg-branch
bash run.sh test
bash run.sh prepare
bash run.sh smoke
bash run.sh run
```

실험을 처음부터 재현하려면 아래처럼 **새 프로젝트 경로**에 실행 코드만 복사한다. 출력 디렉터리와 adapter는 복사하지 않는다. 같은 디렉터리에서 다시 실행하면 저장된 query와 완료한 optimizer step을 읽고 이어서 실행한다. 재현용 사본에서 기존 서버의 목록을 변경하지 않고 계산과 MD 생성만 수행하려면 마지막 명령의 `compute`를 사용한다.

```bash
cd /home/irteam/experiments/vtg-branch
dest="../vtg-branch-replay-$(date +%Y%m%d-%H%M%S)"
mkdir "$dest" && cp -R run.sh _lib "$dest/" && cd "$dest"
bash run.sh test && bash run.sh prepare && bash run.sh smoke && bash run.sh compute
```

`run`과 `compute`는 검증된 smoke 기록이 없으면 첫 단계에서 직접 수행한다. Smoke 업데이트를 제거하고 원래 Base로 시작한다. `run`은 GPU 단계와 보고서가 끝나면 검증, 8780 통합 목록 연결, 브라우저 검사도 진행한다. 완료된 run의 수치를 다시 확인할 때는 다음 CPU 명령을 사용한다.

```bash
bash run.sh inputs
bash run.sh audit
bash run.sh report
bash run.sh publish
bash run.sh verify
```

`finalize`는 이 다섯 단계를 순서대로 실행한다. `publish`는 로컬 결과 조회용이다. 기존 실험이 덮어써지지 않도록 공통 `build_index.py`와 `family_catalog.py`를 임시 경로에서 사용해 새 계열만 생성한다. 기존 등록 목록과 새 계열을 합친 index와 catalog는 공통 8780 서버에서 메모리로 제공한다. 기존 디스크의 index, catalog, 다른 프로젝트는 유지한다. 서버가 사라졌을 때 같은 디렉터리에서 `bash run.sh publish`로 복원한다. 기존 서버 종료를 요청하지 않는다.

## 구현과 해석 범위

- `_lib/data.py`에서 기존 `fps_spatial_control.py`의 grid, temporal plan, prepare_input, TimeLens의 데이터 로더와 prompt를 재사용한다. Video ID를 먼저 분리하고 seed 42로 영상당 한 query를 선택한다. 원본 GT가 실제 영상 길이를 조금 벗어나는 경우도 보정하지 않는다.
- `_lib/core.py`에서 기존 `deterministic_rollout300.py`의 sites, parse, complete와 실행용 `rollout_cache.Evaluator`를 사용한다. 같은 prefix에서 원 확률이 가장 큰 허용 대안으로 분기 위치를 정하고 상위 세 대안까지만 선택한다. 첫 수집은 숫자와 점으로만 이루어진 token을 열거했다. 전체 1,347개 응답을 다시 검증하니 선택된 action ID는 모두 한 자리 숫자 또는 점 한 개였다. 재실행 시 열거 단계부터 이 11개로 제한한다. 실제 실행 코드의 hash와 변경 내역은 `metadata/runtime_sources.json`에 있다.
- `_lib/pilot.py`, `experiment.py`, `stages.py`가 smoke, 수집, 3개 독립 adapter의 학습과 평가를 제어한다. 학습에서 cache를 끄고 prefix를 다시 forward한다. PEFT 의존성 없이 PyTorch LoRA를 사용하며 저장한 adapter는 `core.install`과 `stages.load`로 읽는다.
- `_lib/mechanism.py`의 강제 시작과 시간 이동, residual patch는 평가용이다. 시간 이동은 영상 슬롯과 PTS를 유지한 채 실제로 샘플링한 두 프레임 단위로 수행한다. 의미 검토 자료는 원본 run의 정성 기록이며 독립 재실행에서는 자동 생성되지 않는다.
- 대응 비교의 분모는 자유 생성 96 query, 고정 후보에 보상 차이가 있는 91 query, 두 시작이 가능한 92 query, 영상 개입 16 query다. 모두 같은 평가 집합에서 나온 부분집합이므로 합산하지 않는다.

## 실행 환경

`run.sh`는 `experiments/_shared/timelens`의 복구된 Python 환경과 로컬 Qwen3-VL-8B-Instruct를 사용한다. `VTG_GPU` 기본값은 0이며 H200 한 장만 노출해야 한다. `VTG_MODEL`, `VTG_DATA_ROOT`로 로컬 모델과 데이터의 위치를 지정할 수 있다. 모델 가중치나 공통 frame cache를 옮기지 않는다.
