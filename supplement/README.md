# VTG 연구 자료와 결과표

[실험별 CSV 78개](TABLES.md)에서 각 표의 행·열 수와 실행 경로를 확인할 수 있다. [실험별 보고서](../reports/)와 [상태·설정·표본·정량 근거](../evidence/)는 기존 위치에 그대로 있다. 전체 평가, 파일럿, 입력 순서·Attention, 샘플링, 실패 분석의 구분은 [실험 목록](../EXPERIMENTS.md)을 따른다.

## 논문 조사

| 구분 | 파일 |
| --- | --- |
| VTG·MR·HD 논문 278편 | [Excel](outputs/catalogue/VTG_MR_HD_2026.xlsx) · [CSV](outputs/catalogue/VTG_MR_HD_2026.csv) · [JSON](outputs/catalogue/VTG_MR_HD_2026_catalogue.json) |
| 선정 기준과 분류 | [조사 보고서](outputs/catalogue/VTG_MR_HD_2026_조사보고서.md) · [조사 기록](outputs/catalogue/VTG_MR_HD_2026_조사기록.json) · [분류 근거](outputs/catalogue/VTG_MR_HD_2026_분류근거.json) · [형식별 비교](outputs/catalogue/cross_format_verification.json) |
| 초기 목록과 프레임 샘플링 | [논문 목록 초판](outputs/initial/2026_VTG_MR_HD_논문목록.xlsx) · [FPS 비교표](outputs/initial/Frame_Sampling_FPS_Review.xlsx) |
| 표 미리보기 | [초판·FPS](previews/initial/) · [조사표](previews/catalogue/) · [분류표](previews/classification/) |
| 조사·분류 코드와 근거 | [초기 조사](research_2026/) · [후속 조사](research_2026_update/) · [프레임 샘플링](research_fps/) |

논문 분류의 원본 기준일은 각 문서에 표시했다. 초기 목록과 후속 조사에는 같은 논문이 포함될 수 있다. [분류 현황](research_2026_update/taxonomy/stats.json)은 본문·초록·메타데이터 등 근거의 수준을 구분한다.

## 실험 기록과 예시

- [연구 노트](notes/VTG.md)와 [주요 요청·최종 보고 발췌](notes/decisions.md)는 해당 시점의 기록이다. 현재 실험과 대화의 연결은 [대화 목록](../CONVERSATIONS.json)에서 확인한다. 삭제·보관된 원본은 다시 추적하지 않는다.
- [적응형 시간 샘플링 설계](outputs/adaptive_temporal_sampling_pilot_v1/SPEC.md)는 2026년 10월 당시 계획과 근거다. [프레임 추출 집계](analysis_summary.json)와 [영상 메타데이터](video_metadata_verified.json), [전체](analysis_frames/manifest.csv)·[경계](analysis_boundary/manifest.csv)·[세부](analysis_detail/manifest.csv)·[실시간](analysis_live/manifest.csv) 표는 영상 원본 없이 열 수 있다.
- [오프라인 비교 페이지](../examples/index.html)는 저장소를 내려받은 뒤 `examples/index.html`을 브라우저에서 열어 사용한다. 세 데이터셋의 입력 순서별 개선·악화 사례 6건과 MTLA의 집계 순위상관 행렬 두 개를 보여 준다. 사례는 변화가 큰 예로, 전체 성능은 [벤치마크 표](../evidence/experiments/zero-shot/artifacts/runs/baseline/input_order/overview/metrics/benchmark_metrics.csv)에서 확인한다.
- 영상을 함께 보려면 해당 사례에 표시된 파일명과 같은 로컬 MP4를 선택한다. 브라우저 밖으로 파일을 전송하지 않는다. 이 페이지에는 원본 영상, 원시 Attention 행렬, 모델 가중치가 필요하지 않으며 저장소에도 해당 원본을 포함하지 않았다. 집계 행렬은 원시 행렬과 구분한다.

## 보관 범위와 검증

2026년 12월 21일 통합 기준은 [기존 공개 커밋](https://github.com/iamigm/vtg-research-context/tree/e659d87cc5ec9551660605037ab2a0c2960b8b32)과 로컬 연구 자료다. 원본 [실험 목록](../EXPERIMENTS.json)의 수집 시각은 2026년 12월 3일 15:00 KST다. 이 통합으로 실험을 재실행하거나 서버 수집 시각을 변경하지 않았다. [서버 CSV 32개](server-tables.json)는 당시 수집 한도로 건너뛴 파일로, 원본 크기와 경로만 확인됐다.

공개용으로 개인 작업 경로와 비공개 Page 주소를 정리했다. 로컬 조사 코드의 출력 폴더 이름을 `initial`, `catalogue`로 통일했다. 조사 코드 실행에는 별도 라이브러리와 원본 자료가 필요하다. 이전 설계 안의 해시와 파일 목록은 당시 수집본 기준이다. 옛 보고서가 참조한 파일은 해당 시점의 Git 이력에 있을 때만 연결했다. 서버에만 있던 파일은 경로로 표시한다. 수정 전 중간 사본, 검사 로그, 원시 검색 캐시, 프레임 모음은 제외했다.

외부 코드의 이미지 주소 두 곳에서 접근용 서명을 제거했다. [공개본 비교 정보](public-copy.json)는 변경 전후 해시를 구분한다. 기존 실험 목록의 해시는 수집 당시 값이다. 추가 자료와 서명을 제거한 코드의 해시는 [검증 목록](SHA256SUMS)에 있다. 저장소 최상위에서 다음 명령으로 확인할 수 있다.

```sh
shasum -a 256 -c supplement/SHA256SUMS
```
