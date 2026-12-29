"""Shared, data-checked method descriptions for the report and the sample viewer."""
from html import escape
from pointwise_probe_core import PROMPTS, best_run, rule_scores, run_interval
from study import P, VIDEO, read, iou, probe_times

EXAMPLE = 'activitynet-timelens_02911'
COMMON = (
    'Qwen3-VL-8B-Instruct에 system prompt 없이 user turn 하나로 묻는다. 영상이나 이미지가 있으면 text보다 먼저 넣는다. '
    '네 조건 모두 각 출력 위치에서 확률이 가장 높은 token을 사용한다. A는 문장을 생성한다. B와 두 C 조건은 첫 생성 위치의 token distribution만 계산하고 문장을 생성하지 않는다.'
)
TIMES = (
    'B, C-single, C-grid는 길이 D초인 영상을 64등분하고 각 칸의 중앙을 묻는다. '
    'i = 1,…,64일 때 tᵢ = (i − 0.5) × D / 64다. 실제 timestamp는 0.1초 단위로 반올림한다. '
    '반올림 전 간격은 30초 영상에서 약 0.47초, 180초 영상에서 약 2.81초다. 이 64개는 질문할 시각이며 A와 B의 영상 frame 수는 길이에 따라 달라진다.'
)
CLASSIFY = (
    'B와 두 C 조건은 query마다 서로 독립적인 질문 64개를 처리한다. 다른 timestamp의 질문과 답은 볼 수 없다. '
    '첫 생성 위치의 token distribution에서 가장 확률이 높은 token을 yes, no, unclear 중 하나로 분류한다. '
    '이것이 frame-level classification의 label이다. 별도로 전체 어휘의 softmax에서 yes의 대소문자와 앞 공백을 달리한 6개 첫 token의 확률을 더한 P(yes)를 frame-level score로 저장한다. '
    'label은 P(yes)를 50%에서 나눠 만든 값과 다를 수 있다.'
)
METHODS = [
    ('A', 'Direct span generation', 'full video', 'span', '1회',
     '목표 2 FPS, frame당 목표 약 100,352 pixel인 영상 전체와 사건을 설명한 문장. 두 frame씩 시간축으로 병합하고 각 쌍에 <1.3 seconds> 같은 timestamp token을 붙인다.',
     '모델이 시작과 끝을 한 문장으로 생성한다. 중간 label이나 temporal grouping은 없다.',
     '예를 들어 “The event happens in 12.0 - 18.5 seconds”에서 숫자 두 개를 읽으면 12.0–18.5초가 최종 span이다.'),
    ('B', 'Frame-level classification, full-video context', 'full video', 'timestamp별 label, P(yes)', '64회',
     'A와 같은 영상 tensor와 사건 설명. 질문에 한 번에 하나씩 tᵢ초를 숫자로 적는다.',
     '영상의 timestamp token으로 해당 시각을 찾아 사건이 진행 중인지 판단한다. 64개 대화는 독립적이다.',
     'label 64개와 frame-level score 64개를 저장한다. label에 temporal grouping을 적용해 span을 얻는다.'),
    ('C-single', 'Frame-level classification, single-frame context', '가장 가까운 frame 1장', 'timestamp별 label, P(yes)', '64회',
     'tᵢ에 가장 가까운 원본 frame 한 장과 사건 설명. 영상 전체나 숫자로 된 시각은 주지 않는다.',
     '그 이미지에서 사건이 진행 중인지 묻는다. 각 이미지를 별도의 대화에서 평가한다.',
     'label 64개와 frame-level score 64개를 저장한다. label에 temporal grouping을 적용해 span을 얻는다.'),
    ('C-grid', 'Frame-level classification, local-grid context', '앞뒤 ±0.5초의 3×3 grid', 'timestamp별 label, P(yes)', '64회',
     'tᵢ 전후 ±0.5초에서 0.125초 간격으로 고른 frame 9장을 시간순으로 붙인 3×3 이미지 한 장과 사건 설명. 가운데 칸은 C-single과 같은 원본 frame이다.',
     '주변 칸을 함께 보고 가운데 칸의 순간을 판단한다. 영상 밖이거나 같은 frame이 중복되는 칸은 회색으로 비운다.',
     'label 64개와 frame-level score 64개를 저장한다. label에 temporal grouping을 적용해 span을 얻는다. 2차 입력에는 쓰지 않았다.'),
]
QUESTIONS = {'A': VIDEO.replace('{}', '{query}'), **PROMPTS}
GROUPING = [
    '64개 label을 시간순으로 놓고 yes는 +1, no는 −1, unclear는 0으로 바꾼다.',
    '연속된 timestamp 묶음 중 합이 가장 큰 하나를 고른다. 합이 같으면 더 긴 묶음, 길이도 같으면 더 이른 묶음을 택한다.',
    '첫 timestamp와 바로 앞 timestamp의 중간을 시작으로, 마지막 timestamp와 바로 뒤 timestamp의 중간을 끝으로 잡는다. 영상 양 끝에서는 0초와 D초를 쓴다.',
    '최대 합이 0 이하면 span이 없다. 해당 query의 tIoU는 0이고 평가 분모에 포함한다.',
]
CHANGES = [
    ('A ↔ B', '같은 영상 tensor', 'span을 한 번에 묻고 모델이 생성하는지, timestamp별로 묻고 temporal grouping으로 합치는지가 달라진다.'),
    ('B ↔ C-single', '사건 진행 여부를 묻는 방식과 temporal grouping', '영상 전체와 숫자로 적은 시각을 주던 입력이 해당 frame 한 장으로 바뀐다. visual context와 spatial resolution도 달라진다.'),
    ('C-single ↔ C-grid', '중앙의 원본 frame, canvas 크기와 temporal grouping', '앞뒤 ±0.5초가 추가된다. 중앙 frame이 한 칸으로 작아지고 질문도 가운데 칸을 지정한다.'),
]
LIMIT = (
    'B의 오류에는 사건을 알아보지 못한 경우와 숫자로 주어진 시각을 영상에서 찾지 못한 경우가 섞인다. '
    '두 C 조건의 이미지 canvas는 A와 B의 한 frame보다 가로·세로가 각각 2배다. C-grid는 이 면적을 아홉 칸이 나눠 쓴다. '
    '따라서 B와 C의 성능 차이를 visual context만의 효과로 해석하기 어렵다.'
)
SECOND = [
    ('V · 영상과 text', '영상 전체 → timestamp별 label 또는 score를 적은 text → 사건 구간을 묻는 질문 순으로 넣는다. V+none은 이 text를 생략하고 A를 재실행한다.'),
    ('T · text만', '영상 길이 → V와 같은 64줄의 text → 사건 구간을 묻는 질문 순으로 넣는다. 영상은 제공하지 않는다.'),
    ('R1 · temporal grouping', '같은 64개 label을 숫자로 바꿔 span을 계산한다. 모델을 다시 호출하지 않는다. V와 T가 생성한 span과 별도로 비교한다.'),
]
SOURCE = (
    '2차에서는 B의 label(own-B), C-single의 label(own-single) 또는 frame-level score(own-single-prob)를 prompt에 text로 넣는다. '
    '각 줄에는 “12.3s: yes” 또는 “12.3s: 83%”처럼 시각과 값이 들어간다. GT label(truth), 가짜 구간의 label(decoy), GT label을 확률적으로 뒤집은 조건(flip)도 비교한다. '
    'V와 T는 조건별로 query당 한 번씩 새 문장을 생성하고 그 문장에서 시작·끝을 읽는다. R1의 span을 prompt에 주지 않는다.'
)
THRESHOLD = (
    'own-single-prob는 P(yes)를 정수 %로 반올림한 값을 그대로 모델에 준다. 이 값으로 R1을 계산할 때만 50%를 decision threshold로 사용한다. '
    '50% 초과는 yes, 미만은 no, 정확히 50%는 unclear다.'
)


