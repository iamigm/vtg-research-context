"""Editorial pass over the five fixed rollout studies. No inference or file I/O."""
import re
from pathlib import PurePosixPath

SCORES = ('표에서 정답 구간은 GT라고 쓴다. 예측과 정답이 겹친 시간을 두 구간 중 하나라도 포함한 시간으로 나누면 IoU가 된다. '
          '완전히 겹치면 1, 전혀 겹치지 않으면 0이다. mIoU는 질문별 IoU의 평균이다. R@.5는 IoU가 0.5 이상인 질문의 비율이고, '
          'R@.3과 R@.7은 기준만 다르다. 모두 높을수록 좋다.')
GREEDY = '모델이 매번 가장 확률이 높은 다음 글자나 숫자 단위(token)를 골라 끝까지 쓴 첫 답을 greedy라고 부른다.'
MODES = ('예를 들어 10–15초와 10–14.9초는 거의 같은 장면을 가리킨다. 이처럼 시작과 끝이 가깝고 많이 겹치는 후보를 같은 시간대(temporal mode)로 묶었다. '
         '한 답을 끝까지 만들어 보는 시도를 rollout이라 한다. 같은 답이 반복되거나 형식이 틀려도 한 번으로 센다.')
METHODS = ('세 방법은 **다음에 어디를 더 탐색할지** 정하는 기준이 다르다. probability는 확률과 계산 비용을 고려한다. '
           'token_entropy는 다음 숫자 등을 고르기 어려운 지점에, temporal_mode는 다른 시간대를 새로 찾을 가능성이 큰 지점에 더 기회를 준다.')
MAIN = ('**Main**은 최종 답에 쓸 수 있는 후보를 찾는 탐색이다. **Tail**은 확률이 낮아 놓친 후보가 있는지 사후에 점검한다. '
        'Tail에서 좋은 답을 찾아도 모델이 고를 수 있는 후보에는 넣지 않는다.')
ORACLE = ('표의 **oracle**은 정답을 알고 나서 후보 중 가장 많이 겹치는 구간을 고른 점수다. '
          '후보 안에 얼마나 좋은 답이 있었는지 보여 준다. 실제로 모델이 정답을 모른 채 고른 점수와 구분해야 한다.')
BUDGET = ('512·1,024·2,048은 질문 하나와 방법 하나에 허용한 누적 계산량이다. '
          '답을 쓰는 모델에 입력한 token 위치를 앞부분의 재계산까지 포함해 센다. 한 번의 탐색 도중에 세 번 기록하므로 세 예산을 더하지 않는다.')
BSEARCH = ('**levin**은 확률이 높고 짧은 답의 앞부분부터 이어 쓴다. **native_mass**는 첫 숫자 선택에서 갈라진 경로 중 아직 살펴보지 않은 확률의 합이 큰 쪽을 우선한다. '
           '**numeric_novelty**는 여기에 이미 나온 후보와 덜 겹치는 시간대를 찾아낸 경로를 조금 더 우대한다.')
REVIEW = ('검증 모델이 후보 영상을 보고 고른 구간은 **verified_selection**이다. 원래 모델이 후보 목록만 받아 새로 답하면 **proposal_only**, '
          '후보별 검증 점수까지 받아 답하면 **reviewed**다. 세 행 모두 같은 질문을 평가한다.')
ANGLE = ('여기서 전환은 처음 두 답이 달라진 자리에서 원하는 숫자를 고르는 일이다. 이후 숫자까지 모두 맞히거나 정답 장면에 더 가까워지는지는 따로 확인해야 한다.')
GLOSS = ('원래 답을 앞에서부터 같은 순서로 넣고, 각 자리에서 고른 숫자와 다른 후보의 점수 차이(margin)를 계산했다. '
         '입력을 아주 조금 바꿀 때 이 점수 차이가 얼마나 움직일지 나타내는 값이 gradient다. '
         '값이 커도 그 장면을 바꾸면 실제 답이 꼭 바뀐다고 보장할 수 없다.')
STOP = ('**계획한 600개 질문 중 2개만 끝낸 뒤 중단한 실험이다.** 계산량을 token 수로 제한하자 세 방법의 우선순위 차이를 충분히 시험하기 어려웠다. '
        '완료한 ActivityNet 한 질문과 Charades 한 질문에서 세 방법의 평균 IoU는 모두 0.9170이었다. 이 두 사례로 600개 질문의 성능이나 우열을 추정할 수 없다.')
SPLIT = ('각 행의 n은 질문 수다. 한 질문에 같은 방법을 두 번 돌린 결과는 먼저 그 질문 안에서 평균했다. '
         '질문 수가 작은 칸은 한두 사례만으로도 값이 크게 움직인다.')

def _start(text, opening):
    # Keep split markers, title, source links, and note positioning intact.
    return re.sub(r'(?m)^# [^\n]+',lambda m:m[0]+'\n\n'+opening.strip(),text,count=1)

def _section(text, name, label, explanation='', level=2):
    heading='#'*level+' '
    suffix=('\n\n'+explanation) if explanation else ''
    return re.sub('(?m)^'+re.escape(heading+name)+r' *$',lambda m:heading+label+suffix,text)

def _drop(text,*beginnings):
    return '\n'.join(line for line in text.split('\n') if not (
        line.startswith(beginnings) and '](' not in line and '<!--' not in line and 'http' not in line))

def _rows(text):
    return [[c.strip() for c in ln.strip('|').split('|')] for ln in text.splitlines() if ln.startswith('|')]

def _row(text,*prefix,size=None):
    return next(r for r in _rows(text) if r[:len(prefix)]==list(prefix) and (size is None or len(r)==size))

