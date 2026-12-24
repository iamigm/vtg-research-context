"""A reproducible Korean report; no GPU imports or generation."""
from collections import Counter
from functools import lru_cache
from urllib.parse import urlencode
import math
import numpy as np
from confidence_text import table
from .core import RUN,OUT,META,VALID,NAME,RUN_ID,REV,ARM,write
from .metrics import SIZES,EXPECTED,optional,shared

FIGURES=RUN/'figures'
def fmt(x):return f'{x:.2f}'
def part(a,b):return f'{a}/{b} ({100*a/b:.1f}%)' if b else '해당 없음'
def link(p,label):return f'[{label}]({shared.href(p,OUT)})'
def example(r):
    return '['+r['video_id']+'](detail.html#'+urlencode(dict(split=r['split'],epoch=r['epoch'],sample=r['sample_key'],rollout=r['route']))+')'
def quant(values):
    values=[x for x in values if x is not None and math.isfinite(x)]
    if not values:return '해당 없음'
    return ' / '.join(format(v,'.4g') for v in np.quantile(values,[.1,.5,.9]))

def status(data):
    progress=optional(META/'progress.json')
    failed=(META/'failed.json').exists()
    smoke=(VALID/'smoke.json').exists()
    env=optional(META/'environment.json')
    phase='평가 완료' if data['final'] else '중단' if failed else '실행 중' if smoke or data['steps'] else '실행 전 검증'
    text=[str(env.get('gpu','H200 1장 예정')),f"optimizer step {len(data['steps'])}/192"]
    labels={'source verification passed':'분할·가중치 검증 통과','Train-only smoke profile':'Train 예제로 메모리 측정 중',
        'smoke profile measured':'메모리 측정 완료','CPU rewards and presentation verified':'CPU 보상·화면 검증 통과',
        'starting':'가중치 로딩 중','model ready':'가중치 로딩 완료','Train smoke passed':'Train smoke 통과',
        'greedy evaluation start':'greedy 평가 준비','greedy evaluation':'greedy 평가 중',
        'greedy evaluation verified':'greedy 평가 검증 완료','optimizer update committed':'optimizer 상태 저장 완료',
        'training arm ready':'학습 상태 확인 완료','all Val selections frozen':'Val 선택 확정','Test verified':'Test 평가 검증 완료',
        'training complete':'학습 완료','training evaluation and publication complete':'평가·보고서 검증 완료'}
    if progress.get('event'):text.append(labels.get(progress['event'],progress['event']))
    if env.get('pid') and not data['final'] and not failed:text.append('worker PID '+str(env['pid']))
    for k in ('epoch','split','done','total','batch','peak_gib'):
        if k in progress:
            title={'epoch':'epoch','split':'분할','done':'완료','total':'전체','batch':'batch','peak_gib':'최대 할당 GiB'}[k]
            text.append(title+' '+str(round(progress[k],2) if isinstance(progress[k],float) else progress[k]))
    f=RUN/'logs/gpu.csv'
    if f.is_file():
        with f.open('rb') as fp:
            fp.seek(max(0,f.stat().st_size-1024))
            lines=fp.read().decode(errors='replace').splitlines()
        for line in reversed(lines):
            c=[x.strip() for x in line.split(',')]
            if len(c)>=5 and all(z.isdecimal() for z in [c[1],c[3],c[4]]):
                text.append(f"GPU {c[1]}% · {c[3]}/{c[4]} MiB");break
    if progress.get('at'):text.append(progress['at'][:19].replace('T',' ')+' KST')
    return dict(phase=phase,text=' · '.join(text),smoke=smoke)

