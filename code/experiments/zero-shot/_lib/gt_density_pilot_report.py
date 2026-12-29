"""Render the pilot density report from its saved metrics."""


def render(summary, labels, length_rows, exceptions, RUN, stamp):
    metrics, paired = summary['metrics'], summary['paired']
    lines=['# 정답 구간 전체를 더 촘촘히 보면 시간 구간을 더 잘 맞힐까?','',f'기존 pilot 300개 전체: Charades·ActivityNet·QVHighlights 각 100개 질문. 밀도비 3.5:1, Random seed 42·43. 평가 시각 {stamp()}.','',
        '## 지표를 읽는 법','',
        '**시간 구간 겹침률(IoU)**은 예측과 정답이 겹치는 길이를 두 구간의 합집합 길이로 나눈 값입니다. 이를 전체 질문에서 평균한 값이 **mIoU**입니다. 표에는 %로 표시하며 높을수록 좋습니다. **IoU≥0.5 비율**은 첫 예측 구간의 겹침률이 0.5 이상인 질문 비율입니다. 파싱 실패·역전·0길이·비유한 예측은 0점으로 전체 분모에 포함합니다.','',
        '**평균 절대 오차(Mean Absolute Error, MAE)**는 질문마다 |예측 시각−정답 시각|을 계산한 뒤 평균한 값입니다. 단위는 초이고 낮을수록 좋습니다. 예를 들어 정답 10초, 예측 13초면 절대 오차는 3초입니다. 시작·종료 시각을 따로 계산하며 무효 응답은 이 오차 평균에서 제외하고 수를 별도로 기록했습니다.','',
        '**pp**는 백분율 간 차이입니다. 40%→42%는 +2pp입니다. 영상 단위로 같은 영상의 질문들을 함께 다시 뽑는 bootstrap을 20,000회 시행해 탐색적 95% 신뢰구간을 구했습니다. 0을 포함하면 개선 방향이 불확실합니다. Random 두 응답은 질문별로 평균하며 600개 독립 질문으로 세지 않습니다.','',
        '## 이번 배치 방식','',
        '전체에 남기는 anchors는 없습니다. GT 안과 밖의 목표 초당 프레임 수 비율을 3.5:1로 고정하고, 각 영역을 배정된 수의 같은 길이 칸으로 나눠 중심 시각에 가장 가까운 서로 다른 원본 프레임을 골랐습니다. 바깥은 GT 앞·뒤 시간을 이어 붙인 축에서 선택했습니다. Random은 GT 길이만 알고 위치는 모르는 진단용 대조군이며, 같은 길이의 구간 시작점을 영상 안에서 균등하게 뽑습니다. Random과 GT가 겹치는 것은 허용했습니다. 실용적인 위치 선택기로 해석하면 안 됩니다.','',
        'Uniform은 영상 전체를 같은 길이 칸으로 나눈 중심에서 선택합니다. 모든 조건은 질문별 원래 2fps 입력과 같은 프레임 수·공간 해상도·visual-token 수를 사용합니다. 영상 토큰(visual token)은 영상이 모델 입력 특징으로 바뀐 단위입니다. 같은 source frame의 RGB는 공유 캐시에서 읽습니다. GT가 전체 영상이면 모든 방법이 정확히 같은 Uniform 프레임 목록을 씁니다.','',
        '목표 안쪽 프레임 수는 round(F×3.5L/[3.5L+T−L])입니다. 원본 프레임 수가 모자라면 반대쪽으로 예산을 옮기고, 양쪽에 후보가 있으면 가능할 때 최소 1장씩 배정했습니다. 실제 조정량·목표 간격과 실제 간격의 차이·Random과 GT의 겹침은 sampling_diagnostics.csv에 있습니다.','',
        '## 전체 결과','', '| 벤치마크 | 방식 | 평균 겹침률 % | IoU≥0.5 비율 % | 시작 오차 평균 초 | 종료 오차 평균 초 |','|---|---|---:|---:|---:|---:|']
    names=dict(uniform='전체 균등',gt='GT 전체 구간',random_s42='Random 42',random_s43='Random 43',random_mean='Random 두 seed 평균')
    def f(v):return '—' if v is None else f'{v:.2f}'
    for m in metrics:lines.append(f"| {m['dataset']} | {names[m['condition']]} | {100*m['miou']:.2f} | {100*m['r05']:.2f} | {f(m['start_mean_absolute_error'])} | {f(m['end_mean_absolute_error'])} |")
    lines+=['','## 정확한 위치를 아는 것이 도움이 됐나?','', '| 벤치마크 | 비교 | 평균 겹침률 차이 pp [95% 구간] | 개선/악화/동일 질문 수 |','|---|---|---|---|']
    for p in paired:
        if p['comparison'] not in ['gt-uniform','gt-random_mean']:continue
        lines.append(f"| {p['dataset']} | {'GT−Uniform' if p['comparison']=='gt-uniform' else 'GT−Random 평균'} | {p['delta_miou_pp']:+.2f} [{p['ci95_lower_pp']:+.2f}, {p['ci95_upper_pp']:+.2f}] | {p['improved']}/{p['worsened']}/{p['unchanged']} |")
    lines+=['']
    for label in labels:
        u=next(p for p in paired if p['dataset']==label and p['comparison']=='gt-uniform');r=next(p for p in paired if p['dataset']==label and p['comparison']=='gt-random_mean')
        if u['delta_miou_pp']>0 and r['delta_miou_pp']>0:
            text='두 비교 모두 개선 구간이 0보다 높아 후속 새 영상 확인 후보입니다.' if u['ci95_lower_pp']>0 and r['ci95_lower_pp']>0 else '좋아지는 방향은 있지만 구간이 0을 포함해 불확실합니다. 이 pilot 안에서 비율을 튜닝하기보다 새 영상 확인 여부를 결정해야 합니다.'
        elif u['delta_miou_pp']>0:text='Uniform보다 높아도 Random보다 낫지 않아, 정확한 GT 위치를 골랐기 때문이라고 말할 수 없습니다.'
        else:text='Uniform보다 평균 겹침률이 높지 않습니다. 이 고정 배치를 확대할 근거가 약하므로 다음 가설을 검토할 수 있습니다.'
        lines.append(f'- {label}: {text}')
    lines+=['','## GT가 긴 질문도 포함한 결과','', 'GT가 영상의 80% 이상이면 Random도 GT와 비슷한 위치를 고를 수밖에 없어 위치 효과를 구분하기 어렵습니다. 아래 집단도 전체 평가에서 제외하지 않았습니다.','', '| 벤치마크 | GT 길이/영상 길이 | 질문 수 | Uniform % | GT % | Random 평균 % |','|---|---|---:|---:|---:|---:|']
    for r in length_rows:lines.append(f"| {r['dataset']} | {r['length_group']} | {r['N']} | {100*r['uniform_miou']:.2f} | {100*r['gt_miou']:.2f} | {100*r['random_mean_miou']:.2f} |")
    if exceptions:lines+=['','## 원본 annotation 확인','', 'GT를 조용히 자르지 않았습니다. 다음 항목은 원본 annotation과 영상 파일의 대응을 확인한 후 GT 값을 유지하고 파일의 실제 재생 길이로 계획 구간을 정의했습니다. 평가 GT와 원본 데이터는 수정하지 않았습니다.']+[f"- {x['sample_key']}: annotation 길이 {x['annotation_duration']:.6f}초, GT 끝 {x['gt'][1]}초, 파일 재생 길이 {x['container_duration']:.6f}초. 프레임 계획 T={x['planning_T']:.6f}초." for x in exceptions]
    lines+=['',f"논리적 응답 {summary['logical_responses']}개, 신규 GPU 생성 {summary['new_gpu_responses']}개, 같은 질문·모델·설정·입력 hash가 완전히 같은 응답 재사용 {summary['identical_input_reuses']}개입니다. GPU 생성시간 합계 {summary['gpu_seconds']:.1f}초, 최대 할당 GPU 메모리 {summary['peak_allocated_GiB']:.2f}GiB입니다. 재사용은 모델 입력이 같은 경우에만 허용했고 통계를 독립 반복으로 해석하지 않았습니다.",'',
        '표본·모델·밀도비 하나의 진단입니다. GT는 실용 방법이나 최적 상한이 아닙니다. 결과를 본 뒤 밀도비·시드를 바꾸지 않았습니다.','',
        '[상태](../../artifacts/runs/'+RUN+'/metadata/status.json) · [질문별 원문 평가](../../artifacts/runs/'+RUN+'/metrics/evaluation_records.json) · [전체 수치](../../artifacts/runs/'+RUN+'/metrics/metrics.csv) · [대응 비교·시작/종료 오차 변화와 신뢰구간](../../artifacts/runs/'+RUN+'/metrics/paired_comparisons.csv) · [배정 조정·실제 간격·구간 겹침](../../artifacts/runs/'+RUN+'/metrics/sampling_diagnostics.csv) · [비용](../../artifacts/runs/'+RUN+'/metrics/compute_cost.csv)']
    return '\n'.join(lines)+'\n'