def _overview(text,fam,cap):
    if cap:
        intro=('**누적 900개 질문에서 실제로 모델이 고른 답을 비교했다.** 답을 최대 32번 시도하고 다음 숫자의 불확실성을 고려한 조건(token_entropy)의 '
               '평균 겹침 점수는 0.5289였다. 한 번만 답했을 때의 0.5195에서 100점 만점으로 0.94점 올랐다. 같은 방식으로 256번까지 허용하면 0.5273이었다. '
               '더 오래 탐색한 조건이 항상 앞서지는 않았다.')
        text=_drop(text,'고정 cohort는300','mIoU는 query별 IoU 평균,Δpp')
        text=text.replace('| Query | 총 rollout |','## 시도 횟수와 탐색 기준에 따른 정확도\n\n'+METHODS+'\n\n'+SCORES+
                          ' Δpp는 100 × (해당 방법의 mIoU − 같은 질문의 greedy mIoU)다. seed 42와 43의 결과는 각 질문에서 먼저 평균했다.\n\n| Query | 총 rollout |')
    else:
        intro={
            'greedy_attribution':('모델이 특정 시각을 답할 때 어떤 정보에 민감했을까? 질문 900개에서 원래 답과 다른 숫자를 비교한 지점은 3,600곳이었다. '
                                  '그중 숫자를 바꿔 끝까지 답한 직접 비교 기록이 있는 곳은 2,432곳이고, 원래 구간과 뚜렷이 달라진 곳은 879곳이었다. 한 질문에 여러 지점이 있다.'),
            'oracle_switch':('영상의 색 값을 조금 바꾸면 모델이 처음부터 다른 숫자를 고를까? **특별히 고른 3개 질문**에서 전체 영상을 바꿨을 때 모두 목표 숫자까지 도달했다. '
                             '그중 Charades에서는 21–29초를 목표로 삼았지만 실제 답은 22–29초였다.'),
            'oracle_switch_controls':('영상의 색 값을 같은 크기로 바꿔도 방향에 따라 답이 달라질까? 세 데이터셋에서 20개씩 고른 **60개 질문**에서 비교했다. '
                                      '색 변화 한도가 0.25일 때 데이터셋 비중을 반영한 목표 숫자 도달률은 목표 방향 49.9%, 무작위 방향 1.1%였다.'),
            'probability_budget':('같은 계산량으로 좋은 시간 구간을 찾고 그중 하나를 고를 수 있을까? 900개 질문에서 계산 상한 2,048로 확률을 우선한 탐색(native_mass)을 했을 때 '
                                  '모델 확률로 고른 후보의 평균 겹침 점수는 0.5275였다. 정답을 보고 가장 좋은 후보를 고르면 0.8418이었다.'),
            'temporal_mode_search':STOP}[fam]
        text=_drop(text,'동일 실험 계열에서','300·600·900개를 포함하는','새600/900개 결과는')
        if fam in ('oracle_switch','oracle_switch_controls'):
            n=3 if fam=='oracle_switch' else 60
            text=text.replace('|---|---|---|',f'|---|---|---|\n| pilot {n}개 질문 | [사례와 측정 결과](../{n}/REPORT.md) | '+('데이터셋별 1개씩 선별' if n==3 else '별도 3개 사례를 제외하고 선정')+' |',1)
            intro+='\n\n'+ANGLE
        if fam=='temporal_mode_search':
            intro+='\n\n[시도 횟수로 제한한 후속 실험](capped_rollouts/REPORT.md)은 300·600·900개 질문을 모두 평가했다. 아래 600개 항목은 중단된 초기 기록이다.'
        if fam=='probability_budget':
            intro+='\n\n실제로 다른 모델의 검증을 받아 최종 답을 쓴 결과는 [300개](../300/end_to_end/REPORT.md)와 [900개](../900/end_to_end/REPORT.md)에서 연결해 볼 수 있다.'
    if cap or fam in ('greedy_attribution','probability_budget'):
        intro+='\n\n작은 표본의 모든 질문이 큰 표본의 앞부분에 그대로 포함된다. 가장 넓은 결과는 900개이고, 앞 단계는 같은 결과를 더 작은 범위에서 살펴보기 위한 것이다.'
    return _start(text,intro)

