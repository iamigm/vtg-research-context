# 새 VTG 실험 보관 방식

실험 자료는 이 저장소의 main 하나에 보관한다. 이 문서와 상대 링크는 해당 커밋의 두 번째 부모에 있는 배포 자료 기준이다. 새 결과부터 보려면 [현재 실험 목록](../EXPERIMENTS.md)과 [실험별 표](../supplement/TABLES.md)를 연다. 각 실행의 근거는 [manifest](../EXPERIMENTS.json)의 `files`, `runs`, `compressed_tables`에서 대조할 수 있다.

## 웹 IDE와 같은 경로 유지

- main에는 수집한 파일을 웹 IDE 홈 상대 경로 그대로 둔다. 보고서 PDF는 원본 MD 옆에 두며 압축한 표는 원래 디렉터리에 둔다. 변환으로 원본 검증이 불가능한 파일은 배포 자료로만 보존한다.
- 추가 폴더는 [retired/](https://github.com/iamigm/vtg-research-context/tree/main/retired) 하나다. 확인된 폐기 코드의 마지막 공개 blob을 한국 시각 기준 날짜와 원래 경로 아래에 보관하고 README에 중단 사유와 근거, 출처 커밋, 경로, 해시를 기록한다. 이동, 공용 코드, 결과 삭제만으로는 폐기하지 않는다.
- [수집기와 Qwen 배포 코드](https://github.com/iamigm/local-ai-studio/tree/main/deploy)는 main의 첫 부모에 직전 IDE 상태, 두 번째 부모에 이번 배포 자료를 연결한다. 게시 전후 전체 경로와 해시를 대조하고 최종 main 하나만 갱신한다. GitHub ZIP에는 부모가 포함되지 않는다.

## 실험 결과의 보존 기준

확장자와 저장 형식에 관계없이 수치와 판정의 근거가 되는 결과를 보존한다. 표본별 예측·정답·후보 구간·점수·선택 결과, 조건별 측정값과 집계값은 전수 보존한다. 결과와 영상·특징 벡터·대량 실행 추적이 섞여 있으면 평가에 필요한 부분을 분리한다. 크기가 커지면 결과를 샘플링하지 않고 무손실로 압축하거나 나눈다. 공개할 수 없는 정보는 내보내지 않으며 미확인 파일은 누락으로 표시한다.

기존 수집 목록에 없는 추가 결과는 [결과 목록](../supplement/outcomes.json)의 원래 경로와 저장 경로, 종류 및 해시로 확인한다. Probability Budget Pilot 900의 candidate_oracle 집계는 기존 보고서에서 추출했다. 표본별 실제 탐색 결과를 검증할 때는 동일 설정과 코호트를 고정하고 예산별 해당 시점까지의 후보만 사용한다.

## 실험 경로와 보관 대상

- 기존 실험 폴더와 `experiments/vtg-*`, `experiments/vtg_*`를 탐색한다. 다른 이름의 VTG 프로젝트에는 루트에 `.vtg-experiment` 파일을 둔다. 관련 없는 프로젝트는 포함하지 않는다.
- 원본 보고서는 `results/`, 공통 설정은 `artifacts/common/`, 실행별 코드·설정·결과표는 `artifacts/runs/<실행 경로>/`를 우선한다. 현재 코드 사본과 실제 실행에 쓰인 버전은 다를 수 있다. 결과 보고와 직접 검증한 사실을 구분한다.
- 작은 CSV는 [evidence](../evidence/experiments/)에 원래 형태로 보관한다. 일반 수집 한도 1 MiB를 넘는 결과 CSV는 [별도 목록](../supplement/server-tables.json)에 원본 경로와 SHA-256을 기록하고 같은 저장소에 무손실 압축한다. 표본 수와 표 개수는 다르다. 보존한 이전 사본은 현재 합계에서 뺀다.
- 전체 영상·가중치·대형 배열과 원시 추적 기록(아래 공용 트리 예외), 반복 생성된 미리보기, 인증정보는 제외한다. 서버용 HTML은 원래 경로와 데이터에 의존할 수 있다. 독립 실행 화면은 [examples](../examples/)에서 찾을 수 있다.

## 검증과 복원

저장소 최상위에서 다음 명령으로 압축본과 원본의 크기, 해시, 행과 열 수를 대조한다. 마지막 명령은 아직 없는 폴더에만 복원한다.

```sh
python3 supplement/restore_csv.py
shasum -a 256 -c supplement/SHA256SUMS
python3 supplement/restore_csv.py restored-tables
```

[현재 목록](../EXPERIMENTS.json)의 `integrated_backup`과 `skipped`에서 미확보 파일을 확인한다. CSV 원본이 512 MiB를 넘거나 압축 후 99 MiB를 넘으면 자동 게시를 보류한다. 서버 원본 삭제 또는 일반 CSV 전환을 확인한 압축본은 이전 해시와 소유 범위를 대조한 후 현재 배포본에서 뺀다. 인증 실패, 읽기 오류나 검증 실패 시 마지막 정상본을 유지한다. 이전 버전은 Git 이력에서 찾을 수 있다. [공개본 비교 정보](../supplement/public-copy.json)에서 접근용 서명을 제거한 파일의 원본 및 공개본 해시를 구분한다.

## 새 실험 화면의 예시 준비

한 계열당 공개 가능한 두 사례까지 보관한다. 분기 실험처럼 평가 결과만으로 비교가 가능한 화면은 예측 구간과 정답을 직접 표시한다. 큰 영상이나 행렬을 사용하는 새 화면에는 아래 형식으로 검증한 오프라인 예시를 연결할 수 있다.

`experiments/<프로젝트>/artifacts/runs/<실행 경로>/public_examples/<사례 이름>/` 아래에 페이지와 필요한 자료를 둔다. 예를 들어 `experiments/attention/artifacts/runs/input_order/timelens_instruct/full/9404/public_examples/gain/`이다. 원본과 검증에 쓰는 파일 이름은 영문자, 숫자, 밑줄, 하이픈, 마침표를 사용한다. 각 경로 요소는 영문자, 숫자 또는 밑줄로 시작하고 80자 이내여야 한다.

1. 제삼자에게 공개 재배포할 권한을 확인한다. 영상과 그림의 출처, 권리자, 활용 조건을 확인하고 필요한 저작자 표기를 페이지와 `rights`에 남긴다. 제삼자 제공이나 변경이 제한된 영상, 승인되지 않은 데이터, 개인정보, 인증정보, 서버 절대 경로, 가중치, 원본 배열, 토큰 기록, 대량 프레임을 넣지 않는다. Charades 원본 영상은 공개 사본에서 제외한다.
2. 폴더 하나만 복사한 다음 네트워크 없이 `index.html`을 직접 열어 표시, 재생, 탐색을 확인한다. 검토자는 페이지와 모든 파일을 확인할 책임이 있다. 수집기는 브라우저, 동영상 디코더, 모델을 실행하지 않는다.
3. 확인한 파일만 SHA-256으로 기록한다. 아래 예시의 자리표시자를 64자리 소문자 16진수로 바꾼다. `manifest.json`은 마지막에 원자적으로 교체한다. 자료가 변경되면 내용을 다시 확인하고 승인과 해시를 새로 발급한다.

```json
{
  "version": 1,
  "entry": "index.html",
  "reviewed": true,
  "redistribution_allowed": true,
  "offline_tested": true,
  "rights": "연구진이 직접 제작한 정량 결과 시각화. 공개 재배포 승인.",
  "files": {
    "index.html": "<검토한 HTML의 SHA-256>",
    "replay.mp4": "<검토한 MP4의 SHA-256>",
    "matrix.json": "<검토한 수치 행렬의 SHA-256>"
  }
}
```

`rights`는 출처와 권리 근거를 설명하는 한 줄짜리 일반 텍스트로 작성한다. 길이는 4~240자다. 계정, 개인 연락처, URL, 서명, 비공개 정보는 포함하지 않는다. 검토 파일 목록에는 진입 페이지를 반드시 포함한다. `manifest.json` 자체는 목록에서 제외한다. 목록에 없는 파일은 복사하지 않는다.

다음은 위 구성에 맞는 가장 간단한 페이지다.

```html
<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><title>입력 순서 비교</title></head>
<body>
  <h1>입력 순서 비교</h1>
  <video controls muted playsinline src="replay.mp4"></video>
  <a href="matrix.json" download>시각화에 사용한 수치 행렬</a>
</body></html>
```

## 허용 범위

- UTF-8 `manifest.json`은 최대 8KiB이다. 추가 필드와 중복 키는 허용하지 않는다. 파일은 페이지를 포함해 최대 8개, 합계 6MiB이다. 하위 폴더는 두 단계까지 지원한다. 심볼릭 링크와 하드 링크는 제외한다.
- UTF-8 `index.html`은 최대 256KiB이다. 표의 데이터 셀, PNG 그림, 재생 컨트롤이 있는 동영상 중 하나 이상이 필요하다. 일반 문단·표·제목·목록·그림·details/summary·영상 태그를 허용한다. 스크립트, 이벤트 처리기, 폼, iframe, 인라인 스타일 속성, 주석과 외부 주소는 허용하지 않는다. 스타일은 단순한 style 요소 또는 link rel="stylesheet"로 연결한 CSS 파일에 둔다. CSS는 최대 64KiB이며 함수, 가져오기, 주석, 외부 참조를 사용하지 않는다.
- HTML은 모든 추가 파일을 해당 파일의 정확한 상대 경로로 직접 연결해야 한다. img src와 video poster는 PNG, video src와 source src는 MP4, a href는 JSON·MP4·PNG만 가능하다. 상위·절대 경로, URL 인코딩, 쿼리, 프래그먼트는 허용하지 않는다.
- PNG는 한 변 4,096픽셀 이하이고 최대 2MiB이다. 일반 그림 청크와 CRC를 점검한다. 설명문과 EXIF 등 불필요한 메타데이터를 제거한다. MP4는 최대 5MiB이고 일반 H.264 단일 파일 형식이다. 컨테이너와 영상 트랙 표식을 확인한다. 재생 품질과 파일의 내용은 사람이 확인한다.
- JSON은 최대 256KiB이고 유한한 숫자로 구성된 사각 행렬 하나만 허용한다. 크기는 1~128행, 1~512열이다. 표본별로 축약한 수치만 사용한다. 원본 추적 자료와 학습 파라미터는 제외한다.

## 자동 처리와 검증

수집기는 `public_examples` 안의 파일을 아래 검증 절차에 따라 별도로 처리한다. 수집기는 실험을 실행하거나 원본 파일을 수정하지 않는다.

실험 계열은 프로젝트와 실행 경로를 합친 뒤 `pilot`, `full`, `overview` 중 첫 번째로 나타나는 구분자 직전까지로 판정한다. 예를 들어 `attention/input_order/timelens_instruct/pilot/300`과 `attention/input_order/timelens_instruct/full/9404`는 같은 계열이다. 경로순으로 검증에 성공한 예시를 계열마다 최대 두 개, 전체 24MiB 이내로 보관한다.

검토용 예시가 생기면 `examples/RUNS.md`에 현재 예시와 보류 목록을 구분해 표시한다. `examples/runs/manifest.json`은 사례별 파일 해시와 검토 목록의 해시를 저장한다. 현재 검증을 통과하지 않은 이전 예시는 관리 대상에서 제외하고 이전 버전을 Git 이력에 남긴다. 소유권이나 이전 파일 해시가 맞지 않으면 덮어쓰지 않는다.

| 보류 사유 | 의미 |
| --- | --- |
| `removed` | 이전에 보관하던 사례 폴더가 사라졌다. |
| `missing` | 사례에 필요한 목록이나 파일이 없다. |
| `stale` | 해시가 다르거나 읽는 중 파일이 바뀌었다. |
| `not_approved` | 검토, 재배포, 오프라인 확인 중 하나가 참으로 표시되지 않았다. |
| `invalid` | 경로, 파일 형식, 용량, 참조 또는 공개 안전성 검사를 통과하지 못했다. |
| `limit` | 계열당 개수 또는 전체 용량 한도에 도달했다. |

## 실험 목록의 보고서

서버에서 GitHub로 직접 백업한다. 실험 목록과 각 계열의 manifest에 등록된 모든 Markdown 원본, 부록, 명세, 그림, 도표 PDF와 문서별 PDF를 함께 보관한다. 새 실험과 변경 문서도 같은 규칙을 적용한다. 필수 그림에는 영상과 행렬의 대표 사례 제한을 적용하지 않는다. [검증 목록](../report-site/report-index.json)으로 원본 및 배포 파일의 SHA-256을 확인한다. 필요한 파일이 없거나 출력 검증이 실패하면 새 버전을 게시하지 않는다. Qwen Studio 배포 시 실험 목록을 8780 포트에서 별도로 제공한다.

## 다른 서버에서 결과 탐색 사용

[Qwen 배포 안내](https://github.com/iamigm/local-ai-studio/tree/main/deploy)에 따라 VTG main을 깊이 2 이상으로 복제한다. Local AI Studio 루트에서 `python3 -B deploy/qwen_reports.py --check`로 검증하고 `python3 -B deploy/qwen_reports.py`로 시작한다. [실험 목록](http://127.0.0.1:8780/index.html)의 **결과 탐색**을 연다.

- 결과 탐색은 현재 보고서의 표를 불러온다. **전체 CSV**에서 파일명과 경로로 모든 결과표를 검색할 수 있다. 열 제목으로 정렬하고 검색어를 조합해 행을 좁히거나 수치 열을 골라 비교한다. CSV는 첫 500행 또는 약 200만 글자까지 미리 볼 수 있다. 전체 파일은 결과표 링크를 사용한다. 압축 표 미리보기에는 브라우저의 gzip 해제 기능이 필요하다.
- [화면별 원본 목록](http://127.0.0.1:8780/archive/views.json)에 연결된 문서, 그림과 결과표를 확인할 수 있다. 재생·히트맵은 두 사례의 시각화 영상과 네 행렬을 사용한다. 원본 촬영 영상, 모델 재실행과 전체 프레임 탐색은 지원하지 않는다.
- [연결되지 않았던 원본 목록](linked-resources.md)은 최초 대조 시점의 기록이다. 현재의 [미연결 경로](http://127.0.0.1:8780/archive/pending.json)는 시작 시점의 자료로 계산한다. Git 갱신 뒤 서비스를 다시 시작하면 목록을 새로 읽는다. 결과 탐색은 보고서에 근거한 별도 화면이다. 원본 HTML의 모든 상호작용을 복원했다는 뜻은 아니다.

## 변경과 삭제

가벼운 설정·결과표·검증 파일과 보고서 그림을 모두 보관하고 무거운 자료에는 재생 가능한 예시를 연결한다. 결과가 달라지면 현재 파일과 목록을 함께 교체한다. 삭제를 확인한 실험 산출물만 현재 관리 목록에서 제거한다. 접근 실패를 삭제로 취급하지 않는다. 수동 문서, 라이선스, 이전 대화 보관본과 Git 이력은 유지한다.

## Zero-shot rollout 백업

전체 보존 예외는 experiments/zero-shot/artifacts/common/rollout_tree/다. 같은 입력의 경로와 다음 토큰 확률은 서버 트리에 합치고 input.json에 기록한 자릿수를 따른다. 기존 트리는 4자리를 유지한다. baseline_precision_9 전환은 이전 파일 해시와 질의별 입력, 후보 경로까지 대조한 뒤 같은 폴더에 FP32 복원용 9자리 원본을 보존한다. 입력이 바뀌면 별도 폴더를 사용한다. 생성·읽기 코드와 입력별 input.json, queries.csv, history.csv, 데이터셋별 JSONL XZ를 보존한다. 90,000,000바이트를 넘으면 서버의 질의 순서로 .001.jsonl.xz부터 나누고 Git에도 동일한 파일을 게시한다.

완료 검증과 해시가 일치하는 작업만 한 번 반영한다. 변경되지 않은 파일은 이전 Git 객체를 재사용한다. 실험별 후보는 순서와 종료 토큰까지의 경로를 보존한다. 대응이 확인된 확률 사본은 원래 경로, 대체 경로, 날짜를 트리 README에 기록한 뒤 현재 목록에서만 제외한다. 예측·IoU·점수·선택·비용·통계는 원래 정밀도를 유지한다. 실험별 화면·보고서·그림·PDF와 직접 읽는 자료, 다른 입력의 자료, 서버 원본과 Git 이력을 보존한다.

서버의 artifacts/runs/와 results/에서 탐색은 search/, 기여도는 attribution/, 오라클 개입은 intervention/, 샘플링과 트리 생성은 rollout/을 따른다. 공용 자료는 artifacts/common/rollout_tree/, 구현은 _lib/rollout_tree/에 둔다. 실험 종료 시 확인한 결과를 먼저 백업하고 보고서와 뷰어가 생성되면 별도로 반영한다.
