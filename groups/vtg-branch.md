# 시작 시각 분기와 종료 예측

각 실행의 보고서와 설정, 모델별 평가 결과를 함께 확인한다. 파일럿과 전체 평가는 별도로 해석한다.

## 실행별 보고서·관련 코드

### vtg-branch/grounding

[APPENDIX.md](../reports/experiments/vtg-branch/results/grounding/start_branch/pilot/96/APPENDIX.md) · [REPORT.md](../reports/experiments/vtg-branch/results/grounding/start_branch/pilot/96/REPORT.md) · [SPECIFICATION.md](../reports/experiments/vtg-branch/results/grounding/start_branch/pilot/96/SPECIFICATION.md)

현재 관련 코드 26개. 정확한 파일목록과 설정·상태 evidence는 [실행별 manifest](../EXPERIMENTS.json)에 연결했다.

## 관련 실험 대화

## 코드 백업

아래는 현재 구현의 연결이다. 역사적 실행 revision의 증명은 아니다. 공용 dependency는 [shared](shared.md)를 참조한다.

- [vtg-branch/run.sh](../code/experiments/vtg-branch/run.sh)
- [vtg-branch/_lib/audit.py](../code/experiments/vtg-branch/_lib/audit.py)
- [vtg-branch/_lib/comparison.py](../code/experiments/vtg-branch/_lib/comparison.py)
- [vtg-branch/_lib/core.py](../code/experiments/vtg-branch/_lib/core.py)
- [vtg-branch/_lib/data.py](../code/experiments/vtg-branch/_lib/data.py)
- [vtg-branch/_lib/detail.py](../code/experiments/vtg-branch/_lib/detail.py)
- [vtg-branch/_lib/experiment.py](../code/experiments/vtg-branch/_lib/experiment.py)
- [vtg-branch/_lib/input_checks.py](../code/experiments/vtg-branch/_lib/input_checks.py)
- [vtg-branch/_lib/mechanism.py](../code/experiments/vtg-branch/_lib/mechanism.py)
- [vtg-branch/_lib/pilot.py](../code/experiments/vtg-branch/_lib/pilot.py)
- [vtg-branch/_lib/publish.py](../code/experiments/vtg-branch/_lib/publish.py)
- [vtg-branch/_lib/report.py](../code/experiments/vtg-branch/_lib/report.py)
- [vtg-branch/_lib/serve_index.py](../code/experiments/vtg-branch/_lib/serve_index.py)
- [vtg-branch/_lib/specification.py](../code/experiments/vtg-branch/_lib/specification.py)
- [vtg-branch/_lib/stages.py](../code/experiments/vtg-branch/_lib/stages.py)
- [vtg-branch/_lib/verify.py](../code/experiments/vtg-branch/_lib/verify.py)
- [vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/web/detail.js](../code/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/web/detail.js)
- [vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/web/style.css](../code/experiments/vtg-branch/artifacts/runs/grounding/start_branch/pilot/96/web/style.css)
- [vtg-branch/results/grounding/start_branch/viewer.html](../code/experiments/vtg-branch/results/grounding/start_branch/viewer.html)
- [vtg-branch/results/grounding/start_branch/pilot/96/detail.html](../code/experiments/vtg-branch/results/grounding/start_branch/pilot/96/detail.html)