def _greedy(text,n,kind):
    if n==3:
        text=_drop(text,'**지도 완료','기존 oracle-switch 극단 사례')
        text=_section(text,'비교하는 두 화면','어떤 위치를 강조하는지 두 지도에서 비교하기',
                      '먼저 같은 영상의 같은 시각을 연 뒤 어느 부분이 상대적으로 진한지 본다. 첫 지도는 모델 내부에서 정보가 전달된 경로를, 두 번째 지도는 선택한 숫자의 점수와 연결된 경로를 강조한다.')
        text=_section(text,'수식과 target','왜 이 숫자를 분석했나',
                      '각 영상에서 원래 답과 정답에 가장 가까운 후보가 처음 달라진 자리를 찾았다. 비교 대상은 그 자리에서 원래 모델이 선택한 숫자의 점수다.')
        text=_section(text,'Qwen decoder에 적용한 범위','지도가 설명하는 모델의 범위')
        return _start(text,'**같은 영상을 봐도 어떤 숫자를 설명하느냐에 따라 강조되는 곳이 달라질까?** 원래 답이 정답 장면을 완전히 벗어난 질문 3개에서 '
                      '두 종류의 지도를 모두 만들었다. 분석한 숫자는 각 답의 다섯 번째 token으로, QVHighlights에서는 4, ActivityNet에서는 1, Charades에서는 0이었다. '
                      '이 세 사례는 정답과의 차이가 큰 질문을 골라 본 것이다. 색의 강도로 전체 영상에서의 정답률을 추정할 수 없다.')
    if kind=='APPENDIX.md':
        cells=[_row(text,k+'-timelens')[2].split()[0] for k in ('activitynet','charades','qvhighlights')]
        intro=(f'학습 전 모델이 한 번에 쓴 답은 데이터셋마다 얼마나 정확했을까? 고정 질문 {n}개를 세 데이터셋에서 {n//3}개씩 가져왔다. '
               f'정답 장면과 예측의 평균 겹침(mIoU)은 ActivityNet {cells[0]}, Charades {cells[1]}, QVHighlights {cells[2]}였다. '
               '원래 답을 고정한 채 입력과 답의 관계를 분석했으므로 모든 성능 차이가 0으로 표시된다.')
        text=_drop(text,'이 표는 새 답변의 성능 개선')
        text=_section(text,'Dataset','세 데이터셋에서 원래 답은 얼마나 정확했나',SCORES+' Backward targets는 한 질문 안에서도 여러 번 측정한 점수의 수다.')
        text=_section(text,'영상 길이 s','원본 영상 길이별 성능 (초)','각 행은 영상 전체의 길이로 질문을 묶은 결과다. 정답 장면의 길이는 다음 표에서 따로 본다.')
        text=_section(text,'GT/영상 길이 비율','정답 장면이 영상에서 차지하는 비율','예를 들어 30초 영상에서 정답이 3초간 이어지면 이 비율은 0.10이다. 짧은 장면에서는 1초 차이도 IoU를 크게 떨어뜨릴 수 있다.')
        text=_section(text,'목적과 계측 정의','숫자 하나를 선택한 이유를 어떻게 조사했나',GLOSS)
        text=_section(text,'현재 경쟁과 잠재 경쟁','이미 유력한 후보와 입력 변화에 민감한 후보 구분하기')
        text=_section(text,'Source KV 재현과 gradient 계산','처음 답할 때의 모델 상태를 재현하는 방법')
        text=_section(text,'내부 계측 coverage','모델의 어느 부분까지 측정했나')
    else:
        total=_row(text,'상세 branch target')[1]
        tested=_row(text,'Direct conditional rollout이 있는 branch target')[1].split()[0]
        changed=_row(text,'Direct 구간 분리 branch target')[1].split()[0]
        videos=re.search('고유 영상은 (\\d+)개',text)[1]
        intro=(f'모델이 시작·종료 시각을 쓸 때 숫자 하나를 다르게 골랐다면 다른 장면을 가리켰을까? 영상 {videos}개에 대한 질문 {n}개에서 '
               f'원래 답의 숫자 등과 다른 후보를 비교할 지점 {int(total):,}개를 살펴봤다.\n\n'
               f'그중 다른 후보를 넣고 나머지를 모델이 직접 완성한 기록은 **{int(tested):,}개**였다. 이 기록 중 **{int(changed):,}개**에서 '
               '시작이나 끝이 1초와 영상 길이의 2% 중 더 큰 값보다 많이 움직였다. 한 질문에 여러 지점이 있다. 구간이 달라졌어도 정확도가 올랐는지는 별도 문제다.')
        text=_drop(text,'고정 pilot **','Source greedy token열을 고정한')
        text=_section(text,'목적과 현재 범위','원래 모델의 숫자 선택을 다시 살펴보는 방법',GREEDY+' '+GLOSS+
                      '\n\n영상을 한 번 읽고 저장한 모델 내부 상태(KV)를 재현하면서 앞선 모든 입력까지 연결해 측정했다. 처음과 재현 시점의 확률을 함께 남겼다. 다른 숫자로 완성한 답은 기존 기록만 사용했다.')
        text=_section(text,'Viewer를 읽는 순서','샘플 화면에서 숫자와 입력을 비교하는 순서')
        text=_section(text,'영상 overlay 읽기','영상에 겹쳐 그린 색은 무엇을 뜻하나')
        text=_section(text,'계측 coverage','질문 수, 숫자 위치 수, 측정 횟수가 다른 이유',
                      '한 질문에 여러 token이 있고 같은 자리에서도 서로 다른 후보를 비교한다. 표의 step은 출력 위치, target은 측정 대상이다. 나머지 답을 직접 완성한 기록이 없는 항목은 변화 여부를 모른다.')
        text=_section(text,'Source greedy 성능','바꾸기 전 원래 답의 정확도',SCORES+' 원래 답 자체가 기준이므로 차이는 0이다.')
        text=_section(text,'입력 종류별 계측','영상·질문·앞서 쓴 답 중 어디에 민감했나','입력 종류마다 길이와 값의 단위가 다르다. 숫자가 두 배라고 해서 답에 두 배 더 기여했다고 해석할 수는 없다.')
        text=_section(text,'Backward 반복 감사에서 확인한 한계','같은 계산을 반복했을 때 달라진 부분')
    return _start(text,intro)

