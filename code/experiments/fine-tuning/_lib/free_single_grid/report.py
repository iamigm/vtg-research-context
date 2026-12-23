"""Publish validated counts and intervals without combining held-out splits."""
from collections import defaultdict
from pathlib import Path
from functools import lru_cache
from urllib.parse import urlencode
import csv, io, statistics, math
from confidence_text import table
from .core import RUN, OUT, META, ARMS, REV, read, write, stamp
from .view import SIZES, shared

KEYS=('miou','r03','r05','r07')
METRICS=dict(zip(KEYS,['mIoU','R@0.3','R@0.5','R@0.7']))
COLORS={'Single':'#165b97','Grid':'#00756b','Zero-shot':'#706478'}
FIGURES=RUN/'figures'
def num(v):return f'{v:.2f}'
def pct(a,b):return f'{a:,}/{b:,} ({a*100/b:.1f}%)' if b else '해당 없음'
def ep(k):return f'epoch {k}' if k else '학습 전'
def label(r):return r['arm']+' '+ep(r['epoch'])
def name(r):return r['split'].title()+' '+label(r)
def line(r):return [num(r[k]) for k in KEYS]
def link(r):
    q=urlencode(dict(split=r['split'],method=r['arm'],epoch=r['epoch'],sample=r['sample_key'],both='yes'))
    return f"[{r['video_id']}](detail.html#{q})"
def span(x):return '구간 해석 실패' if not x else f'{x[0]:g}~{x[1]:g}초'

def artifact(path):
    return shared.href(path,OUT)
def figure(tag,alt):
    return f"![{alt}]({artifact(FIGURES/(tag+'.png'))})\n\n[그림 PDF]({artifact(FIGURES/(tag+'.pdf'))})"

@lru_cache(maxsize=16)
def plot_val(entries,zero):
    from image_reasoning.report_figures import chart,axes,save,legend
    FIGURES.mkdir(parents=True,exist_ok=True)
    fig=chart(5.7,'학습이 진행되면서 사건 구간을 더 잘 찾았을까?',
        '같은 Val 영상 96개를 모두 평가한 시점만 표시했습니다. 점수가 높을수록 GT와 더 많이 겹칩니다.',96,'Val')
    ax=axes(fig,[.10,.265,.85,.48],'학습을 마친 epoch 수 (0은 학습 전)','평균 tIoU × 100 (점)')
    ax.set_xticks(range(4));ax.set_xlim(-.13,3.13)
    ax.axhline(zero,color=COLORS['Zero-shot'],linestyle='--',linewidth=1.6,label='Zero-shot (2 FPS)')
    for arm,marker in zip(ARMS,['o','s']):
        points=sorted((k,v) for a,k,v in entries if a==arm)
        if not points:continue
        x,y=zip(*points)
        ax.plot(x,y,color=COLORS[arm],marker=marker,markerfacecolor='white',markeredgewidth=1.8,linewidth=2,label=arm)
    vals=[z[2] for z in entries]+[zero]
    ax.set_ylim(max(0,min(vals)-2.0),min(100,max(vals)+2.0))
    legend(fig,ax,3);save(FIGURES,fig,'val_curve')

