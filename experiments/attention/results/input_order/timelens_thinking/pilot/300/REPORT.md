# 답을 만드는 동안 모델이 무엇을 참고했는지 기록하는 방법

pilot · 300개 질문

영상과 질문 중 무엇을 먼저 주는지에 따라 Qwen3-VL-8B-Thinking이 참고한 입력이 달라지는지 살펴보기 위한 측정 기록이다.

질문 300개에 순서를 바꾸어 두 번씩 답한 600개 실행을 검증했다. 이 수는 측정을 마친 횟수다. 예측 정확도는 [같은 실험의 성능 보고서](FINAL_REPORT.md)에서 비교한다.

여기서 **attention**은 모델이 입력의 각 부분에 주는 가중치다. 영상에 준 가중치만 모아 시간순으로 놓으면 어느 장면을 많이 참고했는지 볼 수 있다. 가중치가 가장 큰 시점이 최고점(peak)이고, 찾으려는 행동의 실제 시작부터 끝까지가 정답 구간(GT)이다. 최고점이 정답 안에 있어도 시작과 끝을 정확히 맞혔다는 뜻은 아니다.

검증 완료: 600/600 실행. 300개 질문에서 두 순서 모두 결과가 남아 있다.

300개 고정 pilot × video_query/query_video. seed=42, temperature=1, top_p=.95, top_k=20, 최대 16,384 생성 토큰. FPS=2, min_tokens=64, total_tokens=14336.

상세: L0/7/14/21/28/35, 모든 key, FP32. Head 압축 방식은 ../../../../../artifacts/runs/input_order/timelens_thinking/pilot/300/metadata/config.json 참조. 전체 36 layers × 32 heads에는 7개 범주의 attention mass를 저장한다. 각 생성 토큰을 예측하는 직전 위치의 attention이며 종료 태그와 EOS 예측 행도 포함한다.

전환 전 기록은 replay, 전환 후 신규 생성은 live 추출이다. 저장된 generation만 있는 미완료 항목은 replay로 복구한다. 각 신규 결과의 measurement_method와 migration_to_live 목록으로 구분한다. Attention은 post-RoPE Q/K의 FP32 softmax다. 실제 생성 실행의 attention과 비트 단위 동일함을 주장하지 않는다. 미래 key는 0이며 key_lengths로 유효 구간을 구분한다. 구간/head 평균은 key 축을 재정규화하지 않는다. input order에 따라 reasoning과 답변도 달라질 수 있어 attention 변화의 인과를 단정하지 않는다.

| Dataset/order | n | reasoning mean | median | p95 | max | mIoU | truncated | GiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| activitynet-timelens/video_query | 100 | 394.8 | 170.5 | 1544.3 | 2496 | 0.4215 | 0 | 14.28 |
| charades-timelens/video_query | 100 | 379.9 | 133.5 | 1625.8 | 4629 | 0.4236 | 0 | 10.54 |
| qvhighlights-timelens/video_query | 100 | 400.9 | 114.5 | 709.1 | 16384 | 0.6135 | 1 | 18.59 |
| activitynet-timelens/query_video | 100 | 1910.7 | 1440.0 | 5109.4 | 15787 | 0.3898 | 0 | 74.55 |
| charades-timelens/query_video | 100 | 1374.3 | 952.0 | 3718.7 | 6171 | 0.4404 | 0 | 41.08 |
| qvhighlights-timelens/query_video | 100 | 1010.6 | 646.0 | 3201.0 | 6558 | 0.6072 | 0 | 40.02 |

category_mass: [layer, generated token, head, category]. layer_XX: [head channel, generated token, key token]. tokens.json/input.json에 위치·토큰·범주 매핑을 저장한다. mean이면 유일한 채널은 32개 head의 산술평균이다. 전체 레이어 요약은 head별로 보존한다.

표본 1개가 전체 길이 분포를 대표하지 않으므로 benchmark/order별 p95와 max, 종료 여부를 함께 확인한다.
