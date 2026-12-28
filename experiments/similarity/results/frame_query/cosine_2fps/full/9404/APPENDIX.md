# Appendix · 질문과 가장 닮은 화면부터 보면 정답 장면을 빨리 찾을까?

full · 9,404개 질문

TimeLens의 전체 질문 9,404개에서 같은 화면을 CLIP과 Qwen Embedding으로 각각 정렬했다. 예를 들어 문을 여는 장면을 찾을 때 그 행동이 담긴 화면이 위쪽에 오는지 본다.

정답에 들어간 화면 수는 영상과 행동의 길이에 따라 다르다. 긴 장면은 아무 화면이나 골라도 맞힐 가능성이 크다. 따라서 정답에 부여한 점수의 몫을 그 영상에서 정답 화면이 차지하는 몫과 비교한다.

영상에서 초당 약 두 장씩 화면을 뽑고 각 화면과 질문을 숫자 벡터로 바꿨다. 두 벡터의 방향이 비슷할수록 높은 점수(cosine similarity)를 매겼다. 질문마다 같은 영상의 화면만 서로 비교했다. 정답 행동이 담긴 화면이 순위 앞쪽에 모일수록 평균 정밀도(mAP)가 높다. 첫 정답 순위가 1이면 가장 높은 점수를 받은 화면에 찾는 장면이 있었다는 뜻이다.

[핵심 보고서](REPORT.md)


## 정답 장면에 점수가 얼마나 모였나

예를 들어 정답 화면이 전체의 10%인데 점수의 20%를 받았다면 균일 배분 대비 배율(lift)은 2다. 전체 배율은 각 질문의 배율을 평균하므로 두 평균을 나눈 수와 다를 수 있다.

<!-- report-part:5:begin -->
### Temperature sensitivity (all 9,404)

| τ | Model | Mean GT mass | Mean uniform baseline | Mean lift |
|---:|---|---:|---:|---:|
| 0.01 | clip | 0.4046 | 0.1890 | 5.7380 |
| 0.01 | qwen | 0.5130 | 0.1890 | 9.0267 |
| 0.03 | clip | 0.2949 | 0.1890 | 2.7920 |
| 0.03 | qwen | 0.4604 | 0.1890 | 7.4101 |
| 0.07 | clip | 0.2318 | 0.1890 | 1.5414 |
| 0.07 | qwen | 0.3536 | 0.1890 | 4.2219 |
| 0.1 | clip | 0.2178 | 0.1890 | 1.3394 |
| 0.1 | qwen | 0.3059 | 0.1890 | 2.9760 |
| 0.3 | clip | 0.1979 | 0.1890 | 1.0951 |
| 0.3 | qwen | 0.2227 | 0.1890 | 1.4010 |
| 1.0 | clip | 0.1916 | 0.1890 | 1.0269 |
| 1.0 | qwen | 0.1982 | 0.1890 | 1.0979 |

<!-- report-part:5:end -->
<!-- report-part:6:begin -->
## 정답 행동이 짧은 영상에서도 높은 순위가 나올까?

| GT fraction | Model | N / valid | mAP | MRR |
|---|---|---:|---:|---:|
| GT<10% | clip | 5179 / 5179 | 0.3052 | 0.4113 |
| GT<10% | qwen | 5179 / 5179 | 0.3813 | 0.5010 |
| 10%<=GT<30% | clip | 2474 / 2474 | 0.4958 | 0.6399 |
| 10%<=GT<30% | qwen | 2474 / 2474 | 0.5511 | 0.6938 |
| GT>=30% | clip | 1751 / 1751 | 0.8179 | 0.8837 |
| GT>=30% | qwen | 1751 / 1751 | 0.8341 | 0.8930 |

<!-- report-part:6:end -->
<!-- report-part:8:begin -->
## 재실행

공유 Python: `/home/irteam/experiments/_shared/timelens/.venv/bin/python`

```bash
cd /home/irteam/experiments/similarity
export SIMILARITY_RUN=full_9404_v1
export SIMILARITY_MANIFEST=/home/irteam/experiments/zero-shot/artifacts/common/predictions/legacy/qwen3/samples.json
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
| all | clip | 9404 | 0.933985 | 203.4 |
| all | qwen | 9404 | 0.893098 | 203.4 |
| activitynet-timelens | clip | 4500 | 0.933011 | 278.5 |
| activitynet-timelens | qwen | 4500 | 0.891741 | 278.5 |
| charades-timelens | clip | 3363 | 0.944960 | 59.2 |
| charades-timelens | qwen | 3363 | 0.903893 | 59.2 |
| qvhighlights-timelens | clip | 1541 | 0.912877 | 298.4 |
| qvhighlights-timelens | qwen | 1541 | 0.873503 | 298.4 |
<!-- report-part:9:end -->