@lru_cache(8)
def plot_val(zero,single,points):
    from image_reasoning.report_figures import chart,axes,save,legend
    FIGURES.mkdir(parents=True,exist_ok=True)
    fig=chart(5.8,'학습 전후에 Val 점수는 어떻게 바뀌었나?',
        '96개를 모두 평가한 시점만 표시합니다. 높은 값일수록 정답과 더 많이 겹칩니다.',96,'Val')
    fig.texts[1].set_text('Cha-TimeLens  /  Val  /  96 query')
    ax=axes(fig,[.105,.264,.85,.48],'완료한 epoch 수 (0은 학습 전)','평균 tIoU × 100 (점)')
    ax.set_xticks(range(4));ax.set_xlim(-.13,3.13)
    ax.axhline(zero,color='#716578',linestyle='--',label='Zero-shot · 2 FPS')
    ax.axhline(single,color='#00756b',linestyle=':',lw=2,label='기존 Single')
    x,y=zip(*points)
    ax.plot(x,y,color='#18599a',marker='o',lw=2,label='BeliefUpdate · greedy')
    vals=[*y,zero,single]
    ax.set_ylim(max(0,min(vals)-1),min(100,max(vals)+1))
    legend(fig,ax,3);save(FIGURES,fig,'val')

def scope_report(data,scope):
    name=scope.title();n=SIZES[scope]
    lines=[f'## {name} {n}개에서 어느 방법이 사건 구간을 더 잘 찾았나?']
    rows=[r for r in data['summary'] if r['split']==scope]
    if not rows:return lines+['Val에서 가중치를 확정하기 전까지 Test를 열지 않습니다. 기존 Zero-shot과 Single도 이 절에서 함께 공개합니다.']
    mine=[r for r in rows if 'epoch' in r]
    lines.append('Zero-shot과 기존 Single은 같은 고정 분할의 결과를 재사용했습니다. 아래 학습 전과 epoch 행은 BeliefUpdate입니다. 진행 중인 행에서는 평가를 마친 query만 세며, 마지막 두 열은 같은 query에서 각 기준을 뺀 mIoU 차이입니다.')
    body=[]
    for r in rows:
        diffs=[f"{r[k]:+.2f}" for k in ('vs_zero','vs_single')] if 'epoch' in r else ['—','—']
        rates=[f"{r[k]:.2f} ({r['count_'+k]})" for k in ('r03','r05','r07')]
        body.append([r['method'],f"{r['n']}/{n}",fmt(r['miou']),*rates,*diffs])
    lines.append(table(['방법','query','mIoU','R@0.3','R@0.5','R@0.7','Δ Zero-shot','Δ Single'],body))
    lines.append('mIoU는 100점 만점입니다. R은 % 단위이며 괄호 안에 성공한 query 수를 표시했습니다. 두 차이는 점 단위입니다.')
    if not mine:
        lines.append('새 방법의 첫 평가 배치를 기다리고 있습니다. 기존 두 행만으로 학습 효과를 판단할 수 없습니다.')
        return lines
    latest=mine[-1]
    if scope=='val':
        points=tuple((r['epoch'],r['miou']) for r in mine if r['n']==n)
        if points:
            plot_val(rows[0]['miou'],rows[1]['miou'],points)
            lines.extend(['!'+link(FIGURES/'val.png','Val 학습 곡선'),link(FIGURES/'val.pdf','그림 PDF')])
            lines.append(f"학습 전의 새 대화 형식은 Zero-shot 대비 {points[0][1]-rows[0]['miou']:+.2f}점입니다. "+
                         (f"가장 최근 완료한 epoch {points[-1][0]}은 같은 형식의 학습 전보다 {points[-1][1]-points[0][1]:+.2f}점입니다." if len(points)>1 else '학습 효과는 첫 epoch 평가가 끝나면 비교합니다.'))
    if latest['n']<n:
        lines.append(f"현재 {latest['method']} 행은 먼저 끝난 {latest['n']}개 영상으로 계산했습니다. 같은 {latest['n']}개에서 Zero-shot은 {latest['miou']-latest['vs_zero']:.2f}점, Single은 {latest['miou']-latest['vs_single']:.2f}점입니다. 짧은 영상부터 평가하므로 현재의 차이가 분할 전체에서도 유지될지는 아직 알 수 없습니다.")
    else:
        lines.append(f"같은 {n}개 영상에서 {latest['method']}의 mIoU는 Zero-shot보다 {latest['vs_zero']:+.2f}점, 기존 Single보다 {latest['vs_single']:+.2f}점 차이가 났습니다. 이 평균 차이는 영상별로 얼마나 자주 개선됐는지와 구분해 읽어야 합니다.")
    lines.append('### 처음 틀린 답을 고치고 맞았던 답을 지켰나?')
    lines.append('교정은 첫 tIoU가 0.5 미만인 query 중 최종 0.5 이상이 된 비율입니다. 훼손은 첫 tIoU가 0.5 이상인 query 중 최종 0.5 미만이 된 비율입니다. 재훼손의 분모는 첫 오답을 1회 또는 2회에 교정한 query이며, 분자는 그중 최종 오답 수입니다.')
    lines.append(table(['학습 시점','교정','훼손','중간 교정 후 재훼손','상승 / 동률 / 하락','파싱 실패'],
        [[r['method'],part(r['corrected'],r['wrong']),part(r['damaged'],r['correct']),part(r['relapsed'],r['recovered']) if 'recovered' in r else '기록 없음',
          f"{r['up']} / {r['same']} / {r['down']}",r['failed']] for r in rows if 'corrected' in r]))
    latest_rows=[r for r in data['samples'] if r['split']==scope and r['epoch']==latest['epoch']]
    for label,key in [('가장 크게 상승한',max),('가장 크게 하락한',min)]:
        x=key(latest_rows,key=lambda r:r['iou']-r['initial'])
        if (x['iou']>x['initial'] if key==max else x['iou']<x['initial']):
            lines.append(f"{name} {latest['method']}에서 {label} 사례는 {example(x)}입니다. 첫 예측부터 3회까지 tIoU는 "+' → '.join(f'{v:.3f}' for v in x['scores'])+'입니다.')
    return lines+observations(latest_rows,name+' '+latest['method'])

