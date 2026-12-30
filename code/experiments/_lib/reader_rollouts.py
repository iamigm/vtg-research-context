"""Korean explanations for the published zero-shot rollout families.

Numerical summaries are read from the matching pilot's own Markdown table.
Never pool overlapping pilots or treat alternatives as independent queries.
Keep all result rows, HTML comments, media and sample URLs intact.
"""
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
BASE=Path('zero-shot/results')
NAMES={'det':'시각의 숫자를 바꿔 만든 후보 비교','review':'완성한 답을 다시 검토한 효과',
       'overlap':'첫 답과 가장 정확한 후보의 위치 비교','tree':'여러 장면 후보를 탐색한 효과',
       'random':'무작위로 답을 다섯 번 생성한 효과'}
DATA=('Charades-TimeLens, ActivityNet-TimeLens, QVHighlights-TimeLens')
SCORE=('**점수를 읽는 법**　문장에서 설명한 행동의 정답 구간을 GT라고 한다. '
       '예측과 정답이 겹친 시간을 둘 중 하나에라도 속한 시간으로 나누면 IoU다. '
       '예를 들어 정답은 2–6초이고 예측은 2–4초라면 2초가 겹치고 전체는 4초여서 IoU는 0.5다. '
       '질문별 IoU를 평균한 값이 mIoU다. R@0.5는 IoU가 0.5 이상인 질문의 비율이다. '
       'R@0.3과 R@0.7도 같은 방식으로 기준만 바꾼다. 모두 높을수록 정확하다.')
METHOD={
'det':('모델이 시각을 적을 때 첫 답에서 선택한 숫자나 소수점 하나를 다른 후보로 바꾸고 나머지를 끝까지 다시 생성했다. '
       '이렇게 갈라져 나온 답 하나를 분기라고 한다. 처음부터 매번 가장 확률이 높은 토큰을 골라 쓴 답이 greedy다.'),
'overlap':('처음 답을 greedy, 여러 답 중 정답 구간과 가장 많이 겹친 답을 oracle이라고 부른다. '
           'oracle은 채점할 때만 알 수 있다. 두 예측이 같은 시각을 가리키는지를 보려면 서로의 겹침을, 정확도를 보려면 각 예측과 정답의 겹침을 비교해야 한다.'),
'review':('한 질문의 답 후보 중 처음 8개 또는 32개를 모았다. 이 범위를 pool8, pool32라고 쓴다. '
          '단순히 한 번 다시 답하는 방식(direct), 모델이 확인할 후보를 스스로 고르는 방식(agent), '
          '장면과 경계를 채점하는 방식(verifier), 두 후보씩 대결시키는 방식(tts)을 비교했다.'),
'tree':('한 질문에 여러 시간 구간을 제안한 뒤, 덜 유망해 보이는 구간을 거르고 일부의 시작·종료 시각을 다시 예측했다. '
        '이미 검토한 후보와 그 후보에서 새로 갈라진 답이 나뭇가지처럼 연결된다. 15개 방법의 차이는 다음에 어느 가지를 더 검토하는가에 있다.'),
'random':('다음 토큰의 후보를 확률 순위로 제한하는 top-k와, 누적 확률이 정한 값에 도달할 때까지만 남기는 top-p를 따로 시험했다. '
          '남은 후보에서 확률에 따라 하나를 뽑는 과정을 답변 끝까지 반복했다. 같은 질문에 대해 이렇게 답을 다섯 번 만들었다.')}
METHOD_KEY={
'det':'처음 답한 시각에서 숫자 하나를 바꾸면 장면을 더 정확하게 찾을 수 있을까?',
'overlap':'정답에 더 가까운 후보는 처음 예측한 구간과 얼마나 자주 겹칠까?',
'review':'영상 속 행동의 시작과 끝을 한 번 답한 뒤 후보들을 다시 검토하면 더 정확해질까?',
'tree':'모델이 한 번에 답하는 대신 여러 장면을 찾아 비교하면 더 정확한 시작과 종료 시각을 고를까?',
'random':'같은 장면의 시작과 끝을 여러 번 무작위로 답하게 하면 평균적으로 더 정확할까?'}

def _rows(text):
    return [[s.strip() for s in line.strip().strip('|').split('|')]
            for line in text.splitlines() if line.startswith('| ')]

def _number(x):
    return x.split()[0]

def _find(rows,a,b=None):
    for row in rows:
        if len(row)>=3 and row[0]==a and (b is None or row[1]==b):
            return row
    raise KeyError((a,b))

