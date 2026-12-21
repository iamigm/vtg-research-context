# VTG 실험 페이지

[저장소 ZIP](https://github.com/iamigm/vtg-research-context/archive/refs/heads/main.zip)을 풀고 브라우저에서 `examples/index.html`을 연다. GitHub의 파일 보기 화면에서는 영상과 스크립트가 실행되지 않는다. 아래 네 페이지 모두 서버, GPU, 모델 가중치 없이 동작한다.

| 화면 | 확인할 내용 |
| --- | --- |
| [시작 시각 분기 비교](branch.html) | 네 모델이 공통으로 평가한 질의를 검색한다. [96개 표본 파일럿](../reports/experiments/vtg-branch/results/grounding/start_branch/pilot/96/REPORT.md)의 정답과 예측 구간을 시간축으로 재생한다. 두 대표 사례는 Branch-RFT와 Base의 IoU 차이가 각각 가장 크고 작은 경우다. |
| [재생과 히트맵](index.html) | 입력 순서에 따라 구간 예측이 달라진 여섯 사례. Charades 두 건은 셀을 선택하면 해당 레이어와 영상 시각으로 이동한다. 별도 MTLA 파일럿 300건의 상관계수 표도 볼 수 있다. |
| [입력 순서 비교](consistency.html) | 9,404건의 질의·표본 ID·영상명 검색, 필터, 반올림 전후 구간 비교. 두 대표 사례의 입력 순서별 응답 네 개를 펼쳐 볼 수 있다. |
| [Attention 분석](attention.html) | 전체 9,404쌍의 정답 구간 비중 변화와 두 분포 사이의 거리. 표본 ID를 선택하면 입력 순서 비교 화면으로 연결된다. |

## 재생 자료

| 표본 | 실측 데이터로 만든 MP4 | 서버의 비교 그림 | 영상 먼저 · NPZ | 질문 먼저 · NPZ |
| --- | --- | --- | --- | --- |
| 01899 · 개선 | [재생](replay/01899.mp4) | [그림](figures/01899.png) | [영상 → 질문](matrices/charades-timelens_01899/video_query.npz) | [질문 → 영상](matrices/charades-timelens_01899/query_video.npz) |
| 02956 · 악화 | [재생](replay/02956.mp4) | [그림](figures/02956.png) | [영상 → 질문](matrices/charades-timelens_02956/video_query.npz) | [질문 → 영상](matrices/charades-timelens_02956/query_video.npz) |

두 MP4는 저장한 실측값으로 만든 시간별 Attention 시각화다. [Charades 이용 조건](https://huggingface.co/datasets/HuggingFaceM4/charades/blob/main/README.md#licensing-information)에 따라 원본 영상과 그 장면을 공개 사본에서 제외했다. 원본 이용 권한이 있으면 **내 영상 선택**에서 표시된 이름의 MP4를 연결할 수 있다. 선택한 파일은 전송하지 않는다.

[재생 영상 생성 코드](render_replay.py)는 이 디렉터리에서 실행한다. Python 3.10 이상, NumPy, Pillow와 FFmpeg 또는 imageio-ffmpeg가 필요하다. macOS 외 환경에서는 한글 글꼴 파일을 REPLAY_FONT, REPLAY_BOLD 환경 변수로 지정한다. 스크립트는 지정된 출력 폴더에 두 MP4를 생성한다.

```sh
python3 render_replay.py --output regenerated
```

## 원본과의 관계

- 서버의 입력 순서 비교 페이지를 오프라인용으로 옮겼다. 표본별 상대 경로를 정리하고 화면에 표시하는 질의 한 건에서 연락처 형태의 문구를 가렸다. [추가 보관 CSV](../supplement/SERVER_TABLES.md)는 원본 바이트를 유지한다.
- Attention 페이지는 서버의 전체 집계표와 그래프를 사용한다. 9,404개 그래프 링크는 [표본별 수치](../evidence/experiments/attention/artifacts/runs/input_order/timelens_instruct/full/9404/metrics/paired_metrics.csv) 검색과 두 사례의 그래프로 바꿨다. 전체 집계 JSON의 모델명은 서버 폴더를 제외했다.
- 원본 NPZ 네 개는 서버의 검증 기록과 SHA-256을 대조했다. 히트맵은 `consumed_temporal[8:22]`의 답변 토큰 축을 평균하고 레이어마다 시간축 합으로 나눈 값이다. 영상에 표시한 평균은 그렇게 만든 14개 행의 평균이다. [실험 보고서](../reports/experiments/attention/results/input_order/timelens_instruct/full/9404/final_report.md)는 레이어와 토큰을 먼저 평균하고 정규화한다.
- [검증용 해시](../supplement/SHA256SUMS)는 공개 파일 기준이다. 2026년 12월 21일에 자료를 추가했으며 모델 추론을 다시 수행하지 않았다.
