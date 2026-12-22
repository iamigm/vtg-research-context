# Appendix · 같은 화면을 써도 처리 시간이 왜 다를까?

pilot · 300개 질문

영상 292개에 달린 질문 300개에 대해 초당 최대 약 16장을 골라 비교했다. CLIP과 Qwen Embedding은 질문과 각 화면의 유사도를 계산하고, Instruct는 시작·종료 시각을 문장으로 답한다.

여기서는 파일 저장까지 잰 시간과 모델 계산 시간을 나눈다. 중단 후 재개했다면 마지막 구간의 표본 수도 함께 읽어야 한다. 아래의 인접 화면 비교에서는 질문을 쓰지 않는다.

GPU 시간은 모델이 직접 계산한 시간이다. 실제 경과 시간에는 입력 준비, 전송, 결과 저장 등 측정 범위에 포함된 다른 작업도 들어간다.

[핵심 보고서](REPORT.md)


## 질문 하나를 처리하는 데 걸린 시간

평균은 전체 소요량을, 중앙값은 보통 한 건이 걸린 시간을 보여 준다. P95는 100건 중 약 95건이 그 안에 끝났다는 기준이다.

<!-- report-part:3:begin -->
### 실제 실행 구간의 전체 경과 시간

아래에는 모델별 마지막 실행 구간의 파일 저장·진행 기록을 포함한 wall time도 제시한다. Loading과 warmup은 별도다. 재개한 경우 측정 sample 수를 명시하므로 전체 300개 측정 시간과 혼동하지 않는다.

| Model | Measured samples | Stage wall seconds | Stage wall / sample | Model loading seconds |
|---|---:|---:|---:|---:|
| clip | 300 | 2169.210 | 7.231 | 2.748 |
| qwen | 300 | 5306.027 | 17.687 | 3.079 |
| instruct | 300 | 4287.027 | 14.290 | 3.094 |

<!-- report-part:3:end -->
<!-- report-part:8:begin -->
## 연속한 두 화면은 얼마나 닮았나

이 표에서는 질문과 화면을 비교하지 않는다. 직전 화면과 현재 화면을 짝지어 내용이 얼마나 바뀌는지 본다.

`a_i = cos(f_(i-1), f_i)` (i=1,…,N−1). Query와 무관한 frame–frame cosine이다. 저장된 이미지 embedding을 사용하며 모델 추론은 추가로 수행하지 않았다.

그래프의 점은 두 frame 중 나중 timestamp t_i에 표시한다. Hover에는 이전·현재 timestamp와 시간 간격을 표시하고, 클릭하면 두 frame을 함께 보여준다. 첫 frame에는 이전 frame이 없어 점이 없다. 연결선은 인접 측정값을 이은 표시이며 사이 시점에서 계산한 값이 아니다.

아래 평균은 각 video–query 샘플에서 인접 pair cosine을 평균한 뒤 샘플에 동일 가중치를 부여한다. 같은 영상의 다른 query는 동일한 frame–frame 곡선을 공유한다. FPS가 다르면 인접 pair의 시간 간격도 달라진다. 기존 frame–query 지표 및 시간·FLOPs 측정은 유지한다.

| Dataset | Model | N | Mean adjacent cosine | Mean pair count |
|---|---|---:|---:|---:|
| all | clip | 300 | 0.974351 | 1644.1 |
| all | qwen | 300 | 0.956399 | 1644.1 |
| activitynet-timelens | clip | 100 | 0.977384 | 2115.3 |
| activitynet-timelens | qwen | 100 | 0.958761 | 2115.3 |
| charades-timelens | clip | 100 | 0.977450 | 421.5 |
| charades-timelens | qwen | 100 | 0.953684 | 421.5 |
| qvhighlights-timelens | clip | 100 | 0.968218 | 2395.5 |
| qvhighlights-timelens | qwen | 100 | 0.956753 | 2395.5 |
<!-- report-part:8:end -->
