# 새 VTG 실험 보관 방식

실험 자료는 이 저장소의 `main`에 누적한다. 새 결과부터 보려면 [현재 실험 목록](../EXPERIMENTS.md)과 [실험별 표](../supplement/TABLES.md)를 연다. 각 실행의 근거는 [manifest](../EXPERIMENTS.json)의 `files`, `runs`, `compressed_tables`에서 대조할 수 있다.

## 실험 경로와 보관 대상

- 기존 실험 폴더와 `experiments/vtg-*`, `experiments/vtg_*`를 탐색한다. 다른 이름의 VTG 프로젝트에는 루트에 `.vtg-experiment` 파일을 둔다. 관련 없는 프로젝트는 포함하지 않는다.
- 원본 보고서는 `results/`, 공통 설정은 `artifacts/common/`, 실행별 코드·설정·결과표는 `artifacts/runs/<실행 경로>/`를 우선한다. 현재 코드 사본과 실제 실행에 쓰인 버전은 다를 수 있다. 결과 보고와 직접 검증한 사실을 구분한다.
- 작은 CSV는 [evidence](../evidence/experiments/)에 원래 형태로 보관한다. 일반 수집 한도 1 MiB를 넘는 결과 CSV는 [별도 목록](../supplement/server-tables.json)에 원본 경로와 SHA-256을 기록하고 같은 저장소에 무손실 압축한다. 표본 수와 표 개수는 다르다. 보존한 이전 사본은 현재 합계에서 뺀다.
- 전체 영상·가중치·대형 배열과 원시 추적 기록, 반복 생성된 미리보기, 인증정보는 제외한다. 서버용 HTML은 원래 경로와 데이터에 의존할 수 있다. 독립 실행 화면은 [examples](../examples/)에서 찾을 수 있다.

## 검증과 복원

저장소 최상위에서 다음 명령으로 압축본과 원본의 크기, 해시, 행과 열 수를 대조한다. 마지막 명령은 아직 없는 폴더에만 복원한다.

```sh
python3 supplement/restore_csv.py
shasum -a 256 -c supplement/SHA256SUMS
python3 supplement/restore_csv.py restored-tables
```

[현재 목록](../EXPERIMENTS.json)의 `integrated_backup`과 `skipped`에서 미확보 파일을 확인한다. CSV 원본이 512 MiB를 넘거나 압축 후 99 MiB를 넘으면 자동 게시를 보류한다. 사라지거나 검증에 실패한 표는 마지막으로 확인한 압축본과 Git 이력을 유지한다. [공개본 비교 정보](../supplement/public-copy.json)에서 접근용 서명을 제거한 파일의 원본 및 공개본 해시를 구분한다.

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
