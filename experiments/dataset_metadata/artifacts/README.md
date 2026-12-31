# 저장 및 재사용 안내

원본은 `/data/video/MR/`에서 읽고 수정하거나 복제하지 않는다.

- `runs/datasets/source_statistics/full/all_sources/20261101/statistics/summary.json`: TimeLens·원본 구분별 통계, 이상 기록, 파일 메타데이터 통계.
- `runs/datasets/source_statistics/full/all_sources/20261101/statistics/timelens_queries.csv`: TimeLens 9,404개 질문별 길이와 정답 비율.
- `runs/datasets/source_statistics/full/all_sources/20261101/sources/manifest.json`: 집계 입력의 경로·바이트 수·SHA-256·생성 시각.
- `runs/datasets/source_statistics/full/all_sources/20261101/validation/checks.json`: 기존 실험 질문 목록과의 대조 및 영상 경로 존재 확인.
- `runs/datasets/source_statistics/full/all_sources/20261101/validation/report_checks.json`: 합계·CSV·보고서 링크 검증.

사람이 읽는 문서는 `results/20261101/REPORT.md`에 유지한다.
`_lib/summarize.py`로 같은 경로에 재생성한다. 추가 패키지와 모델 실행은 필요 없다.

주제 → 실험 계열 → full/pilot → 실제 질문 수 순서를 사용한다. 표본이 없는 조사·공유 자료는 shared에 두고, 전수 메타데이터의 다중 출처는 full/all_sources에서 각각의 모수를 구분한다. 상세 기준은 프로젝트 AGENTS.md와 상위 공통 AGENTS.md를 따른다.