def observations(rows,name):
    if not rows:return []
    lines=[f'### {name}에서 무엇을 보고 판단을 바꿨나?']
    out=[]
    for i in range(3):
        turns=[r['turns'][i] for r in rows]
        a=Counter(x['answer'] for x in turns)
        d=Counter(x['decision'] for x in turns)
        out.append([i+1,len(turns),f"{a['yes']} / {a['no']} / {a['unclear']} / {a['other']}",part(a['unclear'],len(turns)),
                    f"{d['keep']} / {d['revise']} / {d['defer']} / {d['other']}",part(sum(x['changed'] for x in turns),len(turns))])
    lines.append(table(['회차','응답','예 / 아니오 / 판별불가 / 기타','판별불가','유지 / 수정 / 보류 / 기타','구간 변화'],out))
    valid=sum(r['valid_images'] for r in rows)
    lines.append('기타는 정해진 답변이나 판단으로 분류되지 않은 출력입니다. 구간 변화는 직전 예측 구간과 달라진 응답 수입니다. '+
        f"세 차례의 요청 {3*len(rows)}건 중 실제 프레임은 {valid}장입니다. 그중 GT 안에 든 프레임은 {part(sum(r['gt_images'] for r in rows),valid)}입니다. "+
        f"초기 입력에 있던 프레임은 {sum(r['reused'] for r in rows)}장, 같은 경로 안에서 다시 선택한 프레임은 {sum(r['repeated'] for r in rows)}장입니다.")
    complete=[r for r in rows if r['valid_images']==3]
    turns=[t for r in rows for t in r['turns']]
    lines.append('세 이미지를 모두 얻은 경로 중 같은 원본 프레임을 세 번 선택한 비율은 '+
                 part(sum(r['repeated']==2 for r in complete),len(complete))+'입니다. 이 경우 세 번의 관측으로 서로 다른 시점의 근거를 얻지는 못합니다.')
    lines.append('가설 출력에서 공통 전제와 의문, 두 해석의 네 항목을 모두 읽을 수 있던 비율은 '+
                 part(sum(t['g_complete'] for t in turns),len(turns))+'입니다. 두 해석의 문구가 대소문자와 앞뒤 공백을 제외하고 같은 경우는 '+
                 str(sum(t['g_same'] for t in turns))+'건입니다. 문구가 달라도 두 해석이 동시에 성립할 수 있습니다. '+
                 '시각을 쓰지 말라는 요청에도 숫자와 초 단위가 함께 나온 비율은 '+part(sum(t['g_time'] for t in turns),len(turns))+
                 '입니다. 특정 시점의 언급도 포함하므로 예측 구간을 그대로 반복한 비율로 볼 수 없습니다.')
    lines.append('실제 관측 위치(PTS ÷ 영상 길이)의 10 / 50 / 90 백분위수는 '+quant(v for r in rows for v in r['normalized_pts'])+
        '입니다. 목표 2 FPS인 초기 입력의 실제 FPS(장수 ÷ 길이)는 '+quant(r['input_fps'] for r in rows)+'이며 원본 FPS는 '+quant(r['source_fps'] for r in rows)+'입니다.')
    lines.append('초기 프레임 수의 10 / 50 / 90 백분위수는 '+quant(r['frame_count'] for r in rows)+'장입니다. 초기 영상의 visual token 수는 '+quant(r['visual_tokens'] for r in rows)+'개, 세 차례 추가 이미지의 합은 '+quant(r['image_tokens'] for r in rows)+'개입니다.')
    return lines

