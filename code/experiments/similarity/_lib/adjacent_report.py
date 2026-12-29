"""Render saved adjacent frame scores."""
import numpy as np


def markdown(records):
    lines=['## 인접 frame embedding 유사도','',
        '`a_i = cos(f_(i-1), f_i)` (i=1,…,N−1). Query와 무관한 frame–frame cosine이다. 저장된 이미지 embedding을 사용하며 모델 추론은 추가로 수행하지 않았다.',
        '', '그래프의 점은 두 frame 중 나중 timestamp t_i에 표시한다. Hover에는 이전·현재 timestamp와 시간 간격을 표시하고, 클릭하면 두 frame을 함께 보여준다. 첫 frame에는 이전 frame이 없어 점이 없다. 연결선은 인접 측정값을 이은 표시이며 사이 시점에서 계산한 값이 아니다.',
        '', '아래 평균은 각 video–query 샘플에서 인접 pair cosine을 평균한 뒤 샘플에 동일 가중치를 부여한다. 같은 영상의 다른 query는 동일한 frame–frame 곡선을 공유한다. FPS가 다르면 인접 pair의 시간 간격도 달라진다. 기존 frame–query 지표 및 시간·FLOPs 측정은 유지한다.',
        '', '| Dataset | Model | N | Mean adjacent cosine | Mean pair count |', '|---|---|---:|---:|---:|']
    for ds in ['all']+sorted({r['dataset'] for r in records}):
        for model in ['clip','qwen']:
            rr=[r for r in records if r['model']==model and (ds=='all' or r['dataset']==ds)]
            valid=[r['adjacent_similarity']['mean_cosine'] for r in rr if r['adjacent_similarity']['n_pairs']]
            avg=float(np.mean(valid)) if valid else float('nan')
            lines.append(f"| {ds} | {model} | {len(rr)} | {avg:.6f} | {np.mean([r['adjacent_similarity']['n_pairs'] for r in rr]):.1f} |")
    return '\n'.join(lines)+'\n'