def _facts(kind,n,source):
    """Compute leads using the printed scores rather than re-rounding their differences."""
    rows=_rows(source)
    if kind=='det':
        g=_find(rows,'1','greedy')
        w=_find(rows,'32','probability_weighted_medoid')
        top=_find(rows,'32','oracle')
        four=_find(rows,'4','probability_weighted_medoid')
        return (f'**첫 답의 평균 점수는 {_number(g[2])}점이었다.** 질문마다 최대 32개 답을 만든 뒤, 확률이 높은 후보들과 시간상 많이 겹치는 답을 고르자 평균이 {_number(w[2])}점으로 올랐다. '
                f'채점자가 정답을 보고 매번 가장 좋은 후보를 골랐다면 {_number(top[2])}점이었다. 좋은 후보가 있어도 모델이 그 답을 찾아내는 데는 한계가 있었다.',
                f'같은 확률 가중 방식에서 후보 상한을 4개에서 32개로 늘리면 평균 점수는 {_number(four[2])}점에서 {_number(w[2])}점으로 바뀌었다. '
                f'그동안 질문당 평균 디코더 토큰 수는 {four[6]}개에서 {w[6]}개로 늘었다. 첫 답만 만들면 {g[6]}개였다. '
                '후보를 많이 만드는 데 드는 비용과 실제 점수 변화의 크기를 함께 비교해야 한다.')
    if kind=='review':
        g=_number(_find(rows,'greedy')[2])
        w=_number(_find(rows,'probability_weighted_medoid_pool32')[2])
        v=_number(_find(rows,'verifier_pool32')[2])
        d=_number(_find(rows,'direct_pool8')[2])
        ag=_number(_find(rows,'agent_pool32')[2])
        tt=_number(_find(rows,'tts_pool32_select8')[2])
        return (f'**첫 답의 평균 점수는 {g}점, 후보를 최대 8개 모아 한 번 다시 답한 점수는 {d}점이었다.** '
                f'최대 32개를 모아 모델이 장면과 시간 경계를 채점하면 {v}점이었다. 같은 후보 범위에서 모델을 다시 호출하지 않고 후보끼리의 겹침과 생성 확률로 고르면 {w}점이었다.',
                f'후보를 최대 32개 모았을 때, 모델이 검사 순서를 직접 정하면 {ag}점, 장면과 경계를 채점하면 {v}점, 최대 8개를 두 개씩 겨루면 {tt}점이었다. '
                '세 값은 같은 질문을 쓴 각 방법의 평균이다. 재검토 비용이 큰 방법일수록 정확하다는 경향은 보이지 않았다.')
    if kind=='overlap':
        g=_find(rows,'32')
        same,over,dis=[next(r for r in rows if r[0].startswith(s)) for s in ('Identical interval','Overlapping intervals','Disjoint intervals')]
        changed=_number(g[6]).split('/')[0]
        def count(r,i):return r[i].split('/')[0]
        return (f'질문마다 최대 32개 답 중 정답에 가장 가까운 것을 사후에 골랐다. **첫 답보다 점수가 오른 {changed}개 질문 중 {count(over,2)}개는 처음 답한 구간과 일부가 겹쳤고, {count(dis,2)}개는 전혀 겹치지 않았다.** '
                '더 나은 후보 대부분이 처음 답한 시간대 근처에 있었다. 시간대가 겹쳐도 두 답이 같은 행동을 가리키는지는 영상으로 확인해야 한다.',
                f'분모를 전체 {n}개 질문으로 바꾸면 시작과 끝이 모두 같았던 경우는 {count(same,1)}개, 일부 겹친 경우는 {count(over,1)}개, 전혀 겹치지 않은 경우는 {count(dis,1)}개다. '
                f'정답과의 평균 겹침 점수는 첫 답 {g[1]}점에서 사후에 고른 답 {_number(g[2])}점으로 올랐다.')
    if kind=='tree':
        g=_number(_find(rows,'greedy')[2])
        proposal=_number(_find(rows,'proposal_only_token_seed')[2])
        trials=[r for r in rows if re.fullmatch(r'[a-z_]+@(4096|8192)',r[0]) and r[1]==str(n)]
        best=max(trials,key=lambda r:float(_number(r[2])))
        name,budget=best[0].split('@')
        return (f'**한 번에 답한 기준 방법의 평균 점수는 {g}점이었다.** 15개 탐색 방법을 두 가지 계산량으로 시험한 {len(trials)}개 조건 중 가장 높은 평균도 {_number(best[2])}점이었다. '
                '이 실행에서는 후보를 탐색해도 기준을 넘지 못했다. 다만 기준 답과 새 후보에 서로 다른 영상 길이 제한을 적용해 방법 자체의 우열을 단정하기 어렵다.',
                f'30개 탐색 조건 중 가장 높았던 행은 `{name}@{budget}`이다. 탐색을 진행하지 않고 처음 모은 숫자 대안만 비교한 대조 조건(`proposal_only_token_seed`)은 {proposal}점이었다. '
                '비교하는 방법마다 적용한 처리 규칙과 실패율도 달라 이 차이를 계산량의 효과만으로 해석하기 어렵다.')
    scores=[]
    for model,option in [('qwen3','top_k'),('qwen3','top_p'),('qwen25','top_k'),('qwen25','top_p')]:
        subset=[r for r in rows if r[:2]==[model,option] and len(r)==9]
        scores.append(sum(float(r[4])-float(r[3]) for r in subset)/len(subset))
    ex=next(r for r in rows if r[:3]==['qwen3','top_p','charades-timelens'] and len(r)==9)
    return (f'**무작위로 만든 다섯 답의 평균은 기존 한 번의 답보다 낮았다.** 세 데이터셋의 평균 점수를 100점으로 환산하면 Qwen3의 변화는 top-k에서 {scores[0]:+.2f}점, top-p에서 {scores[1]:+.2f}점이었다. Qwen2.5에서는 두 설정 모두 {scores[2]:+.2f}점이었다.',
            f'예를 들어 Charades-TimeLens 100개 질문에서 Qwen3에 top-p를 적용하면 평균 점수는 {ex[3]}점에서 {ex[4]}점으로 내려갔다. 다섯 답 중 하나라도 IoU 0.5를 넘거나 같았던 질문은 {ex[7]}%였다. 이 비율은 좋은 답을 매번 알아볼 수 있다고 가정한 상한이다.')

def _text_of_main(path,original):
    if path.name=='REPORT.md':
        return original
    return (ROOT/path.with_name('REPORT.md')).read_text(encoding='utf-8')

def _subgroups(kind,text,n):
    """Describe an actual comparison in the first stratum, never the pooled score."""
    rows=_rows(text)
    if kind=='det':
        first=next(r for r in rows if r[0].startswith('[0,30)'))
        count=first[1].split()[0]
        value=first[2].split()[0]
        sample=f'예를 들어 30초 미만 영상에 대한 질문 {count}개에서 첫 답의 평균 겹침 점수(mIoU)는 {value}점이었다. 이 값은 길이로 나눈 첫 집단에만 해당한다.'
    else:
        if kind=='overlap':
            r=_find(rows,'32')
            before,after=r[1],_number(r[2])
            tag='정답을 보고 최대 32개 중 가장 좋은 답을 골랐을 때'
        else:
            before=_number(_find(rows,'greedy')[2])
            key='probability_weighted_medoid_pool32' if kind=='review' else 'token_seed_best_first@8192'
            after=_number(_find(rows,key)[2])
            tag='최대 32개 후보의 겹침과 확률을 함께 고려했을 때' if kind=='review' else '숫자가 다른 후보에서 출발해 8,192 토큰 예산으로 탐색했을 때'
        sample=f'첫 표는 ActivityNet-TimeLens 질문 {n//3}개만 포함한다. 첫 답의 평균 겹침 점수(mIoU)는 {before}점, {tag}는 {after}점이었다. 나머지 두 데이터셋의 질문은 이 수치에 포함하지 않았다.'
    return ('**영상이 길거나 정답 장면이 짧아도 같은 결과가 나올까?** '
            f'전체 pilot {n}개 질문을 영상 길이와 정답 장면이 차지하는 비율에 따라 다시 나눴다. '+sample+
            '\n\n영상이 40초이고 정답 장면이 4초라면 영상 길이는 40초, 정답 길이 비율은 4 ÷ 40 = 0.10이다. 길이 표와 비율 표는 같은 질문을 서로 다른 기준으로 분류했다. 두 표의 질문 수를 더하지 않는다. '
            '교차표는 두 조건을 동시에 만족하는 질문만 센다. 표본이 적으면 한 질문이 평균에 큰 영향을 줄 수 있다.')