def training(data):
    steps=data['steps'];nodes=data['nodes'];c=data['candidates']
    lines=['## Train에서 어떤 분기가 학습 신호를 만들었나?']
    if not steps:return lines+['완료된 optimizer step이 없습니다. 첫 step이 저장되면 4개 query의 16개 경로와 공유 부모를 한 번씩 센 분기 통계를 표시합니다.']
    empty=sum(x['empty'] for x in c)
    no_signal=len({s['step'] for s in steps}-{v['step'] for v in nodes if v['advantage']})
    lines.append(f"완료한 {len(steps)} step 중 0이 아닌 advantage가 하나도 없는 step은 {no_signal}개입니다. 같은 기준으로 신호가 비어 있는 query는 {part(empty,len(c))}입니다. epoch을 반복한 query는 각각 한 번 셉니다.")
    rows=[]
    for turn in (1,2,3):
        for field,label in [('G','가설 EVPI'),('a','관측 EIG'),('B','판단 ΔtIoU')]:
            q=[x for x in nodes if x['turn']==turn and x['field']==field]
            if not q:continue
            ok=[x for x in q if x['advantage'] is not None]
            valid=[x for x in q if x['reward'] is not None]
            rows.append([turn,label,len(q),quant(x['reward'] for x in valid),part(len(ok),len(q)),
                         part(sum(x['advantage']==0 for x in ok),len(ok)),part(sum(x['advantage']!=0 for x in ok),len(q))])
    lines+=['분기별 보상의 10 / 50 / 90 백분위수입니다. 비교 가능 비율의 분자는 유효한 형제가 둘인 노드입니다. 동률은 그중 advantage가 0인 비율이며, 유효 신호는 전체 노드 중 0이 아닌 advantage 비율입니다. 평가 불가 항목은 0 보상과 구분했습니다.',
        table(['회차','보상','노드','P10 / 중앙값 / P90','비교 가능','동률','유효 신호'],rows)]
    lines.append('후보 수의 10 / 50 / 90 백분위수는 '+quant(x['count'] for x in c)+'개입니다. 종료 토큰을 포함한 후보별 전체 응답의 원래 확률을 합친 질량은 '+quant(x['mass'] for x in c)+
        '입니다. 구간을 가정할 때 가설의 불확실성이 얼마나 줄어드는지 나타내는 가중 JSD는 '+quant(x['jsd'] for x in nodes if x['field']=='G')+' bit입니다.')
    lines.extend(diagnostics(data))
    lines.append('이후 응답 통계는 경로별로 셉니다. 공유한 질문이나 사진은 이를 사용한 경로마다 나타나므로 서로 독립적인 관측 횟수로 해석할 수 없습니다.')
    return lines+observations([r for r in data['samples'] if r['split']=='train'],'Train 경로별 응답')

