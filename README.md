# 동영상 시간축 접지 연구 (Video Temporal Grounding)

[웹 IDE 경로](https://github.com/iamigm/vtg-research-context/tree/main) · [날짜별 폐기·교체 사유](https://github.com/iamigm/vtg-research-context/tree/main/retired) · [수집과 배포](docs/backup.md)

이 문서는 main의 두 번째 부모에 보관한 실험 기록이다. 아래 상대 링크는 이 커밋을 기준으로 한다.

자연어 질의가 가리키는 사건이 영상에서 언제 시작하고 끝나는지 추정한다. 이 저장소에는 입력 프레임의 수와 시간적 배치를 바꾼 실험, 여러 추론 경로에서 얻은 후보 구간을 검증해 예측을 수정한 실험의 코드와 기록을 모았다.

**핵심 결과**　900개 질의에서 최초 예측의 평균 구간 중첩도(mIoU)는 51.95%였다. Levin Search의 탐색 예산을 512로 설정했을 때 검증 점수가 가장 높은 후보를 직접 선택하면 47.35%, 후보와 점수를 함께 제시해 구간을 다시 예측하면 53.47%였다. [전체 결과 보기](reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/REPORT.md)

[실험별 결과표](supplement/TABLES.md) · [압축 CSV와 복원 방법](supplement/SERVER_TABLES.md) · [논문 목록과 FPS 비교표](supplement/) · [실험 화면 사용법](examples/) · [새 실험 보관 기준](docs/backup.md)

**실험 화면 열기**　[Qwen 배포 안내](https://github.com/iamigm/local-ai-studio/tree/main/deploy)에 따라 보고서 서버에서 결과 탐색을 연다. 9,404건의 예측과 Attention 수치를 검색할 수 있다. 두 대표 사례에 실측 행렬 네 개와 시간별 분포를 보여 주는 MP4 두 편을 연결했다. 데이터셋 영상은 공개 사본에서 제외했다.

**결과 탐색**　Qwen Studio의 실험 목록에서 보고서 표를 검색·정렬하고, 관련 CSV와 그림, 재생 예시를 확인할 수 있다. [배포 방법](docs/backup.md) · [미연결 경로 조사](docs/linked-resources.md)

## 실험별 결과

모델에 영상과 질의를 차례로 입력했다. 각 실험 안에서는 모든 조건에 동일한 질의를 사용했다.

| 실험 | 질의 수 | 비교 조건 | 결과 자료 |
| --- | ---: | --- | --- |
| 기준 성능 평가 | 9,404 | Qwen3-VL-8B-Instruct, 2 fps | [데이터셋별 성능](reports/experiments/zero-shot/results/baseline/all_zeroshot/overview/REPORT.md) |
| 프레임 수 | 300 | 프레임당 목표 화소 수를 100,352로 고정하고 2·4·8 fps 비교 | [Instruct와 Thinking 비교](reports/experiments/zero-shot/results/sampling/fps_spatial_control/pilot/300/REPORT.md) |
| 시간적 배치 | 900 | 총 프레임 수를 고정하고 균등 배치와 정답 구간·경계 집중 배치 비교 | [밀도별 성능](reports/experiments/zero-shot/results/sampling/spatial_allocation/allocation_sweep/pilot/900/APPENDIX.md) |
| 후보 탐색·검증 | 900 | 탐색 전략 3종과 탐색 예산 3단계를 조합한 9개 조건 | [후보 탐색](reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/REPORT.md) · [최종 예측](reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/REPORT.md) |

시간적 배치 실험은 정답 위치를 미리 알 때의 효과를 측정한다. 후보 탐색 실험에서 정답과 가장 많이 겹치는 후보도 사후 분석에만 사용한다. 두 경우 모두 실제 추론에서 정답 없이 얻은 최종 예측과 구분한다.

## 후보 탐색·검증 실험 재현 절차

1. **입력 준비**　TimeLens-Bench의 [질의 목록](evidence/experiments/zero-shot/artifacts/common/cohorts/nested_pilot_v1/pilot_900/samples.json)에 따라 Charades, ActivityNet, QVHighlights에서 각 300개씩 총 900개 질의를 선정한다. 2 fps로 추출한 프레임과 질의별 최초 예측을 준비한다.
2. **후보 탐색**　Qwen3-VL-8B-Instruct로 후보 구간을 생성한다. [탐색 설정](evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/config.json)에 따라 세 전략(Levin Search, Native Mass, Numeric Novelty)을 세 가지 예산(512, 1,024, 2,048)에서 각각 실행한다.
3. **후보 검증 및 최종 예측**　Qwen2.5-VL-7B-Instruct로 각 후보 구간의 영상과 질의의 일치도를 평가한다. [검증 설정](evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/config.json)에 따라 후보 구간과 점수를 생성 모델에 함께 제공해 시작과 끝을 다시 예측한다.
4. **결과 확인**　[탐색 기록](evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/status.json)과 [검증 기록](evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/status.json)에서 각각 900건의 완료 여부를 확인한다. [결과표](reports/experiments/zero-shot/results/rollout/probability_budget/pilot/900/end_to_end/REPORT.md)에서 최초 예측(`greedy`)과 최종 예측(`reviewed`)의 mIoU를 비교한다.

## 주요 코드 구조

[추론 경로 전개와 평가에 사용한 코드](code/experiments/zero-shot/artifacts/runs/rollout/) 중 900개 질의 실험의 주요 파일만 표시했다. 최초 예측 단계에서는 첫 300개 질의의 결과를 재사용하고 나머지 600개를 추가로 처리했다.

![rollout 디렉터리의 최초 예측, 후보 탐색, 구간 검증 및 평가 코드 구조](docs/rollout-pipeline.svg)

[최초 예측](code/experiments/zero-shot/artifacts/runs/rollout/deterministic/pilot/900/code/deterministic_rollout900.py) · [추론 경로 전개](code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/code/probability_budget_search.py) · [후보 검증](code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_models.py) · [최종 예측](code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_runtime.py) · [평가 지표 집계](code/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/code/probability_completion_report.py)

## 실행 환경과 검증 방법

원 실험에서는 NVIDIA H200 GPU 1개(141 GB), BF16, FlashAttention 2를 사용했다. 저장소의 기록만으로도 아래와 같이 완료 건수와 집계 결과를 확인할 수 있다. 모델 추론을 다시 실행하려면 원본 영상, 모델 가중치, 프레임 캐시와 선행 실험의 입력·예측 기록이 필요하다.

<details>
<summary>저장된 결과 확인하기 · Python 3, GPU 불필요</summary>

저장소 최상위 디렉터리에서 실행한다. 두 단계의 완료 건수와 아홉 가지 조건을 확인하고, 이미 집계된 mIoU를 백분율로 표시한다.

```bash
python3 - <<'PY'
import json
from pathlib import Path

run = Path("rollout/probability_budget/pilot/900")
evidence = Path("evidence/experiments/zero-shot/artifacts/runs") / run
results = Path("reports/experiments/zero-shot/results") / run
for stage in (evidence, evidence / "end_to_end"):
    status = json.loads((stage / "metadata/status.json").read_text(encoding="utf-8"))
    assert status["state"] == "complete" and status["completed"] == status["total"] == 900

report = (results / "end_to_end/REPORT.md").read_text(encoding="utf-8")
rows = [[cell.strip() for cell in line.strip("|").split("|")]
        for line in report.splitlines() if line.startswith("| ")]
initial, = [float(row[4].split()[0]) for row in rows if row[0] == "greedy"]
scores = {(row[0], int(row[1])): float(row[4].split()[0])
          for row in rows if len(row) >= 5 and row[2:4] == ["reviewed", "900"]}
assert set(scores) == {(m, b) for m in ("levin", "native_mass", "numeric_novelty")
                              for b in (512, 1024, 2048)}
print(f"최초 예측 {initial:.2%} / 검증 후 {min(scores.values()):.2%} ~ {max(scores.values()):.2%}")
PY
```

예상 출력은 `최초 예측 51.95% / 검증 후 52.47% ~ 53.47%`이다.

</details>

<details>
<summary>원 실험 환경에서 후보 탐색과 검증 다시 실행하기</summary>

아래 명령은 원 서버와 같은 디렉터리 구성과 가상환경을 갖춘 환경에서 사용한다. 공개 저장소는 실험 기록 보관용이며, 복제한 디렉터리만으로 전체 추론을 실행할 수 없다.

- 원 실험의 `experiments/zero-shot`에서 시작한다. `.venv`, `_lib`, `artifacts`와 모델 등록 정보, 공통 전처리 코드, 결과 서버 스크립트와 보고서 생성용 HTML 서식을 준비한다.
- `artifacts/runs/rollout/deterministic/pilot/900/` 아래에 질의별 `inputs`와 `rollouts`가 필요하다. 표본 300개와 600개 목록은 900개 목록의 앞부분과 일치해야 한다.
- 전체 분석에는 생성·검증 모델과 별도로 Qwen3-VL-Embedding-8B가 필요하다. 임베딩 분석 점수는 최종 예측에 입력하지 않는다.
- 새 실행에는 비어 있는 출력 경로를 사용한다. 기존 질의 결과가 있으면 `prepare`가 중단된다. 실행 당시 코드와 일치하는지는 [탐색 파일 목록](evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/metadata/manifest.json)과 [검증 파일 목록](evidence/experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/end_to_end/metadata/manifest.json)의 SHA-256 값으로 대조할 수 있다.

**후보 탐색**　[실행 관리 코드](code/experiments/zero-shot/_lib/probability_budget_manage.py)가 입력 파일을 확인한 뒤 실행용 코드와 설정을 저장한다. GPU 사전 점검을 통과한 후 탐색을 시작한다.

```bash
export PYTHONPATH="$PWD/_lib"
run=artifacts/runs/rollout/probability_budget/pilot/900
.venv/bin/python _lib/probability_budget_manage.py prepare
.venv/bin/python "$run/code/probability_budget_runtime.py" --smoke
.venv/bin/python _lib/probability_budget_manage.py launch
```

**후보 검증 및 최종 예측**　탐색은 백그라운드에서 진행된다. 단일 GPU에서는 `$run/metadata/status.json`의 완료 건수가 900인지 확인한 뒤 [후속 실행](code/experiments/zero-shot/_lib/probability_completion_manage.py)을 시작한다.

```bash
.venv/bin/python _lib/probability_completion_manage.py prepare
.venv/bin/python _lib/probability_completion_manage.py launch
```

후속 실행 상태는 `$run/end_to_end/metadata/status.json`에 기록된다. 결과표에서 `proposal_only`는 후보만 제공한 조건이며, `reviewed`는 검증 점수도 함께 제공한 조건이다.

</details>

## 기록 찾아보기

[실험별 개요](EXPERIMENTS.md) · [코드·설정·결과 목록](EXPERIMENTS.json) · [실험 변경 이력](EXPERIMENT_HISTORY.md) · [관련 대화 목록](CONVERSATIONS.json) · [기록 관리 원칙](AGENTS.md)
