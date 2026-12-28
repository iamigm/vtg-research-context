"""Publish the surviving fixed-input experiments from the frozen prediction ledger."""
import csv
from collections import Counter
from urllib.parse import quote
import numpy as np
import unified_report as study
import confidence_figures as plots
from confidence_analysis import MEASURES, check, finite, save_csv
from confidence_text import (ci, diagram, evidence, group_table, model_table, num, pts,
                             ref, relation, support, table)
from holdout_text import (_p, _performance, _costs,
                          _confidence_appendix, _learning)
from provenance import write, save, read, sha
from . import report, BASELINES, display_order

def load_csv(path):
    def number(value):
        if value=='':return None
        try:return int(value)
        except ValueError:
            try:return float(value)
            except ValueError:return value
    with path.open() as f:
        return [{k:number(x) for k,x in row.items() if x!=''} for row in csv.DictReader(f)]

def scope_data(run,split,scope):
    samples=split[scope]
    records=study._checked_rows(run,samples,scope)
    n=len(samples)
    check(len(records)==n*(13 if scope=='val' else 9),'missing generation')
    conf,figures,_=study._confidence(run,samples,scope,records)
    direct={(r['sample_key'],r['condition'] if r['tag']=='Base' else 'sft_'+r['condition']):r
            for r in records if r['tag'] in ('Base','epoch_5')}
    folder=run/'metrics'/scope
    methods=study.ORIGINAL
    pairs=[(a,b) for a,b in study.PAIRS if a in methods and b in methods]
    wide=[]
    for s,base in zip(samples,conf['wide']):
        k=s['sample_key']
        check(k==base['sample_key'],'changed query order')
        row=dict(base,exposure=s.get('exposure'),independent=bool(s.get('independent')))
        for m in methods:
            r=direct[k,m]
            row[m]=r['iou']
            row[m+'_failure']=r['failure']
            if m in study.SFT:
                row[m+'_start'],row[m+'_end']=r['interval'] or (None,None)
        for a,b in pairs:row[a+'_'+b]=row[a]-row[b]
        row['interaction']=row['sft_U_sft_B']-row['U_B']
        wide.append(row)
    # Retain the original paired bootstrap intervals. Verify every displayed mean
    # on the same videos, and export only the active rows and query fields.
    perf=[r for r in load_csv(folder/'performance.csv') if r['method'] in methods]
    order=[key.replace('GT-SFT-', 'sft_') for key in BASELINES]
    rank={method:order.index(method) for method in methods}
    perf.sort(key=lambda r:rank[r['method']])
    for row in perf:
        row['r03']=sum(x[row['method']]>=.3 for x in wide)/n
    contrasts={a+'_'+b for a,b in pairs}|{'interaction'}
    paired=[r for r in load_csv(folder/'paired.csv') if r['name'] in contrasts]
    costs=[r for r in load_csv(folder/'cost.csv') if r['label'] in {study.LABEL[m] for m in methods}|{'B → U'}]
    costs.sort(key=lambda r:next((rank[m] for m in rank if r['label']==study.LABEL[m]),len(rank)))
    check(len(perf)==len(methods) and len(paired)==len(contrasts) and len(costs)==len(methods)+1,'bad baseline table')
    for group,key,col in ((perf,'method','miou'),(paired,'name','delta')):
        for r in group:
            values=np.array([x[r[key]] for x in wide])
            check(r[col+'_n']==len(wide)==n and abs(r[col]-values.mean())<1e-10,'changed '+r[key])
            if col=='miou':
                for j in (5,7):check(abs(r['r0'+str(j)]-(values>=j/10).mean())<1e-10,'recall')
    tables=dict(wide=wide,paired=paired,performance=perf,cost=costs)
    for key,rows in tables.items():save_csv(folder/'baseline'/(key+'.csv'),rows)
    figures['paired_effects']=plots.paired_plot(run/'figures'/scope,scope,paired,n)
    return dict(scope=scope,n=n,tables=tables,conf=conf,figures=figures)

def learning(run,split,val):
    train=study._sft_log(run,split['train'])
    curves=[{k:r[k] for k in ('module','epoch','n','miou','r05','r07','failed')}
            for r in load_csv(run/'metrics/val/curves.csv') if r['module'] in study.SFT]
    check([r['epoch'] for r in curves if r['module']=='sft_B']==list(study.EPOCHS),'GT-SFT epochs')
    save_csv(run/'metrics/val/baseline/curves.csv',curves)
    fig=plots.canvas(5.55,'GT-SFT 학습 경과','초기 관찰 입력으로 매 epoch의 Val 점수를 비교했다. 최종 평가는 5 epoch 가중치를 사용했다.',
                     {'paired':val['n']},'Val')
    for i,(title,values) in enumerate([('Val mIoU  (점)',[100*r['miou'] for r in curves if r['module']=='sft_B']),
                                      ('Train 평균 CE',[r['mean_loss'] for r in train])]):
        x=.093+.48*i
        plots.txt(fig,x-.047,.73,title,11.6,bold=True)
        ax=fig.add_axes([x,.17,.35,.49])
        ax.spines[:].set_visible(False)
        ax.grid(axis='y',color=plots.RULE,lw=.75)
        ax.tick_params(length=0,labelsize=9.5,colors=plots.MUTED,pad=6)
        ax.set(xticks=range(1,6),xlabel='Epoch',xlim=(.7,5.3))
        ax.margins(y=.17)
        ax.plot(range(1,6),values,lw=2,color=(plots.BLUE,plots.TEAL)[i],marker='o',mfc='white',mew=1.6)
        for j,y in enumerate(values,1):
            ax.annotate(format(y,'.4f' if i else '.2f'),(j,y),xytext=(0,9),textcoords='offset points',
                        ha='center',fontsize=9,color=plots.INK)
    val['figures']['learning_curve']=plots.export(run/'figures/val','learning_curve',fig)
    return dict(sft=train,curves=curves)

