# 실험 통합 목록

[전체 실험 열기](index.html)에서 실험을 검색하거나 프로젝트별로 선택한다. 각 계열의 **비교**로 두 페이지를 선택한 뒤 **두 실험 함께 보기**를 누르면 한 화면에서 독립적으로 탐색할 수 있다. 비교 화면의 선택 메뉴로 실험을 교체하거나 좌우를 바꿀 수 있으며, 현재 주소를 저장하면 같은 조합을 다시 연다. 좁은 화면에서는 두 결과를 위아래로 배치한다. 개별 결과 화면은 `results/<주제>/<실험 계열>/<full|pilot>/<질문 수>/report.html`을 사용하며, `index.html`은 이 디렉터리의 공통 진입점 하나만 유지한다.

접속: [통합 실험 목록](<studio-url>). 실험 결과 서버는 8780 통합 서버 하나만 유지한다.

```bash
python $HOME/experiments/_lib/refresh_result_servers.py
```

서버는 시작할 때 목록을 갱신한다. 새 결과를 만든 뒤 실행 중인 서버의 목록만 갱신하려면 `python $HOME/experiments/_lib/build_index.py`를 실행한다. 개별 결과는 표준 directory 구조로 관리하고, 각 계열의 대표 뷰에서 탐색한다.

# 실험 구성과 저장 기준

[공통 AGENTS.md](AGENTS.md)의 **프로젝트 → 주제 → 실험 계열 → full/pilot → 질문 수 → 자료 종류** 순서를 따른다. 실제 폴더와 생성·검증 코드도 같은 기준으로 유지한다.

```text
<project>/
├── README.md
├── _lib/
├── results/<주제>/<실험 계열>/
│   ├── full/<질문 수>/
│   ├── pilot/<질문 수>/
│   ├── pilot/overview/              # 등록된 pilot 단계 누적 비교
│   └── overview/                    # 전체·pilot 혼합 비교가 필요한 경우
└── artifacts/
    ├── README.md
    ├── common/
    └── runs/<주제>/<실험 계열>/      # results와 같은 상대 경로
        ├── full/<질문 수>/<category>/
        └── pilot/<질문 수>/<category>/
```

결과에는 MD·HTML·화면별 최신 preview만 둔다. JSON·CSV·배열·embedding·score·영상·웹 자산·검증·로그는 대응 artifacts/runs에 둔다. 모델·조건 반복 수와 실제 질문 수를 구분한다. 파일·표본을 복제하지 않고 고정 manifest를 참조하며, 새로운 pilot600·900개가 생기면 같은 계열 아래 등록한다. 없는 단계의 빈 폴더는 만들지 않는다. 버전이 다른 조건은 별도 계열로 구분한다. 표본과 무관한 자료는 shared, 여러 원본·수정판 전수 비교는 full/all_sources로 표시한다.

| 프로젝트 | 안내 |
|---|---|
| attention | [조건·실행](attention/README.md) · [통합 보고서](attention/results/token_attention/mtla/pilot/300/REPORT.md) |
| zero-shot | [실행·보고서 목록](zero-shot/README.md) · [재사용 저장소](zero-shot/artifacts/README.md) |
| similarity | [CLIP·Qwen embedding 비교](similarity/README.md) |
| analysis | [입력 변환·실패 분석](analysis/README.md) |
| audio caption 자료 | [자료 조사](audio_caption_resources_20260930/README.md) |

`analysis`의 중간 폴더는 실험 분류용이며 실제 프로젝트는 `analysis/failure_mode_timestamp/failure_cases/`다. 각 실제 프로젝트에 같은 저장 규칙을 적용한다. [_shared](_shared/README.md)와 [_lib](_lib/README.md)는 실험 결과와 구분한다.

기존 경로의 임시 호환 링크는 실행 작업 종료 후 제거했다. [자동 정리 상태](artifacts/maintenance/project_roots_status.json) · [자동 정리 로그](artifacts/maintenance/project_roots_finalize.log).

[계층 이동 기록](artifacts/maintenance/artifact_hierarchy.json) · [파일·수치·링크 검증](artifacts/maintenance/validation.json) · [브라우저 검증](artifacts/maintenance/viewer_validation.json)

현재 index는6개 project의21개 experiment family만 표시한다. 상세 HTML·cohort·MD는 각 대표 viewer 안에서 선택한다. 기술 용어는 영어, 설명 문장은 한국어로 통일한다. v1/v2 순번 폴더는 사용하지 않는다.
