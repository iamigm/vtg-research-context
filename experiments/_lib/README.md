# 실험 디렉터리 관리 도구

뷰어와 보고서의 작성 원본은 [Local AI Studio의 Result Studio](../../local-ai-studio/result-studio/README.md)에 둔다. 이 디렉터리와 프로젝트별 `_lib/`에서 [배포 목록](../artifacts/maintenance/result_studio_deployment.json)에 포함된 파일은 실행본이다. 원본을 변경한 뒤 `local-ai-studio/`에서 `./manage.sh result-studio deploy`와 `./manage.sh result-studio check`를 실행한다.

결과 경로 변환, 정리 검증, 뷰어 검증을 위한 공통 코드다. 가상환경과 외부 의존성은 [별도 공통 자원](../_shared/README.md)에 둔다. 실험별 구현은 각 실험의 `_lib/`에 둔다.

- `result_layout.py`: 기존 경로를 정리된 실제 위치로 해석
- `validate_result_layout.py`: 이동 전 수치·파일 기록과 현재 링크·구문 검증
- `check_result_viewers.py`: 뷰어와 영상 재생 확인, 최신 preview 덮어쓰기
- `finalize_project_roots.py`: 실행 중인 작업 종료 후 임시 경로 링크 제거와 자동 검증

최초 이동 스크립트는 재현 기록이며 중복 적용을 차단한다. 현재 정리 현황은 [상위 안내](../README.md)에 기록한다.

- `build_index.py`: 전체 실험의 단일 `index.html` 생성과 공통 탐색 갱신
- `serve_index.py`: 통합 목록·실험 페이지·영상 재생 제공 (기본 포트 8780)

- `index_compare.js` · `index_compare.css`: 통합 목록의 두 실험 선택·동시 열람 UI (기존 통합 서버 사용)
- `check_comparison.py`: 프록시 경로의 선택·독립 영상 재생·교체·URL 복원·모바일 배치 검증

- `index_catalog.js` · `index_catalog.css`: 프로젝트 핸들 드래그·상단 고정·위/아래 이동·검색. 순서와 고정은 localStorage에 저장하고 같은 주소의 다른 탭에도 동기화한다. 실험 링크와 비교 시작은 새 탭을 연다.
- `experiment_theme.css`: index·비교·계열 대표 뷰·상세 HTML의 공통 글꼴, 색상, 입력 요소, 표, 헤더. `build_index.py`가 상세 HTML에 스타일 참조를 넣어 재생성 후에도 적용한다. 그래프와 정답/오답 등 데이터 색상은 각 분석 정의를 유지한다.
- `check_index_preferences.py`: 실제 포인터 드래그, 저장·복원, 상단 고정, 검색, 새 탭, 모바일, 저장 불가 시 동작, 전체 상세 페이지 테마 검증. 공용 브라우저 의존성에 맞춰 `/usr/bin/python3`로 실행한다.

- `history_controls.js`: 실제 브라우저 뒤로/앞으로 이동, 홈, 화면별 새로고침. Chrome의 이동 기록에 따라 사용 가능한 화살표만 활성화한다. index는 목록 문서만, 계열 화면은 선택한 결과/보고서만, 비교 화면은 양쪽 결과만 갱신한다. 열린 다른 탭에 새로고침을 전파하지 않는다.
- 계열 화면 상단은 이동·홈·새로고침, `실험` 패널 토글, `결과`/`보고서` 탭, 원본 MD와 새 탭 버튼으로 구성한다. `실험` 패널은 기본으로 접히는 전체 실험 북마크이며, 현재 계열의 범위·분석·appendix 문서는 본문 상단에서 직접 선택한다. 같은 분석의 결과/보고서는 하나의 선택 항목으로 묶는다. iframe 로드는 별도 이동 기록을 추가하지 않는다.
- `check_view_controls.py`: 결과/보고서 전환, 키보드 탭 조작, 페이지 안/밖 뒤로·앞으로 이동, 새 탭의 이동 기록 경계, 모바일 검증. 최신 기록은 `../artifacts/maintenance/view_controls_validation.json`이다.

- `family_bookmarks.js`: 공통 family catalog를 참조하는 전체 프로젝트·계열 탐색. index의 프로젝트 고정·정렬을 공유하고 검색·현재 계열 표시·새 탭 열기를 제공한다.
- `check_bookmark_refresh.py`: 전체 실험 접근성, 고정·정렬·검색, 범위·분석·appendix 문서 전환, index/실험 새로고침 독립성, 선택 상태 유지와 모바일 검증. 최신 결과는 `../artifacts/maintenance/bookmark_refresh_validation.json`에 기록한다.

- `report_appendices.py`: 의미별 section 선택으로 핵심 MD와 `APPENDIX.md`를 분리한다. `build_index.py`에서 실행하며 모든 원문 section·수치·링크를 순서 주석으로 보존한다. 기존 상세 MD도 대표 뷰의 `appendix` 메뉴에서 탐색한다.

## 결과 행 순서

기본값은 묶음별로 부모 직후에 자손을 두고 같은 단계에서 자연 알파벳순으로 표시한다. 수동 순서를 우선한다. 새 화면의 묶음과 부모는 `data-result-group`과 `data-result-parent`로 연결한다.

상세 뷰어는 공통 진입점 `history_controls.js`에서 `result_rows.js`와 `result_rows.css`를 불러온다. 비교 구간의 점 손잡이를 드래그하거나 포커스한 다음 방향키, Home, End로 이동한다. 표와 카드에서는 **행 순서**를 열고 각 행의 손잡이 또는 화살표로 옮긴 뒤 **적용**한다. **기본 순서**로 복원할 수 있다.

- 순서는 브라우저의 localStorage에 프로젝트·계열·범위·분석·비교 영역별로 저장한다. 같은 분석의 pilot 규모와 query 사이에는 순서를 공유한다. 실제 점수와 입력, 원본 예측 및 다운로드 파일은 바뀌지 않는다.
- 새 구간 비교 영역에는 `data-result-order="영역 식별자"`, 그 직계 자식 중 이동할 행에만 `data-result-row="방법 식별자"`를 지정한다. 식별자는 query마다 달라지는 수치와 분리한다. 축과 범례에는 지정하지 않는다. 기존 DOM 형식의 대응 규칙은 `result_rows.js`에서 관리한다.
- 통합 서버 8780이 실행 중일 때 `experiments/`에서 `_shared/timelens/.venv_recovered/bin/python -B _lib/check_result_rows.py`를 실행하면 전체 catalog의 상세 화면과 대표 뷰 내 모바일·데스크톱 조작을 확인한다. `--embedded`는 대표 뷰의 상세 조작만 검사한다.
