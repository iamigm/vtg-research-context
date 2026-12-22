# Appendix · 질문과 가장 닮은 화면부터 보면 정답 장면을 빨리 찾을까?

pilot · 300개 질문

TimeLens의 시험용 질문 300개에서 같은 화면을 CLIP과 Qwen Embedding으로 각각 정렬했다. 예를 들어 문을 여는 장면을 찾을 때 그 행동이 담긴 화면이 위쪽에 오는지 본다.

정답에 들어간 화면 수는 영상과 행동의 길이에 따라 다르다. 긴 장면은 아무 화면이나 골라도 맞힐 가능성이 크다. 따라서 정답에 부여한 점수의 몫을 그 영상에서 정답 화면이 차지하는 몫과 비교한다.

영상에서 초당 약 두 장씩 화면을 뽑고 각 화면과 질문을 숫자 벡터로 바꿨다. 두 벡터의 방향이 비슷할수록 높은 점수(cosine similarity)를 매겼다. 질문마다 같은 영상의 화면만 서로 비교했다. 정답 행동이 담긴 화면이 순위 앞쪽에 모일수록 평균 정밀도(mAP)가 높다. 첫 정답 순위가 1이면 가장 높은 점수를 받은 화면에 찾는 장면이 있었다는 뜻이다.

[핵심 보고서](REPORT.md)


## 정답 장면에 점수가 얼마나 모였나

예를 들어 정답 화면이 전체의 10%인데 점수의 20%를 받았다면 균일 배분 대비 배율(lift)은 2다. 전체 배율은 각 질문의 배율을 평균하므로 두 평균을 나눈 수와 다를 수 있다.

<!-- report-part:5:begin -->
### Temperature sensitivity (all 300)

| τ | Model | Mean GT mass | Mean uniform baseline | Mean lift |
|---:|---|---:|---:|---:|
| 0.01 | clip | 0.4322 | 0.1767 | 5.4788 |
| 0.01 | qwen | 0.5398 | 0.1767 | 9.0599 |
| 0.03 | clip | 0.3156 | 0.1767 | 2.8785 |
| 0.03 | qwen | 0.4938 | 0.1767 | 7.6253 |
| 0.07 | clip | 0.2354 | 0.1767 | 1.6365 |
| 0.07 | qwen | 0.3942 | 0.1767 | 4.6683 |
| 0.1 | clip | 0.2164 | 0.1767 | 1.4091 |
| 0.1 | qwen | 0.3411 | 0.1767 | 3.4291 |
| 0.3 | clip | 0.1889 | 0.1767 | 1.1175 |
| 0.3 | qwen | 0.2262 | 0.1767 | 1.5274 |
| 1.0 | clip | 0.1802 | 0.1767 | 1.0334 |
| 1.0 | qwen | 0.1900 | 0.1767 | 1.1280 |

<!-- report-part:5:end -->
<!-- report-part:6:begin -->
## 정답 행동이 짧은 영상에서도 높은 순위가 나올까?

| GT fraction | Model | N / valid | mAP | MRR |
|---|---|---:|---:|---:|
| GT<10% | clip | 158 / 158 | 0.2992 | 0.3709 |
| GT<10% | qwen | 158 / 158 | 0.3650 | 0.4695 |
| 10%<=GT<30% | clip | 89 / 89 | 0.5686 | 0.6870 |
| 10%<=GT<30% | qwen | 89 / 89 | 0.6669 | 0.7891 |
| GT>=30% | clip | 53 / 53 | 0.7912 | 0.8834 |
| GT>=30% | qwen | 53 / 53 | 0.8417 | 0.9244 |

<!-- report-part:6:end -->
<!-- report-part:8:begin -->
## 재실행

공유 Python: `/home/irteam/experiments/_shared/timelens/.venv/bin/python`

```bash
cd /home/irteam/experiments/similarity
export SIMILARITY_RUN=pilot_300_v1
export SIMILARITY_MANIFEST=/home/irteam/experiments/zero-shot/artifacts/common/predictions/legacy/cohorts/pilot_300/samples.json
PY=/home/irteam/experiments/_shared/timelens/.venv/bin/python
$PY _lib/download_models.py
$PY _lib/prepare.py
$PY _lib/infer.py --model clip --batch-size 256
$PY _lib/infer.py --model qwen --batch-size 128
$PY _lib/report.py
$PY _lib/validate.py
```

Embedding 캐시가 있으면 재사용한다. 입력·설정을 바꾸는 실험은 별도 output version으로 분리해야 한다.

<!-- report-part:8:end -->
<!-- report-part:9:begin -->
## 연속한 두 화면은 얼마나 닮았나

이 표에서는 질문과 화면을 비교하지 않는다. 직전 화면과 현재 화면을 짝지어 내용이 얼마나 바뀌는지 본다.

`a_i = cos(f_(i-1), f_i)` (i=1,…,N−1). Query와 무관한 frame–frame cosine이다. 저장된 이미지 embedding을 사용하며 모델 추론은 추가로 수행하지 않았다.

그래프의 점은 두 frame 중 나중 timestamp t_i에 표시한다. Hover에는 이전·현재 timestamp와 시간 간격을 표시하고, 클릭하면 두 frame을 함께 보여준다. 첫 frame에는 이전 frame이 없어 점이 없다. 연결선은 인접 측정값을 이은 표시이며 사이 시점에서 계산한 값이 아니다.

아래 평균은 각 video–query 샘플에서 인접 pair cosine을 평균한 뒤 샘플에 동일 가중치를 부여한다. 같은 영상의 다른 query는 동일한 frame–frame 곡선을 공유한다. FPS가 다르면 인접 pair의 시간 간격도 달라진다. 기존 frame–query 지표 및 시간·FLOPs 측정은 유지한다.

| Dataset | Model | N | Mean adjacent cosine | Mean pair count |
|---|---|---:|---:|---:|
| all | clip | 300 | 0.927792 | 209.1 |
| all | qwen | 300 | 0.885944 | 209.1 |
| activitynet-timelens | clip | 100 | 0.933057 | 266.7 |
| activitynet-timelens | qwen | 100 | 0.889876 | 266.7 |
| charades-timelens | clip | 100 | 0.945476 | 61.9 |
| charades-timelens | qwen | 100 | 0.902259 | 61.9 |
| qvhighlights-timelens | clip | 100 | 0.904842 | 298.7 |
| qvhighlights-timelens | qwen | 100 | 0.865696 | 298.7 |
<!-- report-part:9:end -->