def publish(data,state):
    selection=data['selection']
    lines=['# '+NAME,
        'Qwen3-VL-8B-Instruct가 Cha-TimeLens 영상에서 문장에 맞는 사건의 시작과 끝을 찾습니다. 장면을 세 번 더 확인하며 판단을 유지·수정·보류하도록 학습하면, 처음 틀린 답을 더 많이 고치고 맞았던 답은 덜 훼손하는지 봅니다. 같은 영상의 Zero-shot, 기존 Single, 새 대화 형식의 학습 전후 결과를 비교합니다.',
        '**'+state['phase']+'** · '+state['text'],
        '고정 pilot의 Train 256개, Val 96개, Test 256개는 영상마다 query가 하나씩이며 서로 겹치지 않습니다. 평가에서는 모든 단계에서 greedy 한 경로만 생성합니다. 학습 전과 매 epoch의 Val mIoU 중 가장 높은 가중치를 고르고 동률이면 이른 시점을 채택합니다.',
        ('선택한 가중치는 '+('학습 전' if not selection[ARM]['epoch'] else 'epoch '+str(selection[ARM]['epoch']))+'입니다. 이 가중치로만 Test를 평가합니다.') if selection else '아직 가중치를 선택하지 않았습니다.',
        'tIoU는 예측과 정답 구간(GT)의 교집합 길이를 합집합 길이로 나눈 값입니다. 구간 해석 실패는 0으로 셉니다. mIoU는 query별 tIoU 평균에 100을 곱한 값입니다. R@τ는 반올림 전 tIoU가 τ 이상인 query 수를 전체 평가 수로 나눈 백분율입니다. 네 지표 모두 높을수록 좋습니다.']
    for scope in ('val','test'):lines.extend(scope_report(data,scope))
    lines.extend(training(data))
    lines+=['## 무엇을 학습하고 어떻게 재개하나?',
        '초기 영상은 목표 2 FPS로 입력하고 인접한 프레임 2장을 시간축으로 병합합니다. 세 차례 모두 기존 Single과 같은 visual token 예산으로 원본 이미지 한 장을 봅니다. 가설과 질문·시각, 판단은 같은 LoRA로 만들며 초기 구간, 이미지 답변과 각 회차의 구간은 동결 모델이 생성합니다.',
        'Train의 한 step에는 query 4개가 들어갑니다. 두 query는 가설 2개마다 관측을 2개 생성하고, 나머지 두 query는 관측 2개마다 같은 실제 답변을 읽고 판단을 2개 생성합니다. query당 최종 경로는 4개입니다. 분기 회차는 세 epoch에 걸쳐 한 번씩 돌아갑니다.',
        '공통 후보는 greedy와 첫 이탈 대안 최대 8개에서 유효하고 고유한 구간을 남겨 구성합니다. 종료까지 포함한 후보의 전체 로그 확률을 정규화한 p₀와 후보별 가설 확률 q를 곱해 J(y,i)를 만듭니다. 가설 보상 EVPI는 가설을 알 때 얻는 최적 기대 tIoU에서 현재 최적 기대 tIoU를 뺀 값입니다. 독립적인 8 FPS 검증에서 공통 전제와 한 가설이 지지되면 그대로 쓰고 명확한 반박이나 둘 다 아닌 경우는 0, 증거 부족이나 모순은 제외합니다.',
        '관측 보상 EIG는 J에 가설별 예상 답변 확률을 적용한 구간과 답변 간 상호정보량(bit)입니다. 가중 JSD는 구간과 가설 간 상호정보량을 보여주는 진단입니다. 판단 보상은 최종 tIoU에서 분기 전 tIoU를 뺀 값입니다. 각 노드의 advantage는 보상에서 같은 부모의 유효한 형제 평균을 뺀 값입니다. 분기 토큰에만 한 번씩 적용합니다.',
        'H200 1장 · BF16 · FlashAttention 2 · LoRA q_proj/v_proj, rank 8, alpha 16, dropout 0 · seed 42 · AdamW, 학습률 1e-5, β=(0.9, 0.999), ε=1e-8, weight decay 0, warmup 0 · gradient norm 상한 1 · clip 0.2 · KL 계수 0 · temperature 1, 전체 어휘에서 분기만 sampling · 3 epoch × 64 step.',
        'Train의 여러 경로에는 공통 구간이 있어 독립적인 표본으로 볼 수 없습니다. Val은 모델 선택에도 사용하므로 최종 성능 판단은 별도 Test를 기준으로 합니다.',
        runtime(data),
        f'실행 ID `{RUN_ID}` · revision `{REV}` · split SHA-256 `{EXPECTED}`',
        ' · '.join(link(p,label) for p,label in [(META/'run.json','실행 설정'),(VALID/'cpu.json','CPU 보상 검사'),(VALID/'smoke_view.json','Train 화면 검사'),(RUN/'logs/campaign.log','실행 로그'),(RUN/'logs/publisher.log','발행 로그'),(META/'environment.json','환경'),(VALID/'sources.json','분할과 모델 검증'),(VALID/'smoke.json','Train smoke 검증'),(META/'progress.json','진행 상태'),(RUN/'logs/gpu.csv','GPU 기록'),(META/'selection.json','선택 기록')] if p.is_file()),
        ' · '.join(link(p,p.stem+' CSV') for p in sorted((RUN/'metrics').glob('*.csv')))]
    write(OUT/'REPORT.md','\n\n'.join(x for x in lines if x)+'\n')