def _overview(kind,path):
    sizes=[300] if kind=='random' else [300,600,900]
    def report(n):
        scope=path.parents[2] if kind=='review' else path.parents[1]
        return (ROOT/scope/str(n)/('reconsideration' if kind=='review' else '')/'REPORT.md').read_text()
    if kind=='random':
        points=_facts(kind,300,report(300))[0]
        return (f'**{METHOD_KEY[kind]}** 이번 공개 범위는 세 데이터셋에서 100개씩 뽑은 질문 300개다. 모델 두 개와 생성 방식 두 개로 질문당 다섯 번씩 답해 응답은 6,000개다.\n\n'+points)
    values=[]
    for n in sizes:
        rows=_rows(report(n))
        if kind=='det':v=_find(rows,'32','probability_weighted_medoid')
        elif kind=='review':v=_find(rows,'verifier_pool32')
        else:v=_find(rows,'token_seed_best_first@8192')
        values.append(_number(v[2]))
    method={'det':'답을 최대 32개 만들어 생성 확률과 후보 간 겹침으로 고른 방식',
            'review':'최대 32개에서 검토할 답을 추린 뒤 모델이 장면과 경계를 채점한 방식',
            'tree':'처음 답의 시각 숫자를 바꾼 후보에서 탐색을 시작한 방식(8,192 토큰 예산)'}[kind]
    return (f'**{METHOD_KEY[kind]}** {method}의 평균 겹침 점수(mIoU)는 300개 질문에서 {values[0]}점, 600개에서 {values[1]}점, 900개에서 {values[2]}점이었다. '
            '세 수치는 같은 방법에 서로 다른 수의 질문을 넣은 결과다.\n\n'
            '900개 안에 앞의 600개가, 600개 안에 앞의 300개가 포함된다. 가장 큰 범위를 보려면 900개 보고서를 선택하면 된다. 세 단계의 점수가 달라진 것은 평가한 질문 구성이 달라졌기 때문이다. 이 실험에서 모델을 다시 학습하지 않았다.')