def _switch(text,controls,entropy):
    if not controls:
        intro=('원래 답이 틀린 영상에서 픽셀의 색 값을 조금 바꾸면 모델이 정답에 가까운 숫자를 스스로 고를까? '
               '세 데이터셋에서 한 질문씩, 원래 예측이 정답과 전혀 겹치지 않지만 기존 후보 중에는 완전히 일치한 답이 있는 **3개 사례**를 골랐다.\n\n'
               '세 사례 모두 영상 전체에 변화를 줬을 때 목표 숫자에 도달했다. 처음 전환을 관측한 변경량에서 최종 예측은 QVHighlights 5–10초, '
               'ActivityNet 75–79초, Charades 22–29초였다. Charades의 정답은 21–29초였다. '+ANGLE)
        text=_drop(text,'**측정 완료','선택된 기존 greedy·oracle')
        text=_section(text,'선택된 사례','색 값을 바꾸기 전의 답과 목표 후보',GREEDY+' '+ORACLE+' 첫 표는 사례를 고를 때 사용한 기존 점수다.')
        text=_section(text,'측정 대상과 해석','어떤 색을 얼마나 바꿨나','모델의 원래 숫자보다 목표 숫자가 더 유리해지도록 각 픽셀의 색 값을 늘릴지 줄일지 정했다. 원하는 숫자는 정답을 보고 골랐으므로 실제 평가에서 그대로 쓸 수 없는 진단이다.')
        text=_section(text,'PNG 비교의 의미','변경 전후 이미지를 비교할 때의 주의점')
        for ds,key,example in [('QVHighlights','qvhighlights-timelens_00229','6–10초에서 5–10초로'),('ActivityNet','activitynet-timelens_00812','1–10초에서 75–79초로'),('Charades','charades-timelens_00810','0–6초에서 22–29초로')]:
            name=ds+' · '+key
            text=_section(text,name,name,'영상 전체의 색 값을 바꾼 실험에서 전환 경계 바로 아래와 위의 예측은 '+example+' 바뀌었다. 아래 표의 다른 두 조건은 변경 범위를 더 좁힌 경우다.')
    elif entropy:
        intro=('**답을 더 확신하게 되면 정답 장면도 더 정확히 찾을까?** 같은 질문 60개에서 영상의 색 값을 최대 0.25단계(0–255 척도) 바꿨다. '
               '정답에 유리한 방향과 그 반대 방향을 비교했다. 반대 방향에서는 53개에서 모델이 한쪽 답에 더 확신을 보였지만 장면을 더 정확히 찾은 경우는 7개뿐이었다. '
               '두 수는 각각 60개 전체를 센 값이다.')
        text=_section(text,'이 결과를 어떻게 읽는가','다음 숫자의 확률과 최종 답을 나눠 보는 이유',
                      '모델이 여러 후보에 고르게 확률을 나눠 줄수록 entropy(H)가 높다. H가 내려가면 소수의 후보에 확률이 몰린다. 틀린 숫자에 몰려도 이 값은 내려간다.')
        text=_section(text,'먼저 읽을 결과','같은 크기로 바꾸고 방향만 뒤집었을 때')
        text=_section(text,'자료와 지표 정의','60개 질문에서 비교한 확률의 범위',ANGLE+' 지표를 계산할 때 원래 가능성이 가장 높던 후보 30개를 고정했다.')
        text=_section(text,'4. Matched 대조 방향과의 차이','4. 같은 질문에서 변경 방향만 바꾸면 차이가 얼마나 나나')
        text=_section(text,'5. 변경 범위별 adaptive 경계는 보조 진단','5. 변경 범위를 좁혀 처음 전환한 지점 찾기')
    else:
        intro=('영상의 색을 같은 크기로 바꿔도 모델이 특정 숫자를 고르도록 방향을 정하면 무작위로 바꿀 때보다 답이 더 자주 바뀔까? '
               '세 데이터셋에서 20개씩 고른 **60개 질문**에서, 정답에 가장 가까운 기존 후보가 처음으로 다른 숫자를 쓴 자리를 찾았다. 그 숫자가 목표다.\n\n'
               '색 값의 변화 한도를 0–255 척도에서 0.25로 고정했다. **목표 숫자에 도달한 비율은 목표 방향 49.9%, 무작위 방향 1.1%**였다. '
               '선정 기준을 충족한 805개 질문의 데이터셋 비중에 맞춰 가중한 비율이다. '+ANGLE)
        text=_drop(text,'**Control 확정','같은 RGB 변경 예산에서')
        text=_section(text,'현재 관측의 해석','더 자주 전환하면 장면을 더 정확히 찾았나',
                      '변화 한도를 0.25에서 1로 키우자 목표 방향의 도달률은 49.9%에서 56.8%로 올랐다. 하지만 정답과의 평균 겹침 개선량은 0.0675에서 0.0199로 줄었다. 원래 입력의 답은 60개 모두 재현했다.')
        text=_section(text,'모집단과 표본','어떤 질문을 골랐나')
        text=_section(text,'같은 변경량에서 비교하는 조건','색 값을 바꾸는 다섯 방법','원하는 숫자에 유리한 방향, 반대 방향, 무작위 방향을 비교했다. 같은 계산을 다시 했을 때와 색 값을 8비트 정수로 반올림했을 때도 확인했다. 무작위 3회는 한 질문 안에서 먼저 평균했다.')
        text=_section(text,'수치 정밀도 진단','컴퓨터가 소수점을 처리하는 방식에 따른 차이')
        text=_section(text,'변경 범위별 native scan · 선정60 query','60개 질문에서 영상 전체와 일부 영역을 바꾼 결과')
        for budget in ('0.25','1'):
            text=_section(text,'공통 예산 ε₂₅₅='+budget,'한 색 값당 최대 '+budget+'단계 바꾼 결과 (0–255 척도)',
                          '첫 표는 전체 데이터셋의 비중을 반영한다. 이어지는 데이터셋별 표는 각각 20개 질문의 결과다. ‘관측 전환률’은 목표 숫자를 고른 비율이고 ΔIoU는 바꾸기 전보다 정답과 얼마나 더 겹치는지 나타낸다.')
    return _start(text,intro)

