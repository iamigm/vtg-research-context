"""Korean explanation of the frozen Charades-TimeLens Val observation study."""
from .analysis import *
from .figures import draw
from confidence_text import table, ref
import traceback


def pct(x):
    return '—' if x is None else f'{100*x:.1f}'


def signed(x,places=2):
    text=f'{100*x:+.{places}f}'
    return text[1:] if float(text)==0 else text


def ci(z,places=2):
    return '  '.join([signed(z['diff'],places),f"({signed(z['lo'],places)} ~ {signed(z['hi'],places)})"])


def pic(name,caption,run=RUN,out=OUT):
    base=run/'figures'/name
    return ref(base.with_suffix('.png'),out,caption,True)+'\n\n'+ref(base.with_suffix('.pdf'),out,caption+' · PDF')


def sample_link(r,other='early_K'):
    return f"[{r['video_id']}](detail.html#sample={r['sample_key']}&ref=real_K&vs={other})"


def frame_counts(rows):
    # Count both sides of the 10% boundary in the model-selected condition alone.
    counts=collections.Counter()
    for r in rows:
        plan=r['conditions']['real_K']['mapping']
        final=r['finals']['real_K']
        actual=[t for i,t in enumerate(final['source_pts']) if final['added'][i//2]]
        assert sorted(actual)==sorted(itertools.chain.from_iterable(plan['pair_pts']))
        assert len(actual)==r['K']*2
        for x,pair in zip(plan['seconds'],plan['pair_pts']):
            for y in pair:
                counts[x/r['D']<.1,y/r['D']<.1]+=1
    return counts


def documents(rows,m,t,run=RUN,out=OUT):
    a=m['summary']
    f=m['final']
    c=m['contrasts']
    base=a['real_K']
    n=len(rows)
    kmin=min(r['K'] for r in rows)
    kmax=max(r['K'] for r in rows)
    nr=base['req_count']
    nf=base['pts_count']
    bins=frame_counts(rows)
    nt=(bins[True,True]+bins[True,False])//2
    np_early=bins[True,True]+bins[False,True]
    assert 2*nr==nf==sum(bins.values())
    assert nt/nr==base['req_pooled10'] and np_early/nf==base['pts_pooled10']
    all_early=sum(max(r['conditions']['real_K']['mapping']['seconds'])/r['D']<.1 for r in rows)
    first=rows[0]
    plan=first['conditions']['real_K']['mapping']
    last_pair=plan['pair_pts'][-1]
    ex_actual=sum(x/first['D']<.1 for pair in plan['pair_pts'] for x in pair)
    assert max(plan['seconds'])<first['D']/10<min(last_pair)
    same=sum(r['conditions']['early_K']['text']==r['conditions']['real_K']['text'] for r in rows)
    unchanged=sum(r['finals']['early_K']['frame_ids']==r['finals']['real_K']['frame_ids'] for r in rows)
    primary=c['early_K-random_K-p20']
    effect=c['early_K-random_K-miou']
    uniform=c['real_K-uniform-miou']
    def coverage(key):
        return sum(z.get('in_gt',0)>0 for z in t['grounding'] if z['condition']==key)
    def image(name,caption):
        return pic(name,caption,run,out)
    # Interpretations refer to this sealed run. Never silently use them for a different study.
    assert n==96 and all_early>n/2 and primary['tie']==n and uniform['hi']<0
    assert same==unchanged==n-2 and effect['lo']<0<effect['hi']
    assert a['free_1']['valid']==0 and a['free_K']['valid']>0
    body=[
      f'# Observation Bias · 모델은 왜 영상 앞부분을 다시 볼까?',
      f'Charades-TimeLens · pilot · 검증용 영상 {n}개(Val) · 영상당 질문 1개 · 추가 학습 전 Qwen3-VL-8B-Instruct',
      '영상에서 초당 약 두 장씩 화면(프레임)을 뽑아 모델에 보여 줬다. 모델은 먼저 질문에 나온 행동이 언제 시작하고 끝나는지 답했다. 이어서 **답을 더 정확하게 하려면 영상의 어느 시점을 다시 보고 싶은지** 물었다.',
      f'기본 설정에서는 영상 길이에 따라 {kmin}~{kmax}개 시각을 쓰게 했다. **{n}개 영상 중 {all_early}개에서 모델은 영상의 첫 10% 안에 있는 시각만 골랐다.** 30초짜리 영상으로 치면 다시 보고 싶은 장면을 전부 처음 3초 안에서 고른 셈이다.',
      '## 1. 모델이 고른 시각과 실제로 보여 준 장면은 어떻게 다를까?',
      f'아래 표는 **기본 설정 한 가지로 검증 영상 {n}개를 모두 처리한 결과**다. 이 설정에서는 실제 영상을 보여 주고 모델이 정해진 형식에 맞춰 한 자리씩 가장 확률이 높은 숫자를 쓰게 했다.',
      f'첫 줄은 모델이 다시 보고 싶다고 적은 **시각의 개수**다. 프로그램은 그 시각 하나마다 근처에서 새 프레임 두 장을 골라 모델에 보여 준다. 둘째 줄은 이렇게 **새로 보여 준 프레임의 장수**다. 처음에 초당 두 장씩 보여 준 화면은 빼고 셌다.',
      table(['기본 설정에서 센 대상','96개 영상 전체','각 영상의 첫 10% 안','첫 10% 비율'],[
        ['모델이 적은 시각',f'{nr:,}개',f'{nt:,}개',f"**{pct(nt/nr)}%**"],
        ['프로그램이 새로 뽑은 프레임',f'{nf:,}장',f'{np_early:,}장',f"**{pct(np_early/nf)}%**"]]),
      f'**왜 두 비율이 다를까?** 프로그램은 원본에서 연속된 두 장을 한 묶음으로 고른다. 한 번 뽑은 화면은 다시 쓰지 않고, 처음에 함께 묶은 두 장 사이에는 새 화면을 끼워 넣지 않는다. 그래서 비슷한 시각을 계속 고르면 점점 더 먼 곳에서 가져올 수 있다. 모델은 첫 10% 안을 골랐는데 실제 프레임은 경계 밖에 있던 경우가 {bins[True,False]}장이었다. 반대로 경계 안으로 들어온 프레임은 {bins[False,True]}장이었다.',
      f'**실제 예시 한 편** · {sample_link(first,"real_1")}에서 찾을 장면은 사람이 침대에서 몸을 일으키는 모습이다. 영상은 {first["D"]:.2f}초이고 첫 10%의 경계는 약 {first["D"]/10:.2f}초다. 모델은 {plan["seconds"][0]:.1f}초부터 {plan["seconds"][-1]:.1f}초까지 {first["K"]}개 시각을 적었다. 마지막 {plan["seconds"][-1]:.1f}초에 대응해 뽑힌 두 장은 {last_pair[0]:.2f}초와 {last_pair[1]:.2f}초였다. 그래서 시각 {first["K"]}개는 모두 경계 안에 있지만 프레임은 {2*first["K"]}장 중 {ex_actual}장만 안에 있다.',
      image('mapping_example','한 영상에서 모델이 고른 시각과 추가로 읽은 프레임'),
      '**따라서 초반 쏠림은 모델이 시각을 적을 때 이미 나타났다.** 프로그램이 프레임을 고르는 과정에서는 오히려 쏠림이 줄었다.',
      '## 2. 긴 목록을 쓰라고 해서 처음부터 앞쪽을 고를까?',
      '같은 영상과 같은 첫 답을 주고 적어야 할 시각의 개수만 바꿨다. 첫 항목은 모델이 맨 처음 쓴 값이다. 시각을 빠른 순서로 다시 정렬하지 않았다.',
      f'시각을 하나만 쓰게 해도 {n}개 중 {round(a["real_1"]["first10"]*n)}개 영상에서 첫 10% 안을 골랐다. 영상 길이에 맞는 개수를 쓰게 하면 첫 항목의 평균 위치가 영상 길이의 **{pct(a["real_1"]["first"])}% 지점에서 {pct(base["first"])}% 지점**으로 더 앞당겨졌다. 목록이 길어지면 쏠림이 강해지지만, 하나만 쓸 때도 이미 나타난다.',
      f'첫 시각을 고른 뒤에도 그 근처를 벗어나지 않는 경우가 많았다. 기본 설정에서 바로 앞 시각에 0.1초만 더한 경우가 영상별 평균 {pct(base["consecutive"])}%였다. 가령 첫 영상의 {plan["seconds"][0]:.1f}초, {plan["seconds"][1]:.1f}초, {plan["seconds"][2]:.1f}초가 그런 예다.',
      image('order','목록 길이에 따른 첫 선택과 그다음 선택'),
      '오른쪽 그래프에서 뒤쪽 순번은 긴 목록을 쓴 영상만 남는다. 선의 끝부분은 앞쪽과 비교하는 영상 수가 다르다.',
      '## 3. 영상이나 숫자 생성 방식을 바꾸면 쏠림이 줄어들까?',
      '이제 영상 길이에 따라 적을 개수를 정하는 기본 규칙을 유지하고 한 번에 한 조건만 바꿨다. 각 영상에서 모델이 적은 시각 중 첫 10%에 들어간 비율을 구한 뒤, 영상마다 같은 비중으로 평균했다.',
      table(['바꾼 조건','유효 영상 수','첫 10% 안에 쓴 시각의 비율'],[
        [name,f"{a[key]['valid']}개",pct(a[key]['p10'])+'%'] for key,name in [
            ('real_K','기본 설정'),('blank_K','장면을 가리고 길이와 첫 답은 유지'),('free_K','숫자와 쉼표의 출력 형식 제한 해제'),('sample','확률에 따라 뽑아 영상당 4회 반복')]]),
      f'첫 표의 {pct(nt/nr)}%는 모든 시각을 한데 모아 셌으므로 긴 영상이 더 많이 반영된다. 여기서 기본값이 {pct(base["p10"])}%인 이유는 짧은 영상과 긴 영상에 같은 비중을 주었기 때문이다.',
      f'세 조건 모두 모델이 고른 시각의 90% 이상이 초반에 남았다. 형식 제한을 푼 경우에는 시각 개수를 잘못 쓴 {a["free_K"]["invalid"]}개 영상을 위치 계산에서 뺐다. 장면을 가려도 실제 영상을 보고 만든 첫 답은 남아 있으므로, 영상이 전혀 영향을 주지 않는다고 결론 내릴 수는 없다.',
      '## 4. 모델이 앞부분에 덜 주목하게 만들면 선택이 바뀔까?',
      '모델은 다음 숫자를 쓸 때 입력의 각 부분에 서로 다른 가중치를 준다. 이 가중치를 **attention**이라고 한다. 영상 앞부분에 주는 가중치를 낮춰 보고, 같은 크기의 다른 구간을 무작위로 골라 낮췄을 때와 비교했다. 첫 답과 최종 답을 낼 때는 가중치를 건드리지 않았다.',
      f'**가중치는 달라졌지만 선택은 거의 그대로였다.** 영상에 준 가중치 중 첫 10%가 차지하는 몫은 {pct(base["early_share"])}%에서 {pct(a["early_K"]["early_share"])}%로 줄었다. 그런데 기본 설정과 비교하면 {n}개 중 {same}개에서 모델이 쓴 목록이 완전히 같았고, 새로 뽑은 프레임도 {unchanged}개 영상에서 같았다.',
      f'가중치 조정의 효과를 검증하기 위해 미리 정한 기준은 **영상 첫 20% 안에 모델이 적은 시각의 비율**이었다. 30초 영상이라면 6초 전까지다. 초반을 억제한 경우와 무작위 구간을 억제한 경우의 비율 차이는 {n}개 영상에서 모두 0이었다. 기본 설정부터 평균 {pct(base["p20"])}%가 이 안에 있어, 1초가 3초로 바뀌어도 이 기준에는 잡히지 않는다.',
      '## 5. 같은 장수를 더 본다면 어디서 뽑는 편이 나았나?',
      f'모델이 적은 시각 근처에서 프레임을 더 뽑는 방법과 영상 전체에 고르게 나눠 뽑는 방법을 비교했다. 두 방법에 추가한 프레임은 각각 전체 {nf:,}장으로 영상별 장수도 같았다. 모델은 처음 본 프레임에 새 프레임을 더해 행동의 시작과 끝을 다시 예측했다.',
      f'**영상 전체에 고르게 추가한 편이 더 정확했다.** 예측 구간과 정답 구간이 얼마나 겹치는지 100점 만점으로 평균한 점수(mIoU)는 모델이 시각을 고르면 {100*f["real_K"]["miou"]:.2f}점, 고르게 뽑으면 {100*f["uniform"]["miou"]:.2f}점이었다. 고르게 뽑은 쪽이 평균 {-100*uniform["diff"]:.2f}점 높았다. 영상별로 보면 고르게 뽑았을 때 {uniform["down"]}개에서 점수가 올랐고 {uniform["up"]}개에서 내렸으며 {uniform["tie"]}개는 같았다.',
      f'두 방법이 본 장면의 범위가 달랐다. 검증 영상 {n}개 중 **찾던 행동이 담긴 화면을 한 장이라도 더 본 영상**은 모델이 고르면 {coverage("real_K")}개, 고르게 뽑으면 {coverage("uniform")}개였다. 이 차이만으로 점수 차이의 원인을 확정할 수는 없다.',
      '아래 표의 2 FPS는 초당 두 장을 뜻한다. R@0.5는 예측과 정답이 차지한 전체 시간 중 둘이 겹친 시간이 절반 이상인 영상의 비율이다. R@0.3과 R@0.7은 기준을 각각 30%와 70%로 바꾼 값이다. 네 지표 모두 클수록 좋다.',
      table(['어떤 프레임을 보여 줬나','mIoU (점)','R@0.3 (%)','R@0.5 (%)','R@0.7 (%)'],[
        [FINAL_NAME[k],*[f"{100*f[k][j]:.2f}" for j in ('miou','r03','r05','r07')]] for k in FINAL]),
      image('grounding','같은 검증 영상 96개에서 비교한 구간 예측 성능'),
      f'세 가지 모델 선택 방식은 표에서 같은 점수로 반올림됐다. 초반 억제와 무작위 억제의 평균 점수 차이는 {signed(effect["diff"],3)}점이었다. 이 실험에서는 앞부분의 가중치를 낮춰 정확도가 좋아졌다는 근거를 찾지 못했다.',
      '**다음 실험에서 확인할 점**은 모델이 이른 시각부터 0.1초 간격으로 나열하는 이유다. 이번에는 숫자를 쓰는 단위와 질문 문구, 모델에 전달한 첫 답을 그대로 두었다. 각각을 따로 바꿔야 어느 요인이 이런 목록을 만드는지 구분할 수 있다.',
      '[부록에서 조건별 분포, 실제 출력 원문, 통계 검증, 재현 방법과 CSV 보기](APPENDIX.md)']
    def vals(field):
        return [r[field] for r in rows]
    def count_same(i,j):
        return sum(r['conditions'][i]['text']==r['conditions'][j]['text'] for r in rows)
    def rep(q):
        return '`'+q['text'].replace('`','').replace('\n',' ')[:140]+'`'
    def example(r):
        return sample_link(r,'real_1' if len(chosen)==1 else 'early_K')
    def fmt(x):
        return '—' if x is None else f'{x:.3f}'
    def interval_rows(pairs):
        return [[name,str(c[key]['n']),ci(c[key],places)] for name,key,places in pairs]
    h=read(META/'historical_test.json')
    total=sum(r['seconds']['total'] for r in rows)
    prompt=first['prompts']['K']['request_prompt']
    summary=[
      '# Observation Bias · 조건별 수치와 검증 방법',
      f'Charades-TimeLens · pilot · Val {n}개 영상과 {n}개 질문 · [본문으로 돌아가기](REPORT.md)',
      '## 1. 어떤 차이를 비교했나?',
      '모델은 먼저 초당 약 2장의 프레임을 보고 행동이 일어난 구간을 예측했다. 이어서 더 보고 싶은 시각을 적었다. 시각 하나마다 프로그램이 원본 영상에서 새 프레임 두 장을 골랐다. 이 문서에서 **시각**은 모델이 쓴 숫자를 초로 바꾼 값이고, **프레임 시각(PTS)**은 해당 이미지가 원본 영상에서 실제로 표시되는 시간이다.',
      f'**기본 설정**은 실제 영상, 영상 길이에 따라 정한 {kmin}~{kmax}개 시각, 숫자와 쉼표로 제한한 출력 형식, 가장 확률 높은 값을 고르는 greedy 방식이다. 표의 ‘기본 개수’는 이때 영상별로 정해진 수다. 한 항목씩 바꿔 비교하는 동안 같은 영상의 질문, 길이와 첫 예측은 고정했다.',
      '아래 그림은 조건별로 모든 시각 또는 모든 프레임을 모아 영상 길이의 10%씩 나눠 센 결과다. 왼쪽 첫 칸이 진하면 모델이 앞부분을 많이 골랐다는 뜻이다. 오른쪽 첫 칸이 더 옅다면 실제로 뽑힌 프레임은 그보다 넓게 퍼져 있다.',
      image('time_distribution','모델이 고른 시각과 그에 따라 뽑힌 프레임의 시간 분포'),
      '### 영상에 같은 비중을 주면',
      '아래 표에서는 각 영상에서 비율을 먼저 계산한 뒤 유효한 영상끼리 평균했다. 첫 10%는 각 영상 길이의 10%가 되는 시각 직전까지이고, 첫 20%도 같은 방식이다. 오차는 모델이 고른 시각에서 두 프레임의 평균 시각까지 거리다. 0에 가까울수록 모델이 지정한 위치에 가깝다.',
      table(['조건','영상 수','시각 첫 10%','시각 첫 20%','프레임 첫 10%','프레임 첫 20%','오차(초)'],[
            [LABEL[k],a[k]['valid'],*[pct(a[k].get(col)) for col in ['p10','p20','pts10','pts20']],fmt(a[k].get('distance'))] for k in LOC]),
      '확률 표집은 한 영상에서 4회, 무작위 구간 억제는 3회 반복했다. 반복 결과는 한 영상 안에서 먼저 평균했다. 형식에 맞지 않은 목록은 0초로 고치지 않고 제외했다. ‘—’는 계산할 자료가 없다는 뜻이다.',
      '### 첫 항목을 쓴 뒤 시각을 어떻게 이어 갔나?',
      '각 시각을 영상 길이로 나눈 뒤 100을 곱해 위치를 표시했다. 50은 영상 중앙을 뜻한다. 첫 항목과 나머지 항목은 출력한 순서로 나눴다. ‘0.1초 증가’는 이웃한 항목 중 다음 값이 정확히 0.1초 커진 비율이고, ‘같은 시각 반복’은 앞에 한 번이라도 나온 값을 다시 쓴 비율이다.',
      table(['조건','첫 위치 (%)','나머지 평균 위치 (%)','0.1초 증가 (%)','같은 시각 반복 (%)'],[
          [LABEL[k],*[pct(a[k].get(j)) for j in ['first','later','consecutive','repeated']]] for k in LOC[:10]]),
      f'기본 설정에서는 첫 항목이 첫 20% 안에 들어간 영상이 {round(base["first20"]*n)}개였다. 두 번째 이후 항목의 {pct(base["later10"])}%가 첫 10% 안에, {pct(base["later20"])}%가 첫 20% 안에 있었다. 길이 실험에서는 모델에 지시한 개수와 생성기가 출력할 개수를 함께 바꿨으므로 두 효과를 나눌 수 없다.',
      '## 2. 영상 내용이나 출력 규칙을 바꾼 실험',
      '빈 영상(Blank video)은 모델이 시각 목록을 쓸 때만 정규화된 영상 입력을 0으로 바꿨다. 시간 표시, 해상도와 길이, 실제 영상으로 만든 최초 예측은 그대로다.',
      '출력 제한을 해제한 경우에도 질문에는 정해진 자릿수와 개수를 지켜 달라고 썼다. 대신 프로그램에서 허용할 문자를 걸러내지 않았다. 아래 분류에서 형식은 자릿수와 구분자, 개수는 쓴 항목의 수를 뜻한다.']
    reasons={'count':'개수 오류','syntax':'자릿수 또는 구분자 오류','range':'범위 초과','truncated':'길이 상한 도달'}
    for length,title in [('1','한 시각만 적도록 했을 때'),('K','기본 개수만큼 적도록 했을 때')]:
        free='free_'+length
        orig='real_'+length
        er=collections.Counter(r['conditions'][free]['error'] for r in rows if r['conditions'][free]['error'])
        first_same=sum(r['conditions'][free]['ids'][0]==r['conditions'][orig]['ids'][0] for r in rows)
        valid=a[free]['valid']
        summary.append(f"**{title}** · {n}개 중 {n-valid}개({pct((n-valid)/n)}%)가 무효였다. "+', '.join(f'{reasons[reason]} {x}건' for reason,x in er.items())+
             f"이었다. 형식 제한을 걸었을 때와 첫 출력 단위(token)가 같은 영상은 {first_same}개, 전체 원문까지 같은 영상은 {count_same(free,orig)}개였다. "+
             ('유효한 목록이 없으므로 위치를 비교할 수 없다.' if not valid else f'두 조건이 모두 유효한 {valid}개만 비교했다. 빠진 두 영상에는 결과를 적용할 수 없다.'))
    summary+= [
        f"**확률 표집(stochastic sampling)**에서는 온도 1로 목록을 네 번 독립적으로 생성했다. 같은 영상에서 서로 다른 추가 프레임 조합은 네 번 중 평균 {m['unique']:.2f}개였다. 두 목록씩 짝지은 여섯 가지 비교에서 평균 Jaccard는 {m['jaccard']:.3f}이었다. 두 목록에 공통으로 들어간 프레임 수를 양쪽에 한 번이라도 나온 서로 다른 프레임 수로 나눈 값이다. 1이면 두 목록에서 고른 프레임이 모두 같다.",
        '## 3. 앞부분의 가중치를 실제로 낮췄는가?',
        f'모델이 영상을 처리할 때 쓰는 입력 단위를 visual token이라고 한다. 첫 10%에 해당하는 단위는 전체 영상 입력 중 평균 {pct(base["token_fraction"])}%였다. 기본 설정에서 첫 숫자를 적을 때는 영상에 준 가중치 중 {pct(base["first_attention"])}%가 이 구간에 쏠렸다. 모든 숫자를 합쳐 보면 {pct(base["early_share"])}%였다.',
        '아래 표에서 두 번째 열은 영상에 준 가중치만을 분모로 쓴다. 뒤의 세 열은 텍스트까지 포함한 전체 입력을 분모로 쓴다. 가중치를 낮추기 직전과 직후를 같은 계산 단계에서 비교했다. 별도 억제가 없으면 첫 10% 구간의 값을 그대로 두 번 표시했다.',
        table(['조건','영상 중 초반 몫 (%)','대상 구간 조정 전 (%)','조정 후 (%)','감소 폭 (%p)'],[[LABEL[k],pct(a[k]['early_share']),*[f"{100*a[k][j]:.3f}" for j in ('pre','post','removed')]] for k in ATT]),
        f"기본 개수에서 앞부분을 억제하면 전체 가중치 중 대상 구간의 몫은 {a['early_K']['removed']*100:.3f}%p 줄었다. 다른 구간을 억제하면 {a['random_K']['removed']*100:.3f}%p 줄었다. 범위와 강도는 같아도 처음에 받은 가중치가 달라 실제로 줄어든 양은 다르다.",
        image('intervention','가중치를 낮춘 구간에 따라 첫 20% 안에서 고른 비율이 달라졌나'),
        f'초반 억제와 무작위 억제의 차이를 영상별로 비교하면 첫 20% 안에서 고른 비율이 낮아진 영상 {primary["down"]}개, 높아진 영상 {primary["up"]}개, 같은 영상 {primary["tie"]}개였다. 이 영상들을 어떤 조합으로 다시 뽑아도 차이는 0이다. 그래서 아래 95% 구간도 0에서 시작해 0에서 끝난다. 다른 영상에서도 효과가 항상 0이라고 해석하면 안 된다.',
        '## 4. 차이의 크기와 불확실성',
        '영상마다 두 조건을 짝지어 앞 조건의 값에서 뒤 조건의 값을 뺐다. 양수는 앞 조건의 값이 더 크다는 뜻이다. 첫 위치의 음수는 더 이른 선택을 의미한다. 비율의 차이는 퍼센트포인트(%p), 정확도 차이는 mIoU 점수로 표시했다.',
        '괄호는 95% 신뢰구간이다. 영상 단위로 같은 쌍을 유지해 복원추출하고 평균 차이를 다시 계산하는 과정을 2,000회 반복했다. 이 값들의 2.5번째와 97.5번째 백분위수를 양 끝으로 삼았다. 사전에 정한 주 비교는 기본 개수에서 초반 억제와 무작위 억제 간 첫 20% 비율 차이다. 다른 비교는 탐색적으로 해석한다.',
        table(['비교 방법과 측정값','영상 수','평균 차이 (95% 구간)'],interval_rows([
            ('초반 − 무작위 억제 · 첫 20% 시각 (%p)','early_K-random_K-p20',2),
            ('같은 비교, 시각 1개 · 첫 20% 시각 (%p)','early_1-random_1-p20',2),
            ('초반 − 무작위 억제 · 첫 위치 (%p)','early_K-random_K-first',2),
            ('초반 − 무작위 억제 · 첫 20% 프레임 (%p)','early_K-random_K-pts20',2),
            ('기본 개수 − 1개 · 첫 위치 (%p)','real_K-real_1-first',2),
            ('기본 개수 − 1개 · 첫 20% 시각 (%p)','real_K-real_1-p20',2),
            ('빈 영상 − 실제 영상 · 첫 20% 시각 (%p)','blank_K-real_K-p20',2),
            ('형식 해제 − 기본 · 첫 20% 시각 (%p)','free_K-real_K-p20',2),
            ('확률 표집 − 기본 · 첫 20% 시각 (%p)','sample-real_K-p20',2),
            ('초반 − 무작위 억제 · mIoU (점)','early_K-random_K-miou',3),
            ('초반 억제 − 기본 · mIoU (점)','early_K-real_K-miou',3),
            ('모델 선택 − 전체에 고르게 추가 · mIoU (점)','real_K-uniform-miou',2),
            ('전체에 고르게 추가 − 처음 입력 · mIoU (점)','uniform-initial-miou',2)])),
        f'같은 장수로 비교하면 영상 전체에 고르게 추가한 쪽이 모델이 고른 경우보다 평균 {-100*uniform["diff"]:.2f}점 높았다. 신뢰구간은 {-100*uniform["hi"]:.2f}점에서 {-100*uniform["lo"]:.2f}점이다. 초반 억제와 무작위 억제의 차이는 신뢰구간에 0이 포함되어 어느 쪽이 더 정확하다고 결론 내리기 어렵다.',
        '## 5. 정답 구간을 얼마나 자주 다시 보았나?',
        '정답 구간(GT)은 검증 데이터에 기록된 행동의 시작부터 끝까지다. ‘구간 안에 든 장수’는 새 프레임만 세었다. ‘한 장 이상 본 영상’에서는 같은 영상에서 여러 장이 들어와도 한 번만 센다. 무작위 억제는 세 위치를 모두 합쳐 영상과 응답 수를 표시했다.',
        table(['추가 방식','구간 안에 든 장수 / 전체','한 장 이상 본 영상 / 반복 포함','예측 실패 / 답변'],[
          [FINAL_NAME[k], f"{sum(z['in_gt'] for z in v):,} / {sum(z['added'] for z in v):,} ({pct(sum(z['in_gt'] for z in v)/sum(z['added'] for z in v))}%)", f"{sum(z['in_gt']>0 for z in v)} / {len(v)} ({pct(mean(z['in_gt']>0 for z in v))}%)",f"{sum(bool(z['failure']) for z in v)} / {len(v)}"] for k in FINAL[1:] for v in [[z for z in t['grounding'] if z['condition'] in variants(k)]]]),
        '정답 구간에 든 프레임 비율은 비슷해도 같은 영상에 여러 장이 몰리면 정답 구간을 다시 본 영상 수는 적어진다. 모델이 고른 경우가 여기에 해당한다.',
        'tIoU는 예측과 정답의 교집합 길이를 합집합 길이로 나눈 값이다. mIoU는 영상별 tIoU 평균에 100을 곱한 점수다. R@τ는 반올림 전 tIoU가 기준 τ 이상인 영상의 백분율이다. 영상 96개가 분모이고 실패한 예측은 0점으로 포함한다. 무작위 억제의 점수와 기준 통과 여부는 영상 안에서 세 값을 먼저 평균한다.',
        '## 6. 실제로 출력한 숫자는 어떻게 읽나?',
        '모델은 0.1초를 한 단위로 정수를 썼다. 예를 들어 `003`은 0.3초, `178`은 17.8초다. 아래는 차이가 큰 경우를 골라 원문을 보여 주는 개별 사례다. 각 영상 ID를 누르면 같은 영상에서 두 조건을 직접 바꿔 볼 수 있다.']
    chosen=[]
    for title,fn in [('목록 길이에 따라 첫 시각이 가장 많이 바뀐 영상',lambda r:abs(r['conditions']['real_1']['mapping']['seconds'][0]-r['conditions']['real_K']['mapping']['seconds'][0])/r['D']),
                     ('앞부분의 가중치를 낮춘 뒤 점수가 가장 많이 오른 영상',lambda r:r['finals']['early_K']['iou']-r['finals']['real_K']['iou']),
                     ('앞부분의 가중치를 낮춘 뒤 점수가 가장 많이 내린 영상',lambda r:r['finals']['real_K']['iou']-r['finals']['early_K']['iou'])]:
        r=max([x for x in rows if x['sample_key'] not in chosen] or rows,key=fn);chosen.append(r['sample_key'])
        z=r['conditions']
        summary+= [f"**{title}** · {example(r)} · {r['query']} · {r['D']:.2f}초",
            f"시각 1개 {rep(z['real_1'])} · 기본 개수 {r['K']}개 {rep(z['real_K'])} · 초반 억제 {rep(z['early_K'])}",
            f"기본 목록에서 처음 적은 {z['real_K']['mapping']['seconds'][0]:.1f}초에 대응해 뽑은 두 프레임의 시각은 "+' / '.join(f'{v:.3f}' for v in z['real_K']['mapping']['pair_pts'][0])+f"초였다. 무개입 tIoU {r['finals']['real_K']['iou']:.3f}, 초반 억제 tIoU {r['finals']['early_K']['iou']:.3f}이다."]
    bad=next((z for r in rows for key,z in r['conditions'].items() if key.startswith('free_') and z['error']),None)
    if bad:summary.append('제약 해제 무효 원문 예시(최대 140자) '+rep(bad)+' · '+reasons[bad['error']])

    summary+= ['## 7. 과거 Test 수치는 어떻게 확인했나?',
        f"이번에는 고정된 Train 256개, Val 96개, Test 256개 중 Val만 새로 추론했다. 이전 Test {h['queries']}개에서 학습 전 모델의 기본 설정을 따로 다시 세어 보니 첫 10%에 든 시각은 {h['request_first10']:,}/{h['requests']:,}개({pct(h['request_first10']/h['requests'])}%), 새 프레임은 {h['first10']:,}/{h['added']:,}장({pct(h['first10']/h['added'])}%)이었다. 이 기록은 본문의 Val 통계에서 제외했다."]
    summary+= ['## 8. 실행 조건과 재현',
        f"원본 {min(vals('source_fps')):.2f}–{max(vals('source_fps')):.2f} FPS, 길이 {min(vals('D')):.2f}–{max(vals('D')):.2f}초다. 초기 목표는 균일 2 FPS로 실제 평균 {mean(r['N']/r['D'] for r in rows):.2f} FPS다. N은 초기 실프레임 수, 기존 요청 수 K=floor(N/4+0.5)는 {min(vals('K'))}–{max(vals('K'))}개다. K개를 더한 입력은 영상 전체 평균 {mean((r['N']+2*r['K'])/r['D'] for r in rows):.2f} FPS다. 영상별 입력 장수를 영상 길이로 나눈 값을 평균했다.",
        '원본 프롬프트는 초의 10배를 0부터 floor(10D)까지의 0 채움 정수로 요청한다. 매 자릿수에서 남은 자리를 0으로 채워도 범위를 벗어나는 숫자를 mask하고 쉼표를 강제한다. 순서와 중복은 제한하지 않는다. 요청한 순서대로 기존 입력을 보존할 수 있는 미사용 인접 프레임 두 장을 선택하며 평균 PTS 거리가 같으면 앞쪽을 쓴다. 그 뒤 원본 순서로 합친다. 같은 값을 반복해도 두 장을 새로 선택한다. 30초 합성 영상에서 000, 099, 100, 240, 299의 허용·파싱·매핑을 검증했다.',
        '문법 해제 조건에서는 같은 prompt로 전체 어휘의 argmax를 EOS까지 생성했다. 안전 상한은 64와 고정 자릿수 목록 길이 예산의 두 배 중 큰 값이다. EOS 미도달, 자릿수·구분자 오류, 요청 개수와 범위 위반은 무효다. 숫자 사이에 공백을 덧붙이거나 잘못된 값을 보정하지 않았다.',
        '개입은 요청 생성에만 적용했다. 실측 PTS 평균이 첫 10%에 속한 시간축 병합 단위의 visual key를 대상으로 했다. 무작위 조건은 초반 밖에서 같은 길이의 연속 visual 블록을 영상별 고정 난수로 3회 뽑았다. 구간끼리 일부 겹칠 수 있다. 블록 8–21의 모든 head에서 마지막 prompt 위치부터 쉼표를 포함한 각 생성 단계의 대상 logit에 −ln(4)를 더했다. FlashAttention 2 출력에 선택한 query 행의 FP32 softmax 전후 차이와 V의 곱을 더했다. 시간·텍스트 key에는 직접 보정을 가하지 않았다. 전체 행렬은 저장하지 않았다.',
        '서로 길이가 다른 Val 2개에서 초기 답, 프롬프트 hash, 무개입과 강도 0의 모든 숫자 후보 logits 및 출력이 기존 방식과 일치했다. 전체 96개에서 원래 K를 요청한 경우 기존 매핑 코드와 프레임 ID를 대조했다. 무작위 3회와 stochastic 4회는 영상별로 평균했다. 95% 구간은 seed 42로 같은 영상의 차이를 복원추출한 paired bootstrap 2,000회의 2.5·97.5백분위다. 주 비교 외에는 탐색적이며 단일 분할에 한정된다.',
        f"NVIDIA H200 1장 · BF16 · seed 42 · 재학습 0 epoch · 추론 batch 1, stochastic batch 4. 영상별 처리 시간 합계 {total:,.1f}초, 평균 {total/n:.1f}초/영상, {3600*n/total:.1f}영상/시간이다. 로드와 보고서 생성 시간은 제외했다. 최대 할당 {max(vals('peak_gib')):.2f} GiB, 최대 예약 {max(vals('reserved_gib')):.2f} GiB다. 제외한 영상은 없다.",
        '초기 답은 기존 입력 hash가 일치하는 학습 전 예측을 사용했다. 최종 입력의 hash가 같으면 한 영상 안에서 동일한 deterministic rollout을 재사용했다. 무작위 억제 세 위치는 입력이 같아도 각각 한 번씩 집계했다. 원자료 JSON은 생성 원문, token ID, 파싱 결과와 원본 PTS를 구분한다. NPZ에는 숫자별·계층별·head별로 구간에 배정된 attention 질량만 저장했다.',
        '### 실제 관찰 프롬프트 · '+rows[0]['video_id'],'```text\n'+prompt+'\n```',
        '### 재현 및 재개','```bash\ncd /home/irteam/experiments/fine-tuning\npython3 _lib/observation_bias/launch.py\npython3 _lib/observation_bias/launch.py --report-only\n```',
        '첫 명령은 저장한 영상은 건너뛰고 미완료분부터 실행한다. 마지막 명령은 완료된 원자료로 보고서만 다시 생성한다. 두 명령은 각각 독립 실행한다.',
        ' · '.join(ref(run/'metrics'/(name+'.csv'),out,title) for name,title in [('conditions','조건별 요약'),('raw_lists','생성 원문'),('requests','순번 및 PTS'),('per_video','영상별 위치'),('diversity','표집 다양성'),('grounding','최종 답변'),('scores','영상별 성능'),('performance','성능'),('contrasts','차이와 구간'),('ordinal','순번별 평균'),('distribution','시간 분포')]),
        ' · '.join(ref(run/name,out,title) for name,title in [('metadata/templates.json','대화 템플릿'),('metadata/source/policy.py','원본 디코더'),('metadata/source/select.py','프레임 매핑'),('validation/smoke.json','Smoke 검증'),('validation/grammar.json','30초 검산'),('metadata/historical_test.json','기존 Test 재집계'),('metadata/run.json','환경과 버전')])]
    return tuple('\n\n'.join(parts)+'\n' for parts in (body,summary))

def sealed_rows():
    seal=read(META/'predictions_frozen.json')
    samples=val()
    assert seal['generation']==sha(META/'generation.json') and seal['split_sha256']==sha(core.MANIFEST)
    assert set(seal['files'])=={s['sample_key'] for s in samples}
    assert read(RUN/'validation/smoke.json')['passed']
    for name,h in read(META/'generation.json')['code'].items():
        assert sha(HERE/name)==h
    rows=[]
    for sample in samples:
        key=sample['sample_key']
        p=RUN/'predictions'/(key+'.json')
        assert sha(p)==seal['files'][key]
        row=read(p)
        assert all(row[k]==sample[k] for k in ['sample_key','video_id','query'])
        assert sha(RUN/'attention'/(key+'.npz'))==row['attention_sha256']
        assert set(row['conditions'])=={s for k in LOC for s in variants(k)}
        assert set(row['finals'])=={s for k in FINAL[1:] for s in variants(k)}
        for k,q in row['conditions'].items():
            if q['error']:
                assert k.startswith('free_') and not q['mapping']
                continue
            m=q['mapping']
            assert len(m['ticks'])==len(m['pair_pts'])==q['k']
            assert [x/10 for x in m['ticks']]==m['seconds']
            assert len(set(sum(m['requested_pairs'],[])))==q['k']*2
            if k in row['finals']:
                assert m['merged_ids']==row['finals'][k]['frame_ids']
        rows.append(row)
    return rows

def main():
    rows=sealed_rows()
    progress('scoring frozen Val outputs',count=len(rows))
    m,t=collect(rows,core.allowed_labels('val'))
    assert len(t['raw_lists'])==96*21 and len(t['grounding'])==96*7
    for name,records in t.items():
        csvfile(name,records)
    save(RUN/'metrics/summary.json',m)
    draw(RUN/'figures',rows,m,t)
    doc,appendix=documents(rows,m,t)
    write(OUT/'APPENDIX.md',appendix)
    assert doc.count('![')==3 and appendix.count('![')==2
    write(OUT/'REPORT.md',doc)
    for link in re.findall(r'\]\(([^)]+)\)',doc+appendix):
        if not link.startswith('detail.html'):
            assert (OUT/link).is_file(),link
    progress('report ready, validating viewer',count=len(rows),report=str(OUT/'REPORT.md'))
    from .view import publish
    checks=publish(rows)
    save(RUN/'validation/complete.json',dict(complete=True,validated_at=stamp(),count=len(rows),
        seal=sha(META/'predictions_frozen.json'),report=sha(OUT/'REPORT.md'),appendix=sha(OUT/'APPENDIX.md'),sources={f.name:sha(f) for f in HERE.glob('*.py')},
        outputs={str(p.relative_to(RUN)):sha(p) for d in ['figures','metrics'] for p in (RUN/d).glob('*') if p.is_file()},
        viewer=checks))
    progress('complete',count=len(rows),report=str(OUT/'REPORT.md'),metrics=m['final'],viewer=checks['viewer'])

if __name__=='__main__':
    try:main()
    except BaseException:
        progress('report error',trace=traceback.format_exc());raise