@lru_cache(maxsize=4)
def plot_pair(entries,changes):
    from image_reasoning.report_figures import chart,axes,save,legend
    import matplotlib.ticker as tick
    FIGURES.mkdir(parents=True,exist_ok=True)
    fig=chart(5.9,'같은 Test 영상에서 Grid와 Single은 얼마나 달랐을까?',
        '점은 Grid에서 Single을 뺀 값입니다. 가로 막대가 0을 가로지르면 차이의 방향을 확정하기 어렵습니다.',len(changes),'Test')
    ax=axes(fig,[.156,.264,.78,.49],'Grid − Single (mIoU는 점, R은 %p)','평가 지표','x')
    ax.axvline(0,color='#7a8090',linestyle='--',label='차이 없음')
    for i,(metric,d,l,h) in enumerate(entries):
        ax.plot([l,h],[i,i],lw=2.6,color='#155a96',marker='|',markersize=10,label='영상별 bootstrap 95% 신뢰구간' if not i else None)
        ax.plot(d,i,marker='o',ms=7,mec='#fff',mfc='#00756b',ls='none',label='관측한 성능 차이' if not i else None)
    ax.set_yticks(range(len(entries)),[METRICS[x[0]] for x in entries])
    ax.set_ylim(len(entries)-.55,-.45);ax.margins(x=.12)
    legend(fig,ax,3);save(FIGURES,fig,'test_difference')
    fig=chart(5.8,'평균과 별개로, 어느 방법이 더 정확한 영상이 많았을까?',
        '한 영상은 한 번만 셉니다. 0은 두 방법이 같은 점수를 얻은 경우이며, 양수는 Grid의 tIoU가 높은 경우입니다.',len(changes),'Test')
    ax=axes(fig,[.102,.258,.85,.5],'영상별 tIoU 차이 (Grid − Single, −1~1)','영상 수 (개)')
    import numpy as np
    bins=np.linspace(-1,1,21)
    for title,shade,items in [('Single 우세','#155a96', [x for x in changes if x<0]),('Grid 우세','#00756b',[x for x in changes if x>0])]:
        ax.hist(items,bins=bins,color=shade,rwidth=.86,label=title+' ('+str(len(items))+'개)')
    ties=sum(x==0 for x in changes)
    ax.axvline(0,color='#7a8090',linestyle='--',label=f'동률 {ties}개는 막대에서 제외')
    ax.set_xlim(-1,1);ax.yaxis.set_major_locator(tick.MaxNLocator(integer=True))
    legend(fig,ax,3);save(FIGURES,fig,'test_samples')

def train_table(steps):
    if not steps:return []
    out=io.StringIO(newline='')
    cols=['arm','epoch','step','seconds','peak_gib','tokens','loss','reward','tied','grad_norm','lr']
    writer=csv.DictWriter(out,fieldnames=cols,extrasaction='ignore')
    writer.writeheader()
    writer.writerows(steps)
    write(RUN/'metrics/training.csv','\ufeff'+out.getvalue())
    by=defaultdict(list)
    for r in steps:by[r['arm'],r['epoch']].append(r)
    rows=[]
    for arm in ARMS:
        for k in range(1,4):
            block=by.get((arm,k))
            if not block:continue
            n=len(block)
            rows.append([arm,k,f'{n}/64',num(sum(t['seconds'] for t in block)),num(max(t['peak_gib'] for t in block)),
                   f"{sum(t['tokens'] for t in block):,}",pct(sum(t['tied'] for t in block),n*4)])
    return ['## 학습에 시간이 얼마나 들었나?',
            '학습 시간은 저장한 optimizer step의 연산 시간을 합산했습니다. 검증과 Test 추론은 아래에 따로 표시합니다. 동률은 같은 query에서 생성한 네 경로의 최종 tIoU가 모두 같은 경우입니다. 경로 간 차이를 이용한 학습 신호가 사라져도 질문 보상은 남습니다.',
            table(['방법','epoch','완료 step','학습(초)','최대 할당(GiB)','생성 토큰 수','동률 query'],rows)]