def _probability(text,n,kind,end):
    if end:
        if kind=='REPORT.md':
            def score(k):return _row(text,'native_mass','2048',k)[4].split()[0]
            base=_row(text,'greedy')[4].split()[0]
            intro=(f'영상에서 찾을 장면의 후보를 여러 개 만든 뒤, 다른 모델까지 동원해 검토하면 첫 답보다 정확해질까? **같은 {n}개 질문**에서 세 탐색 방법과 세 계산 한도를 비교했다. '
                   '아래 숫자는 그중 미탐색 확률을 우선하는 native_mass 방식에 가장 큰 계산량(2,048)을 허용한 조건이다.\n\n'
                   f'정답과 예측이 겹치는 정도를 평균한 mIoU는 처음 한 번 답했을 때 **{base}**, 검증 모델이 고른 구간을 그대로 썼을 때 **{score("verified_selection")}**였다. '
                   f'원래 모델이 후보만 보고 다시 답하면 **{score("proposal_only")}**, 검증 점수도 보고 답하면 **{score("reviewed")}**였다. '
                   f'정답을 아는 상태에서 가장 좋은 후보를 골랐을 때의 {score("candidate_oracle")}에는 미치지 못했다.')
            text=_drop(text,'후속 계산 완료','검증 모델이 고른 구간(verified_selection)')
            text=_section(text,'최종 답변의 실제 성능','후보를 그대로 고를 때와 답을 다시 쓸 때의 차이',GREEDY+' '+REVIEW+'\n\n'+ORACLE+' '+SCORES+
                          ' 괄호의 Δpp는 같은 질문에서 얻은 첫 답과의 차이에 100을 곱한 값이다.\n\n'+BSEARCH+' '+BUDGET)
            text=_section(text,'답변 변화와 최종 생성 비용','같은 질문에서 답이 바뀐 횟수와 추가 시간','같은 예산과 방법 안에서 검증 점수를 보여 주기 전후의 변화를 비교한다. 답이 바뀌었다는 사실만으로 정확도가 개선됐다고 볼 수는 없다.')
        elif kind=='APPENDIX.md':
            total,unique=re.search(r'구간 합 ([\d,]+)개, 고유 crop 합 ([\d,]+)개',text).groups()
            intro=(f'질문 {n}개에서 후보를 검증할 때 영상을 몇 번 다시 읽어야 했을까? 시각으로 구분한 구간은 총 {int(total.replace(",","")):,}개였고, '
                   f'실제 입력 영상 조각은 중복을 합친 뒤 {int(unique.replace(",","")):,}개였다. 서로 다른 시작·종료 시각을 적어도 같은 이미지가 뽑힐 수 있어 두 수가 다르다.')
            text=_section(text,'독립 구간 검증·semantic의 추가 비용','후보 영상을 읽고 비교하는 데 든 계산량','verifier는 장면이 질문과 맞는지 판단한다. instruct와 embedding을 이용한 영상 유사도 분석은 후보의 차이를 조사하는 절차다. 아래 합계에는 묶음 처리 검산도 들어가 영상 조각 수와 호출 수가 다를 수 있다.')
            text=_section(text,'시간 그룹과 semantic 차이','시간이 가까운 장면은 영상 내용도 비슷한가','같은 시간대 안의 영상 유사도에서 다른 시간대와의 유사도를 뺀 값이 양수이면 같은 시간대의 화면이 더 비슷했다는 뜻이다. 이 값은 최종 답을 고르는 데 쓰지 않았다.')
            text=_section(text,'중단·재개 기록','중단된 계산을 이어서 실행한 기록')
        else:
            intro=(f'후보 목록과 검증 점수가 최종 답에 주는 영향을 분리하기 위한 질문 {n}개의 실행 명세다. '
                   'Qwen3-VL이 만든 후보는 그대로 두고 Qwen2.5-VL이 각 구간의 영상과 질문만 보고 평가한다. '+REVIEW+'\n\n'+BUDGET)
            text=_section(text,'독립 구간 검증과 최종 생성','어느 모델에 무엇을 보여 주나',BSEARCH)
            text=_section(text,'Crop과 연산 재사용','서로 다른 후보가 같은 이미지를 쓸 때 계산을 줄이는 방법')
            text=_section(text,'Query-free semantic 측정','질문을 빼고 영상 자체의 유사도만 측정하는 이유','내용이 비슷한 후보를 반복해서 만든 것은 아닌지 확인한다. 이 결과로 후보 순위를 바꾸지 않는다.')
            text=_section(text,'평가와 비용','정확도와 실행 비용을 나누어 기록하는 방법',SCORES)
    elif kind=='REPORT.md':
        base=_row(text,'—','greedy')[3].split()[0]
        def score(b,k):return _row(text,b,'native_mass · '+k)[3].split()[0]
        intro=(f'영상을 보고 한 번에 답할 때보다, 여러 시작·종료 시각을 후보로 만들면 더 정확한 구간을 찾을까? '
               f'같은 질문 {n}개에 세 방법을 적용했다. 아래는 **남은 확률이 큰 경로부터 탐색한 방법(native_mass) 하나**에서 계산량을 늘린 결과다.\n\n'
               f'정답과 겹치는 정도의 평균(mIoU)은 한 번에 답했을 때 {base}였다. 계산 한도를 512에서 2,048로 늘리면 **모델 확률로 고른 구간**은 '
               f'{score("512","native_mass")}에서 {score("2048","native_mass")}로, **정답을 보고 고른 최선의 구간**은 '
               f'{score("512","candidate_oracle")}에서 {score("2048","candidate_oracle")}로 바뀌었다. 더 좋은 후보가 생겨도 그 후보를 모델 스스로 골라내는 데 한계가 있었다.')
        count=re.search(r'고유 영상은? ?(\d+)개|고유 영상 (\d+)개',text)
        if count:
            intro+=f' {n}개 질문에 사용한 서로 다른 영상은 {next(v for v in count.groups() if v)}개다.'
            text=_drop(text,str(n)+' query 중 후보 생성')
        text=_drop(text,'IoU=예측·GT 교집합','최대 native-mass 후보는')
        text=_section(text,'후보 품질과 greedy 대비 차이','좋은 후보를 찾았나, 그 후보를 실제로 골랐나',GREEDY+' '+BSEARCH+'\n\n'+BUDGET+
                      '\n\n표에서 가운데점 앞은 탐색 방법이고 뒤는 선택 기준이다. 뒤에 native_mass가 붙으면 같은 구간을 가리킨 여러 답의 확률을 합쳐 가장 큰 구간을 골랐다. '+ORACLE+
                      '\n\n'+SCORES+' 괄호의 Δpp는 같은 질문에서 첫 답과의 차이에 100을 곱한 값이다. 별도 모델의 검증을 거친 답은 후속 실험에서 평가한다.')
        text=_section(text,'실제 연산 비용과1% 달성률','계산 한도를 다 쓰기 전에 멈춘 질문은 몇 개인가',
                      '‘1% 도달’은 허용한 경로 안에서 아직 탐색하지 않은 확률의 상한 비중이 1% 이하로 줄어든 경우다. 정답을 맞힐 확률이 99%라는 의미는 없다.')
        text=_section(text,'Greedy 대비 오버헤드','한 번 답할 때보다 계산량과 시간은 몇 배 늘었나','영상 입력을 처음 읽는 비용(prefill)을 포함하면 답을 쓰는 단계만 비교할 때보다 배수가 작아질 수 있다.')
    elif kind=='APPENDIX.md':
        a,b=[_row(text,'512',k)[2] for k in ('levin','native_mass')]
        intro=(f'세 방법은 가능한 답을 얼마나 폭넓게 찾아봤을까? {n}개 질문에서 처음으로 숫자 선택지가 갈라지는 곳을 기준으로 경로를 묶었다. '
               f'계산 한도 512에서 유효한 답을 하나라도 완성한 묶음의 비율은 질문별 평균으로 levin {a}, native_mass {b}였다. '
               '여러 묶음에서 답을 완성해도 같은 시간대일 수 있다.')
        text=_section(text,'분기 coverage와 확률 질량','숫자 후보 묶음 중 몇 곳에서 답을 완성했나',BSEARCH+'\n\n'+BUDGET+
                      ' 아래 표의 확률 가중 비율은 모델이 처음부터 더 높은 확률을 준 묶음을 더 크게 반영한다.')
        text=_section(text,'Dataset·영상 길이·GT 비율별 결과','데이터셋과 영상 길이에 따라 달라지는 성능',SCORES+' GT 비율은 정답 구간 길이를 영상 전체 길이로 나눈 값이다.')
        text=_section(text,'Viewer용 token distribution 보충','샘플 화면에서 숫자별 확률을 더 보여 주기 위해 한 계산')
    elif kind=='APPENDIX_COMPUTE.md':
        a,b=[_row(text,'native_mass',v,size=7) for v in ['512','2048']]
        intro=(f'첫 답을 만든 뒤 후보를 더 찾는 데 시간이 얼마나 걸렸을까? {n}개 질문에서 미탐색 확률을 우선한 native_mass 방식은 계산 한도가 512일 때 질문당 평균 '
               f'{a[2]}초, 2,048일 때 {b[2]}초를 후보 탐색에 더 썼다. 영상 입력과 원래 답 생성까지 합친 시간은 각각 첫 답만 만들 때의 {a[6]}, {b[6]}였다. 후보 검증과 답을 다시 쓰는 비용은 뒤에서 별도로 센다.')
        text=_section(text,'비용을 읽는 방법','질문당 시간과 전체 시간의 차이',BUDGET)
        text=_section(text,'핵심 비교','같은 계산 한도에서 실제로 더 걸린 시간',BSEARCH+' 중앙값은 질문 절반이 이 시간 안에 끝났다는 뜻이다. P95는 약 95%가 끝난 시점이다.')
        text=_section(text,'공유 입력과 greedy 기준 비용','영상과 질문을 읽고 첫 답을 쓰는 데 든 시간',GREEDY)
        text=_section(text,'방법·예산별 후보 탐색의 추가 비용','후보를 찾는 동안 어디에 계산을 썼나','같은 답의 앞부분을 다시 계산한 비용은 replay에 포함된다. 모델 호출 횟수, 입력 길이, 실제 소요 시간은 서로 다른 단위다.')
        text=_section(text,'후속처리 조건별 귀속 원칙','여러 방법이 같은 후보를 검증했을 때 비용을 나누는 방법',REVIEW)
        text=_section(text,'실제 공유 후속처리 전체 작업량','중복 계산을 줄인 뒤 실제 실행한 검증과 답 생성의 총량')
    elif kind=='APPENDIX_OVERLAP.md':
        a=_row(text,'native_mass','512',size=10)
        intro=(f'질문 {n}개에서 후보를 여러 개 만들면 서로 다른 시간대를 찾는지 조사했다. 미탐색 확률을 우선한 방법(native_mass)에 계산 한도 512를 준 경우, '
               f'질문당 평균 {a[4]}개 구간이 나왔다. 두 구간 이상을 얻은 {a[5].split()[0]}개 질문에서 후보끼리 겹치는 정도는 평균 {a[6]}이었다. '
               '여기서는 후보를 다른 후보와 비교한다. 정답 장면과의 일치도는 측정 대상이 아니다.')
        text=_section(text,'1. 후보들은 영상의 어디를 가리키는가','1. 한 질문에서 서로 다른 장면을 얼마나 찾았나','먼저 한 사례를 보고, 전체 질문에 대한 결론은 4절의 집계에서 확인한다.')
        text=_section(text,'2. 어느 후보들이 서로 비슷한가','2. 두 후보가 겹친 시간은 색으로 어떻게 나타나나','가로와 세로에서 후보 하나씩을 골라 두 구간이 만나는 칸을 읽는다. 자기 자신과의 비교는 중복 통계에서 뺀다.')
        text=_section(text,'4. 여러 query에서도 같은 경향인가','4. 전체 질문에서 후보가 서로 겹치는 정도','후보가 많은 질문이 평균을 좌우하지 않도록 각 질문 안에서 먼저 계산했다. 서로 다른 후보가 두 개 미만이면 겹침을 계산할 수 없다.')
    else:
        intro=(f'같은 영상과 질문 {n}개에서, 다음에 어떤 숫자를 시도할지 정하는 세 가지 규칙을 비교한다. '
               '모델은 같은 시작·종료 시각을 여러 표현으로 쓸 수 있다. 같은 구간을 가리키는 답은 하나로 합치고 확률을 더한다.\n\n'+BSEARCH+'\n\n'+BUDGET)
        for prefix,title in [('모델은 Qwen3','영상 입력과 모델에서 고정한 조건'),('매 step에서','어느 숫자에서 다른 답을 시도하나'),('Depth는','세 방법이 다음 경로를 고르는 기준'),('각 query×방법','계산량과 조기 종료를 판단하는 기준'),('완성 interval은','유효한 시간 구간을 가리는 규칙')]:
            text=text.replace('\n'+prefix,'\n## '+title+'\n\n'+prefix,1)
    return _start(text,intro)

