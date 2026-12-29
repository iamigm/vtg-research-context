"""Korean report and appendix. Numbers come only from the exported cohort."""
from analysis import *
from plots import make
REL=os.path.relpath(A,D)
def tab(head,body):
    rows=[head,['---']*len(head),*list(body)]
    assert all(len(r)==len(head) for r in rows)
    return '\n'.join('| '+' | '.join(str(v) for v in row)+' |' for row in rows)
def f(v):return f'{v:.4f}'
def pp(v):return f'{v:+.2f}'
def picture(key,caption):
    return f'![{caption}]({REL}/figures/{key}.png)'
def sample_link(k,m):
    return f'[{k}](../../viewer.html?view=pilot%2F900%2Fdetail.html#key={k}&method={m.replace("+","%2B")})'
def fulltable(group):
    mm=group['methods'];b=mm[BASE]
    def row(m):
        v=mm[m]
        return [m,v['n'],f(v['mIoU']),pp(100*(v['mIoU']-b['mIoU'])),*[f"{v[k]:.2f} ({pp(v[k]-b[k])})" for k in ['R03','R05','R07']],
                v.get('parse_failures','—'),v.get('missing_eos','—'),v.get('readable_without_eos','—'),v.get('invalid','—')]
    return tab(['조건','query','mIoU','Δ pp','R@0.3 % (Δ pp)','R@0.5 % (Δ pp)','R@0.7 % (Δ pp)','파싱 실패','미종료','미종료 중 채점','무효 합계'],[row(m) for m in [SAVED,*METHODS]])
