"""Korean milestone report. Scores come only from committed records."""
from .core import *
import os,csv,io,statistics,itertools,math,json
from collections import Counter,defaultdict
import numpy as np
from image_reasoning.report_figures import chart,axes,legend,save as save_figure,FONT
from confidence_text import table
from .pipeline import baseline

NAMES={'A':'Free Image Reasoning','B':'Proposal-Guided Image Reasoning'}
def avg(x):
    x=list(x)
    return statistics.mean(x) if x else 0.
def csvout(name,rows):
    if not rows:return
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
    w.writeheader()
    w.writerows(rows)
    write(RUN/'metrics'/f'{name}.csv','\ufeff'+f.getvalue())
def figout(fig,ax,name,n):
    dst=RUN/'figures'
    dst.mkdir(parents=True,exist_ok=True)
    legend(fig,ax,n)
    paths=save_figure(dst,fig,name)
    return f"![{name}]({os.path.relpath(paths['png'],OUT)})\n\n[그림 PDF]({os.path.relpath(paths['pdf'],OUT)})"
def link(r,scope):
    return f"[{r['video_id']}](../../viewer.html?view=pilot%2F256%2Fdetail.html#split={scope}&sample={r['sample_key']})"
def profile_section():
    path=META/'profile.json'
    if not path.exists():return '## 연산량 측정\n\n서로 다른 길이의 Train 영상 16개를 측정 중입니다.'
    p=read(path)
    d=p['independent']
    n=len(p['rows'])
    times=[x['shared']['total'] for x in p['rows']]
    rate=p['separate_seconds']/p['union_seconds']
    lines=['## 대안 구간 생성에 시간이 얼마나 드나?',
      f"영상 길이 순으로 고른 Train {n}개에서 K는 처음 답을 만든 뒤 추가로 시도한 분기 수입니다. 같은 영상에 네 가지 K를 따로 실행하면 {p['separate_seconds']:.1f}초, 한 번에 필요한 분기를 모아 결과를 공유하면 {p['union_seconds']:.1f}초가 걸렸습니다. 계산 시간은 {100-100/rate:.1f}% 줄었습니다. 이 값은 네 설정을 비교할 때의 절감량입니다. 실제 추론에서 K 하나를 사용할 때의 비용은 아래 표에서 해당 행을 읽으면 됩니다.",
      table(['K','영상 준비 (초)','영상 입력 (초)','첫 답 (초)','분기 (초)','구간 선정 (ms)','합계 (초)','token','forward','최대 GiB'],
        [[k,*[f"{d[k][j]:.3f}" for j in ('preparation','prefill','greedy','branch')],f"{d[k]['selection']*1000:.2f}",f"{d[k]['total']:.3f}",f"{d[k]['tokens']:.1f}",f"{d[k]['forwards']:.1f}",f"{max(r['separate'][k]['peak_gib'] for r in p['rows']):.1f}"] for k in map(str,KS)]),
      '시간과 횟수는 query당 평균이고 최대 메모리는 PyTorch가 할당한 최댓값입니다. 영상 준비에는 저장된 visual feature를 읽는 시간이 포함됩니다. 영상 입력은 모델이 초기 영상과 질문을 한 번에 처리하는 단계입니다. token 수에는 강제로 바꾼 첫 숫자 또는 소수점이 들어갑니다. forward는 여러 응답을 한 번에 처리한 모델 호출을 1회로 셉니다. 디스크에 원자료를 쓰는 시간은 제외했습니다.']
    csvout('profile',[dict(key=r['key'],duration=r['duration'],mode=k,**v) for r in p['rows'] for k,v in [('union',r['shared']),*r['separate'].items()]])
    fig=chart(6.1,'분기 수에 따른 처리 시간','각 점은 같은 Train 16개에서 따로 실행한 K별 평균입니다. 숫자가 작을수록 빠릅니다.',n,'Train')
    ax=axes(fig,[.10,.26,.86,.49],'추가 분기 예산 K (개)','평균 처리 시간 (초 / query)')
    for j,c,label in [('total','#185988','영상 준비부터 구간 선정까지'),('branch','#b14825','분기 뒤 응답 생성만')]:
        ax.plot(range(4),[d[str(k)][j] for k in KS],marker='o',color=c,label=label,lw=2)
    ax.set_xticks(range(4),list(map(str,KS)))
    ax.set_ylim(bottom=0)
    lines.extend([figout(fig,ax,'proposal_cost',2),
        f"한 번에 모은 분기는 영상당 평균 {avg(times):.2f}초, 중앙값 {statistics.median(times):.2f}초가 걸렸습니다. 영상과 첫 답의 KV cache를 영상당 평균 {avg(r['shared']['kv_reused_tokens'] for r in p['rows']):,.0f} token 분량씩 재사용했습니다(한 영상의 전체 분기 합)."])
    smoke=read(VALID/'branch_smoke.json')
    lines.append(table(['분기 batch 상한','실제 최대','두 영상 합계 (초)','최대 GiB','기준과 제안 구간 일치'],[[v['batch'],max(m['actual'] for m in v['metrics']),f"{v['seconds']:.2f}",f"{max(m['peak_gib'] for m in v['metrics']):.2f}",f"{sum(m['same_selections'] for m in v['metrics'])}/2"] for v in smoke['trials'] if v['safe']]))
    chosen=smoke['selected']
    pairs=[(read(VALID/f'branch_batch_8_{i}.json'),read(VALID/f'branch_batch_{chosen}_{i}.json')) for i in range(2)]
    changes=[b['branches'][k]['ids']!=v['ids'] for a,b in pairs for k,v in a['branches'].items()]
    lines.append(f"Train 두 영상의 연산 시간을 합쳐 가장 빠른 상한 {chosen}을 고정했습니다. 메모리가 부족하면 분기를 나눠 계산합니다. BF16에서 batch 형태가 달라지면 같은 seed에서도 응답이 달라질 수 있습니다. 기준 batch 8과 선택한 설정의 분기 원문은 {len(changes)}개 중 {sum(changes)}개가 달랐습니다. 같은 영상의 K와 M을 비교할 때는 저장한 동일 분기를 참조합니다.")
    if (VALID/'smoke.json').exists():
        x=read(VALID/'smoke.json')
        lines+=['### 학습과 평가의 처리 속도',f"학습은 한 번에 {x['train_batch_size']}개 query를 처리하고 총 4개가 모일 때마다 가중치를 갱신합니다. 평가는 최대 {x['eval_batch_size']}개를 묶습니다. 학습 속도는 Train 4개에서 역전파까지, 평가 속도는 Train 16개에서 단일 greedy 경로로 측정했습니다. 이 측정에서 optimizer는 갱신하지 않았습니다.",table(['경로','batch','query/초','token/초','최대 GiB'],[['학습' if r['mode']=='train' else '평가',r['batch'],f"{r['qps']:.3f}",f"{r['tokens_per_second']:.1f}",f"{r['peak_gib']:.1f}"] for r in x['performance'] if r.get('safe')])]
        csvout('throughput',x['performance']+x['trials'])
    f=RUN/'logs/gpu.csv'
    if f.exists():
        samples=[a for a in csv.reader(f.read_text().splitlines()) if len(a)==6 and all(v.strip().isdigit() for v in a[1:5])]
        if samples:
            util=[int(a[1]) for a in samples]
            lines.append(f"실행 중 1초 간격으로 측정한 GPU 사용률은 {len(util):,}회 평균 {avg(util):.1f}%, 중앙값 {statistics.median(util):.0f}%였습니다. 장치 전체의 최대 메모리 점유량은 {max(int(a[3]) for a in samples)/1024:.1f} GiB입니다. 모델을 불러오는 시간과 검증도 포함합니다. 사용률은 표본 구간 중 GPU에서 연산을 실행한 시간 비율입니다.")
    return '\n\n'.join(lines)

