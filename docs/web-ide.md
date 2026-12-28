# 웹 IDE 경로와 폐기 이력

[web-ide](https://github.com/iamigm/vtg-research-context/tree/web-ide)에서 웹 IDE의 홈 디렉터리를 기준으로 파일을 찾는다. 예를 들어 `experiments/zero-shot/_lib/`에는 제로샷 공용 코드가, 같은 프로젝트의 `results/`에는 보고서가 있다. 모델 출처 기록은 `backbones/manifests/`에 있다. 웹 IDE에 없는 폴더는 [retired](https://github.com/iamigm/vtg-research-context/tree/web-ide/retired) 하나다.

[main](https://github.com/iamigm/vtg-research-context/tree/main)은 서버 수집기와 Qwen 배포가 사용하는 원본 백업이다. 여기에는 실험 색인, 공개용 보고서와 PDF, 예시, 대화 보관본, 사용자 자료와 검증 도구도 있다. [배포 방법](backup.md)에 따라 보고서를 열 때는 이 브랜치를 쓴다.

## 경로 대응

- [실험 목록](../EXPERIMENTS.json)의 `code/`, `reports/`, `evidence/` 접두사 하나를 제거하고 서버 원래 경로와 일치하는지 비교한다. URL 접근용 서명을 제거한 [공개 사본](../supplement/public-copy.json)을 사용한다.
- 보고서의 필수 그림, 글꼴, 도표 PDF는 [보고서 색인](../report-site/report-index.json)의 원본 해시로 대조한다. [저장된 연결 자료](../report-site/archive/resource-index.json)는 `stored` 항목의 원래 경로를 사용한다. 텍스트로 보관한 HTML이나 Python은 파일명만 복원하며 자동 실행하지 않는다.
- 원본과 다른 배포용 목록이나 뷰어를 원본 위치에 넣지 않는다. 데이터셋 통계 화면은 배포용 스크립트 한 줄을 제거한 파일의 SHA-256이 원본과 일치할 때만 복원한다. 최초 정리에서 원본 바이트가 확인되지 않은 계열 목록 1개와 화면 목록 10개는 배포본에만 남겼다.
- [큰 CSV](../supplement/server-tables.json)는 본래 디렉터리에서 파일명 뒤에 `.gz`를 붙인 채 보존한다. 압축 전후 해시는 표 목록에 있다. 소스 경로가 없는 배포용 PDF, 재생 예시, 내부 기록은 홈 디렉터리 트리에 추가하지 않는다.

## 갱신과 검증

GitHub가 `main` 푸시를 받으면 [갱신 작업](../.github/workflows/web-ide.yml)이 [경로 생성기](web-ide.cjs)로 분석 파일과 실제 파일 해시를 검증한다. 원본과 대상이 아직 같은 기준일 때만 `web-ide` 브랜치를 앞으로 갱신한다. 폐기 사유 확인이 필요한 삭제는 기존 VTG 예약 점검에서 처리한다.

같은 내용은 기존 Git blob을 재사용한다. 파일이 달라지지 않으면 이력만 늘리지 않는다. `web-ide` 커밋의 `Source-main`은 마지막으로 트리를 변경한 기준 커밋이다. 수집 시각만 다른 더 최근의 `main`과 내용이 같을 수 있다.

## 삭제와 폐기 구분

- 원본에서 사라진 파일은 이전 Git blob과 원본 변경 이력을 대조한다. 이동·이름 변경·중복 제거와 공용 의존성은 폐기 사유가 아니다. 서버에서 삭제 또는 교체가 확인된 자동 관리 파일만 현재 목록에서 뺀다.
- 폐기 또는 역할 교체가 확인되면 마지막으로 확인한 공개 코드를 `retired/YYYY-MM-DD/<웹 IDE 상대 경로>`에 보존한다. 날짜는 한국 시각이다. 날짜별 README에 사유, 원본 경로, 출처 커밋, blob SHA, 판단 근거와 날짜 기준을 남긴다. 코드의 실제 실행 버전은 별도 근거가 있을 때만 명시한다.
- 실험을 폐기한 경우에는 그 실험 전용 코드와 공유 코드를 구분한다. 웹 IDE에 아직 남은 이력 경로는 함께 유지한다. 폐기한 결과, 인증정보, 데이터셋이나 대형 추적 자료는 복원하지 않는다.
- 원본 누락, 접근 오류, 분류가 불분명한 삭제, 해시 충돌 또는 수동 편집이 있으면 갱신을 멈추고 마지막 검증본을 유지한다. 기존 브랜치를 강제로 덮어쓰지 않는다.
