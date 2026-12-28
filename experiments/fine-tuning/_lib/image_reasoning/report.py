"""Korean paper-style report and CSVs from the sealed Image Reasoning campaign."""
from __future__ import annotations

import math
from statistics import median
import re
from urllib.parse import unquote

from provenance import read, save, write, sha, stamp, digest
from confidence_analysis import save_csv
from confidence_text import table, ref, diagram
from .core import RUN, OUT, records
from .statistics_report import (LABEL, METRICS, WORDS, METHODS, POLICIES, DRAWS,
                                average, check, collect, inputs)

CSV = dict(test='Test 성능과 교정·훼손',paired='모든 방법 간 차이와 신뢰구간',
           test_queries='질문별 정답·최종 예측·점수',validation='Val 학습 곡선과 가중치 선택',
           training='학습 중 관찰 다양성과 동점',training_totals='학습 시간과 GPU 메모리',
           runtime='분할·epoch별 시간과 토큰 수',rounds='관찰 회차별 성능',
           frames='영상별 프레임 수와 실제 FPS',observations='회차별 선택 시각과 실제 프레임 범위',
           positions='상대 시간대별 선택 시각과 프레임 수',repetition='생성 문장 반복',verification='가설 검증별 변화')


def fmt(z):
    return '—' if z is None else f'{z:.2f}'


def delta(z):
    if z is None:return '—'
    if z and abs(z)<.005:return '+0.00' if z>0 else '−0.00'
    return f'{z:+.2f}' if z else '0.00'


def fraction(a,b):
    return f'{a:,}/{b:,} ({100*a/b:.1f}%)' if b else '—'


def ci(r,key='mIoU',signed=True):
    f=delta if signed else fmt
    return f"{f(r[key])} [{f(r[key+'_lo95'])}, {f(r[key+'_hi95'])}]"


def direction(row):
    if row['mIoU_lo95']>0:return '영상 단위 95% 신뢰구간 전체가 0보다 높았다.'
    if row['mIoU_hi95']<0:return '영상 단위 95% 신뢰구간 전체가 0보다 낮았다.'
    return '95% 신뢰구간에 0이 포함돼 어느 쪽이 더 정확한지 단정하기 어렵다.'


def link(row):
    return f"[{row['video_id']}](detail.html#sample={row['sample_key']})"


def cases(queries,policy):
    rows={r['sample_key']:r for r in queries if r['method']=='B'}
    pairs=[(r['iou']-rows[r['sample_key']]['iou'],rows[r['sample_key']],r)
           for r in queries if r['method']==policy]
    def span(s,e):
        return '읽기 실패' if s is None or e is None else f'{s:.2f}~{e:.2f}'
    def prediction(r):
        return '읽기 실패' if r['failed'] else span(r['start_s'],r['end_s'])
    picks=[max(pairs,key=lambda x:x[0]),min(pairs,key=lambda x:x[0])]
    if picks[0][0]==picks[1][0]:picks=picks[:1]
    return table(['영상','찾는 장면','정답(초)','Uniform(초)',LABEL[policy]+'(초)','tIoU 차이(점)'],[
        [link(k),k['query'],span(k['gt_start_s'],k['gt_end_s']),prediction(b),prediction(k),delta(100*d)] for d,b,k in picks])