def verification():
    groups=[read(p) for p in sorted(VALID.glob('smoke_train_?_?.json'))]
    greedy=[read(p) for p in sorted(VALID.glob('smoke_greedy_?_?.json'))]
    if len(groups)!=4 or len(greedy)!=4:return ''
    cols=[];errs=[]
    for g in groups:
        r=g['rollouts'][0]
        v=g['qa_turn']
        left,right=r['actions'][2*v-2:2*v]
        q=r['qa']
        errs.append(q['unshared_max_abs'])
        cols.append([NAMES[g['arm']],g['video_id'],v,f"{q['before']:.4f}",f"{q['after']:.4f}",f"{q['reward']:+.4f}",
                     f"{left['advantages'][0]:+.4f}",f"{right['advantages'][0]:+.4f}"])
    return '\n\n'.join(['## 학습 전에 무엇을 검증했나?',
        'Train 영상 2개에서 두 방법의 학습용 경로 16개와 greedy 평가 경로 4개를 만들었습니다. 이 과정에서는 가중치를 갱신하지 않았습니다. 아래는 영상과 방법마다 첫 번째 학습용 경로의 실제 기록입니다. CE는 GT 시각의 정수부 숫자에 모델이 준 확률의 음의 자연로그 평균이며 단위는 nat입니다.',
        table(['방법','영상','회차','문답 전 CE','문답 후 CE','감소량','질문 가중치','시각 가중치'],cols),
        '선택한 한 회차의 질문에만 CE 감소량을 −1에서 1 사이로 제한해 절반을 더했습니다. 표의 마지막 열은 원래 경로 가중치입니다. 토큰 위치를 대조해 나머지 질문과 모든 시각이 원래 값을 유지하는지 확인했습니다. 이미지, 입력 지시문, 모델이 읽어 준 답, 처음과 마지막 구간, GT 토큰에는 정책 손실이 없습니다.',
        f"GT를 채점할 때는 현재 회차까지 본 프레임으로 같은 입력을 만들고 현재 질문과 답만 더했습니다. 공유한 KV cache로 계산한 CE와 전체 입력을 다시 계산한 CE 사이의 최대 절댓값 차이는 위 네 경로에서 {max(errs):.4f} nat였습니다. BF16 계산 순서에 민감한 작은 보상 차이는 해석에 주의해야 합니다."])
    