# A section must name the comparison before presenting the values. Explanations
# live next to the corresponding table so that linked appendices stand alone.
SECTIONS={
'Autoregressive decoding — 시간 구간 답변은 어떻게 만들어지는가':
 ('시간 구간을 숫자로 쓰는 과정','여기서 토큰은 모델이 한 번에 쓰는 문자나 단어 조각이다. 예를 들어 종료 시각이 ‘1’로 시작하면 다음 한 글자에 따라 1초대가 될 수도, 10초 이상이 될 수도 있다.'),
'Notation — 기호가 가리키는 값':('수식에 나오는 기호','표에서 입력과 이미 쓴 답을 먼저 구분한다. 같은 숫자를 쓰더라도 앞에서 생성한 문장이 다르면 다음 숫자의 확률이 달라진다.'),
'Probability normalization — 어떤 집합 안에서의 확률인가':('어느 후보를 분모에 넣은 확률인가','전체 어휘에서의 확률과 몇 개 후보만 남겨 다시 합계를 1로 맞춘 확률은 크기가 다르다. 예를 들어 두 후보에 각각 0.10과 0.05를 줬다면 그 둘만 비교한 첫 후보의 몫은 0.10 ÷ 0.15, 약 67%다.'),
'Evaluation and cost — 성능과 계산량':('정답과의 겹침 및 계산 비용','정답을 아는 채점자가 가장 좋은 후보를 골랐을 때의 점수와 실제로 모델이 선택한 답의 점수를 나란히 본다. 계산량에는 후보를 만들어 놓고 버린 비용도 포함될 수 있다.'),
'Shared pipeline — Deterministic rollout 후보 생성':('기존 답에서 숫자 하나를 바꾼 뒤 어디부터 다시 계산하나','첫 번째 답을 보존해 두고 특정 위치까지 돌아간다. 그 앞 문장은 고정하고 다른 토큰을 하나 선택한 뒤 문장 끝까지 다시 답하게 한다.'),
'Candidate selection — 추가 모델 추론 없이 하나를 고르는 기준':('여러 후보 중 하나만 고르는 세 가지 기준','전체 문장의 확률이 가장 높은 답, 다른 예측들과 가장 많이 겹치는 답, 겹침을 계산할 때 각 답의 확률을 반영한 답을 비교한다. 같은 후보들을 사용해도 선택은 달라질 수 있다.'),
'32개 후보 선택의 오차·형식 진단':('후보를 최대 32개 만들 때 얼마나 자주 답이 잘못됐나','시각을 읽을 수 없거나 구간이 뒤집힌 경우와 정상적인 형식으로 틀린 시각을 쓴 경우를 구분한다. 유효한 답에서만 구한 시간 오차에는 형식 실패가 들어가지 않는다.'),
'오답 복구·정답 훼손·후보 선택 실패':('처음 틀린 답을 고친 경우와 맞힌 답을 놓친 경우','교정률은 처음에 틀린 질문 중에서, 훼손률은 처음에 맞힌 질문 중에서 계산한다. 후보에 정답이 있었는데 잘못 골랐는지는 이와 별개다.'),
'시작·종료 경계의 오차와 편향':('시작과 끝 중 어느 쪽을 얼마나 일찍 또는 늦게 예측했나','부호를 살린 평균 오차는 빠른 예측과 늦은 예측이 서로 상쇄될 수 있다. 오차 자체의 크기는 초 단위 절대오차(MAE)로 본다.'),
'분기 위치별 개선과 시작→종료 변화':('어느 숫자를 바꿀 때 점수가 달라지나','시작 시각을 고치면 그 뒤에 생성하는 종료 시각도 달라질 수 있다. 한 질문에서 여러 숫자를 바꿔 봤으므로 분기 수가 질문 수보다 클 수 있다.'),
'후보를 더 만들 때 추가 비용과 얻은 정답':('후보 수를 한 단계 늘릴 때 정답은 얼마나 늘었나','한 단계 더 탐색해 새로 맞힌 질문과 놓친 질문을 함께 센다. 추가 계산이 들더라도 정답 수가 줄 수 있다.'),
'토큰 분포와 generation step 확률의 곱':('각 토큰의 확률에서 문장 전체의 확률을 구하는 법','이미 쓴 문장을 조건으로 다음 토큰에 부여한 확률을 차례로 곱한다. 생성되기 쉬운 답도 실제 시각과 다를 수 있다.'),
'영상 검토가 필요한 지표: 아직 측정하지 않음':('시간 정보만으로 판정할 수 없는 것','같은 행동이 영상에 두 번 나온다면 시간을 조금 바꾼 것이 경계를 고친 것인지, 다른 장면으로 옮긴 것인지 영상으로 확인해야 한다. 아래 항목은 미측정이다.'),
'샘플별 분기 확인':('한 질문에서 어느 숫자를 바꿨는지 직접 확인하기','먼저 영상을 열어 정답 장면을 본다. 그다음 분기 전후 답에서 강조된 숫자를 찾고 두 예측 구간을 재생하면 점수 변화의 원인을 살펴볼 수 있다.'),
'Oracle interval overlap':('가장 좋은 후보가 첫 장면과 얼마나 겹쳤나','후보를 골라내지 못한 이유가 시간 경계에 있는지 다른 장면을 볼 필요가 있는지 알아보기 위한 추가 분석이다.'),
'Measurement — 무엇을 비교했는가':('시간이 겹친다는 말의 의미','예를 들어 2–5초와 4–8초는 1초를 공유하므로 겹친다. 2–5초와 5–8초는 5초에서 맞닿을 뿐 함께 재생되는 시간이 0초라 겹치지 않는다.'),
'Oracle performance':('후보 수에 따라 정답을 보고 고른 점수가 얼마나 올랐나','K는 첫 답을 포함해 살펴본 후보 수의 상한이다. 각 질문에서 정답과 가장 많이 겹치는 후보 하나를 고른 뒤 평균한다. K를 늘리면 이전 후보도 남으므로 이 점수는 내려가지 않는다.'),
'Greedy → oracle · K=32':('최대 32개 중 가장 좋은 답과 첫 답의 관계','왼쪽은 전체 질문, 그다음 열은 점수가 오른 질문만 분모로 사용한다. 마지막 열은 모든 질문에서 얻은 점수 상승분 중 해당 유형이 차지한 몫이다.'),
'Greedy → oracle · K=8':('최대 8개 중 가장 좋은 답과 첫 답의 관계','구간이 완전히 일치한 경우와 일부만 겹친 경우를 따로 센다. 점수가 오른 경우에 한정한 열은 전체 질문을 분모로 한 열보다 표본이 작다.'),
'Overlap by budget':('후보 수와 시간대 겹침의 관계','첫 답과 가장 좋은 답이 떨어져 있는 질문 수, 나머지 후보 중 가장 좋은 답과 시간이 겹친 비율을 구별한다.'),
'Dataset · K=32':('각 데이터셋에서 최대 32개를 비교한 결과','각 행은 해당 데이터셋의 질문만 포함한다. 질문마다 후보 수가 달라 모든 분기를 합친 비율과 질문별 비율의 평균이 다를 수 있다.'),
'Cases · K=32':('최대 32개를 검토한 실제 사례','아래 예시는 개별 질문의 답이 바뀐 모습을 보여 준다. 사례가 얼마나 흔한지는 위의 전체 질문 표에서 확인한다.'),
'Reproducibility':('조건별 결과와 재현 방법','질문별 자료와 분기별 자료의 행 수가 다르다. 같은 질문에서 여러 후보가 나왔을 때 각 후보를 따로 세는 파일은 분기별 자료다.'),
'Shared pipeline — 기존 rollout 후보를 재검토하는 실험':('다시 영상을 볼 후보를 추린 방법','처음 만든 후보를 전부 다시 평가하는 대신 중복되는 구간을 걸러냈다. 후보를 모을 수 있는 최대 개수와 실제로 다시 평가한 개수가 다를 수 있다.'),
'Review procedures — 방법별 수행과 예산':('무엇을 다시 검토하고 몇 번 계산했나','후보에 점수를 매기는 단계와 최종 시각을 답하는 단계를 나누어 본다. 좋은 후보를 고르고도 마지막에 다른 시각을 답할 수 있기 때문이다.'),
'Clustering sensitivity':('다른 장면으로 바뀌었다고 보는 기준을 바꾸면','두 예측이 시간상 덜 겹치면 서로 다른 장면을 가리킬 수 있다. 실제 영상 속 행동이 달라졌는지는 이 수치로 확정할 수 없다.'),
'Model selection와 final regeneration':('고른 후보와 마지막에 다시 쓴 답이 같았나','selected는 모델이 골랐던 후보이고 final은 마지막에 실제로 출력한 답이다. 두 열의 차이는 답을 다시 쓰면서 얻거나 잃은 점수다.'),
'event change와 boundary refinement':('다른 시간대로 옮긴 경우와 비슷한 시간대에서 경계를 고친 경우','처음과 나중에 예측한 구간의 겹침을 기준으로 두 경우를 나눴다. 장면에 붙인 별도의 정답 표시는 없다.'),
'token distribution과 path probability':('숫자별 확률과 완성한 답의 확률','중간 숫자 한 개의 확률과 전체 답이 생성될 확률은 서로 다른 값이다. 최종적으로 영상에 맞는 답인지 판단할 때는 GT와의 겹침을 사용한다.'),
'Paired comparison · 95% bootstrap CI':('같은 영상에서 두 방식의 점수 차이는 얼마나 확실한가','minus 앞 방법의 점수에서 뒤 방법의 점수를 뺀 값이다. 같은 영상을 묶어 다시 뽑았을 때 차이가 얼마나 달라지는지 95% 신뢰구간으로 표시했다. 구간에 0이 포함되면 어느 쪽이 우세한지 확정하기 어렵다.'),
'Reconsideration 프로세스 탐색':('모델이 어떤 후보를 검토하고 무엇을 답했는지 확인하기','초기 답, 모델이 살펴본 후보, 최종적으로 쓴 시각을 순서대로 비교한다. 검토 목록의 마지막 후보와 실제 출력은 다를 수 있다.'),
'Shared pipeline — 한 query가 최종 답이 되기까지':('질문 하나에서 최종 시작·종료 시각을 얻는 과정','먼저 장면을 여러 곳 제안한다. 다음으로 어떤 제안을 더 살펴볼지 정하고 시간 경계를 수정한다. 마지막에는 남은 구간 중 하나를 최종 답으로 고른다.'),
'Implementation details — 위 절차의 수식과 고정 설정':('각 단계에서 쓴 입력, 계산식과 고정 설정','구간을 제안하는 비용과 후보를 채점하는 비용을 나눠 기록해야 서로 다른 탐색 방법의 계산량을 비교할 수 있다.'),
'Search policies — 다음에 무엇을 검토할지 고르는 방법':('15개 탐색 방법이 다음 후보를 고르는 기준','어떤 방법은 이미 점수가 높은 후보를 집중적으로 다듬고, 다른 방법은 아직 살펴보지 않은 구간에 계산을 쓴다. 같은 예산에서 이 선택이 성능에 미치는 차이를 본다.'),
'사건 proposal과 oracle':('제안한 장면 중 정답에 가까운 구간이 있었나','제안된 구간 중 실제 정답에 가장 가까운 것을 사후에 골랐다. 영상 길이 기준을 통과한 후보와 장면 적합성 검사까지 통과한 후보를 비교하면 어느 단계에서 좋은 구간이 사라지는지 알 수 있다.'),
'사건 선택 이후 boundary refinement와 backtracking':('장면을 고른 뒤 시작과 끝을 다듬으면 얼마나 좋아졌나','처음 고른 구간(root)과 마지막 구간(final)이 모두 유효한 질문에서만 두 점수를 비교한다. 이 표의 질문 수가 작아지면 실패가 빠져 평균이 높아질 수 있다.'),
'Paired video bootstrap':('같은 영상에서 비교한 점수 차이와 불확실성','각 행에서 minus 앞의 조건에서 뒤의 조건을 뺀다. 대괄호 안에 0이 들어 있으면 이 영상 표본에서 어느 쪽이 더 좋은지 확정하기 어렵다.'),
'Analytic coverage audit':('시간대를 고르게 덮는 계산이 제대로 작동했나','여기서 확인한 값은 후보 네 개로 여러 시간대를 얼마나 잘 덮었는지를 나타내는 내부 점수다. 가능한 네 개 조합을 모두 살핀 최고값과 비교했다. 비율이 1에 가까워도 정답 장면과의 겹침이 크다는 뜻은 아니다.'),
'Shared pipeline — 실제 sampling을 사용했던 초기 실험':('무작위로 다섯 답을 만드는 과정','후보를 남기는 단계와 그중 실제로 토큰을 뽑는 단계는 별개다. 다음 숫자를 뽑을 때마다 이미 생성한 문장을 반영해 확률을 다시 계산한다.'),
'Sampling methods — truncation 방법만 분리한 비교':('순위로 제한할 때와 누적 확률로 제한할 때의 차이','top-k는 남길 후보 수를 정한다. top-p는 확보할 누적 확률을 정하므로 후보 수가 달라질 수 있다. Qwen2.5에서 p가 1이면 누적 확률 기준으로 후보를 줄이지 않는다.'),
'핵심 지표 정의':('채점 기준과 표의 단위','질문이 한 개라면 여러 번 답해도 질문 수는 한 개다. 성공률 차이를 나타내는 %p는 두 백분율을 그대로 뺀 값이다.'),
'Appendix':('상세 설정과 조건별 결과',''),
}

