# VTG Branch 원자료

이번 pilot의 기준 경로는 [runs/grounding/start_branch/pilot/96](runs/grounding/start_branch/pilot/96/)이다. 96은 평가 query 수다. Train 256 query와 조건별 반복 응답을 포함한 합계와 구분한다. 단일 run ID는 `metadata/config.json`에서 확인한다.

| 상대 경로 | 역할과 재사용 방법 |
|---|---|
| `metadata/` | 설정, 환경·기존 실행 소스 hash, split과 annotation 출처, 실제 학습 순서, 영상 이동·token 정렬 계획, 단계별 상태 |
| `media/` | 원본 경로 hash별 frame cache 메타데이터와 필요한 RGB 배열. 기존 호환 cache는 SHA-256을 확인한 뒤 원본을 참조한다. |
| `inputs/` | sample key별 prompt, token ID, 영상 grid, 원본·입력 tensor hash와 PTS. Train과 eval의 annotation을 입력 구성에 쓰지 않는다. |
| `rollouts/` | 분기 전 Base의 고정 참조 자료. train과 eval을 별도 JSONL로 보존한다. 다른 조건에서 새로 분기하지 않는다. |
| `training/` | 조건과 step별 query 순서, loss, gradient norm, update norm, GPU 최고 메모리와 시간. 중간 재개용 상태는 adapter 저장과 검증을 마치면 제거한다. |
| `adapters/` | 조건별 adapter_config.json과 adapter_model.safetensors. Base 가중치는 공통 경로에서 읽는다. |
| `evaluation/` | 네 조건의 자유 생성, 후보 선택, 동일 시작 강제 후속 생성. sample_key로 Base rollout과 연결한다. |
| `mechanism/` | 고정 개입 표본의 네 margin, 양방향 patch 효과, 배경 대조, 원본·이동본 자유 생성. |
| `metrics/` | 보고서 생성기가 JSONL을 읽어 산출한 지표별 CSV. 산출 조건과 단위는 REPORT.md와 APPENDIX.md가 기준이다. |
| `web/` | 상세 화면의 JS·CSS와 상대 경로 목록. 원본 영상은 기존 similarity의 H.264 파일을 읽고 응답은 JSONL을 직접 읽는다. |
| `logs/` | frames.log, progress.log, finalize.log와 로컬 통합 서버 기록. |
| `validation/` | smoke 및 입력 검증, 의미 검토, loss와 후보 재계산, 보고서·브라우저 검사, 실행 파일 hash. |

계열 단위 탐색 정보는 [overview/web](runs/grounding/start_branch/overview/web/)에 둔다. `view_manifest.json`과 `catalog_entry.json`에는 경로와 표시 정보만 기록한다. `bash run.sh report`는 모델을 로드하지 않고 JSONL과 고정 manifest로 MD와 CSV를 다시 계산한다.