def overview(rows,rec,s,comparisons,vals):
    groups=s['groups'];all_=groups['all'];mm=all_['methods'];rr=all_['rules'];n=len(rows);base=mm[BASE]['mIoU'];ac=s['A_check']
    main=comparisons['primary'];p1,p2,p3=main[:3]
    paragraphs=['# Pointwise integration · Zero-shot · pilot 900 query',
        '문장에 적힌 사건이 영상의 어느 구간에서 일어나는지 Qwen3-VL-8B-Instruct에 물었다. 영상만 보고 답하는 A와, 64개 시점의 메모를 함께 읽는 V, 영상 없이 길이와 메모만 읽는 T를 비교했다. 같은 메모에서 연속한 시점의 점수 합이 가장 큰 구간을 택하는 1차 규칙 R1도 평가했다.',
        f"세 데이터셋에서 각 300개씩 고정한 {n:,} query와 고유 영상 {all_['videos']:,}개를 썼다. V 10조건과 T 9조건을 합쳐 {s['answers']:,}개 응답을 채점했다. 구간이 무효인 응답도 0점으로 분모에 포함했다.",
        f"영상만 본 A의 mIoU는 {f(base)}였다. 같은 모델이 한 장씩 보고 판단한 메모를 넣으면 {f(mm[PRIMARY[0]]['mIoU'])}로 {pp(p1['delta_pp'])} pp, 정답에서 만든 메모는 {f(mm[PRIMARY[1]]['mIoU'])}로 {pp(p2['delta_pp'])} pp, 가짜 메모는 {f(mm[PRIMARY[2]]['mIoU'])}로 {pp(p3['delta_pp'])} pp 차이가 났다.",
        '## 무엇을 어떻게 셌나',
        '정답 구간(GT)과 예측의 시간 교집합 길이를 합집합 길이로 나눈 값이 tIoU다. mIoU는 query별 tIoU 평균(0–1), R@τ는 반올림 전 tIoU가 τ 이상인 query 수를 전체 query 수로 나눈 백분율이다. 값이 높을수록 GT와 잘 맞는다. Δ는 비교 조건에서 기준을 뺀 차이이며 mIoU 차이는 100을 곱해 pp로 쓴다.',
        'truth는 GT의 시점별 정답, own-single은 한 장씩 보여 준 1차 답, own-B는 영상 전체와 시각을 보여 준 1차 답이다. own-single-prob는 한 장씩 본 모델의 yes 확률이다. decoy는 GT와 길이가 같고 겹침을 최소화한 가짜 구간이다. flip은 truth의 각 라벨을 지정 확률로 뒤집는다.',
        '## 사전 지정한 세 비교에서 차이는 얼마나 컸나',
        f"기준 A는 재실행 V+none이다. 저장 Greedy의 원본 mIoU는 {f(ac['stored'])}이며 재실행 차이는 {pp(ac['delta_pp'])} pp다. 두 답의 유효 구간이 다른 query는 {ac['changed_intervals']:,}/{n:,}개다. "+('**경고** 1.0 pp 차이를 넘었다.' if ac['warning'] else '절대 차이는 경고 기준 1.0 pp 이내다.'),
        tab(['비교','V 조건','기준','Δ mIoU (pp)','대응 95% 구간 (pp)'],
            [[d['test'],d['method'],d['baseline'],pp(d['delta_pp']),f"{pp(d['lower_pp'])} ~ {pp(d['upper_pp'])}"] for d in main]),
        '고유 영상을 복원 추출하고 같은 영상에 속한 query와 두 방법의 답을 함께 유지했다. seed 42의 10,000회 차이 분포에서 2.5·97.5 백분위수를 사용했다. 각 구간은 개별 비교의 불확실성을 나타낸다. 다중비교 보정은 하지 않았다. 아래는 보조 분석이다.',
        '## 전체 조건의 성능은 어땠나',
        '아래 Δ는 재실행 A 대비다. 파싱 실패는 A의 파서가 시각 두 개를 읽지 못한 경우다. 종료 token(EOS)이 없어도 0 ≤ 시작 < 끝인 유한한 구간을 읽으면 채점했다. 무효 합계에는 파싱 실패와 이 조건을 만족하지 않는 구간을 센다. 저장 기준의 오류 항목은 재생성 집계에서 제외했다.',
        fulltable(all_),picture('conditions','메모별 V, T, R1의 mIoU 및 재실행 A'),
        f"정확한 메모에서 R1은 {f(rr['truth']['mIoU'])}, V는 {f(mm['V+truth']['mIoU'])}, T는 {f(mm['T+truth']['mIoU'])}다. V와 R1 사이에는 {pp(100*(mm['V+truth']['mIoU']-rr['truth']['mIoU']))} pp 차이가 있다. truth는 GT에서 만든 진단용 메모라 실제 배포 시의 성능으로 볼 수 없다.",
        '## 같은 메모에서 영상과 규칙은 어떤 차이를 만들었나',
        '모델↔R1은 두 예측 구간 사이의 tIoU 평균이다. 어느 한쪽에라도 유효한 구간이 없으면 0점이다. 높으면 두 답이 비슷하다는 뜻이며 모델이 실제로 같은 계산을 했다는 증거는 아니다. V−T에는 영상 유무와 질문 문구가 함께 바뀐 효과가 담긴다.',
        tab(['메모','R1 mIoU','R1 없음','V↔R1','T↔R1','V−T (pp)'],
            [[c,f(rr[c]['mIoU']),rr[c]['missing'],f(mm['V+'+c]['model_rule_iou']),f(mm['T+'+c]['model_rule_iou']),pp(all_['V_minus_T'][c]['delta_pp'])] for c in LABELS]),
        '## 가짜 구간을 얼마나 따랐나',
        f"GT와 decoy가 겹치는 query는 {sum(iou(q['gt'],q['decoy'])>1e-12 for q in rows)}/{n}개다. 이 때문에 가짜 구간과의 일치도 일부는 GT와의 겹침에서도 생긴다.",
        tab(['입력','GT 대비 평균 tIoU','가짜 구간 대비 평균 tIoU','가짜−GT (pp)'],
            [[m,f(mm[m]['mIoU']),f(mm[m]['iou_decoy']),pp(100*(mm[m]['iou_decoy']-mm[m]['mIoU']))] for m in ('V+decoy','T+decoy')]),
        picture('decoy','두 입력 방식에서 모델과 GT 및 가짜 구간의 평균 tIoU'),
        f"가짜 구간과의 평균 tIoU는 V에서 {f(mm['V+decoy']['iou_decoy'])}, T에서 {f(mm['T+decoy']['iou_decoy'])}다. 같은 메모를 줬을 때 두 입력 방식의 차이는 {pp(100*(mm['V+decoy']['iou_decoy']-mm['T+decoy']['iou_decoy']))} pp다.",
        '## 메모 오류가 어느 정도일 때 A와 만났나',
        picture('flip_curve','지정 반전 확률에 따른 mIoU와 실제 메모의 오류율 위치'),
        '선의 가로축은 지정 반전 확률이다. 마름모와 삼각형은 실제 라벨 오류율을 사용한다. 오류율은 64개 시점에서 truth와 다른 답의 총수 ÷ 전체 시점 수이며 unclear도 오류로 센다. 실제 메모의 오류는 독립 반전과 양상이 다를 수 있다.',
        tab(['조건','실제 오류율 (%)','라벨 정확도 (%)','V mIoU','T mIoU','R1 mIoU'],
            [[c,f"{s['flip']['actual_error_pct'][c]:.2f}",f"{100-s['flip']['actual_error_pct'][c]:.2f}",f(mm['V+'+c]['mIoU']),f(mm['T+'+c]['mIoU']),f(rr[c]['mIoU'])] for c in [*FLIPS,'own-single','own-B']])]
    def crossing(m):
        x=s['flip']['intersections'][BASE][m]
        return ', '.join(f'{v:.2f}% (기대 정확도 {100-v:.2f}%)' for v in x) if x else '0–40%에서 교점 없음'
    paragraphs+=['인접한 두 측정값 사이를 직선으로 이은 근사치다. 교점은 실제 메모에 요구되는 보편적인 정확도 기준으로 해석할 수 없다.',
        tab(['방법','A와 만나는 반전 확률','A를 넘은 지정 확률'],[[m,crossing(m),', '.join(str(p)+'%' for p,v in zip(s['flip']['x_percent'],s['flip']['series'][m]) if v>base) or '없음'] for m in ['V','T','R1']]),
        '## 같은 평균 속에 개선과 악화가 얼마나 섞여 있나',
        '각 query의 tIoU가 A보다 0.05 이상 높거나 낮은 횟수를 센다. 가운데 열은 절대 차이 0.05 미만이며 정확한 동률도 포함한다. 표준편차는 query 간 분산의 제곱근이며 평균의 오차가 아니다.',
        tab(['조건','+5 pp 이상','±5 pp 미만','−5 pp 이하','정확한 동률','표준편차','25·50·75 백분위수'],
            [[m,*[mm[m]['comparisons'][BASE][v] for v in ('up_5pp','within_5pp','down_5pp','ties')],f(mm[m]['sd']),' / '.join(f(x) for x in mm[m]['quartiles'])] for m in METHODS]),
        '## 개별 답은 어떻게 달라졌나',
        '아래 사례는 결과를 확인한 뒤 변화가 가장 큰 query를 골라 본 사후 분석이다. 사례의 크기를 전체 효과로 해석하지 않는다. 링크를 열면 원본 영상, 메모, 원문 답을 대조할 수 있다.']
    for typ,desc in [('gain','V+own-single과 A의 차이가 가장 큰 사례'),('loss','V+own-single과 A의 차이가 가장 작은 사례'),('decoy','가짜 구간과 GT에 대한 V+decoy 일치도 차이가 가장 큰 사례')]:
        k=s['examples'][typ];idx=next(i for i,q in enumerate(rows) if q['sample_key']==k);m=PRIMARY[2 if typ=='decoy' else 0]
        paragraphs.extend([f"### {desc}",sample_link(k,m)+f" · {rows[idx]['query']}",
             f"이 query에서 A의 tIoU는 {f(vals[BASE][idx])}, {m}의 tIoU는 {f(vals[m][idx])}다. "+
             (f"가짜 구간과의 tIoU는 {f(rec[m][idx]['iou_decoy'])}다." if typ=='decoy' else f"차이는 {pp((vals[m][idx]-vals[BASE][idx])*100)} pp다."),
             picture('timeline_'+typ,desc)])
    paragraphs+=['## 데이터셋별로 같은 결과가 나왔나']
    for ds in DATASETS:
        if ds not in groups:continue
        g=groups[ds];m=g['methods']
        paragraphs.extend([f"### {DATASET_LABEL[ds]} · {g['n']} query · 고유 영상 {g['videos']}개",
             '재실행 A 대비 mIoU 차이는 '+', '.join(f"{key} {pp(m[key]['comparisons'][BASE]['delta_pp'])} pp" for key in PRIMARY)+'다.',fulltable(g)])
    paragraphs+=['## 해석 범위와 원자료',
        '고정 pilot은 길이와 GT 비율을 고려해 구성한 진단 표본이다. 전체 benchmark의 무작위 평균으로 일반화할 수 없다. A의 파서는 명시한 구간을 우선하고 없으면 앞의 시각 두 개를 쓴다. 설명문 속 숫자가 구간으로 처리될 수 있어 미종료 응답도 원문과 함께 확인해야 한다. 주 비교 세 가지는 모두 V 단건으로 계산했다. T는 실행 중간부터 배치로 생성해 V와 T의 차이에 연산 방식의 영향도 섞일 수 있다. 보조·사후 비교에 유의성 판단을 추가하지 않았다.',
        '[부록](APPENDIX.md)에서 계산 비용, 검증, 고정 부분집합과 길이별 수치를 볼 수 있다. [설계](SPEC.md)와 [판단 기록](DEVIATIONS.md)에 입력과 예외 처리를 적었다.',
        f'[query별 답과 점수]({REL}/analyses/answer_table.csv.gz) · [조건별 집계]({REL}/analyses/summary.json) · [대응 비교]({REL}/analyses/comparisons.json) · [계산 비용]({REL}/compute_cost/summary.json)']
    return '\n\n'.join(paragraphs)+'\n'
