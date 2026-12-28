# 2026-11-10 · 폐기와 교체 기록

19:41:58 KST 수집본에서 원본 부재와 호출부 교체를 확인했다. 정확한 삭제 시각은 확인되지 않았다.

## 조건부 롤아웃 예산 진단을 공용 캐시로 교체

30개 질의를 쓰던 독립 진단을 정리하고, 후속 실행에서 평가기와 캐시 검증기를 공용 `rollout_cache` 모듈에서 가져오도록 바꿨다. 코드 변경으로 확인한 교체 사유다. 성능 때문에 중단했는지는 확인되지 않았다. 다른 실험에서 같은 내용으로 계속 쓰인 사본은 제외했다.

[변경 이력](https://github.com/iamigm/vtg-research-context/blob/0bb5e20a43120de92088ca21d34338c2c84c39d3/EXPERIMENT_HISTORY.md#L3112-L3132) · [교체 후 호출부](https://github.com/iamigm/vtg-research-context/blob/0bb5e20a43120de92088ca21d34338c2c84c39d3/code/experiments/zero-shot/_lib/deterministic_rollout300.py)

출처는 [`1600526368cafe4f9f9e572a5eaab1810380642c`](https://github.com/iamigm/vtg-research-context/commit/1600526368cafe4f9f9e572a5eaab1810380642c)에 보관된 코드다. 실행 당시의 리비전과 일치하는지는 별도 근거가 필요하다.

| 원래 경로 | Git blob SHA |
| --- | --- |
| [experiments/zero-shot/_lib/conditional_rollout_analysis.py](experiments/zero-shot/_lib/conditional_rollout_analysis.py) | [`2fb9017f07774700c138a579605a42da05567a00`](https://github.com/iamigm/vtg-research-context/blob/1600526368cafe4f9f9e572a5eaab1810380642c/code/experiments/zero-shot/_lib/conditional_rollout_analysis.py) |
| [experiments/zero-shot/_lib/conditional_rollout_budget.py](experiments/zero-shot/_lib/conditional_rollout_budget.py) | [`dd3065bf7b6313fcaeb72a503dca5772ae43612d`](https://github.com/iamigm/vtg-research-context/blob/1600526368cafe4f9f9e572a5eaab1810380642c/code/experiments/zero-shot/_lib/conditional_rollout_budget.py) |
| [experiments/zero-shot/artifacts/runs/rollout/conditional_budget/pilot/30/code/conditional_rollout_analysis.py](experiments/zero-shot/artifacts/runs/rollout/conditional_budget/pilot/30/code/conditional_rollout_analysis.py) | [`2fb9017f07774700c138a579605a42da05567a00`](https://github.com/iamigm/vtg-research-context/blob/1600526368cafe4f9f9e572a5eaab1810380642c/code/experiments/zero-shot/artifacts/runs/rollout/conditional_budget/pilot/30/code/conditional_rollout_analysis.py) |
| [experiments/zero-shot/artifacts/runs/rollout/conditional_budget/pilot/30/code/conditional_rollout_budget.py](experiments/zero-shot/artifacts/runs/rollout/conditional_budget/pilot/30/code/conditional_rollout_budget.py) | [`e159532f6e3ceca18edf84af17792164a08374d6`](https://github.com/iamigm/vtg-research-context/blob/1600526368cafe4f9f9e572a5eaab1810380642c/code/experiments/zero-shot/artifacts/runs/rollout/conditional_budget/pilot/30/code/conditional_rollout_budget.py) |