def worked_example(rows):
    q = next(r for r in rows if r['sample_key'] == EXAMPLE)
    data = read(P / 'probes/C-grid' / (EXAMPLE + '.json'))
    t, labels = data['times'], data['answer']
    assert t == probe_times(q['duration']) and q['gt'] == [132, 145]
    weights = rule_scores('R1', labels, [], [])
    a, b = best_run(weights)
    assert (a, b) == (48, 53)
    span = run_interval(t, (a, b), q['duration'])
    assert abs(span[0]-133.2) < 1e-8 and abs(span[1]-149.8) < 1e-8
    table = [['timestamp 번호', *range(a+1, b+6)], ['시각 (초)', *[f'{x:.1f}' for x in t[a:b+5]]],
             ['C-grid label', *labels[a:b+5]], ['누적 합', *[int(sum(weights[a:i+1])) for i in range(a,b+5)]]]
    intro = (f'길이 {q["duration"]:.2f}초인 영상에서 남자가 초콜릿 파이를 양손으로 들어 카메라에 보여 주는 사건의 GT는 132–145초다. '
             '아래는 전체 64개 중 49–58번이다. 번호는 1부터 세며, 0부터 세면 48–57번이다.')
    result = (f'49–54번에는 yes 5개와 no 1개가 있어 합이 {sum(weights[a:b+1]):.0f}다. 58번까지 늘리면 {sum(weights[a:b+5]):.0f}로 줄어든다. '
              f'전체에서 선택된 49–54번의 시작은 ({t[a-1]:.1f} + {t[a]:.1f}) / 2 = {span[0]:.1f}초, '
              f'끝은 ({t[b]:.1f} + {t[b+1]:.1f}) / 2 = {span[1]:.1f}초다. GT와 겹치는 시간은 11.8초, 합집합은 17.8초여서 tIoU는 {iou(span,q["gt"]):.4f}다.')
    return intro, table, result