def strata(rows,values):
    length=np.array([q['duration'] for q in rows]);ratios=np.array([(q['gt'][1]-q['gt'][0])/q['duration'] for q in rows])
    di=np.digitize(length,[30,60,120,180]);ri=np.digitize(ratios,[.05,.10,.20,.40])
    dl=['0–30','30–60','60–120','120–180','180 이상'];rl=['0–5','5–10','10–20','20–40','40 이상']
    groups=[('전체',np.ones(len(rows),bool)),*[(label+'초',di==i) for i,label in enumerate(dl)]]
    cols=[('전체',np.ones(len(rows),bool)),*[(label+'%',ri==j) for j,label in enumerate(rl)]]
    masks=[[(name,d&r) for name,r in cols] for _,d in groups]
    out=['## 영상 길이와 GT 길이 비율별 차이',
         '각 방법에서 행은 영상 길이(초), 열은 GT 길이 ÷ 영상 길이(%)다. 구간은 하한을 포함하고 상한은 제외한다. 각 칸은 지표값과 query 수 n을 함께 쓴다. n이 10 미만이면 별표를 붙이고 빈 칸은 — (0)으로 표시한다. 분할이 작을수록 해석에 주의한다.']
    for key in [SAVED,*METHODS]:
        v=values[key];out+=['### '+key]
        for metric,arr in [('mIoU',v),*[(f'R@{t} (%)',100*(v>=t)) for t in THRESH]]:
            def fmt(mask):
                n=int(mask.sum())
                if not n:return '— (0)'
                return (f'{arr[mask].mean():.4f}' if metric=='mIoU' else f'{arr[mask].mean():.2f}')+f" ({n}{'*' if n<10 else ''})"
            out+=[f'**{metric} · 값 (n)**',tab(['길이 / 비율',*[x for x,_ in cols]],[[label,*[fmt(mask) for _,mask in masks[i]]] for i,(label,_) in enumerate(groups)])]
    return out