def runtime(data):
    status=optional(VALID/'smoke.json')
    steps=data['steps']
    lines=[]
    if status:
        lines.append(f"Train 예제로 검증한 초기 microbatch는 학습 {status['train_batch_size']}개, 평가 {status['eval_batch_size']}개입니다. GPU 메모리가 부족하면 microbatch만 줄이고 optimizer step당 query 4개는 유지합니다.")
        measurements=[]
        for row in status['performance']:
            if row.get('oom'):continue
            util=row.get('gpu_utilization_mean')
            measurements.append(['학습' if row['mode']=='train' else 'greedy',row['batch'],row['queries'],
                                 fmt(row['seconds']),fmt(row['peak_gib']),fmt(util) if util is not None else '미측정'])
        if measurements:lines.append(table(['Train smoke','batch','query','시간(초)','최대 할당(GiB)','평균 GPU 사용률(%)'],measurements))
    if steps:
        s=steps[-1]
        lines.append(f"가장 최근 저장한 optimizer step은 {s['step']}/192이며, gradient norm은 {s['grad_norm']:.6g}, 계산 시간은 {s['seconds']:.1f}초, 최대 GPU 할당량은 {s['peak_gib']:.2f} GiB입니다. 이 step의 유효 신호는 {s['active_nodes']}/24개이며 동률은 {s['tied']}개, 비교 제외는 {s['masked']}개입니다.")
    lines.append("중단 후에는 fine-tuning 폴더에서 `python3 _lib/belief_update/launch.py`로 재개합니다. 현재 실행과 GPU 사용 여부를 먼저 확인하며, 마지막 optimizer 상태와 저장된 평가 응답을 검증한 뒤 남은 항목만 이어갑니다.")
    return '\n\n'.join(lines)