def generate(run,out,split):
    with report.chart_labels():
        val=scope_data(run,split,'val')
        test=scope_data(run,split,'test')
    curves=learning(run,split,val)
    greedy=load_csv(run/'metrics/greedy_totals.csv')
    check(sum(r['n'] for r in greedy)==5088,'generation counts')
    ctx=dict(run=run,out=out,val=val,test=test,split=split,curves=curves,greedy=greedy)
    body,appendix=documents(ctx)
    write(out/'REPORT.md',body)
    write(out/'APPENDIX.md',appendix)
    info=dict(complete=True,passed=True,greedy=5088,methods=list(study.ORIGINAL),
              retirement_sha256=sha(run/'metadata/retired_methods.json'),
              split_sha256=read(run/'metadata/run.json')['split_sha256'],
              sources={s:sha(run/'evaluation'/s/'responses.jsonl') for s in ('train','val','test')},
              tables={p.relative_to(run).as_posix():sha(p) for p in (run/'metrics').glob('*/baseline/*.csv')})
    save(run/'validation/baseline.json',info)
    return info

def _examples(z):
    data = z["tables"]["wide"]
    rows = []
    for diff,ref_id,vs,label in (("U_B","B","U","Zero-shot · 2 → 약 3 FPS"),("sft_B_B","B","sft_B","2 FPS · Zero-shot → GT-SFT")):
        for sign in (1,-1):
            pool = [r for r in data if finite(r[diff]) and r[diff]*sign>1e-10]
            if not pool:
                continue
            r = min(pool,key=lambda r:(-r[diff]*sign,r["sample_key"]))
            suffix = f"&ref={ref_id}&vs={vs.replace('sft_','GT-SFT-')}"
            link = f"[{r['video_id']}](../../../method-comparison/viewer.html#sample={quote(r['sample_key'],safe='')}{suffix})"
            def span(prefix):
                lo,hi = [r.get(prefix+"_"+edge) for edge in ("start","end")]
                return f"{num(lo,1)}–{num(hi,1)}" if finite(lo) and finite(hi) else "실패"
            rows.append([label,link,r["query"],span("gt"),span(ref_id),span(vs),pts(r[diff])])
    return table(["바꾼 조건","영상","입력 문장","GT(초)","변경 전(초)","변경 후(초)","점수 차이"],rows) if rows else "비교 가능한 점수 변화가 없다."


def _accounting(ctx):
    g = ctx["greedy"]
    split = ctx["split"]
    stats = split.get("stats",{})
    history = stats.get("test_history",Counter(key for r in split["test"] for key in r.get("history",[])))
    blocks = [
       "## 어떤 영상을 학습과 평가에 사용했나",
       "영상마다 문장을 하나씩 정했다. 학습용 Train 256개, 경과 확인용 Val 96개, 최종 평가용 Test 256개 사이에 영상 ID나 원본 파일 SHA-256이 같은 사례는 없었다. 이전 pilot 96개 중 88개는 Val에 포함됐다.",
       "Test 256개는 모두 과거 전체 통계에 포함된 적이 있다. 과거의 개별 탐색에 사용한 영상, 이력이 불명확한 영상, 과거에 전혀 쓰지 않았다고 확인된 영상은 각각 0개다. 이 실험에서는 학습과 평가를 분리했지만 완전히 새로운 데이터에서의 성능으로 일반화하기는 어렵다."]
    if stats:
        blocks.append(f"Charades-TimeLens에는 문장 {stats['source_queries']:,}개와 영상 {stats['source_videos']:,}개가 있다. "
                      f"영상 네 구간 모두에서 추가 프레임을 확보할 수 있는 {stats['eligible']:,}개를 남겼고 {stats['excluded']}개를 제외했다. 적격 영상 중 564개는 추후 학습용으로 보관했다. "
                      f"기존 pilot 96 중 제외된 영상은 {stats.get('prior96_excluded','NA')}개다. "
                      f"이전 학습·개별 검토로 Test에 넣을 수 없는 영상과의 중복은 {stats.get('test_prohibited_overlap','NA')}개다.")
    if history:
        blocks.extend(["아래는 이전 기록별 중복 영상 수다. 한 영상이 여러 기록에 나타날 수 있다.",
                       table(["이전 기록","Test 중복"],[[k,x] for k,x in sorted(history.items())])])
    blocks.extend([
        "## GT 구간을 학습하는 동안 무엇이 변했나",
        "원본 Qwen3-VL-8B-Instruct에 작은 학습 모듈(LoRA)을 추가했다. 영상 하나와 문장 하나를 입력할 때마다 GT 시작·종료 시각을 포함한 답변과 종료 신호(EOS)를 예측하도록 했다. 네 문장분의 오차를 모아 가중치를 한 번 갱신했다. 학습 영상 256개를 한 번씩 쓰면 1 epoch이고, 5 epoch 동안 총 320번 갱신했다.",
        "CE는 GT 토큰을 얼마나 잘 예측했는지 나타내는 학습 손실이다. 낮을수록 좋다. gradient norm은 갱신에 쓰는 기울기의 크기다. 둘 다 해당 epoch 안에서 갱신별 평균이다. checkpointing은 메모리를 아끼려고 중간 값을 재계산한 갱신 횟수다. peak는 GPU 최대 할당량이다.",
        "첫 표는 학습, 두 번째 표는 같은 Val 96개의 구간 예측 결과다. 첫 epoch에 답변 형식 오류 등을 포함한 생성 실패가 1건 있었다. 실패한 영상도 0점으로 포함했다. 최종 평가에 사용할 가중치는 사전에 5 epoch로 정했다.",
        *_learning(ctx),
        "## 분할별 생성 비용",
        "여기서는 영상 수와 응답 수를 구분한다. 같은 영상에 여러 입력을 적용해 매번 가장 확률이 높은 토큰을 고르는 방식(greedy)으로 답을 만들었다. Train은 256개 × 6조건, Val은 96개 × 13조건(원본 7개와 GT-SFT 6개), Test는 256개 × 9조건(원본 7개와 GT-SFT 2개)이다. 총 5,088개 응답을 한 번씩 센 기록이다. 이전 응답을 재사용한 경우에도 최초 생성 비용을 포함하므로 실제 경과 시간과 다르다. 후속 강화학습 비용은 여기서 제외했다.",
        table(["분할","응답","입력 token","생성 token","forward","초","peak GiB"],[
            [r["label"],r["n"],int(r["input_tokens"]),int(r["output_tokens"]),int(r["forwards"]),num(r["seconds"]),num(r["peak_gib"])] for r in g]),
        "아래 두 표는 한 영상당 비용이다. 맨 마지막 행은 초당 2장으로 한 번 답하고 프레임을 더한 뒤 다시 답한 두 번의 비용을 합친 값이다. 새 프레임은 전에 보지 않은 원본 프레임 수다. forward는 모델을 실행한 횟수다. 입력 토큰 수에는 영상과 시간 정보, 지시문을 포함한다. 초 단위 시간은 전처리를 뺀 모델 연산 시간이다. peak는 최대 GiB, 나머지 비용은 영상별 평균이다."])
    return blocks


