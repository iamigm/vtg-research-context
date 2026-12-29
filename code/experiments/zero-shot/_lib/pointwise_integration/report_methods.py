"""Narrative and tables for the 1st-stage source data and the 2nd-stage comparison."""
from study import P, read
from . import guide


def methods(rows, records, summary, table):
    result = summary['groups']['all']
    scores = result['methods']
    original = read(P/'analyses/summary.json')
    primary = {r['condition']: r for r in original['interval']
               if r['stratum'] == '전체' and r['rule'] == 'R1' and r['probes'] == 64 and r['fill'] == 'zero'}
    assert set(primary) == {'B', 'C-single', 'C-grid', 'upper'}
    for key, source in [('B','own-B'),('C-single','own-single'),('upper','truth')]:
        assert abs(primary[key]['miou'] - result['rules'][source]['mIoU']) < 1e-10
    saved = scores['A (stored)']
    out = [
        '## 1차에서 네 조건은 무엇을 입력받고 무엇을 출력했나?',
        guide.COMMON,
        table(['조건','방법','visual context','query당 질문','모델 출력'],
              [[k,name,context,calls,output] for k,name,context,output,calls,*_ in guide.METHODS]),
        guide.TIMES,
    ]
    for k,name,_,_,calls,inputs,process,output in guide.METHODS:
        out.extend([f'### {k} · {name}',
                    f'- **입력** {inputs.replace("<1.3 seconds>", "`<1.3 seconds>`")}\n'
                    f'- **처리** query당 {calls} 묻는다. {process}\n- **출력** {output}',
                    '`'+guide.QUESTIONS[k]+'`'])
    out.extend([guide.CLASSIFY,
                '## 64개 label은 어떻게 span 하나가 되나?',
                'B, C-single, C-grid에서는 모델 호출을 여기서 마친다. 고정된 temporal grouping(R1)이 아래 순서로 span을 계산한다.',
                '\n'.join(f'{i}. {s}' for i,s in enumerate(guide.GROUPING,1))])
    intro, grid, result_text = guide.worked_example(rows)
    link = '../../viewer.html?view=pilot%2F900%2Fdetail.html#key='+guide.EXAMPLE+'&method=V%2Bown-single&stage=1&timestamp=49'
    out.extend(['### C-grid에서 중간에 no가 있어도 한 구간으로 묶이는 예',
                intro+f' [이 query의 49번 timestamp 열기]({link})',table(grid[0],grid[1:]),result_text,
                '### 조건을 바꿀 때 무엇이 함께 달라지나?',
                table(['비교','같은 것','달라지는 것'],guide.CHANGES),guide.LIMIT,
                '### 같은 pilot 900 query의 1차 결과',
                'A는 저장된 Direct span generation의 예측을 썼다. B, C-single, C-grid는 각각 64개 label에 R1을 적용했다. 마지막 행은 GT 안의 timestamp에만 yes를 부여한 진단 결과다.',
                table(['1차 방법','query','mIoU','R@0.3 (%)','R@0.5 (%)','R@0.7 (%)'],
                      [['A · 저장 결과',saved['n'],f"{saved['mIoU']:.4f}",*[f'{saved[k]:.2f}' for k in ('R03','R05','R07')]]]+
                      [[k+' + R1' if k!='upper' else 'GT label에 grouping을 적용한 upper bound',
                        v['queries'],f"{v['miou']:.4f}",*[f'{v[m]:.2f}' for m in ('r03','r05','r07')]]
                       for k in ['B','C-single','C-grid','upper'] for v in [primary[k]]]),
                f"GT label에 grouping을 적용한 upper bound는 mIoU {primary['upper']['miou']:.4f}로, 100점 척도에서 {100*primary['upper']['miou']:.1f}점이다. "
                f"GT label이 정확해도 64개 timestamp 사이에서 경계가 달라진다. GT 안에 timestamp가 하나도 없는 {primary['upper']['no_segment']}/900개는 span이 없다. 이 값은 이 sampling과 R1에 한정한 참조값이다.",
                '## 2차에서는 어떤 정보를 prompt에 넣었나?',
                guide.SOURCE,
                table(['비교 방법','입력 → 처리 → 출력'],guide.SECOND),
                'V+own-single은 영상과 C-single의 label을, T+own-single은 영상 길이와 같은 label을 받는다. 두 조건 모두 query를 받는다. '
                'V+none은 별도 label과 score를 생략한 Direct span generation이다. C-grid의 출력은 1차 비교에만 썼다.',
                guide.THRESHOLD])
    i = next(i for i,q in enumerate(rows) if q['sample_key']==guide.EXAMPLE)
    q = rows[i]
    def span(m):
        r=records[m][i]
        assert r['valid']
        return f"{r['start']:.1f}–{r['end']:.1f}초"
    assert not q['rules']['own-single']['pair']
    assert read(P / 'probes/C-single' / (guide.EXAMPLE+'.json'))['answer'] == ['no']*64
    out.extend(['### 같은 label 64개가 서로 다른 결과로 이어진 예',
        f"초콜릿 파이 영상에서 C-single은 64개 timestamp에 모두 no로 답했다. R1은 합이 양수인 묶음을 찾지 못해 span이 없다. 영상과 이 label을 함께 받은 V+own-single은 {span('V+own-single')}를 생성했다.",
        f"영상 없이 길이와 같은 label을 받은 T+own-single은 사건이 일어나지 않았다고 답했다. 그런데 설명에 첫 시각과 마지막 시각을 썼고 파서가 이를 {span('T+own-single')}로 읽어 채점했다. "
        f"이 사례에서는 원문 답과 채점에 쓰인 span이 다르다. [T+own-single 응답 원문 열기](../../viewer.html?view=pilot%2F900%2Fdetail.html#key={guide.EXAMPLE}&method=T%2Bown-single)"])
    return out