SPECIAL={
 '1. Duration 기준의 불일치':('1. 같은 답도 영상 길이 제한에 따라 점수가 바뀐다','원래 기준 답은 영상 길이를 약간 넘어도 채점했다. 새 후보는 길이 제한에서 걸러냈다. 같은 제한을 기준 답에도 적용해 차이가 얼마나 줄어드는지 계산했다.'),
 '2. Proposal 자체와 gate':('2. 괜찮은 답이 있었지만 검사 단계에서 빠졌나','처음 제안한 모든 구간에서 영상 길이 검사를 통과한 것만 남기고, 이어서 모델이 장면에 맞다고 판단한 구간만 남겼다. 각 단계의 최고 점수는 정답을 보고 골랐을 때 가능한 상한이다.'),
 '3. 어느 단계에서 좋은 후보를 잃었는가':('3. 후보를 거를 때와 마지막에 고를 때 각각 얼마를 잃었나','왼쪽부터 전체 후보, 유효 구간, 검사 통과 후보, 최종 비교 대상, 실제 선택한 답 순이다. 마지막 열의 분모는 비교 대상 중 IoU 0.5 이상이 하나라도 있었던 질문 수다.'),
 '4. 최종 pool의 동일 구간 중복':('4. 마지막 비교에 같은 구간이 여러 번 들어간 경우','후보마다 문장이 조금 달라도 시작과 끝이 같으면 사실상 같은 선택지다. 목록 크기와 실제로 비교할 수 있는 고유 구간 수를 나눠 본다.'),
 '5. Visual score와 pairwise 선택의 진단':('5. 장면 채점과 두 답의 대결은 더 좋은 쪽을 골랐나','올바른 후보가 목록에 있어도 낮은 점수를 주거나 비교에서 탈락시키면 최종 답에는 남지 않는다.'),
 '6. 탐색과 refinement가 실제로 한 일':('6. 새 구간을 찾았나, 기존 경계만 다듬었나','후보를 새로 생성한 횟수와 그 후보가 실제 최종 비교까지 도달한 횟수는 구분한다.'),
 '8. GT 기준 회복과 손상':('8. 첫 답에서 틀린 질문을 몇 개 고치고 맞힌 질문을 몇 개 놓쳤나','회복과 손상의 분모가 다르다. 회복은 처음 틀린 질문을, 손상은 처음 맞힌 질문을 기준으로 본다.'),
 '핵심 사례: 정수 prefix의 내부 대안을 놓침':('첫 숫자가 같은 다른 시각을 놓친 실제 사례','첫 숫자만 바꿔 보는 방식은 같은 숫자로 시작하는 대안을 놓칠 수 있다. 이 사례는 그런 실패가 가능하다는 예시다. 빈도는 앞의 전체 표에서 확인한다.'),
 'duration':('영상 길이 초과 사례',''), 'duplicate_pool':('최종 비교에서 구간이 겹쳐 들어간 사례',''),
 'selection':('최종 선택에서 놓친 사례',''), 'prune':('도중에 제거한 후보 사례',''),
 'new_candidate_unused':('새로 생성하고도 사용하지 않은 후보 사례',''), 'requested_reference':('비교를 위해 지정한 사례',''),
 '저장 범위와 제외':('어떤 숫자를 분석에 남겼나','다른 토큰을 억지로 넣은 자리와 모델이 그 뒤에 스스로 고른 자리를 구분했다. 이 표에서는 같은 질문에서 여러 후보가 나올 수 있다.'),
 '비교 정의와 분모':('불확실성이 올랐다는 판단과 오류의 기준','예측 숫자의 후보 확률이 여러 선택지로 퍼질수록 엔트로피가 높다. 정답 시각으로 문장을 완성할 가능성을 처음 없앤 숫자를 오류로 봤다.'),
 '다른 decoding step에서도 상승이 오류를 구분하는가':('엔트로피가 직전보다 오르면 틀린 숫자일까','오류에서 상승한 비율이 높아도 정상 숫자에서 마찬가지로 자주 상승하면 오류를 가려내기 어렵다.'),
 '같은 부모에서 분기한 다음 숫자 entropy와 최종 성능':('같은 문장에서 갈라진 두 답 중 더 확신한 쪽이 정확했나','갈림길에서 강제로 고른 토큰을 제외하고, 같은 시작 또는 종료 시각에서 모델이 이어 쓴 숫자를 비교했다.'),
 '질문과 주 비교':('어느 순간으로 돌아가 다시 답하게 할까','문장 전체를 다시 쓰는 방식과 달리, 숫자를 하나 선택하기 직전까지 같은 단어를 유지한다. 이때 검토 의견을 전달한 경우와 전달하지 않은 경우를 비교할 계획이다.'),
 '입력·cohort·분기 선정':('어떤 질문에서 어느 숫자를 다시 선택하게 할까','처음 답과 시간대가 달라지는 후보, 비슷한 시간대에서 경계만 달라지는 후보를 구분한다. 한 질문에서 두 종류가 모두 나올 수 있다.'),
 'context 구성과 start/end conditioning':('시작과 끝을 다시 생성할 때 앞 문장을 어떻게 유지할까','시작 시각을 다시 선택하는 실험에서는 이후 종료 시각도 변할 수 있다. 종료 시각만 바꾸는 실험에서는 이미 쓴 시작 시각이 조건에 남는다.'),
}
SECTIONS.update(SPECIAL)