def documents(run,out,t,scores,figures,selection,config,env,smoke):
    test={r['method']:r for r in t['test']}
    pair={(r['method'],r['reference']):r for r in t['paired']}
    stages={(r['method'],r['stage']):r for r in t['rounds']}
    pos={(r['method'],r['source'],r['round']):r for r in t['positions']}
    fr=[r for r in t['frames'] if r['method']=='B']
    n=len(fr)
    count=t['training'][0]['groups']
    nv=t['validation'][0]['videos']
    m=max(POLICIES,key=lambda k:test[k]['mIoU'])
    best=' · '.join(LABEL[k] for k in POLICIES if test[k]['mIoU']==test[m]['mIoU'])
    modes=' · '.join(f"{LABEL[k]} {selection[k]['epoch']} epoch" for k in POLICIES)
    def series(field):
        return [r[field] for r in fr]
    def spread(field,places=0):
        x=series(field)
        return f'{min(x):.{places}f}~{max(x):.{places}f}' if min(x)!=max(x) else f'{max(x):.{places}f}'
    def image(name,cap):
        return diagram(figures,out,name,cap)
    def location(k,src,part):
        row=pos[k,src,0]
        return fraction(row['first'+str(part)],row['n'])
    def outside(k):
        row=pos[k,'requested',0]
        return fraction(row['before_start']+row['after_end'],row['total'])
    def match(k,b):
        row=pair[k,b]
        return [LABEL[k]+' − '+LABEL[b],ci(row),row['improved'],row['worse'],row['tie']]
    base=pair[m,'B']
    extra=pair['B','A']
    ex=next(r for r in t['observations'] if r['method']==m and r['round']==1)
    history=' '.join(f"**{LABEL[k]}**은 전체 기록을 함께 줬을 때 {ci(pair[k,k+'0'])}점 차이가 났다. {direction(pair[k,k+'0'])}" for k in 'DE')
    risks=[k for k in POLICIES if pair[k,'B']['mIoU_lo95']>0]
    reason=' · '.join(LABEL[k] for k in risks)+'에서 Uniform 대비 차이의 95% 신뢰구간이 0보다 높았다.' if risks else '이번 표본에서는 세 방법 중 어느 것도 Uniform보다 확실히 낫다고 판단할 수 없었다.'
    body=[
        '# Image Reasoning · 장면을 더 보기 전후에 생각을 적으면 더 정확해질까?',
        f'모델에 영상과 행동을 설명하는 문장을 차례로 보여 주고, 그 행동이 몇 초에 시작하고 끝났는지 물었다. Charades-TimeLens의 최종 평가용 영상(Test) {n}개에 각각 질문 하나씩을 사용했다. 모델이 다시 볼 장면을 직접 고르면 영상 전체에서 골고루 더 보는 경우보다 나은지, 그때 적은 설명도 최종 답에 도움이 되는지 비교했다.',
        f'**초당 약 두 장만 봤을 때 예측 구간과 정답 구간이 겹친 정도는 100점 만점에 평균 {fmt(test["A"]["mIoU"])}점이었다.** 영상 전체에서 화면을 골고루 약 50% 더 보여 주면(Uniform) {fmt(test["B"]["mIoU"])}점이었다. 다시 볼 시각을 직접 고르는 세 방법 중 최고점은 **{best}**의 {fmt(test[m]["mIoU"])}점이었다. {reason}',
        '## 1. 같은 수의 화면을 더 줄 때 어떤 방법이 나았나?',
        '모든 방법이 같은 Qwen3-VL-8B-Instruct로 첫 답을 만들었다. **Zero-shot**은 이 답으로 끝낸다. **Uniform**은 영상 전체에서 고르게 뽑은 화면을 추가한 뒤 다시 답한다. 다음 세 방법은 모델이 매번 원하는 시각을 하나 고르고 그 부근에서 새 화면을 받아 예측을 갱신하는 과정을 세 번 거친다.',
        '- **Observation Only**는 보고 싶은 시각과 새 예측 구간만 쓴다.\n- **Post-observation**은 확인할 내용을 정하고, 화면을 본 뒤 보이는 사실을 설명하고 기존 답이 타당한지 다시 판단한다.\n- **Pre-observation**은 화면을 보기 전에 검증할 가설까지 세우고, 새 화면이 가설을 뒷받침하는지 판단한 뒤 답을 갱신한다.',
        '각 영상에서 예측과 정답이 겹치는 시간을 두 구간이 차지하는 전체 시간으로 나눈 값이 **tIoU**다. 이를 평균해 100을 곱한 값이 **mIoU**다. **R@0.5**는 반올림 전 tIoU가 0.5 이상인 질문의 비율이다. 0.3과 0.7도 같은 방식으로 계산한다. 네 지표는 모두 클수록 좋고, 읽을 수 없는 답은 0점으로 포함한다.',
        table(['Test 방법','mIoU(점)','R@0.3(%)','R@0.5(%)','R@0.7(%)','Zero-shot 대비(점)','Uniform 대비(점)'],[
            [LABEL[k],*[fmt(test[k][f]) for f in METRICS],*[delta(pair[k,b]['mIoU']) if k!=b else '—' for b in 'AB']] for k in 'ABCDE']),
        f"마지막 두 열은 mIoU의 차이다. 골고루 더 본 효과는 {ci(extra)}점이었다. {LABEL[m]}과 Uniform을 같은 영상끼리 비교하면 {base['improved']}개에서 점수가 올랐고 {base['worse']}개에서 떨어졌으며 {base['tie']}개에서 같았다. 평균 차이는 **{ci(base)}점**이다. {direction(base)}",
        '대괄호는 같은 영상에서 나온 답을 한 묶음으로 다시 뽑아 계산한 95% 신뢰구간이다. 아래 그림에서 0선을 가로지르는 범위는 이 표본만으로 차이의 방향을 확정하기 어렵다는 뜻이다. 마지막 두 행은 다음 절에서 설명한다.',
        image('paired','Test에서 같은 영상끼리 비교한 mIoU 차이'),
        '## 2. 장면을 잘 골랐을까, 적어 둔 내용이 도움이 됐을까?',
        'Post-observation과 Pre-observation에서 **이미 선택해 본 화면은 그대로** 두고 최종 답만 두 가지로 다시 비교했다. ‘이미지만’에도 처음 영상, 추가 화면, 시간 정보와 원래 질문이 들어간다. ‘전체 기록’에는 여기에 첫 답, 각 회차의 시각과 판단, 중간 답까지 들어간다. 추가 학습은 하지 않았다.',
        table(['관찰 방식','이미지만(점)','전체 기록(점)','이미지만 − Uniform(점)','전체 기록 − 이미지만(점)'],[
            [LABEL[k],fmt(test[k+'0']['mIoU']),fmt(test[k]['mIoU']),ci(pair[k+'0','B']),ci(pair[k,k+'0'])] for k in 'DE']),
        '‘이미지만 − Uniform’은 최종 질문 양식을 맞춘 상태에서 관찰 위치를 바꾼 차이다. ‘전체 기록 − 이미지만’은 같은 화면에 대화 기록을 더한 차이다. '+history,
        f"같은 화면에서 기록을 함께 주자 Post-observation은 {pair['D','D0']['improved']}개에서 점수가 올라가고 {pair['D','D0']['worse']}개에서 내려갔다. Pre-observation은 각각 {pair['E','E0']['improved']}개, {pair['E','E0']['worse']}개였다. 나머지는 동점이다.",
        '기록에는 설명 외에 이전 예측과 시각 정보도 있다. 차이가 나더라도 설명 문장 하나의 효과로 돌릴 수 없다. 세 정책을 서로 비교할 때는 선택한 위치와 대화 내용이 함께 달라진다.',
        image('performance','다섯 가지 방법과 최종 입력에서 기록을 뺀 두 경우의 성능'),
        '## 3. 처음에 맞힌 답도 바뀌었나?',
        '한 질문에서 tIoU가 0.5 이상이면 정답으로 정했다. 교정률은 처음 틀린 질문 중 최종 답이 맞은 비율이다. 훼손율은 처음 맞은 질문 중 최종 답이 틀린 비율이다. 두 열은 분모가 서로 다르다.',
        table(['Test 방법','오답 교정 / 처음 오답','정답 훼손 / 처음 정답','정답 수 순변화'],[
            [LABEL[k],fraction(test[k]['corrected'],test[k]['initial_misses']),fraction(test[k]['harmed'],test[k]['initial_hits']),
             f"{test[k]['corrected']-test[k]['harmed']:+d}"] for k in 'BCDE']),
        f"예를 들어 {LABEL[m]}에서는 처음 틀린 질문 {test[m]['initial_misses']}개 중 {test[m]['corrected']}개가 정답으로 바뀌었다. 반대로 처음 맞았던 {test[m]['initial_hits']}개 중 {test[m]['harmed']}개는 틀리게 됐다.",
        f'아래는 {LABEL[m]}과 Uniform 사이의 점수 차이가 가장 큰 쪽과 가장 작은 쪽에서 고른 **개별 사례**다. 영상 이름을 누르면 같은 장면에서 다섯 방법의 예측과 세 번의 관찰 기록을 볼 수 있다.',
        cases(t['test_queries'],m),
        '## 4. 모델이 보고 싶은 시각과 실제 화면은 얼마나 일치하나?',
        f"**{link(ex)}의 {LABEL[m]} 첫 관찰**을 보자. 영상 길이는 {ex['duration_s']:.2f}초다. 모델이 고른 시각은 {ex['requested_s']:.2f}초 한 개다. 프로그램은 그 근처에서 이미 쓴 프레임을 피하고 두 장씩 묶어 {ex['added_frames']}장을 더 보여 줬다. 실제로 뽑힌 화면 중 가장 이른 것은 {ex['first_pts_s']:.2f}초, 가장 늦은 것은 {ex['last_pts_s']:.2f}초였다.",
        f'아래 표에서 시각은 Test {n}개 영상에서 세 번씩 고른 숫자를 합쳐 센다. 영상 범위 밖의 값은 별도로 적었다. 프레임은 원본에서 더 가져온 각 화면을 하나씩 센다. 첫 10%는 30초 영상이라면 0초부터 3초 직전까지다.',
        table(['Test 방법','범위 밖 시각','시각 첫 10%','시각 첫 20%','프레임 첫 10%','프레임 첫 20%'],[
            [LABEL[k],outside(k) if k!='B' else '—',*[location(k,'requested',p) if k!='B' else '—' for p in (10,20)],*[location(k,'frames',p) for p in (10,20)]] for k in 'BCDE']),
        image('locations','모델이 고른 시각과 가져온 프레임의 상대 위치'),
        '왼쪽 그림의 첫 점은 모델이 선택한 시각 중 영상의 첫 10%에 든 비율이다. 오른쪽은 같은 시간대에 속하는 추가 프레임 비율이다. Uniform에서는 모델이 시각을 쓰지 않아 오른쪽에만 표시했다. 긴 영상일수록 프레임을 많이 더하므로 오른쪽에서 더 큰 비중을 차지한다.',
        '## 5. 관찰을 거듭할수록 답이 나아졌나?',
        table(['Test mIoU(점)','처음','1회 후','2회 후','3회 후','최종 답'],[
            [LABEL[k],*[fmt(stages[k,i]['mIoU']) for i in range(5)]] for k in POLICIES]),
        f"예를 들어 {LABEL[m]}의 세 번째 중간 답은 첫 답 대비 {delta(stages[m,3]['mIoU']-test['A']['mIoU'])}점, 최종 답은 세 번째 중간 답 대비 {delta(test[m]['mIoU']-stages[m,3]['mIoU'])}점이었다. 1~3회는 관찰 정책이 낸 중간 답이고, 마지막은 원본 모델이 같은 화면과 대화를 다시 읽고 낸 답이다. 마지막에 화면이 더 늘어나지는 않는다.",
        image('stages','Test 관찰 회차별 점수와 Val 학습 단계별 점수'),
        f'오른쪽은 검증용 영상(Val) {nv}개의 결과다. Train 영상 {count}개로 세 번씩 학습하고, 학습 전(0)과 각 epoch 직후의 Val mIoU가 가장 높은 가중치를 방법별로 골랐다. 동점이면 이른 시점을 택했다. Test에 쓴 가중치는 {modes}다.',
        f"세 정책이 낸 최종 tIoU의 중앙값은 "+', '.join(f"{LABEL[k]} {median(scores[k]):.3f}" for k in POLICIES)+'이다. 이 값은 개별 영상의 점수를 0에서 1 사이로 표시한 것이다.',
        '이 결과는 Charades-TimeLens의 고정 pilot에서 얻었다. Test 영상은 과거 실험에도 사용했다. 신뢰구간은 영상을 다시 뽑을 때의 변동을 나타내며, 학습을 다른 난수로 반복한 변동이나 여러 비교에서 좋은 결과를 고른 영향은 반영하지 않는다.',
        '[부록에서 학습 비용, 시각 선택의 다양성, 문장 반복, 가설 검증, 전체 수치와 재현 방법 보기](APPENDIX.md)'
    ]
    tr={r['method']:r for r in t['training_totals']}
    va={(r['method'],r['epoch']):r for r in t['validation']}
    costs={k:[r for r in t['runtime'] if r['method']==k] for k in POLICIES}
    test_cost={k:next(r for r in costs[k] if r['split']=='test') for k in POLICIES}
    rep={(r['method'],r['field']):fraction(r['repeated'],r['eligible']) for r in t['repetition']}
    video_frames={k:[r for r in t['frames'] if r['method']==k] for k in 'BCDE'}
    frame_totals={k:sum(r['added_frames'] for r in rows) for k,rows in video_frames.items()}
    verify=max(t['verification'],key=lambda x:x['n'])
    attempts=sum(t['format_retries'] for t in t['observations'])
    tr_groups=sum(r['groups'] for r in t['training'] if r['method']=='C')
    totaltime=sum(tr[k]['seconds'] for k in POLICIES)
    validationtime=sum(r['seconds'] for r in t['runtime'] if r['split']=='val')
    testtime=sum(r['seconds'] for r in test_cost.values())
    def aggregate(k,scope,col):
        return sum(r[col] for r in costs[k] if r['split']==scope)
    def fmt_seconds(n):
        return f'{n:,.1f}'
    def baseline_time(k):
        return sum(r['reader_seconds'] for r in t['test_queries'] if r['method']==k)
    smoke_case=''
    probe=run/'validation/smoke_E_0.json'
    if probe.exists():
        raw=read(probe)['group']
        bad=[r['final'] for r in raw['rollouts'] if r['final'].get('failure')=='nonpositive']
        if bad:
            example=bad[0]['interval']
            smoke_case=f" 예를 들어 학습 전 구현 검증에서 Pre-observation으로 본 Train 영상 {raw['video_id']}에서는 네 경로 중 {len(bad)}개의 최종 답이 이 기준을 위반했다. 그중 하나가 {example[0]:.2f}~{example[1]:.2f}초였다. 이 사례는 Test 표에 들어가지 않는다."
    app=[
        '# Image Reasoning · 평가 세부 결과와 실행 방법',
        f'Charades-TimeLens pilot · Train {count}개, Val {nv}개, Test {n}개. 영상 한 편마다 서로 다른 질문을 하나씩 골랐다. [본문으로 돌아가기](REPORT.md)',
        '이 부록에서는 같은 영상의 정답과 예측이 얼마나 겹쳤는지, 관찰 기록의 어느 부분이 달라졌는지, 학습과 평가에 각각 얼마나 걸렸는지 확인할 수 있다. 점수와 성공률은 소수 둘째 자리까지 표시한다. ‘—’는 해당하지 않거나 계산할 분모가 없는 경우다.',
        '## 1. 기준을 바꿔도 성능 차이가 보이나?',
        f'Test {n}개 영상을 한 편씩 같은 확률로 다시 뽑았다. 중복을 허용해 매번 {n}개를 채우고 모든 방법을 똑같은 목록으로 계산했다. {DRAWS:,}회 결과의 2.5백분위와 97.5백분위를 대괄호에 적었다(영상 단위 paired bootstrap, seed 42). 질문당 영상이 하나라서 질문 수와 고유 영상 수가 같다.',
        '예측과 정답의 교집합 길이를 합집합 길이로 나눈 tIoU를 평균한 뒤 100배 한 값이 mIoU다. R@τ는 반올림 전 tIoU가 τ 이상인 질문 수를 전체 질문 수로 나누고 100을 곱한 값이다. 종료 표시 없이 생성을 끝냈거나 유효한 구간으로 읽을 수 없는 답은 실패로 세고 0점을 주었다.',
        table(['Test 방법','mIoU(점)','R@0.3(%)','R@0.5(%)','R@0.7(%)','실패(개)'],[
            [LABEL[k],*[ci(test[k],f,False) for f in METRICS],test[k]['failed']] for k in METHODS]),
        '종료 토큰이 없으면 ‘생성 중단’, 답에서 두 시각을 읽을 수 없으면 ‘해석 실패’다. 시작 시각이 음수이거나 종료가 시작보다 이르거나 같으면 ‘잘못된 구간’이다. 특히 시작과 끝이 같으면 구간 길이가 0초라서 0점으로 계산한다. 형식은 올바르지만 정답과 겹치지 않은 경우도 점수는 0이며 아래 실패 횟수에는 포함하지 않았다.'+smoke_case,
        table(['Test 방법','생성 중단(개)','해석 실패(개)','잘못된 구간(개)','전체 실패 / 영상 수'],[
            [LABEL[k],test[k]['truncated'],test[k]['parse'],test[k]['nonpositive'],fraction(test[k]['failed'],n)] for k in METHODS]),
        '아래 표는 같은 영상끼리 점수를 뺀 뒤 평균했다. 양수면 앞의 방법이 더 정확하다. 성공률의 차이는 퍼센트포인트(%p)다.',
        table(['방법 − 기준','mIoU(점)','R@0.3(%p)','R@0.5(%p)','R@0.7(%p)'],[
            [LABEL[k]+' − '+LABEL[b],*[ci(pair[k,b],f) for f in METRICS]]
            for k,b in [('B','A')]+[(k,b) for k in METHODS[2:] for b in 'AB']+[('D','D0'),('E','E0'),('D','C'),('E','C'),('E','D')]]),
        '평균이 비슷해도 영상별로 오르내림이 클 수 있다. 예측 구간이 변해도 점수가 같으면 동률이다. 아래 차이는 성공과 실패를 나누기 전의 tIoU를 기준으로 했다.',
        table(['방법 − 기준','mIoU 차이(점)','개선(개)','악화(개)','동률(개)'],[
            match(k,b) for k,b in [('B','A'),('C','B'),('D','B'),('E','B'),('D','D0'),('E','E0'),('D','C'),('E','C'),('E','D')]]),
        '## 2. 실제 화면을 얼마나 더 보았나?',
        f"Test 영상 길이는 {spread('duration_s',2)}초, 원본 속도는 {spread('source_fps',2)} FPS다. 처음에는 전체 영상에서 초당 약 두 장씩 {spread('initial_frames')}장을 뽑았다. Zero-shot 외에는 모두 영상당 {spread('added_frames')}장을 더 봤다. 영상별 총 프레임 수를 영상 길이로 나눠 평균하면 처음 {average(series('initial_fps')):.2f} FPS, 추가 후 {average(series('total_fps')):.2f} FPS다. 한곳에 모아 뽑았을 때도 이 값은 영상 전체 평균이다.",
        f"영상 길이의 초 단위 정수 부분을 M으로 두면 처음 프레임은 2M장이다. 새 화면은 M장이 목표지만 시간축에서 두 장을 함께 처리하므로 M이 홀수면 한 장을 더했다. 실제 추가 비율은 처음 장수의 {spread('added_ratio_pct',1)}%였다. 먼저 묶인 두 장은 그대로 두었다. 세 번 고를 때는 묶음 수를 3으로 나누고 남는 몫을 앞 회차부터 하나씩 줬다.",
        f"입력 해상도는 높이 {spread('height_px')}픽셀, 너비 {spread('width_px')}픽셀이다. 처음 영상의 시각 토큰 수는 {spread('initial_visual_tokens')}개, 추가 관찰을 마친 뒤에는 {spread('total_visual_tokens')}개였다. 같은 영상에서 Uniform과 세 학습 방법의 최종 해상도와 시각 토큰 수가 일치하는지 확인했다.",
        '모델이 적은 시각과 두 프레임의 평균 시각이 가까운 순으로 미사용 묶음을 고른다. 거리가 같으면 이른 쪽부터 뽑는다. 원본 프레임 번호로 중복이 없는지 확인했다. 아래 포함률은 실제 표시 시각(PTS)이 정답 시작과 종료 사이에 드는 추가 프레임 수를 추가 장수로 나눈 값이다. 정답 구간이 길수록 우연히 포함될 기회도 늘어난다.',
        table(['Test 방법','추가 프레임(장)','정답 구간 안 / 추가 장수','한 장 이상 포함 / 영상 수'],[
            [LABEL[k],f'{frame_totals[k]:,}',fraction(sum(r['added_in_gt'] for r in video_frames[k]),frame_totals[k]),
             fraction(sum(r['added_in_gt']>0 for r in video_frames[k]),n)] for k in 'BCDE']),
        f'영상 길이로 나눈 상대 시각이 0.1보다 작으면 첫 10%, 0.2보다 작으면 첫 20%에 속한다. 영상 밖의 시각은 위치 통계에서 뺐지만 실제 프레임은 원래 숫자에 가장 가까운 곳에서 뽑았다. 시각 하나를 해석할 수 없어 출력 형식을 다시 요청한 횟수는 세 정책과 모든 Test 회차를 합쳐 {attempts:,}회다.',
        table(['방법','회차','유효 시각 / 전체','시각 첫 10%','시각 첫 20%','실제 프레임 첫 10%','실제 프레임 첫 20%'],[
            [LABEL[k],j,fraction(r['n'],r['total']),fraction(r['first10'],r['n']),fraction(r['first20'],r['n']),
             fraction(p['first10'],p['n']),fraction(p['first20'],p['n'])]
            for k in POLICIES for j in range(1,4) for r,p in [(pos[k,'requested',j],pos[k,'frames',j])]]),
        '## 3. 이미 쓴 설명을 반복했나? 가설을 검증한 뒤 답을 바꿨나?',
        'Test 한 영상 안에서 두 번째와 세 번째 문구를 앞선 같은 종류의 문구와 대조했다. 첫 회차와 비어 있는 문구, 비교할 앞 문구가 없는 경우는 분모에서 뺐다. 대소문자와 유니코드 표기, 연속 공백과 문장 끝의 마침표·물음표·느낌표를 정리한 뒤 완전히 같은 경우를 반복으로 셌다. 표현만 바꾼 반복은 잡지 못한다.',
        table(['문구 종류','Post-observation 반복 / 비교 가능','Pre-observation 반복 / 비교 가능'],[
            [name,rep['D',f],rep['E',f]] for f,name in WORDS.items()]),
        '‘목적 외 전체’는 장면 설명, 가설, 가설 검증, 구간 재평가 문구의 횟수를 합친 값이다. 시각 숫자와 예측 구간은 제외했다.',
        f"Pre-observation에서 가설이 보이는 장면과 맞으면 Supported, 충돌하면 Contradicted, 확인하기 어려우면 Unclear로 답하게 했다. 세 표현을 찾지 못하면 Unparsed로 분리했다. **가장 자주 나온 응답은 {verify['verdict']}**로 {3*n:,}회 중 {verify['n']:,}회였다. 분모는 영상 수가 아니라 영상당 세 번의 가설 검증 횟수다.",
        table(['모델의 판단','횟수','구간 변경 / 판단 수','점수 상승','점수 하락','동점','평균 tIoU 변화(점)','읽기 실패'],[
            [r['verdict'],r['n'],fraction(r['changed'],r['n']),r['improved'],r['worse'],r['same_iou'],delta(r['delta_miou']),r['failures']]
            for r in t['verification']]),
        '이전 구간과 이번 중간 답의 시작 또는 끝이 달라지면 변경으로 셌다. 파싱할 수 있는 구간이 생기거나 사라지는 경우도 포함한다. 첫 회차의 비교 대상은 최초 예측이다. 변화량은 이번 tIoU에서 직전 tIoU를 뺀 뒤 100을 곱했다. 검증 판정은 모델이 스스로 적었으므로 실제로 가설이 옳았는지, 그 판정 때문에 예측이 바뀌었는지는 알 수 없다.',
        '## 4. 학습 과정에서 같은 질문을 얼마나 다르게 풀었나?',
        f'Train에서 각 방법은 질문 하나에 매번 네 경로를 새로 만들었다. 한 epoch에 질문 {count}개, 세 epoch에 그룹 {tr_groups:,}개와 경로 {4*tr_groups:,}개다. 같은 그룹의 네 경로에서 두 경로씩 고르는 조합은 여섯 개다. 각 조합에서 같은 회차끼리 비교했으므로 그룹당 최대 18번의 비교가 있다.',
        '선택 시각의 거리는 두 시각의 차이의 절댓값을 영상 길이로 나눈 뒤 100을 곱해 평균했다. 범위를 벗어난 시각이 있는 조합은 제외했다. 실제 화면 차이는 100 × (1 − 두 경로가 함께 고른 프레임 수 / 양쪽에서 한 번이라도 고른 프레임 수)다. 0%면 같은 프레임을 골랐고 100%면 겹치는 프레임이 없었다.',
        image('training','Train에서 네 경로의 관찰 위치 차이와 보상 동점률'),
        '왼쪽 선이 높을수록 시각 선택이 다양하다. 오른쪽 선이 높을수록 같은 질문에서 보상 차이로 더 좋은 경로를 구분할 수 없던 그룹이 많다. 많이 다르게 골라도 최종 예측이 같으면 보상은 같다.',
        table(['Train 방법','epoch','평균 보상(0~1)','유효 시각 비교 수','시각 거리(%)','실제 화면 차이(%)','동점 / 전체 그룹'],[
            [r['label'],r['epoch'],f"{r['reward']:.4f}",r['request_pairs'],fmt(r['mean_abs_distance_pct']),
             fmt(r['mean_jaccard_distance_pct']),fraction(r['tied'],r['groups'])] for r in t['training']]),
        'Val에서는 학습 전과 매 epoch 직후에 가장 확률이 높은 토큰을 차례로 고르는 greedy 방식으로 평가했다. 0은 가중치를 갱신하기 전부터 해당 방식의 관찰과 대화를 수행한 결과다.',
        table(['Val 방법','학습 전(점)','1 epoch(점)','2 epoch(점)','3 epoch(점)','선택한 epoch'],[
            [LABEL[k],*[fmt(va[k,j]['mIoU']) for j in range(4)],selection[k]['epoch']] for k in POLICIES]),
        '## 5. 학습과 평가에 얼마나 걸렸나?',
        f'세 방법의 학습 단계 합계는 {totaltime/3600:.2f}시간이었다. 가중치를 바꾸지 않은 Val 추론은 {validationtime/3600:.2f}시간, Test 추론은 {testtime/3600:.2f}시간이었다. 학습은 각 optimizer step의 시간 합계로 rollout 생성, 채점, 역전파와 갱신을 포함한다. Val과 Test는 질문별 처리 시간의 합계다. 프로세스 준비, 가중치 저장, 보고서 생성 시간은 제외했다.',
        table(['방법','학습 step','학습(초)','Val 4회(초)','Test(초)','학습 최대 GiB','Test 최대 GiB','동점 / 그룹'],[
            [LABEL[k],tr[k]['steps'],fmt_seconds(tr[k]['seconds']),fmt_seconds(aggregate(k,'val','seconds')),
             fmt_seconds(test_cost[k]['seconds']),fmt(tr[k]['peak_gib']),fmt(test_cost[k]['peak_gib']),fraction(tr[k]['tied'],tr_groups)]
            for k in POLICIES]),
        f'메모리는 PyTorch가 할당한 GPU 메모리의 최대값이다. Test에서 처음 답을 만드는 데 {baseline_time("A"):.1f}초, Uniform 답을 만드는 데 {baseline_time("B"):.1f}초가 걸렸다. 두 결과는 영상마다 한 번만 생성해 같은 입력에서 재사용했다. 처음 계산한 실행에만 시간이 포함되므로 합계에 이 두 값을 다시 더하지 않는다.',
        '아래 표의 정책 토큰은 모델이 관찰 과정에서 쓴 시각, 설명과 중간 답을 합친 것이다. 최종 답 토큰은 원본 모델의 답이다. Test의 최종 추론 시간에는 Post-observation과 Pre-observation의 ‘이미지만’ 비교도 들어간다. 정책 시간에는 중간 프레임을 가져오는 처리도 포함된다.',
        table(['방법','Train 정책 토큰 / 경로','Test 정책 토큰 / 질문','최종 답 토큰 / 질문','이미지만 토큰 / 질문','Test 정책(초)','Test 최종 추론(초)'],[
            [LABEL[k],fmt(aggregate(k,'train','policy_tokens')/(4*tr_groups)),fmt(r['policy_tokens']/n),fmt(r['final_tokens']/n),
             fmt(r['ablation_tokens']/n) if k!='C' else '—',fmt(r['policy_s']),fmt(r['reader_s'])] for k in POLICIES for r in [test_cost[k]]]),
        '## 6. 실험 설정과 검증',
        f"실험명은 `{config['name']}`이다. Qwen3-VL-8B-Instruct, {env['gpu']} 한 장, BF16, FlashAttention 2, seed 42를 사용했다. 입력은 영상 다음 질문 순서다. PyTorch {env['torch']}, CUDA {env['cuda']}, Transformers {env['transformers']}, flash-attn {env['flash_attn']}에서 수행했다.",
        '관찰을 학습하는 세 방법은 각각 동일한 초기 가중치에서 시작했다. decoder의 q_proj와 v_proj에만 LoRA(rank 8, alpha 16, dropout 0)를 적용했다. AdamW 학습률은 0.00001, gradient norm 상한은 1이다. 사전 SFT와 warm-up 없이 매번 네 질문을 모아 한 번 갱신했다. 질문당 네 경로를 현재 정책에서 독립 표집했다. 온도 1의 전체 어휘 확률을 사용했다.',
        'GRPO의 보상은 마지막에 LoRA를 끈 원본 모델이 낸 답과 정답의 tIoU 하나다. 같은 질문의 네 보상에서 평균을 빼고 모집단 표준편차에 0.000001을 더한 값으로 나눴다. 네 보상이 같으면 해당 그룹의 gradient 기여는 0이다. 중간 점수나 가설의 찬반에는 별도 보상이 없다.',
        '정책이 직접 생성한 토큰만 경로별 평균 손실에 포함했다. 이미지, 질문, 프로그램이 제공한 정보와 원본 모델의 첫 답·최종 답은 제외했다. 같은 정책으로 만든 경로를 한 번만 갱신에 사용해 확률 비율은 갱신 시점에 1이다. 비율 제한 폭은 0.2, KL 계수는 0이다. 정답 구간은 채점과 보상 계산에만 사용했다.',
        f"학습 전에 길이가 다른 Train 영상 {smoke['train_queries']}개에서 학습과 같은 무작위 생성 경로 {smoke['rollouts']}개와 평가와 같은 greedy 경로 {len(smoke.get('greedy_checks',[]))}개를 확인했다. 아래 표는 질문마다 네 개를 생성한 학습 방식의 검증 결과다. 중간 출력이 다음 입력에 포함되는지, 원본 프레임 시각과 실제 모델 입력이 일치하는지, 정책 토큰과 LoRA 파라미터에만 학습이 적용되는지 검사했다. 검증용 경로는 학습 표본 수에 더하지 않았다.",
        table(['검증 방법','영상','길이(초)','초기 장수','세 번의 추가 장수','네 경로의 보상','gradient norm'],[
            [LABEL[r['arm']],r['video_id'],fmt(r['duration']),r['frames'],' / '.join(map(str,r['extra'])),
             ' · '.join(f'{v:.3f}' for v in r['rewards']),f"{r['grad_norm']:.5f}"] for r in smoke['checks']]),
        '표의 gradient norm은 네 경로의 실제 보상으로 계산했다. 보상이 모두 같은 그룹에서는 0이 맞다. 이때도 정책 출력에서 LoRA까지 미분할 수 있는지는 정책이 생성한 토큰의 평균 로그 확률을 따로 미분해 확인했다. 이 검사의 값은 학습 보상이나 가중치 갱신에 사용하지 않았다.',
        '## 7. 재현과 원자료',
        '아래 디렉터리에서 목적에 맞는 명령 하나를 실행한다. 기본 명령은 미완료 단계부터 이어 가고, --report-only는 이미 완료된 예측으로 그림과 보고서를 다시 만든다.',
        '```bash\ncd /home/irteam/experiments/fine-tuning\npython3 _lib/image_reasoning/launch.py\npython3 _lib/image_reasoning/launch.py --report-only\n```',
        ref(run/'metadata/protocol.md',out,'실험 명세서') if (run/'metadata/protocol.md').is_file() else '',
        ref(run/'validation/trajectory_audit.json',out,'전체 경로의 입력 및 학습 토큰 검산') if (run/'validation/trajectory_audit.json').is_file() else '',
        ' · '.join(ref(run/k,out,label) for k,label in [
            ('metadata/run.json','설정과 실제 프롬프트'),('metadata/environment.json','실행 환경'),('validation/smoke.json','사전 검증'),
            ('metadata/selection.json','가중치 선택'),('metadata/scored.json','최종 채점'),('logs/campaign.log','실행 로그')]),
        ' · '.join(ref(run/'metrics'/f'{name}.csv',out,title+' CSV') for name,title in CSV.items()),
        'CSV의 A, B, C, D, E는 각각 Zero-shot, Uniform, Observation Only, Post-observation, Pre-observation이다. D0과 E0은 각각 같은 화면에서 최종 입력의 대화 기록을 뺀 방법이다. 시간대별 분포 CSV에서 회차 0은 세 번을 합친 값이다.'
    ]
    return '\n\n'.join(body)+'\n','\n\n'.join(app)+'\n'


