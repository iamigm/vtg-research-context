# 2026-12-23 · 폐기와 교체 기록

17:11:52 KST 수집본에서 원본 부재와 호출부 교체를 확인했다. 정확한 삭제 시각은 확인되지 않았다.

## 중간 보고서 전용 그림 모듈을 공용 함수로 교체

Frozen 비교의 중간 보고서가 `interim_figures`를 따로 호출하던 구조에서 공용 `image_reasoning.report_figures`로 그림을 만드는 구조로 변경됐다. 삭제된 모듈의 역할이 대체된 것을 호출부에서 확인했다. 실험 자체는 폐기되지 않았다.

[변경 이력](https://github.com/iamigm/vtg-research-context/blob/0bb5e20a43120de92088ca21d34338c2c84c39d3/EXPERIMENT_HISTORY.md#L6351) · [공용 함수 호출부](https://github.com/iamigm/vtg-research-context/blob/0bb5e20a43120de92088ca21d34338c2c84c39d3/code/experiments/fine-tuning/_lib/image_reasoning_frozen/interim.py)

출처는 [`3c05beaf9c3f9ebf5d594aa6584073b08417f9e6`](https://github.com/iamigm/vtg-research-context/commit/3c05beaf9c3f9ebf5d594aa6584073b08417f9e6)에 보관된 코드다. 실행 당시의 리비전과 일치하는지는 별도 근거가 필요하다.

| 원래 경로 | Git blob SHA |
| --- | --- |
| [experiments/fine-tuning/_lib/image_reasoning_frozen/interim_figures.py](experiments/fine-tuning/_lib/image_reasoning_frozen/interim_figures.py) | [`5b809e4bf09204ecc51eab8a02b919abb0be55de`](https://github.com/iamigm/vtg-research-context/blob/3c05beaf9c3f9ebf5d594aa6584073b08417f9e6/code/experiments/fine-tuning/_lib/image_reasoning_frozen/interim_figures.py) |