def _strata_heading(s):
    det=re.fullmatch(r'후보(\d+) (\w+): (.+)',s)
    if det:
        k,rule,axis=det.groups()
        label={'greedy':'첫 답','medoid':'후보 간 겹침','max_probability':'생성 확률 최대',
               'probability_weighted_medoid':'생성 확률을 반영한 겹침','oracle':'정답으로 고른 상한'}.get(rule,rule)
        key={'duration':'영상 길이(초)','ratio':'정답 길이 ÷ 영상 길이'}.get(axis,axis.replace('길이×GT비율','영상 길이와 정답 비율별'))
        return f'최대 {k}개 · {label} · {key}'
    if 'timelens' in s and not ' ' in s.removeprefix('dataset '):
        return '데이터셋별 결과 · '+s.removeprefix('dataset ')
    if ' × ' in s:
        m=s.split(' · ')[-1]
        return '영상 길이와 정답 비율을 함께 나눈 결과 · '+{'r30':'R@0.3','r50':'R@0.5','r70':'R@0.7','miou':'mIoU'}.get(m,m)
    for old,new in [('duration ','영상 길이(초) '),('gt_ratio ','정답 길이 ÷ 영상 길이 '),('ratio ','정답 길이 ÷ 영상 길이 ')]:
        if s.startswith(old):return new+s[len(old):]
    return s

def _extra(s,kind,n,filename,fact):
    if filename=='STRATA.md':
        h=_strata_heading(s)
        if ' × ' in s or '후보1 greedy: 길이×GT비율 mIoU'==s:
            return h,'두 조건을 모두 만족하는 질문만 해당 칸에서 센다. 비어 있는 칸은 해당 질문이 없다는 뜻이다.'
        if 'timelens' in s:return h,f'여기서는 이 데이터셋에서 뽑은 질문 {n//3}개만 비교한다. 같은 표 안에서 방법을 바꾼 차이를 본다.'
        return h,''
    if s=='전체 성능':
        helptext=('pool은 처음 모은 후보 수의 상한이고 select는 두 후보씩 대결시킬 때 남기는 최대 개수다. 0회 평가로 표시한 방법은 저장된 후보를 그대로 사용했다. R@ 열의 0.50은 50%다.'
                  if kind=='review' else
                  '방법 이름의 @ 뒤 숫자는 탐색에 배정한 토큰 예산이다. 같은 이름의 두 행을 비교하면 예산을 4,096에서 8,192로 늘린 영향을 볼 수 있다. R@ 열은 백분율이다.')
        return '한 질문당 한 답씩 채점한 전체 비교',helptext+'\n\n'+fact
    if s in ('지표','지표와 비교 기준'):return '어떤 답을 기준으로 얼마나 좋아졌는지 계산하는 법','첫 답(greedy)에 비해 평균 점수가 얼마나 달라졌는지 Δ로 표시했다. R@의 변화는 정답률 차이를 퍼센트포인트(%p)로 나타냈다.'
    if s.startswith('다른 후보·분기와 oracle의 overlap'):
        return '최선의 후보와 겹치는 다른 후보 · '+s.split(' · ')[-1],'전체 후보를 한꺼번에 세면 후보가 많은 질문의 영향이 크다. macro는 질문별 비율을 먼저 계산해 같은 비중으로 평균한다. 첫 답과 최선의 답을 뺀 행을 따로 본다.'
    if s.startswith('Greedy와 겹치지 않는 oracle'):return '첫 답과 전혀 다른 시간대에서 최선의 답을 찾은 질문 · K=32','첫 답과 최선의 답이 떨어져 있는 질문으로 범위를 좁혔다. singleton은 가장 좋은 후보와 겹치는 다른 후보가 없는 경우다.'
    if s.startswith('GT 종료는100초대'):return '정답은 100초대에 끝나지만 분기 직전 답이 1초대인 사례','‘부모’는 숫자를 바꾸기 직전의 답이다. 앞서 다른 숫자도 바꿨다면 처음 만든 답과 다를 수 있다.'
    if s.startswith('종료 소수점 분기가 있었던 전체'):return re.sub(r'전체(\d+)개',r'전체 \1개',s),'아래는 이 분기가 한 번이라도 나온 질문만 모은 표다. 한 질문에서 여러 후보를 만들었어도 한 행만 표시한다.'
    return SECTIONS.get(s,(s,''))

def _lead(kind,n,path,text,source):
    filename=path.name
    if filename=='END_DECIMAL_CASES.md':
        m=re.search(r'(\d+)질문 중 (\d+)질문에서 (\d+)개 분기',text)
        q,hit,branches=m.groups()
        return (f'**종료 시각에 소수점을 찍는 위치만 달라져도 답이 크게 달라질까?** pilot {q}개 질문 중 {hit}개에서 소수점 기호 자체를 다른 토큰으로 바꿔 보았다. 한 질문에서 여러 번 바꿀 수 있어 새로 만든 답은 {branches}개였다. '
                '예를 들어 ‘1.’을 ‘10’으로 바꾸면 1초대에서 끝나던 답이 10초 이상으로 이어질 수 있다. 아래는 해당 질문의 사례 모음이다.'),''
    if filename=='APPENDIX_ENTROPY.md':
        return ('**숫자를 더 확신하며 쓴 답이 실제 장면에 더 가까웠을까?** 세 데이터셋에서 300개씩 뽑은 900개 질문의 저장된 답을 분석했다. 같은 앞 문장에서 갈라진 두 답 중 다음 숫자의 불확실성(엔트로피)이 줄어든 경우는 7,205쌍이었다. 이 가운데 정답과의 겹침이 좋아진 경우는 2,340쌍, 나빠진 경우는 3,915쌍이었다. 한 질문에서 여러 쌍이 나올 수 있다.\n\n'
                '엔트로피는 모델의 확률이 여러 숫자 후보로 얼마나 퍼졌는지 나타낸다. 낮을수록 한쪽으로 쏠렸다는 뜻이다. 이 분석에서는 더 확신한 답을 고르는 것만으로 정확도가 나아지지 않았다.' ),''
    if filename=='FINDINGS.md':
        return ('**탐색하면서 좋은 답을 어디서 잃었을까?** 900개 질문에서 실제로 만든 후보를 단계별로 대조했다. 처음 제안한 구간 중 정답에 가장 가까운 것을 골랐을 때의 평균 점수는 0.7204점이었다. 영상 길이를 검사한 뒤에는 0.6983점, 모델이 장면에 맞다고 판단한 후보만 남기면 0.6523점이었다. 검사하는 과정에서도 좋은 후보가 사라졌다.\n\n'
                '단, 원래 한 번만 답한 기준 방법에는 새 후보와 다른 영상 길이 제한을 적용했다. 새 제한을 기준 답에도 적용하면 900개 중 79개가 탈락하고 평균 점수는 0.5193점에서 0.4638점으로 바뀐다. 재실행 없이 저장된 답만 다시 채점한 결과다.\n\n'+SCORE),''
    if filename=='NEXT_EXPERIMENT.md':
        return ('**답을 다 쓴 뒤에 고치는 대신, 시각을 쓰다가 잘못된 숫자를 고른 지점으로 돌아가면 나아질까?** 기존 600개 질문에서 이 방법을 시험하기 위한 설계다. 다른 시간대를 검토할 질문 187개와 비슷한 시간대 안에서 경계를 다시 정할 질문 595개 중 182개가 겹친다. 따라서 서로 다른 질문은 600개, 비교할 분기는 782개다. 이 수치는 대상 수이고 새 모델의 정확도는 아직 측정하지 않았다.'),''
    if filename=='STRATA.md':
        return _subgroups(kind,text,n)+'\n\n'+METHOD[kind]+'\n\n'+SCORE,''
    first,second=_facts(kind,n,source)
    prefix='**'+METHOD_KEY[kind]+'** '
    size=f'{DATA}에서 각각 {n//3}개씩 뽑은 {n}개 질문으로 비교했다. '
    target='각 질문에서 모델은 문장에 나온 행동이 영상의 몇 초부터 몇 초까지인지 답했다. '
    role={'SPEC.md':'이 명세는 아래 결과가 나온 입력과 계산 절차를 설명한다.',
          'APPENDIX.md':'이 부록은 후보를 만드는 과정과 결과를 해석하는 데 필요한 세부 조건을 다룬다.'}.get(filename,'')
    if kind=='random':size+='같은 질문에 모델 2개, 방식 2개, 각각 5회로 총 6,000개 응답을 만들었다. '
    unit=('이 보고서의 점수는 100점으로 환산했다.' if kind=='random' else '평균 겹침 점수(mIoU)는 0부터 1까지이고 높을수록 좋다.')
    lead=prefix+size+target+unit+'\n\n'+first+'\n\n'+METHOD[kind]
    if role:lead+='\n\n'+role+' '+second
    if filename=='REPORT.md' and kind in ('det','tree','review','overlap'):
        lead+='\n\n'+SCORE
    return lead,second