def appendix(rows,s,vals,cost,smoke,chk):
    mm=s['groups']['all']['methods'];peaks=cost['peaks'];inp=cost['sampling'];ct=cost['methods']
    def rng_text(k):
        v=inp[k];return f"{v['mean']:.2f} (범위 {v['min']:.2f}–{v['max']:.2f})"
    total=sum(v['input_tokens'] for v in ct.values());computed=round(sum(v['computed_input_tokens'] for v in ct.values()))
    rc=read(VALID/'rescoring.json')
    check=read(VALID/'cuda_graph.json')['rows']
    before=sum(r['old_seconds'] for r in check)
    after=sum(r['including_capture'] for r in check)
    matched=sum(r['exact_tokens'] and r['exact_text'] for r in check)
    impact=read(VALID/'batch_impact.json')['all']
    divergence=read(VALID/'batch_divergence.json')
    mixed=sum(n for m,x in ct.items() if m.startswith('T+') for b,n in x['batch_sizes'].items() if int(b)>1)
    paras=['# Pointwise integration · pilot 900 query · 부록',
        '[본문](REPORT.md)에 전체와 데이터셋별 주 지표가 있다. 이 부록의 비용은 같은 실행의 기록이다.',
        '## 검증과 비용',
        f"smoke {smoke['attempt']}회차에서 {smoke['parsed']}/380개를 파싱했다. 종료를 요구했을 때 유효한 답은 {smoke['valid']}/380개였고, 미종료 구간도 채점하면 {rc['smoke_valid']}/380개다. 배치와 단건의 구간 차이는 최초 {chk['different']}/50개, 변경 후 {rc['batch_different']}/50개다. 둘 다 2%를 넘어 처음에는 단건으로 실행했다. 이후 사용자 지시에 따라 이 기준을 진단용으로만 유지하고 남은 T를 최대 72개씩 처리했다. V는 단건을 유지했다.",
        f"**사후 분석 · 배치와 단건이 달라진 경로** 20 query에서 고른 50쌍은 입력 token hash가 모두 같았다. batch 8과 단건의 전체 출력이 같았던 쌍은 {divergence['identical_tokens']}/50개였다. V 3쌍은 시각을 쓰는 도중 숫자가 처음 달라졌고 T 12쌍은 설명의 단어·문장 부호·공백에서 갈렸다. 그중 최종 구간까지 달라진 경우는 V 3쌍과 T 5쌍이다. [첫 분기 token]({REL}/validation/batch_divergence.json)",
        f"배치 크기에 따라 GPU 연산의 순서와 반올림 결과가 달라지면 greedy에서 선택하는 token이 바뀔 수 있다. 그 다음에는 서로 다른 문맥이 들어간다. 최초 분기 시점의 후보별 점수는 기록하지 않아 원인을 확정할 수 없다. 검증 50쌍의 mIoU는 배치 {impact['batch_miou']:.4f}, 단건 {impact['single_miou']:.4f}였다. 이는 작은 검증 표본의 수치이며 새 T 배치의 효과를 추정한 값으로 볼 수 없다. [구간별 차이]({REL}/validation/batch_impact.json)",
        f"T에서 배치로 생성한 응답은 {mixed:,}개다. 실제 batch 크기와 decoder는 CSV 각 행에 남겼다. 질의 순서에 따라 실행 방식이 다르므로 V와 T의 차이에는 계산 경로의 영향도 섞일 수 있다.",
        f"실행 도중 사용자가 지정한 채점 기준을 원문 전체에 적용했다. 이전 체크포인트에서 새로 채점한 미종료 구간은 {rc['restored_prechange']:,}개다. [채점 정의]({REL}/metadata/scoring.json)와 [재채점 검산]({REL}/validation/rescoring.json)에 기록했다.",
        f"사후 실행 검증으로 같은 50개 입력(V 20개, T 30개)을 CUDA Graph로 재생성했다. 출력 token과 원문은 {matched}/50개가 일치했다. 영상 공통 처리를 제외한 생성 시간 합계는 기존 {before:.1f}초, graph 준비를 포함해 {after:.1f}초였다. 기존 실행과 GPU를 동시에 사용한 검증이므로 전체 실행의 배속으로 환산할 수 없다. [개별 측정]({REL}/validation/cuda_graph.json)",
        f"추론 종료까지 {cost['elapsed_until_inference']/60:.1f}분이 걸렸다. GPU 메모리 최고치는 할당 {peaks['peak_allocated_bytes']/2**30:.2f} GiB, 예약 {peaks['peak_reserved_bytes']/2**30:.2f} GiB였다. 평가 응답의 논리 입력은 {total:,} token, prefix를 한 번씩 센 입력은 {computed:,} token으로 {(1-computed/total)*100:.2f}% 줄었다. 검증용 추가 응답은 이 입력 합계에서 제외했다.",
        'forward 시간은 GPU를 호출 전후 동기화해 재었다. 한 묶음의 시간을 행 수로 나누고 영상 prefix 시간은 공유한 V 응답에 나누어 배정했다. 입력 token은 생성 직전 길이이며 visual token을 포함한다. 출력 token은 EOS가 생성됐을 때 그 token도 센다. main은 최초 단건, accelerated는 CUDA Graph 단건, text_batch는 T 묶음이다. 같은 길이의 입력끼리 prompt를 처리한 뒤 서로 다른 길이도 각자 위치를 유지하며 다음 token을 계산한다. EOS 이후 묶음 내 대기 비용까지 배분한다. CUDA Graph 준비와 검증 시간은 개별 응답의 forward 시간과 별도로 기록한다.',
        tab(['방법','입력 token','visual token','출력 token','forward (초)'],[[k,f"{v['input_tokens']:,}",f"{v['visual_tokens']:,}",f"{v['output_tokens']:,}",f"{v['forward_seconds']:.2f}"] for k,v in ct.items()]),
        '아래는 실제로 진행한 각 단계의 합이다. 검증 응답을 재사용했다면 해당 계산은 smoke에만 기록된다. 언어 모델 시간은 전체 forward 시간에서 vision encoder 시간을 뺀 값이다. 검증·저장과 Python 처리 등으로 wall time과 차이가 난다.',
        tab(['단계','영상 준비 (초)','전처리 (초)','GPU 전송 (초)','vision (초)','언어 모델 (초)','OOM 재시도'],
            [[k,*[f"{v.get(x,0):.2f}" for x in ['load_seconds','preprocess_seconds','transfer_seconds','vision_seconds']],
              f"{v.get('forward_seconds',0)-v.get('vision_seconds',0):.2f}",v.get('oom_retry',0)] for k,v in cost['stages'].items() if k!='load']),
        f"원본 FPS의 query별 평균은 {rng_text('source_fps')}다. 목표 2 FPS에서 중복을 제거한 실제 frame 수 ÷ D는 {rng_text('unique_fps')} FPS, 병합용 반복까지 포함한 입력 frame 수 ÷ D는 {rng_text('packed_fps')} FPS였다. query당 고유 frame은 {rng_text('frames')}장, 2장씩 묶기 위해 마지막 frame을 반복한 횟수는 총 {inp['padding']:,}회다. 추가 관측은 없다. 프레임 면적은 {rng_text('area')}픽셀이며 visual token 수는 {rng_text('visual')}개다.",
        '## 저장 Greedy 대비 변화',
        tab(['조건','Δ mIoU (pp)','+5 pp 이상','±5 pp 미만','−5 pp 이하','동률'],
            [[m,pp(mm[m]['comparisons'][SAVED]['delta_pp']),*[mm[m]['comparisons'][SAVED][k] for k in ['up_5pp','within_5pp','down_5pp','ties']]] for m in METHODS]),
        '## 고정 부분집합 비교','아래는 동일한 순서의 앞부분을 참조한 보조 집계다. 서로 겹치므로 독립 표본으로 합산할 수 없다. Δ는 같은 범위의 V+none 대비다.']
    for n in [300,600]:
        key=f'pilot{n}'
        if key in s['groups']:paras.extend([f'### pilot {n} query',fulltable(s['groups'][key])])
    paras.extend(strata(rows,vals))
    paras+=['## 재현과 검증 기록',
        f"seed, 입력과 조건은 [설정]({REL}/metadata/config.json), 고정 순서와 hash는 [manifest]({REL}/metadata/manifest.json)에 있다. [단건 검증]({REL}/validation/batch_single.json)과 [재실행 비교]({REL}/validation/A_check.json), [CSV 재검산]({REL}/validation/answer_audit.json)을 연결했다.",
        '실행 디렉터리의 code/start.sh가 진입점이다. 중단 후 같은 진입점으로 재시작하면 완료된 조건과 query를 검증하고 건너뛴다. 메모 원문은 notes 아래 조건 이름과 sample_key별 UTF-8 텍스트로 보존한다. 조건별 입력 기록에는 source PTS, 실제 frame ID, 해상도와 입력 hash를 남긴다.']
    return '\n\n'.join(paras)+'\n'