def _temporal(text,n,kind,cap,shared):
    if shared:
        intro=('모델이 시각을 다르게 써도 같은 장면을 가리킬 수 있다. 이 설계에서는 비슷한 시간 구간을 묶어 모델이 실제로 몇 가지 장면 사이에서 고민하는지 살펴본다. '
               '아래의 예시는 탐색 방법을 설명하기 위한 것이다. 이 설계 문서에는 평가 표본이나 실험 성적이 없다.')
        text=_section(text,'2. 전체 과정: 대안을 찾고, 묶고, 비교한다','2. 여러 답에서 대표 시간대를 골라 다시 비교하는 과정',MODES)
        text=_section(text,'10. 예산과 비교 단위','10. 답을 시도한 횟수와 실제 계산량이 다른 이유',MAIN)
        text=_section(text,'3. 어디까지를 모델이 지지하는 분기로 보는가','3. 다음 숫자를 고를 때 남겨 두는 선택지',GREEDY+' 다른 답을 탐색할 때도 모델이 아주 낮은 확률을 준 숫자는 제외한다.')
        text=_section(text,'4. 왜 서로 다른 응답을 temporal mode로 묶는가','4. 거의 같은 시각을 하나로 묶는 이유',MODES)
        text=_section(text,'6. 실제 예산은 어디에 더 쓰는가','6. 다음에 시도할 답을 정하는 세 가지 기준',METHODS)
        text=_section(text,'9. Tail을 조사하되 후보로 주지 않는 이유','9. 드문 답은 따로 조사하는 이유',MAIN)
    elif not cap:
        intro=STOP+'\n\n'+METHODS
        text=_drop(text,'상태: 중단·미완료.')
        text=_section(text,'비용과 관측 mode','두 질문에서 사용한 계산량과 발견한 시간대',MODES)
        text=_section(text,'데이터셋별','완료된 질문을 데이터셋별로 나눠 보기',SCORES+' 이 표의 각 데이터셋에 완료된 질문은 하나씩이다.')
        text=_section(text,'Seed별','같은 질문에서 난수만 바꾼 두 번의 결과',SPLIT)
        text=_section(text,'GT ratio별','영상에서 정답 장면이 차지한 비율에 따른 결과')
        text=_section(text,'교차표','영상 길이와 정답 비율을 함께 나눈 결과','표본이 없는 칸은 점수가 0인 경우와 구분한다.')
        text=_section(text,'Clipping과 mode','영상 밖으로 나간 시각을 처리하고 비슷한 후보를 묶는 규칙',MODES)
        text=_section(text,'모델 판단과 tail 격리','실제 답을 고를 때 모델에 보여 준 후보의 범위',MAIN)
        text=_section(text,'예산과 완료','계산 한도에 도달하면 어디에서 멈추나')
    else:
        if kind=='REPORT.md':
            a,b=[_row(text,k,split,'token_entropy') for k,split in [('32','16/16'),('256','128/128')]]
            value=lambda row:row[4].split('→')[1].strip().split()[0]
            intro=(f'영상에서 원하는 장면을 찾을 때 후보를 더 많이 만들면 최종 답도 더 정확해질까? 세 데이터셋에서 {n//3}개씩 고른 질문 {n}개에 세 가지 탐색 방법을 적용했다. '
                   f'**다음 숫자의 불확실성을 우선한 조건(token_entropy)**에서 정답과의 평균 겹침(mIoU)은 한 번만 답하면 {a[4].split()[0]}, 최대 32번 시도하면 {value(a)}, 최대 256번 시도하면 {value(b)}였다.\n\n'
                   f'같은 조건에서 정답을 알고 가장 좋은 후보를 골랐다면 평균은 {a[-1]}에서 {b[-1]}로 올라간다. '
                   '좋은 후보가 생기는 것과 모델이 그 후보를 최종 답으로 고르는 것은 다른 문제다.')
            text=_drop(text,'상태: 완료.','동일 source stream에서','IoU=교집합/합집합,mIoU=query 평균','greedy 기준은 동일 모델·동일 영상 입력')
            text=_section(text,'예산 비교 · greedy 대비','답을 한 번만 쓸 때보다 어느 방법이 얼마나 나아졌나',
                          MODES+' '+MAIN+' 예를 들어 32회는 Main 16회와 Tail 16회다. 전체 네 예산은 한 번의 탐색 과정에서 누적해 기록했다. 처음 공통으로 시도하는 횟수는 최대 8회다.\n\n'+METHODS+
                          '\n\n'+GREEDY+' 입력과 질문은 같고, 양쪽 모두 영상 범위를 벗어난 시각은 영상의 시작과 끝에서 잘랐다. '+SCORES+
                          ' 실패는 0점이다. 같은 질문에서 난수만 바꾼 두 번(seed 42·43)의 결과를 먼저 평균했다. 표의 화살표는 첫 답에서 최종 답으로의 변화, Δpp는 두 값의 차이에 100을 곱한 값이다. '+ORACLE)
            text=_section(text,'실제 시도·중복·적응 선택','실제로 다른 후보가 늘었나, 같은 답을 반복했나','다르게 쓴 답도 시작과 끝이 같을 수 있다. 같은 구간은 한 번만 세고, 비슷한 구간끼리 묶은 시간대 수도 따로 셌다.')
            text=_section(text,'사례 탐색과 mode 비교','한 질문에서 모델이 고른 장면과 놓친 장면 비교하기')
        elif kind=='APPENDIX.md':
            a,b=[_row(text,k,'temporal_mode',str(n),size=8) for k in ('32','256')]
            intro=(f'질문 {n}개에서 새 시간대를 찾는 방법(temporal_mode)은 **어느 단계에서 좋은 후보를 놓쳤을까?** '
                   f'최대 32회와 256회를 비교하면, 정답을 보고 가장 좋은 후보를 고른 평균 겹침 점수는 {a[4]}에서 {b[4]}로 바뀌었다. '
                   f'256회 조건에서 최종 모델에 보여 준 후보만 남기면 이 값은 {b[5]}이고, 모델이 스스로 고른 결과는 {b[3]}이었다.\n\n'+MODES+' '+MAIN)
            text=_section(text,'Rollout 예산별 mIoU · 최종 선택과 oracle','좋은 후보를 놓친 단계 찾기',SCORES+' '+ORACLE)
            text=_section(text,'Exact prefix KV cache','같은 앞부분을 다시 계산하지 않아 절약한 비용','입력과 이미 쓴 답이 같을 때만 저장한 모델의 내부 상태를 재사용했다.',3)
            text=_section(text,'Observed execution · shared-cache nested sweep','여러 방법이 계산을 공유한 실행에서 실측한 시간','먼저 실행한 방법이 저장한 결과를 뒤에서 재사용할 수 있다. 이 시간으로 각 방법을 따로 실행했을 때의 속도 순위를 매길 수 없다.',3)
            for k in ('32','64','128','256'):
                h=int(k)//2
                text=_section(text,'총 rollout 상한 '+k+' · 세부 집계',f'최대 {k}회 시도한 결과 · 후보 탐색 {h}회와 별도 점검 {h}회',SPLIT)
            text=_section(text,'greedy 대비 paired ΔmIoU 95% CI','같은 질문에서 첫 답 대비 평균 변화의 95% 신뢰구간','구간에 0이 포함되면 개선과 악화 중 어느 쪽이 일관적인지 판단하기 어렵다.',3)
            text=_section(text,'GT ratio별','정답 구간 길이 ÷ 영상 전체 길이로 나눈 결과','',3)
            text=_section(text,'Seed별','난수 설정에 따라 달라지는 결과','',3)
        else:
            intro=(f'세 데이터셋에서 {n//3}개씩 고른 질문 {n}개에 대해 세 가지 탐색 규칙을 비교한다. 질문마다 두 번씩 난수를 달리하고 '
                   '최대 32·64·128·256회까지 시도했을 때의 결과를 저장한다. 하나의 질문이 여러 표에 등장해도 질문 수는 늘어나지 않는다.\n\n'+METHODS)
            text=_section(text,'Rollout 예산','시도 횟수의 절반을 별도 점검에 쓰는 이유',MODES+' '+MAIN)
            text=_section(text,'초기화와 우선순위','처음에 공통으로 탐색한 뒤 방법별로 다음 시도를 정하는 과정')
            text=_section(text,'Tail 격리와 예산 간 무결성','나중에 발견한 후보가 이전 점수에 영향을 주지 않게 하는 방법')
            text=_section(text,'Mode와 모델 판단','비슷한 후보를 묶어 모델에 보여 주는 방법')
            text=_section(text,'평가와 비용','정답과의 겹침과 계산량을 각각 측정하는 방법',SCORES+' '+ORACLE)
        text=_section(text,'연산 비용과 성능 대비 비용','시도 횟수가 같아도 계산량과 실행 시간이 다른 이유',
                      '긴 답을 쓰거나 앞부분을 여러 번 처리하면 같은 시도 횟수로도 더 많은 계산이 필요하다. '
                      '한 방법만 실행한다고 가정해 재구성한 작업량과 여러 방법이 계산을 공유할 때 실제로 걸린 시간을 나눠 읽는다.')
    return _start(text,intro)