def overview(counts):
    lines=[]
    for split,n in [('train',256),('val',96)]:
        if counts[split]!=n:continue
        z=[read(branch_path(split,k)) for k in keys(split)]
        rows=[t['analysis']['8'] for t in z]
        a,b,c=[100*avg(q[key] for q in rows) for key in ('initial_iou','oracle_all','oracle_2')]
        same=sum(t['reference']['identical_greedy'] for t in z)
        lines.append(f"{split.title()} {n}개에서 첫 답의 mIoU는 {a:.2f}점입니다. 첫 답과 추가 경로 8개 중 GT와 가장 많이 겹치는 구간을 고르면 {b:.2f}점, 첫 답과 실제로 선정한 후보 두 개 중 고르면 {c:.2f}점입니다. 전체 경로에서 후보 두 개로 줄이는 과정에서 상한이 {b-c:.2f}점 낮아졌습니다. 기존 Zero-shot과 첫 답의 token이 같은 영상은 {same}/{n}개입니다.")
    if lines:lines=['## 후보만 보면 얼마나 개선할 여지가 있나?', 'GT를 알고 영상마다 가장 좋은 답을 골랐을 때의 점수를 상한이라고 부릅니다. 아래 숫자로 학습 효과를 판단할 수는 없습니다.']+lines
    return '\n\n'.join(lines)

def main(final=False):
    counts={s:len(list((RUN/'proposals'/s).glob('*.json'))) for s in ('train','val','test')}
    lines=['# Proposal-Guided Image Reasoning',
        f"Charades-TimeLens pilot (Train 256 / Val 96 / Test 256 query)  {stamp()[:19].replace('T',' ')} KST",
        '모델이 영상에서 사건이 일어난 구간을 처음 예측한 뒤, 다른 후보 구간을 함께 보여 주면 더 유용한 질문을 하고 더 정확한 시점을 찾을 수 있는지 확인합니다. Free는 첫 예측을 보고 세 번 질문합니다. Guided는 첫 예측과 다른 후보도 받아 같은 횟수로 질문합니다. 두 방식 모두 추가로 확인할 시각을 직접 정합니다.',
        f"대안 구간 생성은 Train {counts['train']}/256개, Val {counts['val']}/96개까지 저장했습니다. "+('두 방식의 Test 평가를 완료했습니다.' if final else '실험 진행 중입니다. 아직 두 방식의 최종 성능을 비교할 수 없습니다.')]
    if (MOD/'outcomes.py').exists():
        from .outcomes import section
        lines.append(section(final))
    lines.extend([overview(counts),verification(),profile_section()])
    if (MOD/'branch_report.py').exists():
        from . import branch_report
        import importlib
        section=importlib.reload(branch_report).section
        for scope in ('train','val'):
            if counts[scope]:
                rows=[read(branch_path(scope,k)) for k in keys(scope) if branch_path(scope,k).exists()]
                lines.append(section(rows,scope))
    lines+=['## 실험 조건과 재현 방법',
       'Qwen3-VL-8B-Instruct를 NVIDIA H200 한 장에서 BF16과 FlashAttention 2로 실행했습니다. Seed는 42입니다. 입력은 영상 다음에 query입니다. 영상 전체에서 초당 2장에 맞춰 뽑은 뒤 추가로 약 50%를 세 번에 나눕니다. 모델은 인접 프레임 두 장을 묶어 처리해 추가 장수를 짝수로 맞춥니다. 이미 사용한 프레임은 다시 뽑지 않습니다.',
       '학습은 두 방법 모두 동일한 초기 LoRA로 각각 시작합니다. decoder의 q_proj와 v_proj만 rank 8, alpha 16, dropout 0으로 학습합니다. AdamW 학습률은 0.00001, GRPO clip은 0.2입니다. query당 4개 경로, 업데이트당 4개 query, 3 epoch로 방법당 총 192회 갱신합니다. 질문은 최대 36 token, 시각은 12 token, 이미지 답변은 48 token, 최종 구간은 64 token입니다.',
       'Val에서는 학습 전과 매 epoch의 mIoU를 비교해 가장 높은 시점을 택합니다. 동점이면 이른 시점을 선택합니다. Guided의 K와 M은 같은 가중치에서 다섯 조합을 평가합니다. 최고점과 0.5%p 이내인 조합 중 실제 Val 추론 시간에 Train 16개에서 측정한 해당 K의 독립 실행 시간을 더한 값이 가장 작은 조합을 고릅니다. 선택을 잠근 후에만 Test를 엽니다.',
       f"모델 revision은 `{REV}`이며 고정 split의 SHA-256은 `{sha(MANIFEST)}`입니다. 아래 명령은 중단되면 저장한 optimizer 상태와 완료된 평가 파일에서 재개합니다. 마지막 명령은 보고서만 갱신합니다.",
       '~~~bash\ncd /home/irteam/experiments/fine-tuning\npython3 _lib/proposal_guided_image_reasoning/launch.py\npython3 _lib/proposal_guided_image_reasoning/launch.py --report-only\n~~~']
    write(OUT/'REPORT.md','\n\n'.join(filter(None,lines))+'\n')
