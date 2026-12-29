"""Pure renderers for attention runs. The caller owns metrics and file I/O."""


def thinking_summary(records, groups, *, live):
    description = ('전환 전 기록은 replay, 전환 후 신규 생성은 live 추출이다. 저장된 generation만 있는 미완료 항목은 replay로 복구한다. 각 신규 결과의 measurement_method와 migration_to_live 목록으로 구분한다. Attention은 post-RoPE Q/K의 FP32 softmax다. 실제 생성 실행의 attention과 비트 단위 동일함을 주장하지 않는다. 미래 key는 0이며 key_lengths로 유효 구간을 구분한다. 구간/head 평균은 key 축을 재정규화하지 않는다. 입력 순서에 따라 reasoning과 답변도 달라질 수 있어 attention 변화의 인과를 단정하지 않는다.'
                   if live else 'Attention은 생성 토큰을 고정한 replay에서 얻은 post-RoPE Q/K의 FP32 softmax다. 실제 생성 실행의 attention과 비트 단위 동일함을 주장하지 않는다. 미래 key는 0이며 key_lengths로 유효 구간을 구분한다. 구간/head 평균은 key 축을 재정규화하지 않는다. 입력 순서에 따라 reasoning과 답변도 달라질 수 있어 attention 변화의 인과를 단정하지 않는다.')
    lines=['# Qwen3-VL-8B-Thinking pilot input-order attention','',f'검증 완료: {len(records)}/600 실행. 미완료 결과를 전체 결과로 해석하지 않는다.','', '300개 고정 pilot × video_query/query_video. seed=42, temperature=1, top_p=.95, top_k=20, 최대 16,384 생성 토큰. FPS=2, min_tokens=64, total_tokens=14336.','', '상세: L0/7/14/21/28/35, 모든 key, FP32. Head 압축 방식은 config.json 참조. 전체 36 layers × 32 heads에는 7개 범주의 attention mass를 저장한다. 각 생성 토큰을 예측하는 직전 위치의 attention이며 종료 태그와 EOS 예측 행도 포함한다.','', description,'', '| Dataset/order | n | reasoning mean | median | p95 | max | mIoU | truncated | GiB |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for k,v in groups.items():lines.append(f"| {k} | {v['completed']} | {v['mean_reasoning_tokens']:.1f} | {v['median_reasoning_tokens']:.1f} | {v['p95_reasoning_tokens']:.1f} | {v['max_reasoning_tokens']} | {v['mean_iou']:.4f} | {v['truncated']} | {v['attention_gib']:.2f} |")
    lines+=['','category_mass: [layer, generated token, head, category]. layer_XX: [head channel, generated token, key token]. tokens.json/input.json에 위치·토큰·범주 매핑을 저장한다. mean이면 유일한 채널은 32개 head의 산술평균이다. 전체 레이어 요약은 head별로 보존한다.','', '표본 1개가 전체 길이 분포를 대표하지 않으므로 benchmark/order별 p95와 max, 종료 여부를 함께 확인한다.']
    return '\n'.join(lines)+'\n'


def benchmark_summary(records, groups):
    lines=['# 생성 중 attention 추출 속도 비교','',f'완료된 trial: {len(records)}/8','', '동일한 모델·입력·seed·생성 한도·FP32 저장 설정. 원본 4개 작업과 GPU를 공유하므로 독점 GPU 속도나 전체 실험 ETA를 확정하지 않는다. replay/live/live/replay 순서로 시간 변화의 영향을 줄인다. 전처리와 모델 로드 시간은 제외하고 생성·attention 계산·파일 저장·검증을 포함한다.','', '| 입력 순서 | replay 평균(초) | live 평균(초) | 배속 |','|---|---:|---:|---:|']
    for k,v in groups.items():lines.append(f"| {k} | {v['replay_mean_seconds']:.2f} | {v['live_mean_seconds']:.2f} | {v['speedup']:.3f}× |")
    lines+=['','video_query는 최대 128토큰, query_video는 최대 512토큰으로 제한한 부분 trace 벤치마크다. 전체 답변 길이 실험과 구분한다. 모든 방식은 실제 sampling을 수행하며 원본 token IDs 동일성과 상세/요약 attention 오차를 확인한다.']
    return '\n'.join(lines)+'\n'


def input_order_html(summaries, ORDERS, paired, samples, rows, now, has_plot):
    body=[]
    for dataset, group in summaries.items():
        for order in ORDERS:
            x=group.get(order)
            if x:body.append(f"<tr><td>{dataset}</td><td>{order}</td><td>{x['completed']}</td><td>{x['mean_gt_mass']}</td></tr>")
    page='<!doctype html><meta charset="utf-8"><title>TimeLens input order</title><style>body{font:16px/1.6 system-ui;max-width:1200px;margin:30px auto}td,th{padding:10px;border-bottom:1px solid #ccc}table{border-collapse:collapse}</style><h1>TimeLens: answer → video attention</h1>'
    page+=f'<p>완료 {len(paired):,} / {len(samples):,} pairs · {len(rows):,} runs · {now()}</p>'
    page+='<p>Primary: consumed answer rows, layers 8–21, mean heads/tokens. Predictive rows are also saved. Partial results are provisional; compare paired samples.</p>'
    page+='<p><a href="summary.json">Summary</a> · <a href="sample_metrics.csv">Metrics</a> · <a href="paired_metrics.csv">Paired metrics</a> · <a href="status.json">Status</a></p>'
    page+='<table><tr><th>Dataset</th><th>Order</th><th>n</th><th>GT attention mass</th></tr>'+''.join(body)+'</table>'
    page+='<h2>Paired attention plots</h2><ul>'+''.join(f'<li><a href="{r["dataset"]}/{r["sample_key"]}/comparison.png">{r["sample_key"]}</a></li>' for r in paired if has_plot(r))+'</ul>'
    return page