def _sampling(run,out):
    """Use the same audited frame records and figures as the RL comparison."""
    from . import sampling_report as sr
    records=[]; totals=[]
    for scope in ('test','val'):
        keys=sr.KEYS if scope=='test' else display_order([k for k in sr.KEYS if k!='untrained']+[f'epoch_{i}-B' for i in range(1,5)])
        data=[x for x in sr.collect(scope) if x['method'] in keys]
        data.sort(key=lambda r:keys.index(r['method']))
        records.extend(data)
        totals.extend(sr.summary(data,k) for k in keys)
    for name,rows in [('queries',records),('summary',totals)]:
        sr.save(run/'metrics'/('sampling_'+name+'.csv'),rows)
    a={r['method']:r for r in totals if r['split']=='test'}
    pictures=sr.figures(run,out,a)
    p=[x for x in records if x['split']=='test' and x['method']=='U']
    return a,p,pictures

def paired(z):
    labels=dict(U_B='Zero-shot에서 2 → 약 3 FPS',U_P='Zero-shot에서 재사용 → 새 프레임',
                P_B='Zero-shot에서 2 FPS → 재사용',sft_B_B='2 FPS에서 Zero-shot → GT-SFT',
                sft_U_U='약 3 FPS에서 Zero-shot → GT-SFT',sft_U_sft_B='GT-SFT에서 2 → 약 3 FPS',
                interaction='학습 전후의 프레임 추가 효과 차이')
    return table(['바꾼 조건','영상 수','mIoU 차이(점) [95%]','개선 / 동률 / 악화','R@0.5 차이(%p) [95%]'],[
        [labels[r['name']],r['delta_n'],ci(r,'delta'),f"{r['gain']} / {r['tie']} / {r['loss']}",
         ci(r,'r05_delta') if 'r05_delta' in r else '—'] for r in z['tables']['paired']])

def _confidence_detail(z,measure,out):
    rec=z['conf']['by'][measure]
    parts=_confidence_appendix(z,measure,out)
    lm=rec['models'][2]
    lo,hi=rec['quintiles'][0],rec['quintiles'][-1]
    q5=next(r for r in rec['transitions'] if r['group']=='Q5_misses')
    return [parts[0],f"이 절에서는 {z['scope'].title()} {z['n']}개 영상에 원본 모델을 사용했다. 첫 답을 정상적으로 읽었고 확신도도 계산할 수 있는 영상은 {rec['n']}개였다. 확신도만 누락된 영상은 {rec['missing']}개였다. 이 중 두 입력 조건을 모두 비교할 수 있는 {rec['paired']}개로 개선량을 추정했다.",
            f"**1. 초당 2장으로 처음 답할 때 확신도가 낮으면 프레임을 더 넣었을 때 더 나아졌나?** 확신도가 가장 낮은 Q1에서 평균 점수는 {ci(lo,'du')}점, 가장 높은 Q5에서 {ci(hi,'du')}점 변했다. 표의 두 점수 열은 각각 프레임을 늘리기 전과 후의 mIoU다. D는 영상 길이(초)다.",
            parts[2],parts[8],
            "**2. 같은 수의 프레임을 다른 위치에 넣으면 얼마나 달라졌나?** 각 칸은 먼저 적은 조건에서 뒤의 조건을 뺀 mIoU 차이다. 괄호 안은 비교한 영상 수다. ‘지역’은 영상을 길이가 같은 네 구간으로 나눠 한 구간에만 프레임을 더한 네 실험을 뜻한다. ‘지역 최선’은 GT를 확인한 뒤 가장 좋은 점수를 고른 값이다.",parts[3],
            f"**3. tIoU가 0.5 이상으로 올랐나?** 원본 모델의 2 FPS 답과 전 구간에 프레임을 더한 답을 비교했다. Q5에서 처음에 틀린 {q5['misses']}개 중 {q5['corrected']}개가 기준을 새로 충족했다. 전체 행과 하위 집단은 겹친다. 기준 충족 순증은 교정 수에서 훼손 수를 뺀 값이다.",parts[4],
            "**4. 처음 점수가 비슷한 영상끼리 비교할 수 있나?** 행은 첫 tIoU 범위이고 열은 확신도 순서다. 각 칸은 영상 수, 평균 첫 tIoU(0–1), 프레임 추가 후 평균 점수 변화(점) 순이다. †는 영상이 1–9개인 칸, NA는 관측값이 없는 칸이다. "+support(rec),
            parts[6],parts[9],
            f"**5. 첫 점수와 영상 길이를 고려하면 차이가 남나?** 첫 세 행은 같은 질문을 M0, M1, M2로 분석한 결과다. 주 분석인 M2에서 확신도 75백분위와 25백분위 사이의 예상 개선량 차이는 {ci(lm,'beta')}점이었다. {relation(lm)} 나머지 행은 추가 변수나 비교 대상을 바꿔 결과가 얼마나 달라지는지 보여 준다.",
            parts[7],parts[10]]

