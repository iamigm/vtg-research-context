# 2026-11-02 · 폐기와 교체 기록

공간 해상도 비통제 실험의 정리 기록은 12:17:26 KST다. 기존 8 FPS 비교 코드가 빠진 사실은 19:38:41 KST 수집본에서 확인했다. 두 항목의 날짜는 정리 기록을 기준으로 했다.

## 8 FPS 비교 코드 철거

시각 토큰 총량을 고정한 채 FPS를 올리면 프레임당 해상도도 바뀐다. 최대 768프레임 제한이 있는 영상은 실제로 입력되는 FPS도 달라진다. 시간 샘플링만의 효과를 분리하기 어려워 기존 비교를 폐기하고 공간 예산을 통제한 비교로 전환했다.

[코드가 빠진 이력](https://github.com/iamigm/vtg-research-context/blob/0bb5e20a43120de92088ca21d34338c2c84c39d3/EXPERIMENT_HISTORY.md#L151-L166) · [후속 실험](https://github.com/iamigm/vtg-research-context/blob/0bb5e20a43120de92088ca21d34338c2c84c39d3/groups/spatial-sampling.md)

출처는 [`75d856ce627c183ef8c8c85932eef249a5d0d3b5`](https://github.com/iamigm/vtg-research-context/commit/75d856ce627c183ef8c8c85932eef249a5d0d3b5)에 보관된 코드다. 실행 당시의 리비전과 일치하는지는 별도 근거가 필요하다.

| 원래 경로 | Git blob SHA |
| --- | --- |
| [experiments/zero-shot/_lib/pilot_8fps_traces.py](experiments/zero-shot/_lib/pilot_8fps_traces.py) | [`65b64ced08d3e485bb1e5bd7893ce729a38cef66`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/_lib/pilot_8fps_traces.py) |
| [experiments/zero-shot/_lib/pilot_8fps.py](experiments/zero-shot/_lib/pilot_8fps.py) | [`7eb819ab1ae5fb1ea466f90702905ec369664f34`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/_lib/pilot_8fps.py) |
| [experiments/zero-shot/_lib/report_pilot_8fps.py](experiments/zero-shot/_lib/report_pilot_8fps.py) | [`b351658767e1985f0409840ed9a3d95bab5cb10c`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/_lib/report_pilot_8fps.py) |
| [experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/code/response_only_runner.py](experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/code/response_only_runner.py) | [`ab4f8aeb6a96abfffccc2852955a5796a3c32bc8`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/code/response_only_runner.py) |
| [experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/performance/code/before_pilot_8fps_traces.py](experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/performance/code/before_pilot_8fps_traces.py) | [`6f3fa23caaa6fde9274a2fe25f25b710829f0107`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/performance/code/before_pilot_8fps_traces.py) |
| [experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/performance/code/before_pilot_8fps.py](experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/performance/code/before_pilot_8fps.py) | [`a4146aec768c09c7db996a39a81b12a9ce659262`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/performance/code/before_pilot_8fps.py) |
| [experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/performance/code/benchmark.py](experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/performance/code/benchmark.py) | [`4ceb939dd9b08c4933b575a7e650098c85d0bcde`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/artifacts/runs/thinking_vs_instruct_8fps_v1/performance/code/benchmark.py) |

## 공간 해상도를 통제하지 않은 실험의 전용 구현

시간 샘플링 효과와 공간 해상도 효과가 섞여 기존 실험 10건의 결과를 폐기했다. 아래 파일은 폐기된 실행 ID를 직접 쓰거나 해당 실행 설정을 가져오는 당시의 전용 코드다. 이 날짜의 공개 사본을 보존했다. 서버에서 같은 경로가 삭제됐다는 의미는 없으며, 지금도 사용되는 공용 모듈은 분류에서 제외했다. 폐기한 결과나 캐시는 복원하지 않았다.

[폐기한 실행 목록](https://github.com/iamigm/vtg-research-context/blob/0bb5e20a43120de92088ca21d34338c2c84c39d3/evidence/experiments/zero-shot/artifacts/maintenance/spatial_reset_20261102.json) · [공간 통제 기준](https://github.com/iamigm/vtg-research-context/blob/0bb5e20a43120de92088ca21d34338c2c84c39d3/groups/spatial-sampling.md)

출처는 [`75d856ce627c183ef8c8c85932eef249a5d0d3b5`](https://github.com/iamigm/vtg-research-context/commit/75d856ce627c183ef8c8c85932eef249a5d0d3b5)에 보관된 코드다. 실행 당시의 리비전과 일치하는지는 별도 근거가 필요하다.

| 원래 경로 | Git blob SHA |
| --- | --- |
| [experiments/zero-shot/_lib/boundary_oracle_analysis.py](experiments/zero-shot/_lib/boundary_oracle_analysis.py) | [`891ca3c0580f451cbe15224ca5c66012f5e282dc`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/_lib/boundary_oracle_analysis.py) |
| [experiments/zero-shot/_lib/gt_actual_density.py](experiments/zero-shot/_lib/gt_actual_density.py) | [`dc158f4cf8afc525e9a705d2e3d9411a3ba1f714`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/_lib/gt_actual_density.py) |
| [experiments/zero-shot/_lib/gt_density_combined.py](experiments/zero-shot/_lib/gt_density_combined.py) | [`b51fe83f2754361c00661efe37c78a8f52a4cc45`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/_lib/gt_density_combined.py) |
| [experiments/zero-shot/_lib/gt_density_pilot.py](experiments/zero-shot/_lib/gt_density_pilot.py) | [`3aed254858a8ce92975ddda540e7559e8454978c`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/_lib/gt_density_pilot.py) |
| [experiments/zero-shot/_lib/gt_density_sweep.py](experiments/zero-shot/_lib/gt_density_sweep.py) | [`397f021c1895139a16d9b605e0e3af4ed8dc40d8`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/_lib/gt_density_sweep.py) |
| [experiments/zero-shot/_lib/gt_fraction_comparison.py](experiments/zero-shot/_lib/gt_fraction_comparison.py) | [`aee869720ea14b9bcc1af9dc8a8f852fe3811a87`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/_lib/gt_fraction_comparison.py) |
| [experiments/zero-shot/_lib/gt_threshold_report.py](experiments/zero-shot/_lib/gt_threshold_report.py) | [`f67777c2581808826b4f6d81c3f8d9cb5f93fcd8`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/_lib/gt_threshold_report.py) |
| [experiments/zero-shot/_lib/gt_video_fraction_axes.py](experiments/zero-shot/_lib/gt_video_fraction_axes.py) | [`66ddac9975848cb17c3c2716561f96dacd640ba1`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/_lib/gt_video_fraction_axes.py) |
| [experiments/zero-shot/_lib/pilot900_actual.py](experiments/zero-shot/_lib/pilot900_actual.py) | [`9b3c78ec6ba7da2d7ffda44430dcd75a8e7393ae`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/_lib/pilot900_actual.py) |
| [experiments/zero-shot/_lib/pilot900_extent.py](experiments/zero-shot/_lib/pilot900_extent.py) | [`f623b3e6aba2d8a38516a2bc6fd5dd562bb0b3e0`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/_lib/pilot900_extent.py) |
| [experiments/zero-shot/_lib/pilot900_overview.py](experiments/zero-shot/_lib/pilot900_overview.py) | [`9b341ae738e6a3df3cbb2a6997887a42fe6fb05d`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/_lib/pilot900_overview.py) |
| [experiments/zero-shot/_lib/pilot900_report_tables.py](experiments/zero-shot/_lib/pilot900_report_tables.py) | [`c3a8f02c2bdb0541bb36e5fd55f199656b08297b`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/_lib/pilot900_report_tables.py) |
| [experiments/zero-shot/_lib/pilot900_supervisor.py](experiments/zero-shot/_lib/pilot900_supervisor.py) | [`d83fb3c00179d72c39b696eeb3505a7f3d77b632`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/_lib/pilot900_supervisor.py) |
| [experiments/zero-shot/_lib/temporal_pilot300_run.py](experiments/zero-shot/_lib/temporal_pilot300_run.py) | [`2c27904f4d6945d3d3cae80e82d578ecbf093f8a`](https://github.com/iamigm/vtg-research-context/blob/75d856ce627c183ef8c8c85932eef249a5d0d3b5/code/experiments/zero-shot/_lib/temporal_pilot300_run.py) |