def pipeline_html(rows):
    intro, table, result = worked_example(rows)
    upper = sum(q['rules']['truth']['iou'] for q in rows) / len(rows)
    parts = ['<details class="pipeline"><summary>실험 방법 · 1차 네 조건과 2차 span 생성 과정</summary>',
             '<h2>1차에서는 무엇을 물었나?</h2>', f'<p>{COMMON}</p><p>{TIMES}</p><div class="method-grid">']
    for key, name, _, _, calls, inputs, process, output in METHODS:
        parts.append(f'<section><h3>{key} · {name}</h3><p><b>입력</b> {escape(inputs)}</p>'
                     f'<p><b>처리 · query당 {calls}</b> {process}</p><p><b>출력</b> {output}</p>'
                     f'<details><summary>질문 원문</summary><pre>{escape(QUESTIONS[key])}</pre></details></section>')
    parts.extend(['</div>',f'<p>{CLASSIFY}</p>', '<h2>64개 label은 어떻게 span이 되나?</h2>',
                  '<p>고정된 temporal grouping(R1)이 모델 호출 없이 처리한다.</p><ol>',
                  *[f'<li>{s}</li>' for s in GROUPING], '</ol>',
                  '<details><summary>C-grid 계산 예시 · 133.2–149.8초가 선택된 이유</summary>', f'<p>{intro}</p><div class="scroll"><table>'])
    for row in table:
        parts.append('<tr><th>'+row[0]+'</th>'+''.join(f'<td>{x}</td>' for x in row[1:])+'</tr>')
    parts.extend(['</table></div>',f'<p>{result}</p></details>','<h2>조건 사이에 무엇이 달라지나?</h2>',
                  *[f'<p><b>{k}</b> · {same} 유지<br>{diff}</p>' for k,same,diff in CHANGES],
                  f'<p>{LIMIT}</p>', '<h2>2차에서는 누가 span을 만드나?</h2>',f'<p>{SOURCE}</p>',
                  *[f'<p><b>{k}</b> · {s}</p>' for k,s in SECOND],f'<p>{THRESHOLD}</p>',
                  f'<p>GT label에 grouping을 적용한 upper bound는 pilot {len(rows)} query에서 mIoU {upper:.4f}({100*upper:.1f}점)이다. '
                  '정답 label로도 64개 timestamp 사이의 경계를 정확히 복원하기 어려워 생기는 차이다.</p></details>'])
    return '\n'.join(parts)
