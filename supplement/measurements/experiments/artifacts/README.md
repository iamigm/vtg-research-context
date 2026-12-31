# 공통 관리 자료

공통 index와 결과 탐색 도구가 사용하는 자료를 보관한다. 프로젝트 실험 원자료는 각 프로젝트의 최상위 `artifacts/`에서 관리한다.

- `common/ui/fonts/NotoSansKR.ttf`: 모든 실험 화면의 공통 한글 글꼴. 기존 로컬 Noto Sans KR 파일과 hard link로 공유한다. 다운로드나 원본 이동 없이 재사용하며, 출처와 SHA-256은 같은 폴더의 `manifest.json`에 기록한다.
- `maintenance/family_catalog.json`: `../_lib/build_index.py`가 갱신하는 계열 대표 뷰 목록.
- `maintenance/index_ui_validation.json`: 프로젝트 정렬·고정·새 탭·공통 테마 브라우저 검증의 최신 결과.
- `maintenance/view_controls_validation.json`, `maintenance/bookmark_refresh_validation.json`: 탐색·홈·북마크·화면별 새로고침의 최신 검증.
- `maintenance/servers.json`, `maintenance/serve_index.log`: 포트8780 통합 서버 상태와 로그.

프로젝트 순서와 고정 목록은 사용자 브라우저의 localStorage `experiment-project-layout`에 저장한다. 결과 재생성이나 서버 재시작 후에도 같은 브라우저·주소에서 유지되며, 다른 브라우저에는 자동 공유되지 않는다. `기본 순서로` 버튼은 정렬과 고정을 초기화한다.
