# vtg-baselines

실행별 원본 보고서에서 설정과 결과, 진행 상태를 확인한다.

## 실행별 보고서·관련 코드

### vtg-baselines/grounding

[APPENDIX.md](../reports/experiments/vtg-baselines/results/grounding/gt_sft/pilot/96/APPENDIX.md) · [REPORT.md](../reports/experiments/vtg-baselines/results/grounding/gt_sft/pilot/96/REPORT.md) · [SPECIFICATION.md](../reports/experiments/vtg-baselines/results/grounding/gt_sft/pilot/96/SPECIFICATION.md)

현재 관련 코드 47개. 정확한 파일목록과 설정·상태 evidence는 [실행별 manifest](../EXPERIMENTS.json)에 연결했다.

## 관련 실험 대화

## 코드 백업

아래는 현재 구현의 연결이다. 역사적 실행 revision의 증명은 아니다. 공용 dependency는 [shared](shared.md)를 참조한다.

- [vtg-baselines/run.sh](../code/experiments/vtg-baselines/run.sh)
- [vtg-baselines/_lib/baseline_core.py](../code/experiments/vtg-baselines/_lib/baseline_core.py)
- [vtg-baselines/_lib/baseline_data.py](../code/experiments/vtg-baselines/_lib/baseline_data.py)
- [vtg-baselines/_lib/baseline_dev.py](../code/experiments/vtg-baselines/_lib/baseline_dev.py)
- [vtg-baselines/_lib/baseline_pairs.py](../code/experiments/vtg-baselines/_lib/baseline_pairs.py)
- [vtg-baselines/_lib/baseline_publish.py](../code/experiments/vtg-baselines/_lib/baseline_publish.py)
- [vtg-baselines/_lib/baseline_report.py](../code/experiments/vtg-baselines/_lib/baseline_report.py)
- [vtg-baselines/_lib/baseline_validate.py](../code/experiments/vtg-baselines/_lib/baseline_validate.py)
- [vtg-baselines/_lib/baseline_view.css](../code/experiments/vtg-baselines/_lib/baseline_view.css)
- [vtg-baselines/_lib/baseline_view.js](../code/experiments/vtg-baselines/_lib/baseline_view.js)
- [vtg-baselines/_lib/baseline_view.py](../code/experiments/vtg-baselines/_lib/baseline_view.py)
- [vtg-baselines/_lib/eval_baselines.py](../code/experiments/vtg-baselines/_lib/eval_baselines.py)
- [vtg-baselines/_lib/finish.py](../code/experiments/vtg-baselines/_lib/finish.py)
- [vtg-baselines/_lib/serve_index.py](../code/experiments/vtg-baselines/_lib/serve_index.py)
- [vtg-baselines/_lib/test_baseline_pairs.py](../code/experiments/vtg-baselines/_lib/test_baseline_pairs.py)
- [vtg-baselines/_lib/train_gt.py](../code/experiments/vtg-baselines/_lib/train_gt.py)
- [vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/web/baseline.css](../code/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/web/baseline.css)
- [vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/web/baseline.js](../code/experiments/vtg-baselines/artifacts/runs/grounding/gt_sft/pilot/96/web/baseline.js)
- [vtg-baselines/results/grounding/gt_sft/viewer.html](../code/experiments/vtg-baselines/results/grounding/gt_sft/viewer.html)
- [vtg-baselines/results/grounding/gt_sft/pilot/96/detail.html](../code/experiments/vtg-baselines/results/grounding/gt_sft/pilot/96/detail.html)