def render(rows,rec,s,comp,vals,cost):
    checks=make(rows,rec,s,A/'figures');write(VALID/'figures.json',checks)
    smoke=read(VALID/f"smoke_{cost['inference']['smoke_attempt']}.json");chk=read(VALID/'batch_single.json')
    text=overview(rows,rec,s,comp,vals)
    extra=appendix(rows,s,vals,cost,smoke,chk)
    for m in METHODS:assert m in text
    for d in comp['primary']:assert pp(d['delta_pp']) in text
    atomic(D/'APPENDIX.md',extra)
    deviations=(D/'DEVIATIONS.md').read_text().split('\n## 자동 판정 기록')[0]
    atomic(D/'DEVIATIONS.md',deviations.rstrip()+f"\n\n## 자동 판정 기록\n\nsmoke 통과 회차는 {smoke['attempt']}회차다. 수정 채점에서 단건과 달랐던 구간은 {read(VALID/'rescoring.json')['batch_different']}/50개였다. 실제 최대 batch 크기는 V {cost['max_batch_by_mode']['V']}, T {cost['max_batch_by_mode']['T']}이다. "+('저장 기준 대비 1.0 pp 경고가 발생했다.' if s['warnings'] else '저장 기준 대비 1.0 pp 경고는 없었다.')+'\n')
    atomic(D/'REPORT.md',text)
def test_render(rows,rec,s,c,vals,p):
    text=overview(rows,rec,s,c,vals)
    assert all(m in text for m in METHODS)
    assert len(strata(rows,vals))>100

