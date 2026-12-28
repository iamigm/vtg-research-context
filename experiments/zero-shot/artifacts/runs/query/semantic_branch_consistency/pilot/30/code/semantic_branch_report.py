"""CPU-only analysis, Markdown reports and validation for semantic branching."""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
import hashlib
import json
import math
import os
from pathlib import Path
import random
from urllib.parse import quote

ROOT = Path('/home/irteam/experiments/zero-shot')
REL = Path('query/semantic_branch_consistency/pilot/30')
OUT = ROOT/'artifacts/runs'/REL
RESULTS = ROOT/'results'/REL
ARMS = ('conditioned_branches', 'conditioned_paraphrases', 'unconditioned_branches')
METHODS = ('baseline',) + ARMS
METRICS = ('mIoU', 'R@.3', 'R@.5', 'R@.7')
LE = (0.,30.,60.,120.,180.,float('inf'))
RE = (0.,.05,.10,.20,.40,1.0000000001)
LL = ('[0,30)','[30,60)','[60,120)','[120,180)','[180,∞)')
RL = ('[0,.05)','[.05,.10)','[.10,.20)','[.20,.40)','[.40,1]')

def read(p, default=None):
    return json.loads(Path(p).read_text()) if Path(p).exists() else default

def write(p, v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    t=p.with_name(p.name+f'.{os.getpid()}.tmp')
    t.write_text(v if isinstance(v,str) else json.dumps(v,ensure_ascii=False,allow_nan=False,indent=2)+'\n',encoding='utf-8');t.replace(p)

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()

def digest(v):
    return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

def finite(x):return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def mean(v):
    v=[x for x in v if finite(x)];return sum(v)/len(v) if v else None

def span(v):
    if isinstance(v,dict):
        if v.get('valid') is False:return None
        v=v.get('span')
    if isinstance(v,list) and len(v)==1 and isinstance(v[0],list):v=v[0]
    return list(map(float,v)) if isinstance(v,(tuple,list)) and len(v)==2 and all(finite(x) for x in v) and 0<=v[0]<v[1] else None

def iou(a,b):
    a,b=span(a),span(b)
    if a is None or b is None:return 0.
    intersection=max(0.,min(a[1],b[1])-max(a[0],b[0]))
    return intersection/((a[1]-a[0])+(b[1]-b[0])-intersection)

def medoid(base, branches):
    candidates=[('baseline',span(base))]+[(f'branch_{i}',span(b)) for i,b in enumerate(branches)]
    candidates=[(k,p) for k,p in candidates if p is not None]
    if not candidates:return None,None
    scores=[sum(iou(a,b) for j,(_,b) in enumerate(candidates) if i!=j) for i,(_,a) in enumerate(candidates)]
    return candidates[max(range(len(candidates)),key=lambda i:(scores[i],-i))]

def percentile(v,p):
    if not v:return None
    v=sorted(v);i=p*(len(v)-1);lo,hi=math.floor(i),math.ceil(i)
    return v[lo]+(v[hi]-v[lo])*(i-lo)

def bootstrap(rows,getter):
    strata=defaultdict(lambda:defaultdict(list))
    for r in rows:
        v=getter(r)
        if finite(v):strata[r['dataset']][r['video']].append(v)
    if sum(len(s) for s in strata.values())<2:return None
    counts={d:sum(map(len,c.values())) for d,c in strata.items()};total=sum(counts.values())
    units={d:list(c.values()) for d,c in strata.items()};rng=random.Random(42);draws=[]
    for _ in range(2000):
        value=0.
        for d,videos in units.items():
            v=[x for _ in videos for x in videos[rng.randrange(len(videos))]]
            value+=counts[d]/total*sum(v)/len(v)
        draws.append(value)
    return [percentile(draws,.025),percentile(draws,.975)]

def auroc(scores,errors):
    pos=[s for s,e in zip(scores,errors) if e and finite(s)];neg=[s for s,e in zip(scores,errors) if not e and finite(s)]
    return sum((p>n)+.5*(p==n) for p in pos for n in neg)/(len(pos)*len(neg)) if pos and neg else None

def metric(x,name):return x if name=='mIoU' else float(x>=float(name[2:]))
def score(r,method):return r['baseline_iou'] if method=='baseline' else r['arms'][method]['iou']
def fmt(x,pct=False):return f'{x*(100 if pct else 1):.2f}' if finite(x) else 'undefined'
def esc(x):return str(x).replace('|','&#124;').replace('\n',' ')
def table(head,rows):return '\n'.join(['| '+' | '.join(head)+' |','|'+'|'.join('---' for _ in head)+'|']+['| '+' | '.join(esc(x) for x in r)+' |' for r in rows])+'\n'
def link(p,out):return quote(os.path.relpath(Path(p).resolve(),Path(out).resolve()),safe='/')
def binid(x,edges):return next((i for i in range(len(edges)-1) if edges[i]<=x<edges[i+1]),None)

def arm_stats(base,groundings,gt):
    valid=[span(p) for p in groundings if span(p) is not None]
    c=mean([iou(a,b) for i,a in enumerate(valid) for b in valid[i+1:]])
    selected,pred=medoid(base,groundings)
    return dict(n_generated=len(groundings),n_valid=len(valid),n_invalid=len(groundings)-len(valid),C=c,
                A=mean([iou(base,p) for p in valid]) if span(base) else None,
                selected=selected,selected_span=pred,iou=iou(pred,gt),baseline_retained=selected=='baseline')

def analyze(sample,raw):
    gt=span(sample['span']);base=raw['baseline'];duration=sample['duration']
    row=dict(sample_key=sample['sample_key'],dataset=sample['dataset'],video=sample['video_path'],duration=duration,
             gt_ratio=(gt[1]-gt[0])/duration,baseline_iou=iou(base,gt),baseline_valid=span(base) is not None,
             arms={},cost=raw.get('cost',{}),matched=None)
    for arm in ARMS:
        data=raw['arms'][arm];grounds=data.get('groundings',[])
        result=arm_stats(base,grounds,gt)
        result.update(generated_queries=len(data.get('queries',[])),generator_status=data.get('status',data.get('generator',{}).get('status')),
                      ambiguous_selfreport=data.get('ambiguous'),truncated_groundings=sum(g.get('truncated',False) for g in grounds),
                      generator_truncated=data.get('generator',{}).get('truncated',False),
                      rejected_queries=len(data.get('rejected_queries',[])),duplicate_queries=data.get('duplicate_queries',0))
        row['arms'][arm]=result
    minimum=min(row['arms'][a]['n_valid'] for a in ARMS)
    if minimum>=2:
        matched=dict(K=minimum,arms={})
        for arm in ARMS:
            grounds=[g for g in raw['arms'][arm].get('groundings',[]) if span(g) is not None][:minimum]
            matched['arms'][arm]=arm_stats(base,grounds,gt)
        row['matched']=matched
    return row

def summarize(rows,ci=True):
    perf={}
    for method in METHODS:
        perf[method]={}
        for name in METRICS:
            delta=lambda r:metric(score(r,method),name)-metric(r['baseline_iou'],name)
            perf[method][name]=dict(value=mean([metric(score(r,method),name) for r in rows]),delta=mean([delta(r) for r in rows]),
                                    delta_ci95=bootstrap(rows,delta) if ci and method!='baseline' else None)
    consistency={}
    for arm in ARMS:
        avail=[r for r in rows if finite(r['arms'][arm]['C'])];errors=[r['baseline_iou']<.5 for r in avail]
        s=dict(C=mean([r['arms'][arm]['C'] for r in avail]),n_C=len(avail),n_missing_C=len(rows)-len(avail),
               A=mean([r['arms'][arm]['A'] for r in rows]),error_auroc=auroc([1-r['arms'][arm]['C'] for r in avail],errors),
               error_count=sum(errors),correct_count=len(errors)-sum(errors),
               C_error=mean([r['arms'][arm]['C'] for r in avail if r['baseline_iou']<.5]),
               C_correct=mean([r['arms'][arm]['C'] for r in avail if r['baseline_iou']>=.5]),
               A_error=mean([r['arms'][arm]['A'] for r in rows if r['baseline_iou']<.5]),
               K_distribution=dict(sorted(Counter(r['arms'][arm]['n_valid'] for r in rows).items())),
               baseline_retained=sum(r['arms'][arm]['baseline_retained'] for r in rows))
        for key in ('n_generated','n_valid','n_invalid'):s[key]=sum(r['arms'][arm][key] for r in rows)
        consistency[arm]=s
    paired=[]
    for arm in ('conditioned_branches','unconditioned_branches'):
        def diff(r):
            a,b=r['arms'][arm]['C'],r['arms']['conditioned_paraphrases']['C'];return a-b if finite(a) and finite(b) else None
        paired.append(dict(arm=arm,n=sum(finite(diff(r)) for r in rows),delta=mean([diff(r) for r in rows]),ci95=bootstrap(rows,diff) if ci else None))
    return dict(n_queries=len(rows),unique_videos=len({r['video'] for r in rows}),performance=perf,consistency=consistency,paired_consistency=paired)

def perf_table(rows,summary,with_ci=True):
    body=[]
    for method in METHODS:
        cells=[method,len(rows)]
        for name in METRICS:
            s=summary['performance'][method][name];cell=fmt(s['value'],True)
            if method!='baseline':
                cell+=f" (Δ {fmt(s['delta'],True)} pp)"
                if with_ci and s['delta_ci95']:cell+=' ['+', '.join(fmt(x,True) for x in s['delta_ci95'])+']'
            cells.append(cell)
        body.append(cells)
    suffix=' % (Δpp) [95% CI]' if with_ci else ' % (Δpp)'
    return table(['조건','query 수']+[m+suffix for m in METRICS],body)

def con_table(summary):
    return table(['조건','C','C 유효/결측 query','A','U 오류 AUROC','오류/정답 query'],[[a,fmt(s['C']),f"{s['n_C']}/{s['n_missing_C']}",fmt(s['A']),fmt(s['error_auroc']),f"{s['error_count']}/{s['correct_count']}"] for a,s in summary['consistency'].items()])

def render(samples,rows,summary,matched,raws,config,artifacts,output,final,errors):
    status='추론·집계 검증 완료 · 전체 후처리 상태는 status.json 참조' if final and not errors else '최종 검증 실패' if final else '실행 준비/진행 중 · 미완료'
    now=datetime.now(timezone(timedelta(hours=9))).isoformat(timespec='seconds')
    main=['# Semantic branch consistency · pilot30','',f'상태: **{status}**. 갱신 {now}. 완료 query {len(rows)}/{len(samples) or 30}. 완료 전 수치는 부분 결과다.','',
    '## 목적과 비교','',
    '최초 grounding을 참고해 query의 서로 다른 plausible interpretation을 만들고 각 interpretation을 fresh context에서 다시 grounding한다. branch disagreement가 baseline 오류와 연결되는지와 GT-free 선택이 original benchmark 성능을 바꾸는지는 별도로 확인한다.','',
    '고정 pilot300에서 dataset별 첫 10개를 기존 global 순서대로 선택한 pilot30이다. Charades-TimeLens·ActivityNet-TimeLens·QVHighlights-TimeLens 각 10 query이며 원래 benchmark 분포의 무작위 표본이 아니다. local Qwen3-VL-4B-Instruct로 baseline부터 새로 생성한다.','',
    f"frame sampling은 {config.get('frame_sampling_fps',2)} FPS, 목표 면적 {config.get('target_pixels',100352):,} pixels ±{config.get('area_tolerance',.1)*100:.0f}%, input order는 `{config.get('input_order','video_query')}`다. 모든 조건에서 같은 source frames·timestamp·실제 H×W·video tensor와 official TimeLens grounding template을 사용하며, 동적 total-token budget으로 입력을 줄이지 않는다. 모델 revision·generation 상한·실제 입력은 동결 설정과 query input metadata를 따른다.",'',
    table(['조건','해석 생성 입력/목적'],[['baseline','원본 query + 전체 video의 최초 grounding'],['conditioned_branches','전체 video + 원본 query + fresh baseline 응답; 서로 다른 plausible 의미'],['conditioned_paraphrases','동일 정보; 같은 의미를 보존하는 paraphrase'],['unconditioned_branches','전체 video + 원본 query; baseline 응답 없이 서로 다른 plausible 의미']]),'',
    '각 조건은 최대 3개를 생성하며, 모호하지 않으면 semantic branch 1개를 허용한다. 각 재-grounding은 전체 video와 해당 rewritten query만 포함한 새 user context이고 이전 답변·다른 branch·KV cache를 재사용하지 않는다. GT는 평가에만 사용한다. 최대 호출 수는 30×(baseline 1 + generator 3 + grounding 9)=390이며 실제 호출 수와 query 수는 구분한다.','',
    '## 지표와 사전 고정 선택 규칙','',
    'tIoU(a,b)=시간 구간의 교집합 길이/합집합 길이. mIoU=완료 query의 tIoU(prediction,original GT) 평균, R@τ=IoU≥τ인 query 수/완료 query 수(τ=.3/.5/.7). %는 100배이며 높을수록 original benchmark와 잘 일치한다. Δpp=100×(조건−baseline). 완료 query의 invalid/missing prediction은 IoU=0; 미실행 query는 부분 결과 분모에서 제외한다.','',
    'branch consistency C=2/[K(K−1)]×Σ(i<j)tIoU(pᵢ,pⱼ), K는 유효 branch 수다. K<2는 undefined다. initial agreement A=ΣᵢtIoU(p₀,pᵢ)/K이며 baseline 또는 모든 branch가 invalid이면 undefined다. C/A는 구간 일치 지표이고 정확성 지표가 아니다. paired ΔC는 해당 branch와 paraphrase의 C가 모두 있는 query만 사용한다.','',
    'uncertainty U=1−C의 오류 AUROC=P(U_error>U_correct)+0.5P(tie); baseline 오류는 IoU<.5다. AUROC가 높을수록 baseline 오류를 잘 분리하며 .5는 무작위 수준이다. 오류/정답 한 class가 없으면 undefined로 둔다. 결측 C를 confidence로 임의 대체하지 않는다.','',
    'GT-free medoid는 유효 baseline과 해당 조건의 유효 branch 중 다른 후보와의 tIoU 합이 최대인 후보다. 동률이면 baseline, 이후 원래 branch 순서다. 후보 선택·tie-break에 GT를 사용하지 않는다. baseline만 있으면 baseline을 유지하고 유효 후보가 전혀 없으면 실패다. 유효 baseline과 branch 1개만 있으면 두 후보 점수가 항상 같아 baseline을 유지한다. 이 경우 선택 성능이 바뀌지 않는 것은 selector 구조의 결과이기도 하다.','',
    'paired 변화의 95% CI는 dataset별 video cluster 복원 추출 2,000회(seed42)의 percentile 구간이다. 같은 video의 query는 함께 움직이며 dataset 가중치는 원래 평가 query 수 비율이다. 작은 탐색적 표본의 구간으로 일반화나 유의성을 확정하지 않는다.','',
    '## 현재 성능','',perf_table(rows,summary),'',
    f"현재 {len(rows)} query / 고유 video {summary['unique_videos']}개를 집계했다. baseline invalid는 {sum(not r['baseline_valid'] for r in rows)} query다. 완료 query에서 기록한 실제 model calls={sum(r['cost'].get('calls',0) for r in rows)}, generated tokens={sum(r['cost'].get('generated_tokens',0) for r in rows)}. 진행 중 query의 호출은 여기 포함되지 않으며 실행 상태와 로그에서 확인한다.",'',
    '## Consistency와 baseline 오류','',con_table(summary),'',
    table(['비교 (−conditioned_paraphrases)','paired query 수','ΔC','95% CI'],[[s['arm'],s['n'],fmt(s['delta']),', '.join(fmt(x) for x in s['ci95']) if s['ci95'] else 'undefined'] for s in summary['paired_consistency']]),'',
    '## 해석 범위','',
    '서로 다른 의미가 실제로 다른 사건을 가리키면 낮은 consistency가 정상일 수 있다. original GT는 대안 해석의 유일한 정답이 아니므로 branch별 의미의 진실성을 판정하지 않는다. 높은 C도 anchoring, query insensitivity, 동일한 오류 반복으로 발생할 수 있다. `ambiguous`는 모델 self-report이며 독립적인 ambiguity label이나 사람의 의미 audit이 아니다. branch가 실제로 의미가 다르고 원문에 충실한지는 아직 독립 검증되지 않았다.','',
    '조건별 실제 branch 수가 달라 최대 예산만 일치한다. 따라서 기본 비교에는 branch count와 실제 연산량의 차이가 섞인다. appendix의 secondary 분석은 세 조건 모두 유효 branch≥2인 query에 한해 K=min(세 조건의 유효 수)로 맞추고 각 조건의 원래 순서 첫 K개를 사용한다. 이 subset 자체도 선택된 표본이며 전체 효과를 대체하지 않는다.','',
    f"Count-matched secondary 대상은 {matched['n_queries']}/{len(rows)} query다. pilot30은 실행 가능성과 효과 방향을 보는 진단이며, 이 결과만으로 ambiguity 검출·성능 개선·신규성을 확정하지 않는다.",'',
    '## 선행 연구와 좁은 차별점','',
    '[On the Consistency of Video Large Language Models in Temporal Comprehension (CVPR 2025)](https://arxiv.org/html/2411.12951v2)은 최초 grounding 뒤 rephrased-query consistency를 이미 평가한다. [Enrich and Detect (ICCV 2025)](https://openaccess.thecvf.com/content/ICCV2025/papers/Pramanick_Enrich_and_Detect_Video_Temporal_Grounding_with_Multimodal_LLMs_ICCV_2025_paper.pdf)는 video-conditioned query enrichment를 grounding에 사용한다. [URPA](https://arxiv.org/html/2508.06317v1)는 여러 stochastic rollout의 boundary 분산을 uncertainty로 사용해 adaptation을 수행한다.','',
    '단순 paraphrase 재-grounding, query enrichment, 여러 grounding의 uncertainty 자체는 신규성을 주장하지 않는다. 좁은 차이는 최초 prediction에 조건화한 명시적 의미 분기와 fresh-context 재-grounding을 연결하고, paraphrase·unconditioned branching 대조로 오류 관련 정보를 비교하는 것이다. 조사한 primary papers에서 exact pipeline을 찾지 못했다는 범위이며 최초 제안임을 보장하지 않는다.','',
    '## 원자료와 재생성','',
    f"[상세 결과·사례](APPENDIX.md) · [동결 설정]({link(artifacts/'metadata/config.json',output)}) · [cohort]({link(artifacts/'metadata/selection.json',output)}) · [상태]({link(artifacts/'metadata/status.json',output)}) · [로그]({link(artifacts/'logs/run.log',output)}) · [수치·schema 검증]({link(artifacts/'validation/report.json',output)}) · [보고서 source provenance]({link(artifacts/'metadata/report_provenance.json',output)}) · [파생 집계]({link(artifacts/'metrics/summary.json',output)})",'',
    '재생성: `python experiments/zero-shot/_lib/semantic_branch_report.py`; 완료 gate: 같은 명령에 `--final`. 후처리는 공통 `experiments/_lib/build_index.py`로 대표 viewer·index를 갱신한다.','']
    if errors:main+=['검증 오류: '+'; '.join(esc(e) for e in errors),'']
    appendix=['# Appendix · Semantic branch consistency · pilot30','','[핵심 보고서](REPORT.md)','','## 실제 branch 수와 누락','',
    '유효 여부는 형식·EOS·시간 구간 판정이고 의미의 타당성 판정이 아니다. malformed/truncated generation은 원문에 보존되며 자동으로 성공한 것으로 바꾸지 않는다. 원래 질문과 GT, 모델·입력·응답 hash는 cohort와 query JSON이 원본이다.','',
    table(['조건','생성 grounding','유효/invalid','유효 K 분포','baseline 유지','오류군 C','정답군 C','오류군 A'],[[a,s['n_generated'],f"{s['n_valid']}/{s['n_invalid']}",s['K_distribution'],s['baseline_retained'],fmt(s['C_error']),fmt(s['C_correct']),fmt(s['A_error'])] for a,s in summary['consistency'].items()]),'',
    table(['조건','generator status','truncated generator 수','truncated grounding 수','timestamp 거부 query 수','중복 query 수'],[[a,dict(Counter(str(r['arms'][a].get('generator_status')) for r in rows)),sum(r['arms'][a].get('generator_truncated',False) for r in rows),sum(r['arms'][a].get('truncated_groundings',0) for r in rows),sum(r['arms'][a].get('rejected_queries',0) for r in rows),sum(r['arms'][a].get('duplicate_queries',0) for r in rows)] for a in ARMS]),'',
    '## Count-matched secondary','',f"대상 {matched['n_queries']} query. 세 arm 모두 K≥2이며 query별 minimum K의 원래 순서 첫 K개만 사용한다. baseline은 동일하다. 이 분석에 추가 추론은 없다.",'',perf_table(matched['rows'],matched),con_table(matched),'',
    '## Dataset별 결과','']
    for dataset in sorted({s['dataset'] for s in samples}):
        subset=[r for r in rows if r['dataset']==dataset]
        appendix+=['### '+dataset,'',perf_table(subset,summarize(subset,ci=False),False),'']
    for title,field,edges,labels in (('영상 길이별 결과','duration',LE,LL),('GT/영상 길이 비율별 결과','gt_ratio',RE,RL)):
        body=[]
        for idx,label in enumerate(labels):
            sub=[r for r in rows if binid(r[field],edges)==idx]
            for method in METHODS:
                cells=[label,len(sub),'빈 칸' if not sub else '작은 칸' if len(sub)<5 else '',method]
                for name in METRICS:
                    a=mean([metric(score(r,method),name) for r in sub]);b=mean([metric(r['baseline_iou'],name) for r in sub])
                    cells.append(fmt(a,True)+(f' (Δ {fmt(a-b,True)} pp)' if a is not None and method!='baseline' else ''))
                body.append(cells)
        appendix+=['## '+title,'','빈 칸은 n=0, 작은 칸은 1≤n<5. 분모는 해당 칸의 완료 query다. strata의 영상 길이와 GT 비율은 고정 cohort의 duration을 사용하고 prediction 유효 범위 검증은 실제 decoded input duration을 사용한다.','',table(['구간','query 수','표본','조건']+[m+' % (Δpp)' for m in METRICS],body),'']
    appendix+=['## 영상 길이 × GT 비율 교차표','','셀은 `n: baseline % → 조건 % (Δpp)`다. n<5는 작은 칸이며 반복 응답을 query 수로 세지 않는다.','']
    for name in METRICS:
        appendix+=['### '+name,'']
        for arm in ARMS:
            body=[]
            for li,label in enumerate(LL):
                cells=[label]
                for ri in range(len(RL)):
                    sub=[r for r in rows if binid(r['duration'],LE)==li and binid(r['gt_ratio'],RE)==ri]
                    if not sub:cells.append('n=0 빈 칸');continue
                    a=mean([metric(score(r,arm),name) for r in sub]);b=mean([metric(r['baseline_iou'],name) for r in sub])
                    cells.append(f"n={len(sub)}{' 작은 칸' if len(sub)<5 else ''}: {fmt(b,True)} → {fmt(a,True)} ({fmt(a-b,True)} pp)")
                body.append(cells)
            appendix+=['#### '+arm,'',table(['영상 길이(s)/GT 비율']+list(RL),body),'']
    appendix+=['## Query별 원자료와 의미 audit','','숫자 timestamp 유출의 기계적 검사와 의미 audit은 다르다. 원문에 없던 인물·객체·순서·event phase를 추가했는지, 같은 뜻의 paraphrase를 다른 의미로 잘못 분류했는지는 사람이 검토해야 한다.','']
    bykey={r['sample_key']:r for r in rows}
    for s in samples:
        key=s['sample_key'];appendix+=['### '+key,'','원본 query: '+esc(s['query']),'']
        if key not in bykey:appendix+=['미완료.',''];continue
        path,raw=raws[key];row=bykey[key]
        appendix+=[f"[응답 원자료]({link(path,output)}) · SHA-256 `{sha(path)}` · baseline IoU {fmt(row['baseline_iou'])}.",'']
        body=[]
        for arm in ARMS:
            for i,g in enumerate(raw['arms'][arm].get('groundings',[])):
                body.append([arm,i,g.get('query',''),span(g),row['arms'][arm]['selected'],fmt(row['arms'][arm]['C']),fmt(row['arms'][arm]['A'])])
        appendix+=[table(['조건','branch','생성 query','prediction(s)','선택','C','A'],body),'']
    return '\n'.join(main),'\n'.join(appendix)

def validate(samples,raws,rows,config,selection,final):
    errors=[];warnings=[];hashes={};keys=[s['sample_key'] for s in samples]
    if len(keys)!=len(set(keys)):errors.append('duplicate cohort sample_key')
    if final and (len(samples)!=30 or len(rows)!=30):errors.append(f'final requires 30 cohort/completed queries; got {len(samples)}/{len(rows)}')
    if samples and sorted(Counter(s['dataset'] for s in samples).values())!=[10,10,10]:errors.append('cohort requires three datasets with ten queries each')
    source=selection.get('source_cohort');expected=selection.get('source_sha256')
    if source and expected:
        if not Path(source).exists() or sha(source)!=expected:errors.append('source cohort SHA-256 mismatch')
        else:
            original=read(source);counts=Counter();subset=[]
            for s in original:
                if counts[s['dataset']]<10:subset.append(s);counts[s['dataset']]+=1
            if samples!=subset:errors.append('cohort does not equal original ordered first ten per dataset')
            hashes[source]=expected
    elif final:errors.append('source cohort reference/hash missing')
    for sample in samples:
        key=sample['sample_key'];gt=span(sample['span']);duration=sample.get('duration')
        if gt is None or not finite(duration) or duration<=0:errors.append(f'{key}: invalid GT/duration');continue
        if gt[1]>duration+1e-3:warnings.append(f'{key}: annotation exceeds duration and is retained')
        if key not in raws:continue
        path,raw=raws[key];hashes[str(path)]=sha(path)
        if raw.get('sample_key')!=key:errors.append(f'{key}: sample_key mismatch')
        if raw.get('config_hash')!=digest(config):errors.append(f'{key}: config_hash mismatch')
        if final and (not raw.get('complete') or raw.get('failed')):errors.append(f'{key}: incomplete/failed query')
        if not raw.get('complete'):continue
        if 'baseline' not in raw or any(a not in raw.get('arms',{}) for a in ARMS):errors.append(f'{key}: baseline/arms missing');continue
        calls=[raw['baseline']]
        common=raw.get('input',{}).get('nontext_hashes')
        for arm in ARMS:
            a=raw['arms'][arm];grounds=a.get('groundings',[]);queries=a.get('queries',[])
            if not isinstance(grounds,list) or len(grounds)>3 or len(grounds)!=len(queries):errors.append(f'{key}/{arm}: query/grounding count mismatch')
            calls+=[a.get('generator',{})]+grounds
            for q,g in zip(queries,grounds):
                if q.get('query')!=g.get('query'):errors.append(f'{key}/{arm}: rewritten query mismatch')
        if raw.get('cost',{}).get('calls')!=len(calls):errors.append(f'{key}: call accounting mismatch')
        for call in calls:
            if common is not None and call.get('nontext_hashes')!=common:errors.append(f'{key}: frame/video tensor hash mismatch')
            if not call.get('input_hashes'):errors.append(f'{key}: input hash missing')
            if 'span' in call and call.get('valid'):
                p=span(call)
                if p is None or p[1]>raw.get('input',{}).get('duration',duration)+1e-3 or not call.get('eos_reached'):errors.append(f'{key}: invalid prediction marked valid')
        if sum(len(c.get('generated_ids',[])) for c in calls)!=raw.get('cost',{}).get('generated_tokens'):errors.append(f'{key}: generated token accounting mismatch')
    for row in rows:
        gt=span(next(s for s in samples if s['sample_key']==row['sample_key'])['span'])
        raw=raws[row['sample_key']][1]
        checks=[(span(raw['baseline']),row['baseline_iou'])]+[(row['arms'][a]['selected_span'],row['arms'][a]['iou']) for a in ARMS]
        for p,value in checks:
            overlap=max(0.,min(p[1],gt[1])-max(p[0],gt[0])) if p else 0.
            independent=overlap/(max(p[1],gt[1])-min(p[0],gt[0])) if overlap else 0.
            if abs(value-independent)>1e-12:errors.append(f"{row['sample_key']}: independent interval arithmetic mismatch")
    return errors,warnings,hashes

def generate(artifacts=OUT,output=RESULTS,final=False):
    artifacts,output=Path(artifacts),Path(output)
    selection=read(artifacts/'metadata/selection.json',{});samples=selection.get('samples',[])
    config=read(artifacts/'metadata/config.json',{});raws={};rows=[];loading=[]
    provenance=read(artifacts/'metadata/report_provenance.json',{})
    if provenance:
        if provenance.get('source_sha256')!=sha(__file__):loading.append('report source SHA-256 differs from frozen report provenance')
        snapshot=Path(provenance.get('snapshot_path',''))
        if not snapshot.is_file() or sha(snapshot)!=provenance.get('snapshot_sha256'):loading.append('report snapshot SHA-256 mismatch')
    elif final:loading.append('frozen report provenance missing')
    for s in samples:
        path=artifacts/'responses'/f"{s['sample_key']}.json"
        if not path.exists():continue
        try:
            raw=read(path);raws[s['sample_key']]=(path,raw)
            if raw.get('complete') and not raw.get('failed'):rows.append(analyze(s,raw))
        except (ValueError,TypeError,KeyError) as exc:loading.append(f"{s['sample_key']}: schema error {exc}")
    errors,warnings,hashes=validate(samples,raws,rows,config,selection,final);errors+=loading
    for name in ('config.json','selection.json'):
        p=artifacts/'metadata'/name
        if p.exists():hashes[str(p)]=sha(p)
    summary=summarize(rows)
    matched_rows=[dict(r,arms=r['matched']['arms']) for r in rows if r['matched']]
    matched=summarize(matched_rows);matched['rows']=matched_rows
    summary.update(scope='pilot',planned_queries=30,complete=bool(final and not errors),source_sha256=hashes,
                   bootstrap=dict(draws=2000,seed=42,unit='dataset-stratified paired video cluster'),count_matched={k:v for k,v in matched.items() if k!='rows'})
    write(artifacts/'metrics/per_query.json',rows);write(artifacts/'metrics/summary.json',summary)
    main,appendix=render(samples,rows,summary,matched,raws,config,artifacts,output,final,errors)
    for name,text in (('REPORT.md',main),('APPENDIX.md',appendix)):
        width=None
        for n,line in enumerate(text.splitlines(),1):
            if line.startswith('|'):
                count=line.count('|')
                if width is not None and count!=width:errors.append(f'{name}:{n}: table column mismatch')
                width=count
            else:width=None
        write(output/name,text)
    if errors and summary['complete']:
        summary['complete']=False
        write(artifacts/'metrics/summary.json',summary)
        main,_=render(samples,rows,summary,matched,raws,config,artifacts,output,final,errors)
        write(output/'REPORT.md',main)
    result=dict(ok=not errors,complete=bool(final and not errors),final_requested=final,n_queries=len(rows),errors=errors,warnings=warnings,
                checks=['cohort original subset/hash','query and arm schema/counts','config hash','video input hashes','call/token accounting','independent interval arithmetic','Markdown table columns'],
                source_sha256=hashes,report_sha256=sha(output/'REPORT.md'),appendix_sha256=sha(output/'APPENDIX.md'),code_sha256=sha(__file__))
    write(artifacts/'validation/report.json',result)
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument('--final',action='store_true');p.add_argument('--artifacts',type=Path,default=OUT);p.add_argument('--output',type=Path,default=RESULTS)
    a=p.parse_args();r=generate(a.artifacts,a.output,a.final)
    print(json.dumps({k:r[k] for k in ('ok','complete','n_queries','errors')},ensure_ascii=False))
    if a.final and not r['ok']:raise SystemExit(1)

if __name__=='__main__':main()