def diagnostics(data):
    nodes=data['nodes'];candidates=data['candidates']
    rows=[]
    for i in (1,2,3):
        g=[x for x in nodes if x['turn']==i and x['field']=='G']
        c=[x for x in candidates if x['turn']==i]
        if not c:continue
        rows.append([i,len(c),quant(x['count'] for x in c),quant(x['mass'] for x in c),
                     quant(x['evpi'] for x in g),part(sum(x['reward'] is None for x in g),len(g))])
    lines=['관측 전 EVPI와 검증 후 가설 보상을 구분했습니다. EVPI가 높아도 8 FPS 검증에서 전제가 반박되거나 두 가설이 모두 맞지 않으면 보상은 0입니다.',
           table(['회차','분기 query','후보 수','원래 질량','검증 전 EVPI','가설 평가 불가'],rows)]
    g=[x for x in nodes if x['field']=='G']
    gates=Counter(x.get('reason') for x in g)
    lines.append(f"가설 노드 {len(g)}개 중 명백한 전제 반박은 {gates['refuted']}개, 두 가설 모두 해당하지 않은 경우는 {gates['neither']}개입니다. 증거 부족 {gates['insufficient_evidence']}개와 모순 {gates['contradictory']}개는 비교에서 제외했습니다. "+
                 '검증 영상의 실제 입력 FPS(10 / 50 / 90 백분위수)는 '+quant(x.get('verify_fps') for x in candidates)+'입니다.')
    lines.append(f"후보 부족으로 제외한 분기는 {part(sum(x.get('reason')=='insufficient_candidates' for x in candidates),len(candidates))}입니다. "+
                 f"같은 입력·출력이 반복된 노드는 {sum(x.get('comparison') in ('duplicate','duplicate_pair') for x in nodes)}개입니다. 한 부모를 여러 경로가 공유해도 보상과 advantage 통계에서 한 번만 셉니다.")
    values=[]
    for field in ('G','a','B'):
        for i in (1,2,3):
            v=[x['reward'] for x in nodes if x['field']==field and x['turn']==i and x['reward'] is not None]
            values.append(tuple(float(x) for x in np.quantile(v,[.1,.5,.9])) if v else ())
    if any(values):
        plot_rewards(tuple(values),len(candidates))
        lines.extend(['!'+link(FIGURES/'rewards.png','Train 분기 회차별 보상 분포'),link(FIGURES/'rewards.pdf','그림 PDF'),
            '가운데 점은 각 회차 보상의 중앙값이며 선이 길수록 관측한 보상의 중앙 80%가 넓게 퍼져 있습니다. 각 패널의 단위와 범위가 달라 패널 사이의 선 길이를 직접 비교할 수 없습니다.'])
    return lines

@lru_cache(3)
def plot_rewards(values,n):
    from image_reasoning.report_figures import chart,axes,save
    from matplotlib.lines import Line2D
    from image_reasoning.report_figures import FONT
    FIGURES.mkdir(parents=True,exist_ok=True)
    fig=chart(5.7,'어느 회차에서 학습 보상이 달라졌나?',
        '동일 부모는 한 번만 집계하며, 평가할 수 없었던 노드는 분포에서 제외합니다.',n,'Train')
    fig.texts[1].set_text('Cha-TimeLens  /  Train  /  분기 '+str(n)+'건')
    for j,name in enumerate(('가설 보상 · 검증 후 EVPI (tIoU)','관측 보상 · EIG (bit)','판단 보상 · ΔtIoU (−1~1)')):
        ax=axes(fig,[.082+.326*j,.267,.229,.476],'분기 회차 (회)',name)
        ax.set_xlim(.6,3.4);ax.set_xticks([1,2,3])
        item=values[3*j:3*j+3]
        if not any(item):
            ax.set_ylim(0,1);ax.text(2,.5,'평가 기록 없음',ha='center',fontproperties=FONT)
        for i,entry in enumerate(item,1):
            if not entry:continue
            lo,mid,hi=entry
            ax.plot([i,i],[lo,hi],lw=2.7,color='#225992',marker='_',markersize=13)
            ax.plot(i,mid,'o',color='#007564',mec='white',ms=8)
        ax.ticklabel_format(axis='y',style='sci',scilimits=(-3,3))
    fig.legend([Line2D([],[],color='#225992',lw=2.7,marker='_'),Line2D([],[],color='#007564',ls='none',marker='o')],
        ['세 패널 공통 · 10~90 백분위수','중앙값'],loc='lower center',frameon=False,ncol=2,prop=FONT,bbox_to_anchor=(.5,.031))
    save(FIGURES,fig,'rewards')