def revise(rel: str, text: str) -> str:
    p=PurePosixPath(rel)
    if p.parts[:2]!=('zero-shot','results') or p.suffix!='.md':return text
    if p.parts[2:4] not in {('attribution','greedy_attribution'), ('intervention','oracle_switch'),
                            ('intervention','oracle_switch_controls'), ('search','probability_budget'),
                            ('search','temporal_mode_search')}:return text
    fam=p.parts[3]
    cap='capped_rollouts' in p.parts
    shared='shared' in p.parts
    n=next((int(x) for x in p.parts if x.isdigit()),0)
    text=_drop(text,'상세 설계·조건별 결과·검증 내용이다.')
    if 'overview' in p.parts:
        text=_overview(text,fam,cap)
    elif fam=='greedy_attribution':
        text=_greedy(text,n,p.name)
    elif fam.startswith('oracle_switch'):
        text=_switch(text,fam=='oracle_switch_controls',p.name=='APPENDIX_ENTROPY.md')
    elif fam=='probability_budget':
        text=_probability(text,n,p.name,'end_to_end' in p.parts)
    else:
        text=_temporal(text,n,p.name,cap,shared)
    # Keep raw tables, URLs, formula blocks, and report-part IDs byte-identical.
    out=[]; fence=False
    for line in text.split('\n'):
        if line.startswith(('~~~','```')):fence=not fence
        if not fence and not line.startswith(('|','#','<','    ','```','~~~','!')) and '](' not in line and '`' not in line:
            line=line.replace('greedy greedy','greedy')
            line=re.sub(r'(?<=[가-힣])(?=\d)', ' ', line)
            line=re.sub(r'(?<=,)(?=[가-힣a-zA-Z])',' ',line)
            line=re.sub(r'(?<=다\.)(?=[가-힣A-Za-z0-9])',' ',line)
        out.append(line)
    return re.sub(r'\n{4,}','\n\n','\n'.join(out))