def _prose(s,kind,n):
    # Replace opaque stock prose only outside tables, literal blocks, formulas,
    # comments and links. The detailed technical sections stay with their data.
    if s.startswith(('고정 중첩 pilot','고정 pilot')) and '데이터셋별 질문 수' in s and '프롬프트' in s:
        return ('## 첫 답에서 다른 답을 만든 방법\n\n질문과 지시문, 초당 두 장(2 FPS)으로 추출한 영상 입력과 해상도를 고정했다. '
                '시간을 쓸 때 숫자, 소수점, 콜론 중 다른 선택을 할 수 있는 위치를 찾고 이미 시도한 선택은 반복하지 않았다. '
                '그 위치에서 토큰 하나를 바꾼 다음 매 단계에서 가장 확률이 높은 토큰을 골라 종료 신호(EOS)까지 답을 완성했다. '
                '분과 초(MM:SS)나 시·분·초(HH:MM:SS)로 쓴 답은 채점할 때만 초로 환산했다.')
    if s.startswith('max_probability는 관측한'):
        return ('## 정답 없이 어떤 답을 골랐나\n\n'
                '- **생성 확률 최대(max_probability)**는 처음부터 끝까지 해당 문장이 나올 확률이 가장 높은 답을 고른다.\n'
                '- **겹침 기준(medoid)**은 다른 후보들과 예측 시간이 가장 많이 겹치는 답을 고른다.\n'
                '- **확률 가중 겹침(probability_weighted_medoid)**은 다른 후보와의 겹침을 계산할 때 생성 가능성이 높은 후보에 더 큰 비중을 준다.\n\n'
                '비교를 위해 정답과 가장 많이 겹친 후보를 사후에 고른 점수(oracle)도 표시했다. 실제로는 정답을 볼 수 없으므로 후보 집합에 어느 정도까지 좋은 답이 들어 있었는지 확인하는 용도다. 같은 구간이 여러 번 나온 횟수를 장면의 실제 발생 확률로 해석할 수 없다.')
    if s.startswith('완료:') and 'direct regeneration' in s:
        return '같은 영상과 질문이 들어갔는지 기존 입력의 hash를 대조했다. 세 가지 재검토 방식과 한 번 다시 답하는 대조군 모두 정답을 숨긴 채 실행했다. GT는 결과를 채점할 때 사용했다.'
    if s.startswith('완료:') and 'proposal-only' in s:
        return '여러 후보를 만든 뒤 더 탐색하지 않는 조건도 함께 평가했다. 같은 질문에 방법을 바꿔 여러 번 답했어도 질문 수에는 한 번만 포함했다.'
    if s.startswith('영상 검토') and not s.startswith('#'):return s
    if s.startswith('semantic gold가 아닌 temporal proxy'):
        return '두 답이 모두 유효한 질문만 비교했다. 시간대가 바뀌었다고 분류하는 기준을 0.3, 0.5, 0.7로 바꿔 분류가 얼마나 달라지는지 확인한다.'
    if s.startswith('모델은 start와 end를 한 번에'):
        return '모델은 시작 시각을 먼저 쓰고 그 뒤에 종료 시각을 쓴다. 앞에서 어떤 토큰을 썼느냐에 따라 다음에 쓸 토큰의 확률이 바뀐다. 이 방식을 자기회귀 생성(autoregressive decoding)이라고 한다.'
    if s.startswith('예를 들어 start의 첫 token이'):
        return '가령 시작 시각의 첫 글자가 `1`일 때 다음 글자가 `.`이면 1초대가 된다. `4`라면 14초이거나 더 긴 숫자의 일부일 수 있다. 시작 시각이 달라졌다면 뒤에 오는 종료 시각도 다시 생성해야 한다.'
    if s.startswith('각 step에서 확률이 가장 높은'):
        return '매번 확률이 가장 높은 토큰을 고르면 greedy 방식이다. 한 자리에서만 다른 토큰을 강제로 넣고 나머지는 다시 greedy로 쓰면 그 선택으로 시간이 얼마나 바뀌는지 알 수 있다. 숫자로 읽은 구간이 같아도 실제로 쓴 토큰이 다르면 서로 다른 생성 경로다.'
    if s.startswith('video 단위 paired bootstrap'):
        return '한 영상에 속한 결과는 하나로 묶어 복원추출했다. 95% 구간이 0을 포함하는 비교에서는 방법 간 차이의 방향을 확정하지 않는다.'
    if s.startswith('agent는 실제 controller'):
        return 'agent에서는 모델이 한 행동과 후보를 검사한 결과를 시간 순서대로 볼 수 있다. 명시적으로 고른 후보가 없어 마지막으로 검사한 답을 최종 선택으로 세지 않았다. verifier에서는 해당 장면과 시간 경계가 적절하다고 판단한 확률, 그 곱, 선택한 후보, 마지막에 다시 쓴 답을 대조한다. tts에서는 두 후보의 제시 순서를 바꾼 두 비교의 점수와 각 라운드의 승자·부전승을 확인한다.'
    if s.startswith('pool은 기존 deterministic'):
        return '기존 생성 목록의 앞 8개 또는 32개가 출발점이다. 유효한 구간만 남겨 중복을 빼고, 이미 고른 구간과 멀리 떨어진 후보부터 골라 검토 목록에 최대 8개를 남긴다. 이때 정답은 보지 않는다. verifier는 최대 3개 또는 7개를 평가하고 tts는 최대 4개 또는 8개를 대결시킨다. 화면에는 실제 기록한 후보 수와 원문을 표시한다. 마지막에 생성한 구간이 처음 고른 답과 달라질 수 있다.'
    if s.startswith('상세 설계·조건별 결과·검증 내용이다.'):
        return '표의 한 행이 질문 한 개에 해당하는지, 같은 질문에서 새로 만든 여러 답에 해당하는지 확인해야 한다. 질문 수와 후보 수는 서로 다른 분모다.'
    if s.startswith('고정 pilot') and '기존 deterministic rollout을 CPU' in s:
        return f'앞서 Qwen3-VL-8B-Instruct가 {n}개 질문에 만든 답을 CPU로 다시 집계했다. 기존 영상 입력은 초당 두 장(2 FPS), 화면당 목표 면적은 100,352픽셀이었다. 지시문을 바꾸거나 모델을 다시 실행하지 않았다. 300개 표본은 600개의 앞부분이고 600개는 900개의 앞부분이다.'
    if s.startswith('Oracle GT IoU≥.5:'):
        return s.replace('Oracle GT IoU≥.5:', '정답을 보고 고른 구간의 IoU가 0.5 이상인 질문 수는').replace('duration 초과 oracle:', '그렇게 고른 구간이 영상 길이를 넘은 질문 수는')
    return s

