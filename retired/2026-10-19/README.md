# 2026-10-19 · 폐기와 교체 기록

한국 시각 기준으로 중단된 실행의 표본 설정과 스크립트가 기록된 날이다. 아래 사본은 이후 수집된 이력 경로에서 확인했다.

## 이전 표본으로 시작한 Span Head 실행 중단

잘못된 경로에서 두 벤치마크 각 100개를 읽어 실행을 중단하고 집계에서 제외했다. 다시 구성한 표본은 벤치마크 세 곳에서 각각 100개를 뽑았다. 날짜는 중단한 실행의 기록일이다. 이 파일은 서버의 `provenance/aborted_old_cohort`에도 이력으로 남아 있다. 현재 비교에 쓰인 코드는 별도 경로에 있다.

[이전 표본 설정](https://github.com/iamigm/vtg-research-context/blob/0bb5e20a43120de92088ca21d34338c2c84c39d3/evidence/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/protocol.json) · [집계 제외 근거](https://github.com/iamigm/vtg-research-context/blob/0bb5e20a43120de92088ca21d34338c2c84c39d3/reports/experiments/zero-shot/results/uncertainty/span_head/pilot/300/APPENDIX.md#L35) · [새 표본 기준](https://github.com/iamigm/vtg-research-context/blob/0bb5e20a43120de92088ca21d34338c2c84c39d3/reports/experiments/zero-shot/results/uncertainty/span_head/pilot/300/REPORT.md)

출처는 [`0bb5e20a43120de92088ca21d34338c2c84c39d3`](https://github.com/iamigm/vtg-research-context/commit/0bb5e20a43120de92088ca21d34338c2c84c39d3)에 보관된 코드다. 실행 당시의 리비전과 일치하는지는 별도 근거가 필요하다.

| 원래 경로 | Git blob SHA |
| --- | --- |
| [experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/scripts/monitor.py](experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/scripts/monitor.py) | [`1be17d8efaaeae685e56206af33bac9ee68af40f`](https://github.com/iamigm/vtg-research-context/blob/0bb5e20a43120de92088ca21d34338c2c84c39d3/code/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/scripts/monitor.py) |
| [experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/scripts/report.py](experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/scripts/report.py) | [`8865bddd67c63d260aefc0705433cecabc22a43e`](https://github.com/iamigm/vtg-research-context/blob/0bb5e20a43120de92088ca21d34338c2c84c39d3/code/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/scripts/report.py) |
| [experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/scripts/run.py](experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/scripts/run.py) | [`0f35170cbbb6943eb432645c6b6b4ca54ff57451`](https://github.com/iamigm/vtg-research-context/blob/0bb5e20a43120de92088ca21d34338c2c84c39d3/code/experiments/zero-shot/artifacts/runs/uncertainty/span_head/pilot/300/provenance/aborted_old_cohort/scripts/run.py) |