def publish_tables(run,out,tables,scores,selection,config,env,smoke):
    from .report_figures import draw
    check(set(CSV)==set(tables),('table list',set(CSV)^set(tables)))
    for key,rows in tables.items():
        check(rows,'empty table '+key)
        save_csv(run/'metrics'/f'{key}.csv',rows)
    figs=draw(run/'figures',tables,tables['test'][0]['videos'],tables['validation'][0]['videos'],tables['training'][0]['groups'])
    main_text,appendix=documents(run,out,tables,scores,figs,selection,config,env,smoke)
    write(out/'APPENDIX.md',appendix)
    write(out/'REPORT.md',main_text)
    for link in re.findall(r'\]\(([^)]+)\)',main_text+appendix):
        if link.startswith('detail.html#sample='):continue
        check((out/unquote(link)).is_file(),'missing report target '+link)
    return dict(figures=len(figs),tables={k:len(v) for k,v in tables.items()},metrics=tables['test'])


def main():
    meta=RUN/'metadata'
    selected=read(meta/'selection.json')
    cfg=read(meta/'run.json')
    sealed=read(meta/'scored.json')
    check(sealed['complete'] and digest(cfg)==sealed['config_sha256'] and
          sha(meta/'selection.json')==sealed['selection_sha256'],'unsealed test')
    smoke=read(RUN/'validation/smoke.json')
    check(smoke['passed'] and smoke['split_sha256']==cfg['split_sha256'],'smoke mismatch')
    manifest,labels=inputs()
    tables,scores=collect(RUN,records,selected,manifest,labels)
    for k in POLICIES:
        check(math.isclose(average(scores[k]),sealed['tests'][k]['miou'],abs_tol=1e-10),'Test mIoU mismatch '+k)
        check(sealed['tests'][k]['epoch']==selected[k]['epoch'],'Test checkpoint '+k)
    result=publish_tables(RUN,OUT,tables,scores,selected,cfg,read(meta/'environment.json'),smoke)
    result.update(verified_at=stamp(),scored_sha256=sha(meta/'scored.json'),
                  sample_count=len(manifest['test']),report_sha256=sha(OUT/'REPORT.md'),appendix_sha256=sha(OUT/'APPENDIX.md'))
    save(RUN/'validation/statistics.json',result)
    return result


if __name__=='__main__':
    main()