def paired_section(data,final):
    rows=[z for z in data['paired'] if z['split']=='test']
    if not final or not rows:return []
    values={z['metric']:z for z in rows}
    assert set(values)==set(KEYS)
    p=values['miou'];n=p['n'];assert n==256
    test={a:{r['sample_key']:r for r in data['samples'] if r['split']=='test' and r['arm']==a} for a in ARMS}
    assert test['Single'].keys()==test['Grid'].keys()
    pairs=[(r,test['Grid'][k]) for k,r in test['Single'].items()]
    changes=tuple(g['iou']-s['iou'] for s,g in pairs)
    plot_pair(tuple((m,values[m]['delta'],values[m]['lo'],values[m]['hi']) for m in KEYS),changes)
    lines=['## 한 장면과 아홉 칸 중 어느 쪽이 유리했나?',
      f"Test {n}개에서 Grid의 mIoU는 {p['grid']:.2f}점, Single은 {p['single']:.2f}점입니다. 차이는 {p['delta']:+.2f}점이며 95% 신뢰구간은 {p['lo']:+.2f}~{p['hi']:+.2f}점입니다. "+
      ('이 구간은 0을 포함하므로 어느 쪽이 더 낫다고 결론 내리기 어렵습니다.' if p['lo']<=0<=p['hi'] else '이 표본에서는 '+('Grid' if p['lo']>0 else 'Single')+'가 더 높은 성능을 보였습니다.'),
      figure('test_difference','Grid와 Single의 Test 성능 차이 및 95% 신뢰구간'),
      table(['지표','Single','Grid','Grid − Single','95% 신뢰구간'],[[METRICS[k],num(r['single']),num(r['grid']),f"{r['delta']:+.2f}",f"{r['lo']:+.2f} ~ {r['hi']:+.2f}"] for k in KEYS for r in [values[k]]]),
      f"같은 영상의 두 결과가 한 쌍입니다. 이 쌍을 유지하며 영상 {n}개를 복원 추출하는 과정을 {p['draws']:,}회 반복해 차이의 2.5번째와 97.5번째 백분위수를 구했습니다. mIoU 차이는 점, R 차이는 %p입니다.",
      f"영상별로는 Grid가 {p['up']}개에서 높고 {p['down']}개에서 낮았으며 {p['same']}개에서는 같았습니다. 각 영상의 tIoU는 반올림하기 전에 비교합니다.",
      figure('test_samples','영상별 tIoU 개선과 악화 분포')]
    for phrase,idx in [('Grid가 가장 크게 앞선',max),('Single이 가장 크게 앞선',min)]:
        i=idx(range(len(changes)),key=lambda j:changes[j]);s,g=pairs[i]
        if (idx is max and changes[i]<=0) or (idx is min and changes[i]>=0):continue
        lines.append(f"{phrase} 사례는 {link(g)}입니다. GT는 {span(g['gt'])}입니다. Single은 {span(s['final'])}를, Grid는 {span(g['final'])}를 예측했습니다. tIoU는 각각 {s['iou']:.3f}, {g['iou']:.3f}입니다. 링크에서 각 방법이 확인한 시각과 답변을 나란히 볼 수 있습니다.")
    return lines

def profiling():
    path=RUN/'validation/smoke.json'
    if not path.exists():return []
    proof=read(path)
    valid=[r for r in proof['performance'] if r.get('seconds')]
    rows=[['학습' if r['mode']=='train' else '평가',r['batch'],r['queries'],num(r['seconds']),
           f"{r['qps']:.3f}",num(r['peak_gib']),num(r['tokens_per_second'])] for r in valid]
    lines=['## 몇 개의 영상을 함께 처리했나?',
      f"본 실험 전 Train 영상으로 처리 속도를 측정했습니다. 시작할 때 학습은 한 번에 {proof['train_batch_size']}개 query, 평가는 {proof['eval_batch_size']}개 query를 사용합니다. 메모리 여유가 부족하면 한 번에 처리할 수를 낮춰도 optimizer 한 번당 4개 query는 유지합니다.",
      table(['측정','배치 크기','전체 query','시간(초)','query/초','최대 할당(GiB)','생성 토큰/초'],rows)]
    gpu=RUN/'logs/gpu.csv'
    if gpu.exists():
        records=[]
        for line in gpu.read_text().splitlines():
            try:
                _,util,mem,used,total,power=line.split(',')
                values=float(util),float(used)/1024
                if all(math.isfinite(x) for x in values):records.append(values)
            except ValueError:pass
        if records:
            lines.append(f"실행 로그에서 1초마다 수집한 GPU 상태 {len(records):,}건의 평균 사용률은 {statistics.mean(v[0] for v in records):.1f}%이고, 최대 메모리 사용량은 {max(v[1] for v in records):.2f} GiB입니다. 이 값은 모델 준비와 검증 시간을 포함한 장치 전체 기록입니다. 위 표의 최대 할당량은 각 측정에서 PyTorch가 할당한 메모리입니다.")
    return lines