def revise(rel: str, text: str) -> str:
    path=Path(rel)
    if not path.is_relative_to(BASE):return text
    parts=path.relative_to(BASE).parts
    if parts[:2] not in {('rollout','deterministic'), ('rollout','stochastic'),
                         ('search','event_tree_search')}:return text
    parts=parts[1:]
    kind=('review' if 'reconsideration' in parts else 'overlap' if 'oracle_diversity' in parts
          else 'tree' if parts[0]=='event_tree_search' else 'random' if parts[0]=='stochastic' else 'det')
    name=path.name
    overview='overview' in parts
    n=next((int(v) for v in parts if v.isdigit()),600 if name=='NEXT_EXPERIMENT.md' else 0)
    if overview:
        lead,fact=_overview(kind,path),''
    else:
        source=_text_of_main(path,text) if name in ('REPORT.md','SPEC.md','APPENDIX.md') else ''
        lead,fact=_lead(kind,n,path,text,source)
    out=[];title=False;literal=False;math=False;table_ix=0;was_row=False
    for line in text.splitlines():
        if line.strip().startswith(('~~~','```')):literal=not literal
        if line.strip()=='$$':math=not math
        if literal or math or line.lstrip().startswith(('<!--','~~~','```','$$')):
            out.append(line);continue
        if not title and line.startswith('# '):
            title=True
            label=({'END_DECIMAL_CASES.md':'종료 시각의 소수점을 다른 글자로 바꾼 사례',
                    'NEXT_EXPERIMENT.md':'시각을 쓰던 중간에 되돌아가는 후속 실험 설계',
                    'FINDINGS.md':'장면 탐색에서 좋은 답을 놓친 과정',
                    'APPENDIX_ENTROPY.md':'숫자에 대한 확신과 시각 오류의 관계'}.get(name,NAMES[kind]))
            tail={'SPEC.md':' · 실험 방법','STRATA.md':' · 조건별 결과','APPENDIX.md':' · 부록'}.get(name,'')
            scope=('pilot 300 query' if kind=='random' else 'pilot 300·600·900 query') if overview else f'pilot {n} query'
            if name=='APPENDIX.md':label,tail='Appendix · '+label,''
            out.extend([f'# {label}{tail} · {scope}','',''+lead]);continue
        if overview and line.startswith(('동일 실험 계열에서','300·600·900개를 포함하는','새600/900개','Deterministic rollout의 저장된','pilot300은 pilot600의')):
            if line.startswith('동일 실험'):out.append('아래 표에서 원하는 질문 수의 보고서와 실제 질문 목록을 열 수 있다. 이 표본은 세 데이터셋에서 같은 수씩 골랐으므로 전체 벤치마크와 구성 비율이 다르다.')
            elif line.startswith('Deterministic rollout의 저장된'):out.append('표 왼쪽의 재검토 보고서와 오른쪽의 원래 답 생성 기록을 같은 표본 크기에서 대조할 수 있다.')
            elif line.startswith('pilot300은 pilot600의'):out.append('300개 재검토 결과는 600개 기록의 앞부분을 참조한다. 900개 재검토 결과도 위 표의 마지막 행에서 확인할 수 있다.')
            continue
        if line.startswith('|'):
            if not was_row:
                table_ix+=1
                if name=='REPORT.md' and not overview:
                    if kind=='det' and table_ix==1:
                        out.extend(['## 후보를 늘리면 얻는 점수와 드는 비용','',fact,'','R@ 열의 0.50은 50%를 뜻한다. 괄호는 첫 답과의 차이이며 정답률 차이만 퍼센트포인트로 표시했다.',''])
                    if kind=='random' and table_ix==1:
                        out.extend(['## 다섯 답의 평균과 그중 가장 좋은 답의 차이','',SCORE,'',fact,'','표의 각 행은 해당 데이터셋의 질문 100개다. 각 질문에서 다섯 번의 점수를 먼저 평균했다. 마지막 열은 서로 다른 답을 평균 몇 개 만들었는지 보여 준다.',''])
                    if kind=='random' and table_ix==2:
                        out.extend(['## 숫자를 하나 쓸 때 몇 개의 선택지가 남았나','','다음 표의 후보 수는 완성된 문장 수와 다르다. 한 번에 토큰 하나를 뽑기 직전까지 남긴 선택지 수다.',''])
                    if kind=='overlap' and table_ix==2:out.extend([fact,''])
            was_row=True;out.append(line);continue
        was_row=False
        m=re.match(r'^(#{2,3}) (.+)$',line)
        if m:
            heading,note=_extra(m[2],kind,n,name,fact)
            out.append(m[1]+' '+heading)
            if note:out.extend(['',note])
            continue
        if '](' not in line and '<' not in line[:1] and '$' not in line:
            line=_prose(line,kind,n)
        out.append(line)
    if not title:raise ValueError('Missing report title: '+rel)
    return '\n'.join(out)+('\n' if text.endswith('\n') else '')