def documents(ctx):
    run,out=ctx["run"],ctx["out"]
    v,t=ctx["val"],ctx["test"]
    a,p,(changes,locations,coverage)=_sampling(run,out)
    c=t["conf"]["by"]["confidence"]
    cv=v["conf"]["by"]["confidence"]
    inter=_p(t,"interaction")
    raw=t["conf"]["counts"]
    alt=t["conf"]["by"]["c_int"]["models"][2]
    b,u,s,su,o,e,h=[a[k] for k in ('B','U','GT-SFT-B','GT-SFT-U','untrained','entropy-rl','tiou-rl')]
    def vec(field):return np.array([x[field] for x in p])
    added=vec('new_frames');fps=vec('source_fps');D=vec('duration_s')
    def first(z):return f"{z['bin_0']:,}장({100*z['bin_0']/z['new']:.1f}%)"
    def short(z):return f"{z['miou']:.2f}"
    def strongest(sign):
        r=max(p,key=lambda x:sign*x['delta'])
        return f"[{r['video_id']} · {r['delta']*100:+.1f}점](../../../method-comparison/viewer.html#ref=B&vs=U&sample={r['sample_key']})"
    n=t['n']
    sg=_p(t,'sft_B_B');ug=_p(t,'U_B')
    low,high=c["quintiles"][0],c["quintiles"][-1]
    high_miss=next(x for x in c['transitions'] if x['group']=='Q5_misses')
    m=c["models"][2]
    body=[
        f"# Zero-shot · GT-SFT · Charades-TimeLens pilot · Test {n} query",
        "‘사람이 문을 여는 장면’처럼 문장 하나를 주고 영상에서 그 행동이 시작되고 끝나는 시각을 맞히는 실험이다. **GT를 보여 주며 모델을 학습하는 것과, 같은 영상에서 더 많은 화면을 보여 주는 것 중 어느 쪽이 도움이 될까?**",
        f"방법마다 같은 Test 영상 {n}개를 평가했다. 영상마다 문장은 하나다. 원본 Qwen3-VL-8B-Instruct를 그대로 쓴 조건을 **Zero-shot**, 별도 Train 영상 256개로 GT 시각을 다섯 차례 학습한 조건(5 epoch)을 **GT-SFT**라고 부른다.",
        f"**초당 2장씩 같은 화면을 보여 줬을 때 학습의 효과가 가장 뚜렷했다.** 예측 구간이 GT와 얼마나 겹치는지 100점 만점으로 계산한 평균 점수(mIoU)는 Zero-shot {short(b)}점에서 GT-SFT {short(s)}점으로 **{100*sg['delta']:.2f}점** 올랐다. 반면 학습하지 않은 모델에 영상 전체에서 화면을 더 뽑아 초당 약 3장씩 보여 주면 평균 {short(u)}점이었다. 이 {100*ug['delta']:.2f}점 차이는 영상 표본에 따라 방향이 바뀔 수 있다.",
        "## 1. 모델과 입력을 따로 바꾸면 어떤 차이가 나나",
        "프레임은 영상에서 뽑은 화면 한 장이다. FPS는 1초에 몇 장을 사용하는지 나타낸다. 아래 표에서 가로로 읽으면 같은 모델에 프레임을 더한 효과, 세로로 읽으면 같은 입력에서 모델을 학습한 효과를 볼 수 있다. 각 칸은 Test 전체의 평균 점수다.",
        table(['모델','초당 2장 목표','전 구간에 추가해 평균 약 3장','프레임 추가 효과(점) [95% 구간]'],[
            ['Zero-shot',short(b),short(u),ci(ug,'delta')],['GT-SFT',short(s),short(su),ci(_p(t,'sft_U_sft_B'),'delta')]]),
        f"**같은 프레임으로 학습 전후를 비교하면** 2 FPS에서 {ci(sg,'delta')}점, 약 3 FPS에서 {ci(_p(t,'sft_U_U'),'delta')}점 차이가 났다. 대괄호는 같은 영상들을 다시 뽑아 계산한 차이의 95% 신뢰구간이다. 2 FPS에서만 이 구간 전체가 0보다 높았다. 점수 차이는 반올림하기 전에 계산했다.",
        "### 한 영상의 점수는 어떻게 정하나",
        "데이터셋이 제공한 시작과 종료 시각을 **GT**라고 쓴다. 예측과 GT가 겹치는 시간을 두 구간 중 적어도 하나에 속하는 전체 시간으로 나누면 **tIoU**다. 예를 들어 GT가 2–6초이고 예측이 2–4초라면 겹친 2초를 전체 4초로 나눠 0.5점이 된다. 영상별 tIoU를 평균해 100을 곱하면 mIoU다.",
        f"**R@0.5**는 tIoU가 0.5 이상인 영상의 비율이다. 이 기준에서 2 FPS로 맞힌 영상은 Zero-shot {sg['hits']}개에서 GT-SFT {sg['hits']+sg['net']}개로 늘었다. 처음 틀린 {sg['misses']}개 중 {sg['corrected']}개를 새로 맞혔지만, 처음 맞힌 {sg['hits']}개 중 {sg['harmed']}개는 틀렸다. R@0.3과 R@0.7도 같은 방식으로 기준만 바꾼다. 네 지표 모두 높을수록 좋다.",
        "## 2. 같은 Test 영상에서 모든 방법 비교",
        f"영상은 {D.min():.1f}–{D.max():.1f}초이고 길이의 중앙값은 {np.median(D):.1f}초다. 표는 방법마다 같은 {n}개 영상을 모두 평가한 결과다. 모든 행의 개선·동률·악화는 **Zero-shot 2 FPS**와 한 영상씩 비교한 tIoU 변화다. 0.5를 넘지 못하더라도 전보다 점수가 오르면 개선으로 센다.",
        "‘uniform’은 영상 전체에 목표 시각을 일정한 간격으로 배치한다는 뜻이다. 추가 방식은 2 FPS로 뽑은 기본 프레임을 그대로 두고 그 사이에 원본 화면을 더 넣는다. 재사용 조건은 새 화면 대신 기존 화면을 한 번 더 보여 준다. 사분구간은 영상을 시간 순서대로 4등분한 구간이다. 각 구간에만 화면을 더하는 실험은 원본 모델로 진행했다.",
        "‘모델이 추가 시각 선택’에서는 원본 모델이 어느 시각에 화면을 더 볼지 정한다. 후속 실험인 **Entropy RL**은 두 번째 답에서 모델의 불확실성이 줄면, **tIoU RL**은 GT와 겹치는 정도가 늘면 보상을 주어 이 시각 선택만 학습했다. 두 방법 모두 최종 구간을 답하는 모델은 학습 전과 같다.",
        table(['방법','mIoU 점','R@0.3 %','R@0.5 %','R@0.7 %','개선 / 동률 / 악화(개)'],[[z['label'],*[f"{z[f]:.2f}" for f in ('miou','r03','r05','r07')],f"{z['gain']} / {z['tie']} / {z['loss']}" if z!=b else '기준'] for z in a.values()]),
        changes,
        f"GT-SFT 2 FPS는 {s['gain']}개에서 개선, {s['tie']}개에서 동률, {s['loss']}개에서 악화됐다. Zero-shot에서 전 구간에 프레임을 더했을 때는 각각 {u['gain']}개, {u['tie']}개, {u['loss']}개였다. 평균 점수는 변화 폭에도 영향을 받는다. 예를 들어 원본 모델이 추가 시각을 고르면 개선된 영상({o['gain']}개)이 악화된 영상({o['loss']}개)보다 많았지만 평균은 {short(b)}점에서 {short(o)}점으로 떨어졌다.",
        f"프레임을 더해 가장 많이 나아진 영상은 {strongest(1)}, 가장 많이 나빠진 영상은 {strongest(-1)}다. 두 링크는 **Zero-shot에서 전 구간에 프레임을 더한 경우**의 양 극단을 보여 준다.",
        "## 3. 새로 뽑은 화면은 영상 어디에 있었나",
        f"원본 파일은 초당 {fps.min():.2f}–{fps.max():.2f}장이다. 이 중 2 FPS를 목표로 뽑은 기본 화면은 Test 전체를 합쳐 {b['frames']:,}장이다. 초 단위로 장수를 정해 실제 입력은 영상별로 평균 {b['fps']:.2f} FPS({b['fps_min']:.2f}–{b['fps_max']:.2f})였다.",
        f"프레임을 늘린 각 방법은 여기에 **{u['added']:,}장**을 더해 총 {u['frames']:,}장을 넣었다. 한 영상당 평균 {added.mean():.1f}장, 중앙값 {np.median(added):.0f}장, 범위 {added.min()}–{added.max()}장을 더했다. 입력 장수를 영상 길이로 나눈 뒤 영상별로 평균하면 {u['fps']:.2f} FPS({u['fps_min']:.2f}–{u['fps_max']:.2f})다. 일부에 몰아넣은 경우에도 영상 전체에 대한 평균이다.",
        "모델이 더 보고 싶다고 출력한 시각과 실제로 읽은 프레임의 시각은 다를 수 있다. 예를 들어 3초를 고르면 시스템은 3초 근처에서 아직 쓰지 않은 이웃한 원본 화면 두 장을 찾는다. 모델은 두 화면을 묶어 평균 시각으로 읽지만, 아래 그림은 **각 화면의 원본 재생 시각(PTS)**을 따로 센다.",
        f"길이가 다른 영상을 모두 10등분했다. 30초 영상에서 첫 칸은 시작부터 3초 전까지다. 한 행의 분모는 그 방법으로 새로 뽑은 {u['new']:,}장이다. 첫 칸에는 전 구간에 일정 간격으로 추가한 조건은 {first(u)}, 원본 모델이 위치를 고르면 {first(o)}, Entropy RL은 {first(e)}, tIoU RL은 {first(h)}이 들어갔다. 기본 화면은 이 계산에서 뺐다.",
        locations,
        f"원본 모델, Entropy RL, tIoU RL은 각각 {o['requests']:,}개 시각을 골랐다. 같은 영상 안에서 같은 시각을 다시 고른 횟수는 순서대로 {o['repeated']}, {e['repeated']}, {h['repeated']}회다. 한 번 쓴 화면은 건너뛰므로 중복 시각에도 새 화면을 넣었다. 출력 시각과 두 화면의 평균 재생 시각 사이의 절대 차이를 전체 시각에 걸쳐 평균하면 각각 {o['offset_s']:.3f}초, {e['offset_s']:.3f}초, {h['offset_s']:.3f}초다.",
        "### GT 장면이 담긴 새 화면이 많으면 더 많은 영상에서 그 장면을 봤을까",
        f"전 구간에 추가하면 새 화면 {u['new']:,}장 중 GT 구간에 들어간 화면은 {u['in_gt']:,}장이다. Entropy RL은 {e['in_gt']:,}장으로 더 많았다. 하지만 그 화면들이 한 장이라도 들어간 영상은 Test {n}개 중 각각 **{u['hit']}개와 {e['hit']}개**다. 같은 영상에서 여러 장을 골라도 영상 수에는 한 번만 들어가기 때문이다.",
        coverage,
        f"파란 막대는 전체 새 화면 중 GT 안에 있는 비율이다. 초록 막대는 전체 영상 중 GT 안에 새 화면이 한 장이라도 있는 비율이다. 이런 영상만 골라 평균하면 GT에 들어간 새 화면은 전 구간 추가에서 {u['in_gt']/u['hit']:.1f}장, Entropy RL에서 {e['in_gt']/e['hit']:.1f}장, tIoU RL에서 {h['in_gt']/h['hit']:.1f}장이다. 두 학습 방법은 일부 영상에서 여러 장을 뽑았다. 이 사실만으로 성능이 떨어진 원인을 단정할 수 없다.",
        "표의 ‘영상별 평균’은 영상마다 새 화면 중 GT 안에 있는 비율을 먼저 구하고 모든 영상에 같은 가중치를 준 값이다. ‘GT 안의 장수’ 옆 비율은 전체 장수를 합쳐 계산하므로 긴 영상의 영향이 더 크다.",
        table(['방법','새 화면 수','GT 안의 장수(비율)','영상별 평균 %','GT에 한 장 이상 / 256개','mIoU 점'],[
            [z['label'],f"{z['new']:,}",f"{z['in_gt']:,} ({100*z['in_gt']/z['new']:.1f}%)" if z['new'] else '—',f"{z['per_video_pct']:.1f}" if z['new'] else '—',z['hit'] if z['new'] else '—',f"{z['miou']:.2f}"] for z in a.values() if z['added']]),
        f"Zero-shot과 GT-SFT에 전 구간 추가로 넣은 화면은 같다. 프레임 재사용은 기존 화면 {a['P']['reused']:,}장을 다시 넣어 새 화면이 0장이다. 이때는 새 화면의 GT 비율을 계산할 수 없다.",
        ' · '.join(ref(run/'metrics'/('sampling_'+name+'.csv'),out,label) for name,label in [('summary','조건별 통계 CSV'),('queries','영상별 프레임 수·위치·점수 CSV')] ),
        "## 4. 어떤 영상에서 tIoU가 0.5 이상으로 올랐나",
        f"이 절은 처음 설계한 9개 조건에서 Test {n}개를 비교한다. 기준은 모든 행에서 Zero-shot 2 FPS다. 처음 틀린 {sg['misses']}개 중 새로 맞힌 비율이 ‘교정’, 처음 맞힌 {sg['hits']}개 중 새로 틀린 비율이 ‘훼손’이다. 예를 들어 전 구간에 프레임을 더한 Zero-shot은 {ug['corrected']}개를 고쳤고 {ug['harmed']}개를 놓쳐 기준을 충족한 영상이 {ug['net']}개 늘었다.",
        _performance(t),
        "시작과 끝을 읽을 수 없으면 ‘parse 실패’로 센다. 답변이 끝나기 전에 생성이 멈추거나 유효한 구간을 읽지 못하면 0점으로 채점한다. 파일 오류처럼 평가 자체를 하지 못한 경우에만 비교에서 제외한다. 이번 Test는 모든 조건에서 256개를 채점했다.",
        "### 같은 영상에서 한 가지 조건만 바꾼 차이",
        "아래 그림은 두 조건의 차이와 그 불확실성을 보여 준다. 한 영상에서 조건을 바꾼 뒤의 tIoU에서 바꾸기 전의 tIoU를 뺀 다음 평균했다. 그림에서는 빼기 기호 앞의 조건이, 표에서는 화살표 뒤의 조건이 더 좋을 때 양수가 된다. R@0.5의 차이는 두 기준 충족률을 뺀 퍼센트포인트(%p)다.",
        diagram(t["figures"],out,"paired_effects","Test 조건별 점수 차이"),
        paired(t),
        f"마지막 행은 프레임을 늘렸을 때의 점수 변화가 학습 전보다 얼마나 커졌는지 비교한다. GT-SFT에서 {pts(_p(t,'sft_U_sft_B')['delta'])}점, Zero-shot에서 {pts(ug['delta'])}점 변했으므로 두 변화의 차이는 {ci(inter,'delta')}점이다. {evidence(inter,'delta')}",
        "앞의 전체 비교표와 그림은 저장된 점수의 부호로 개선·동률·악화를 센다. 이 절의 비교표는 계산 오차를 고려해 tIoU 차이의 절댓값이 0.0000000001 이하인 경우를 동률로 센다. 재사용 조건의 I52A6 영상은 이 기준에 따라 악화에서 동률로 바뀐다. 평균과 기준 충족률은 같다.",
        "## 5. 첫 답에 확신이 적을 때 프레임을 더 보여 주면 더 유리할까",
        f"**이 실험에서는 그런 경향을 확인하지 못했다.** 여기서는 학습 전 모델이 초당 2장으로 답한 뒤 영상 전 구간에 프레임을 더했을 때의 점수 변화를 본다. 첫 답을 읽을 수 있는 Test {raw['valid_B']}개 중 {c['n']}개에서 확신도(confidence)를 구했고 두 답을 비교할 수 있는 {c['paired']}개를 분석했다. 처음에 GT와 전혀 겹치지 않은 구간도 포함했다.",
        "확신도는 모델이 시작과 끝의 초 단위 숫자를 쓸 때 후보 중 얼마나 한쪽으로 기울었는지 나타낸다. 각 자리에서 확률이 높은 후보 30개를 비교해 가장 불확실한 자리의 점수를 사용했다. 큰 값일수록 한 후보를 강하게 선호했다는 뜻이다. 실제로 맞힐 확률과는 다를 수 있다.",
        f"확신도 순으로 영상을 다섯 그룹에 나눴다. 가장 낮은 Q1은 {low['n']}개에서 {ci(low,'du')}점, 가장 높은 Q5는 {high['n']}개에서 {ci(high,'du')}점 변했다. Q5에서도 처음 틀린 {high_miss['misses']}개 중 {high_miss['corrected']}개가 기준을 새로 충족했다. 표의 두 점수는 프레임을 늘리기 전과 후의 mIoU다. D는 영상 길이(초)다.",
        group_table(c),
        diagram(t["figures"],out,"confidence_quintiles","Test 확신도 그룹별 점수 차이"),
        "### 처음 GT에 얼마나 가까웠는지와 영상 길이를 고려한 비교",
        "처음부터 잘 맞힌 영상은 점수가 더 오를 여지가 적다. 그래서 확신도만 본 경우(M0), 첫 tIoU를 함께 고려한 경우(M1), 영상 길이까지 고려한 경우(M2)를 비교했다. Q25와 Q75는 확신도 순으로 각각 25%, 75% 지점이다. 각 지점에서 예상한 점수 변화를 비교했다.",
        model_table(c["models"][:3]),
        f"주 분석인 M2에서 높은 확신도(Q75)의 예상 개선량에서 낮은 확신도(Q25)의 예상 개선량을 빼면 {ci(m,'beta')}점이다. 음수라면 확신도가 낮을수록 더 좋아졌다는 뜻이다. 이번에는 95% 구간이 0을 가로질렀다. 모든 토큰 후보를 사용한 대체 확신도(C_int)로 바꿔도 차이는 {ci(alt,'beta')}점이었다.",
        "다음 그림은 첫 tIoU 범위 다섯 개와 확신도 그룹 다섯 개를 교차한 결과다. 같은 행에서 왼쪽과 오른쪽을 비교하면 첫 점수가 비슷할 때의 변화를 볼 수 있다. "+support(c),
        diagram(t["figures"],out,"confidence_heatmap","Test 첫 tIoU와 확신도별 점수 변화"),
        "아래 가로선은 확신도 두 지점의 예상 개선량 차이에 대한 95% 구간이다. 두 그룹의 영상 수가 모두 충분한 경우가 드물어 보정 방법이 달라지면 추정치도 흔들릴 수 있다.",
        diagram(t["figures"],out,"confidence_coefficients","Test 보정 방법별 예상 개선량 차이"),
        "## 7. 변화 폭이 가장 큰 실제 사례",
        "각 비교에서 점수가 가장 많이 오른 영상과 가장 많이 떨어진 영상을 하나씩 골랐다. 동률일 때는 영상에 연결된 표본 ID 순서를 따랐다. 링크를 열면 같은 영상에서 GT와 두 예측을 재생할 수 있다. 네 사례는 변화 폭이 극단적인 예시다.",
        _examples(t),
        f"## 8. 별도 검증 영상 Val {v['n']}개에서는 어땠나",
        f"Val은 학습 경과를 확인하는 데 쓴 별도 영상이다. Zero-shot에서 전 구간에 프레임을 더하면 평균 {ci(_p(v,'U_B'),'delta')}점 변했다. Test에서 관측한 {ci(ug,'delta')}점과는 차이가 있다. 두 분할의 영상을 합산하지 않았다. Val의 확신도 75백분위와 25백분위의 예상 개선량 차이는 M2에서 {ci(cv['models'][2],'beta')}점이었다.",
        "아래 표에서 교정과 훼손의 기준은 Val의 Zero-shot 2 FPS다. 그래프 왼쪽은 같은 검증 영상을 매 epoch 채점한 결과이고 오른쪽은 Train의 GT 예측 오차다. 5회 학습 후 가중치를 쓰기로 미리 정해 두었다.",
        _performance(v),
        diagram(v["figures"],out,"learning_curve","Val 성능과 Train 손실"),
        "## 해석 범위와 재현",
        "Train 256개, Val 96개, Test 256개는 서로 다른 영상이다. 영상마다 입력 문장 하나를 고정했다. 이전 pilot 96개 중 88개를 Val에 넣었다. Test 영상은 모두 과거 전체 집계에는 들어간 적이 있다. 공개 자료 중 일부를 학습에 사용한 자체 분할이므로 이 점수는 전체 벤치마크의 공식 성능과 직접 비교할 수 없다.",
        "95% 신뢰구간은 같은 영상의 모든 조건을 묶어 영상 단위로 복원추출하는 paired bootstrap으로 구했다. seed 42로 2,000회 반복한 뒤 2.5, 97.5백분위를 취했다. 확신도 그룹과 순위는 고정하고 회귀식을 매번 다시 맞췄다. 학습을 반복할 때의 변동이나 여러 비교를 동시에 했을 때의 영향은 반영하지 않았다. 모델이 하나로 묶어 읽는 두 프레임의 시간 간격도 기본 화면과 추가 화면에서 다르다.",
        "[부록 · 비용, 실패, 학습, 민감도 분석](APPENDIX.md) · [설정·실행·재현 명령](SPECIFICATION.md) · "
        +ref(run/"metrics/test/baseline/wide.csv",out,"Test query별 CSV")+" · "+ref(run/"metrics/val/baseline/wide.csv",out,"Val query별 CSV"),
    ]
    appendix = [
        f"# Zero-shot · GT-SFT 부록 · Charades-TimeLens pilot · Test {t['n']} query",
        "이 부록은 영상 속 행동의 시작·종료 시각을 맞히는 실험에서 어떤 영상을 썼고 각 수치를 어떻게 계산했는지 보여 준다. Zero-shot은 원본 모델, GT-SFT는 GT 구간으로 학습한 모델이다. 앞부분에는 학습과 비용을, 뒷부분에는 검증용 Val 96개와 최종 평가용 Test 256개의 세부 결과를 따로 실었다.",
        "[주 보고서](REPORT.md) · [실행 명세](SPECIFICATION.md)",
        *_accounting(ctx),
    ]
    for z in (v,t):
        appendix.extend(["### "+z["scope"].title()+" · 경로별 연산량",_costs(z)])
    appendix.extend([
       "## 지표와 공통 분모",
       "영상별 기본 입력은 목표 2 FPS로, 1초당 화면 두 장을 일정 간격으로 골랐다. 전 구간 추가는 여기에 영상 전체에서 화면을 더 골라 평균 약 3 FPS를 넣었다. 이 두 조건에서 GT 구간과 예측 구간의 겹친 길이를 합집합 길이로 나누면 각각 첫 점수(I0)와 프레임 추가 후 점수가 된다. 두 번째 점수에서 I0를 뺀 것이 개선량이다.",
       "tIoU가 0.5 이상이면 기준을 충족한 것으로 센다. 첫 예측이 기준에 미달했던 영상에서 기준을 충족한 비율이 교정률이다. 첫 예측이 기준을 충족했던 영상에서 반대로 기준에 미달한 비율이 훼손율이다. R@0.3, R@0.5, R@0.7은 전체 영상에서 tIoU가 각 기준 이상인 비율이다. 주 보고서에서 세 기준 충족률을 함께 비교했다.",
       "원자료의 tIoU는 0–1이며 반올림하거나 영상 끝으로 잘라내지 않았다. mIoU와 차이는 100배 한 점수로, "
       "정확도 차이는 %p로 썼다. 개별 차이는 −1–1이고 두 차이의 차이인 상호작용은 −2–2다. "
       "개선·악화는 원자료 차이가 ±10⁻¹⁰을 넘을 때로 집계했다. 분모가 0이면 NA다. "
       "생성 실패는 0점으로 남기고 복구 불가능한 파일·메모리 오류 또는 공통 채점에 필요한 특징 결측은 해당 비교에서 제외한다.",
       "### 확신도는 어떻게 구하나",
       "첫 답의 숫자를 쓸 때 확률이 한 후보에 집중되면 확신도가 높고, 여러 후보에 퍼지면 낮다. 주 지표는 확률이 높은 30개 후보만 비교해서 가장 자신 없던 한 자리로 결정한다. 보조 지표 C_int는 전체 후보를 사용해 시작과 종료 시각에 같은 비중을 둔다. 두 지표 모두 클수록 확신이 강하다. Q1은 확신도가 낮은 20%, Q5는 높은 20%다.",
       "B에서 시작·종료 정수부의 각 token에 대해 raw top-30 logits을 다시 정규화해 자연로그 entropy H₃₀을 구한다. "
       "주 지표는 이 token 전체에 대한 min(1 − H₃₀ / ln 30)이다. C_int는 전 어휘 FP32 entropy를 경계별로 평균한 Hs와 He에서 "
       "1 / ((Hs + He)/2 + 10⁻⁸)로 구한다. 정수부 밖의 token을 제외하고 다자리 token은 한 번만 센다. "
       "각 지표를 독립적으로 순위화한다. 동률의 평균순위 r로 p = (r − 0.5)/n, Q = 1 + floor(5p), x = 2p − 1을 계산한다.",
       "### 확신도가 다른 두 영상의 개선량은 어떻게 비교하나",
       "M0는 프레임을 추가한 뒤의 점수 변화를 확신도 순위 x 하나로 설명한다. M1은 처음에 GT와 얼마나 겹쳤는지, M2는 거기에 영상 길이 D까지 고려한다. M2+는 예측 시각의 자릿수와 GT 길이의 영향도 확인하는 보조 분석이다.",
       "계산할 때 M0에는 상수와 x를 넣었다. M1은 I0, max(I0 − k, 0) 세 열(k = 0.3, 0.5, 0.7), "
       "I0가 정확히 0 또는 1인 두 지시변수를 더한다. M2는 log(D)를, M2+는 양쪽 정수부 자릿수와 log(GT 길이 / D)를 더한다. "
       "Q25·Q75 예측은 다른 공변량을 실제 값에 두고 p만 0.25·0.75로 바꾼 예측의 평균이다. "
       "두 예측의 차이가 x 계수다. 음수이면 낮은 confidence에서 개선량이 크다. 상수열은 제거하고 x가 식별되지 않는 반복은 구간에서 제외한다.",
       "### 추가 위치의 영향은 어떻게 계산하나",
       "영상을 같은 길이로 네 구간으로 나누고 매번 한 구간에만 새 화면을 더했다. 같은 영상을 네 번 평가해 네 점수를 얻었다. 지역 평균·최선·범위는 L1–L4가 모두 있는 영상에서 계산한다. 지역 최선은 GT를 보고 고른 진단치다. "
       "네 점수 중 최댓값과 최솟값의 차이는 위치 민감도다. 분위별 보조 비교의 괄호는 공통 n이다. "
       "표의 각 95% 구간은 영상 단위 paired bootstrap 2,000회에서 얻었다.",
    ])
    for z in (v,t):
        appendix.extend([f"## {z['scope'].title()} · pilot {z['n']} query","각 행의 분모는 해당 조건의 전체 영상 수다. 답변에서 시각을 읽지 못한 경우(parse 실패), 종료 신호를 내지 않은 경우(EOS 미도달), 끝이 시작보다 늦지 않은 경우(무효 구간)를 확인했다. 이 중 하나라도 있으면 생성 실패로 센다.",_performance(z,details=True)])
        if z is v:
            appendix.extend(["아래 표는 화살표 뒤의 방법에서 앞의 방법을 뺀 점수 차이다. 마지막 행은 전 구간에 프레임을 더한 효과가 GT-SFT에서 Zero-shot보다 얼마나 커졌는지 나타낸다.",paired(z),diagram(z["figures"],out,"paired_effects","Val 조건별 점수 차이")])
        for m in MEASURES:
            appendix.extend(_confidence_detail(z,m,out))
        md = run/"metrics"/z["scope"]
        appendix.append(" · ".join(ref(md/(name+".csv"),out,title) for name,title in (
            ("baseline/performance","전체 지표"),("baseline/paired","대응 차이"),("baseline/cost","비용"),("baseline/wide","query별 결과"),
            ("confidence/models","회귀"),("confidence/cells","5×5 셀"))))
    return "\n\n".join(body)+"\n","\n\n".join(appendix)+"\n"