def publish(data,steps,final=False,failed=False):
    cfg=read(META/'run.json')
    lines=['# Free Single Grid',
      '영상에 묘사된 사건의 시작과 끝을 찾을 때, 모델이 원하는 시각 한 장면을 다시 보는 방법(Single)과 그 앞뒤 장면까지 아홉 칸에 담아 보는 방법(Grid)을 비교합니다. 두 방법 모두 처음에 같은 2 FPS 영상과 질문을 한 번 받고, 같은 대화 안에서 세 번 더 관찰한 뒤 구간을 답합니다.',
      'Charades-TimeLens pilot의 Train 256개, Val 96개, Test 256개는 영상당 query 하나로 고정했습니다. '+('두 방법의 평가가 완료됐습니다.' if final else '중단 전 저장된 기록까지 표시합니다.' if failed else '실행 중입니다. 평가 배치가 저장될 때마다 완료한 영상만 집계합니다.')+f" 마지막으로 집계한 시각은 {data['at'][:19].replace('T',' ')} KST입니다.",
      f"실행 ID는 `{cfg['run_id']}`입니다."]
    summary=data['summary']
    for split,title in [('test','Test에서 어떤 결과가 나왔나?'),('val','학습 전후에 어떻게 달라졌나?')]:
        group=[r for r in summary if r['split']==split]
        if not group:continue
        n=SIZES[split]
        group.sort(key=lambda r:(ARMS.index(r['arm']),r['epoch']))
        baseline=data['baseline'][split]
        lines+=['## '+title,
            f"Zero-shot은 같은 {split.title()} 영상 {n}개에서 원본 모델이 2 FPS 영상만 보고 예측한 기존 결과입니다. 표의 ‘첫 예측 대비’는 각 행에서 실제로 평가를 마친 같은 영상끼리 mIoU를 비교한 값입니다. 평가 수가 서로 다르면 행 간 순위를 판단하기 어렵습니다.",
            table(['방법','평가 수','mIoU','R@0.3','R@0.5','R@0.7','첫 예측 대비(점)'],
              [['Zero-shot',f'{n}/{n}',*line(baseline),'—']]+[[label(r),f"{r['n']}/{n}",*line(r),f"{r['miou']-r['initial_miou']:+.2f}"] for r in group]),
            '예측과 GT가 겹친 시간 길이를 두 구간을 합친 시간 길이로 나누면 tIoU입니다. mIoU는 그 평균에 100을 곱한 점수입니다. R@τ는 반올림 전 tIoU가 τ 이상인 영상의 비율(%)입니다. 네 지표 모두 클수록 좋고 구간을 해석하지 못한 예측은 0점입니다.']
        if split=='test':
            lines+=paired_section(data,final)
        else:
            completed=tuple((r['arm'],r['epoch'],r['miou']) for r in group if r['n']==n)
            if completed:
                plot_val(completed,baseline['miou'])
                lines.append(figure('val_curve','학습 전과 epoch별 Val 성능'))
                for arm in ARMS:
                    subset=sorted((e,v) for a,e,v in completed if a==arm)
                    if not subset:continue
                    e,v=subset[-1];start=subset[0][1]
                    lines.append(f"{arm}은 {ep(e)}에 {v:.2f}점입니다. "+(f'학습 전보다 {v-start:+.2f}점 변했습니다.' if e else '아직 학습한 가중치로 평가를 마친 기록은 없습니다.'))
    if not summary:
        lines+=['## 현재 어디까지 진행했나?', '평가가 완료된 배치가 아직 없습니다. 첫 Val 배치가 저장되면 표본 수와 네 가지 성능 지표를 표시합니다.']
    if summary:
        rows=sorted(summary,key=lambda x:(x['split']!='test', ARMS.index(x['arm']),x['epoch']))
        lines+=['## 처음 맞힌 구간을 유지했나?',
          '처음 tIoU가 0.5 미만이었던 영상 중 마지막에 0.5 이상이 된 비율이 교정률입니다. 처음 0.5 이상이었던 영상 중 마지막에 0.5 미만으로 떨어진 비율이 훼손율입니다. 교정률은 높을수록, 훼손율은 낮을수록 좋습니다. 상승과 하락은 0.5 기준을 넘었는지와 무관하게 각 영상의 실제 tIoU가 어떻게 달라졌는지 셉니다.',
          table(['평가','상승','하락','동률','교정률','훼손율','해석 실패'],[[name(r),r['up'],r['down'],r['same'],pct(r['corrected'],r['wrong']),pct(r['harmed'],r['correct']),r['failure']] for r in rows]),
          '## 모델이 요청한 시점과 실제로 본 장면은 어떻게 다른가?',
          '한 영상에서 세 번 요청하며, 매번 입력되는 이미지는 한 장입니다. Single은 한 칸, Grid는 3×3 배열입니다. Grid에서 중앙은 요청 시각, 나머지는 0.125초 간격으로 앞뒤 0.5초를 봅니다. 원본의 실제 프레임 시각(PTS)이 범위를 벗어나거나 한 이미지 안에서 중복되는 칸은 회색으로 비웁니다. 후속 관측에서 같은 프레임을 다시 볼 수 있습니다.',
          table(['평가','입력 이미지','유효 장면','빈칸','처음 본 장면 재사용','관측 간 중복','GT 안의 장면'],[[name(r),r['image_count'],r['valid_frames'],r['blank_cells'],r['reused_initial'],r['repeated'],pct(r['gt_frames'],r['valid_frames'])] for r in rows]),
          '유효 장면은 회색 빈칸을 뺀 원본 프레임 수를 중복 포함해 센 값입니다. 처음 2 FPS 영상에 있던 장면을 이후 다시 본 횟수와, 세 차례의 관측에서 같은 프레임이 두 번째 이후로 나타난 횟수는 겹칠 수 있습니다. GT 안의 장면 비율은 모든 유효 장면의 PTS가 GT 안에 들어가는 비율입니다.']
        for r in rows:
            if r['split']=='val' and r['epoch']!=0:continue
            block=[x for x in data['samples'] if (x['arm'],x['split'],x['epoch'])==(r['arm'],r['split'],r['epoch'])]
            src=[x['source_fps'] for x in block];fps=[x['initial_count']/x['duration'] for x in block]
            lines.append(f"{name(r)}의 원본 영상은 {min(src):.2f}~{max(src):.2f} FPS이고, 목표 2 FPS로 추출한 초기 영상의 실제 입력은 평균 {statistics.mean(fps):.3f} FPS입니다. 각 영상의 프레임 수를 영상 길이로 나눈 뒤 평균했습니다. 세 이미지는 비균일하게 요청하므로 일정한 FPS를 적용하지 않습니다.")
        lines+=['## 실제로 영상 앞부분에 관측이 집중됐나?',
          '첫 10%는 길이가 30초인 영상에서 처음 3초입니다. 요청은 모델이 선택한 시각을, 실제 장면은 빈칸을 뺀 모든 칸의 PTS를 셉니다. 아래 두 비율의 분모가 서로 다릅니다. 초반에 몰린 정도는 위치 선택의 특성이며 이 비율만으로 예측 품질을 판단할 수 없습니다.']
        positions=[]
        for r in rows:
            block=[x for x in data['samples'] if (x['arm'],x['split'],x['epoch'])==(r['arm'],r['split'],r['epoch'])]
            asks=[t/x['duration'] for x in block for t in x['requests'] if t is not None and 0<=t<=x['duration']]
            actual=[t/x['duration'] for x in block for times in x['pts'] for t in times]
            positions.append([name(r),pct(sum(t<.1 for t in asks),len(asks)),pct(sum(t<.1 for t in actual),len(actual)),r['requested_outside']])
        lines.append(table(['평가','첫 10% 요청 / 유효 요청','첫 10% 장면 / 유효 장면','영상 밖 또는 해석 실패 요청'],positions))
    lines+=train_table(steps)
    if summary:
        lines+=['## 평가 추론에 시간이 얼마나 들었나?',
          '재사용한 첫 예측을 제외하고 질문, 시각, 이미지 답변과 최종 구간에서 새로 생성한 토큰을 합산했습니다. 시각 토큰은 추가 이미지 세 장을 모델에 입력할 때 사용한 수입니다. GPU 메모리는 해당 평가에서 최대로 할당한 양입니다. 평가 시간은 각 배치에서 측정해 query에 배분한 시간을 더했습니다.',
          table(['평가','추론(초)','초/query','최대 할당(GiB)','생성 토큰','시각 토큰'],[[name(r),num(r['seconds']),num(r['seconds']/r['n']),num(r['peak_gib']),r['tokens'],r['image_tokens']] for r in rows])]
    lines+=profiling()
    lines+=['## 실험 조건과 해석 범위',
       'Qwen3-VL-8B-Instruct를 H200 한 장에서 BF16, FlashAttention 2로 실행합니다. 초기 영상의 인접 프레임 두 장은 시간축으로 합칩니다. 매 관측은 초기 프레임의 가로와 세로를 두 배로 맞춰 같은 크기의 이미지 한 장으로 입력합니다. Grid는 8 px 간격으로 나눈 한 이미지 안에 여러 시각을 담으므로 장면 하나에 쓰는 면적은 더 작습니다. 시점 수와 공간 해상도가 함께 달라져 어느 한 요소의 인과효과로 단정할 수 없습니다.',
       'Single과 Grid는 같은 초기 가중치와 query 순서에서 독립적으로 학습합니다. 각 방법은 3 epoch, epoch당 64 step을 사용합니다. GRPO 업데이트 한 번당 4개 query와 query당 네 경로를 생성합니다. 질문과 시각 생성에만 LoRA를 켜고, 초기와 최종 구간 및 이미지 답변은 동결 상태입니다. q_proj와 v_proj에 rank 8, alpha 16, dropout 0을 사용하며 학습률은 0.00001, seed는 42입니다.',
       '경로마다 마지막 구간의 tIoU를 같은 query의 네 경로 안에서 표준화합니다. 세 회차 중 하나를 매 epoch 바꿔 해당 질문과 답변이 GT 시각의 정수부를 예측하는 데 얼마나 도움이 됐는지 측정합니다. 평균 교차 엔트로피 감소량을 −1에서 1로 제한하고 0.5를 곱해 그 회차의 질문 토큰에만 더합니다. GT는 원래 대화에 포함되지 않습니다.',
       '학습 전과 각 epoch 종료 후 Val을 평가합니다. 방법별 최고 Val mIoU가 동점이면 이른 시점을 사용하고, 고정한 가중치로 Test를 한 번 평가합니다. 평가에서는 greedy로 한 경로만 생성합니다.',
       f"모델 revision은 `{REV}`, 고정 분할 SHA-256은 `{cfg['split_sha256']}`입니다."]
    csvs={'zero_shot':'Zero-shot 성능','summary':'평가 성능','paired':'같은 영상의 방법 간 차이','samples':'샘플별 시각과 예측','training':'학습 step 기록'}
    links=[f'[{text} CSV]({artifact(RUN/"metrics"/(stem+".csv"))})' for stem,text in csvs.items() if (RUN/'metrics'/(stem+'.csv')).exists()]
    if links:lines+=['## 자료 내려받기',' / '.join(links)]
    lines+=['## 실행과 재개','실험이 중단되면 다음 명령으로 마지막 완료 step부터 재개합니다.', '```bash\ncd /home/irteam/experiments/fine-tuning\npython3 _lib/free_single_grid/launch.py\n```', '저장된 결과만 다시 게시할 때는 다음 명령을 사용합니다.', '```bash\ncd /home/irteam/experiments/fine-tuning\nsource env.sh\nCUDA_VISIBLE_DEVICES="" "$PY" -B -m free_single_grid.publisher --once\n```']
    write(OUT/'REPORT.md','\n\n'.join(lines)+'\n')
