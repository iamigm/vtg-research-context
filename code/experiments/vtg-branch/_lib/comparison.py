"""Secondary paired diagnostics. Never read by any prediction or training step."""
from collections import defaultdict
import statistics
import numpy as np

def interval(values):
    # Each member is a separate video. Bootstrap the paired differences directly.
    x = np.asarray(values,dtype=float)
    draws=np.random.default_rng(42).integers(len(x),size=(5000,len(x)))
    lo,hi=np.percentile(x[draws].mean(1),[2.5,97.5])
    return [float(x.mean()),float(lo),float(hi)]

def describe(ev,mech,roll,train,body,appendix):
    from report import MODELS, B, SFT, RFT, read,R,table,save_csv,mdlink
    assert len({x['video_id'] for x in ev[B].values()})==len(ev[B])
    timeline(body,appendix)
    paired=[]
    def add(label,unit,values):
        if not values:return
        delta,lo,hi=interval(values)
        paired.append(dict(metric=label,unit=unit,n=len(values),delta=delta,lo=lo,hi=hi))
    rows=[(k,ev[SFT][k],ev[RFT][k]) for k in sorted(ev[B])]
    matched=[(a['branch'],b['branch']) for k,a,b in rows if a['branch']]
    for key,name in [('best','후보 내 최적 선택률'),('best_mass','최적 행동 확률합')]:
        add(name,'pp',[100*(float(b[key])-float(a[key])) for a,b in matched])
    add('전 어휘 최적 선택률','pp',[100*(float(b['full_best'])-float(a['full_best'])) for a,b in matched])
    for which in ('near','far'):
        pairs=[(a['forced'][which]['mae'],b['forced'][which]['mae']) for k,a,b in rows if a['forced']]
        add(which+' 종료 MAE','초',[y-x for x,y in pairs if x is not None and y is not None])
    bins=defaultdict(list)
    for k,a,b in rows:
        x,y=a['free'],b['free']
        if x['failure'] or y['failure']:group='무효 포함'
        else:
            same_start=x['interval'][0]==y['interval'][0]
            same_end=x['interval'][1]==y['interval'][1]
            group=('동일 구간' if same_end else '종료만 변경') if same_start else ('시작만 변경' if same_end else '양쪽 변경')
        bins[group].append((y['iou']-x['iou'])*100)
    tie_diagnostics(ev,roll,body,appendix)
    save_csv('branch_contrast',paired)
    appendix.extend(['## Branch-RFT와 Branch-SFT의 차이',
        '각 행은 동일 영상에 대한 Branch-RFT−Branch-SFT 차이의 평균과 paired bootstrap 95% 구간이다. '
        '각 query는 서로 다른 영상에서 왔다. seed 42로 영상을 5,000회 복원 추출했다. 선택률과 확률합은 양수, 종료 MAE는 음수가 개선이다. '
        '여러 지표를 탐색한 결과이며 반복 학습의 분산은 포함하지 않는다.',
        table(['지표','n','단위','평균 차이','95% 구간'],[[p['metric'],p['n'],p['unit'],f"{p['delta']:+.3f}",f"[{p['lo']:+.3f}, {p['hi']:+.3f}]"] for p in paired]),
        '자유 생성에서 두 모델의 경계가 바뀐 위치별로 나눴다. 각 행의 기여량은 해당 그룹의 ΔIoU 합을 전체 평가 query 수로 나눈 값이다. '
        '마지막 열의 합은 전체 ΔmIoU와 같다. 시작이 달라지면 종료를 생성할 때의 문맥도 달라지므로 이 분해는 인과 효과를 나타내지 않는다.',
        table(['변경 위치','n','RFT 우세 / 열세 / 동률','전체 ΔmIoU 기여 pp'],[
            [g,len(v),f"{sum(x>1e-8 for x in v)} / {sum(x< -1e-8 for x in v)} / {sum(abs(x)<=1e-8 for x in v)}",f"{sum(v)/len(rows):+.3f}"] for g,v in sorted(bins.items())])])
    transfer=[]
    for m in MODELS:
        reached=agree=eligible=gain=lost=within=0
        for k,o in ev[m].items():
            r=roll['eval'][k]
            if not o['branch']: continue
            eligible+=1
            j=r['position']
            ids=o['free']['ids']
            if ids[:j]!=r['prefix_ids'] or len(ids)<=j:continue
            reached+=1
            if ids[j] not in r['action_ids']:continue
            within+=1
            c=r['candidates'][r['action_ids'].index(ids[j])]
            agree+=c['ids']==ids
            gain+=o['free']['iou']>c['iou']+1e-10
            lost+=o['free']['iou']<c['iou']-1e-10
        transfer.append([m,eligible,reached,within,agree,gain,lost])
    appendix.extend(['### 고정된 Base 보상이 실제 생성에서도 유지되는가',
        '보상 차이가 있는 평가 query에서 자유 생성이 Base와 같은 분기 직전 token ID에 도달했는지, 이어서 후보 안의 행동을 실제로 냈는지 확인했다. '
        '나머지 세 열의 분모는 그 두 조건을 모두 만족한 건수다. 동일 응답은 EOS까지 전부 같은 경우다. '
        'IoU 상승·하락은 같은 행동을 택했던 Base continuation과 비교하므로 동률인 다른 응답도 있을 수 있다.',
        table(['조건','분기 평가','prefix 도달','후보 안 행동','동일 응답','IoU 상승','IoU 하락'],transfer)])
    gt_over=[s['sample_key'] for s in roll['train'].values() if s['gt'][1]>s['duration']]
    used=set(train['order'])
    appendix.append(f'원본 annotation의 종료가 영상 길이를 넘는 사례는 train {len(gt_over)}/{len(roll["train"])}개, '
                    f'실제 학습 {len(used.intersection(gt_over))}/{len(used)}개다. '
                    '지정된 연속 시간 평가를 유지하기 위해 GT나 예측을 영상 길이에 맞춰 자르지 않았다.')
    review_path=R/'validation/semantic_review.json'
    if review_path.exists():
        review=read(review_path)
        assert [s['sample_key'] for s in review['cases']]==list(mech[B])
        flagged={r['video_id'] for r in review['cases'] if r['decision']=='review'}
        appendix.extend(['### 영상 의미 검토와 민감도',
            '원본 query와 2 FPS frame을 검토했다. '+mdlink(review_path,'검토 기록')+'에 사례별 근거를 남겼다. '
            '반복·순서 변화가 확인된 사례와 판정이 어려운 사례를 구분했다. 주 분석은 정해 둔 전체 표본을 유지한다.',
            table(['video ID','검토가 필요한 이유'],[[r['video_id'],r['evidence_ko']] for r in review['cases'] if r['decision']=='review'])])
        subset=[]
        for m in MODELS:
            data=[o for o in mech[m].values() if o['video_id'] not in flagged]
            if data:
                subset.append([m,len(data),*[f"{statistics.mean(o[k] for o in data):+.3f}" for k in ('V','S')],sum(o['both_hit'] for o in data)])
        appendix.extend(['검토 필요 사례를 제외한 보조 집계다. V, S와 양쪽 성공의 정의는 주 분석과 같다.',
                         table(['조건','n','V','S','양쪽 성공 수'],subset)])

    case_notes=R/'validation/case_review.json'
    if case_notes.exists():
        notes=read(case_notes)['cases']
        appendix.extend(['## 영상과 대조한 자유 생성 사례',
            'Branch-RFT−Branch-SFT 차이가 큰 상승·하락 사례와 두 경계가 모두 바뀐 사례를 골랐다. '
            '원 영상의 2 FPS 표본을 이용한 정성 관찰이므로 정답이나 평가를 수정하지 않는다. '+mdlink(case_notes,'프레임 검토 기록')])
        for note in notes:
            key=note['sample_key']
            r=ev[B][key]
            assert note['video_id']==r['video_id']
            appendix.extend([f"### {r['video_id']} · {r['query']}",
                f"GT {r['gt']}초. "+note['evidence_ko']+' '+note['limitation_ko'],
                table(['모델','자유 생성 구간 s','IoU %','near 고정 시작 → 종료 s','far 고정 시작 → 종료 s'],
                    [[m,ev[m][key]['free']['interval'],f"{100*ev[m][key]['free']['iou']:.2f}",
                      *[f"{ev[m][key]['forced'][w]['start']} → {ev[m][key]['forced'][w]['end']}" for w in ('near','far')]] for m in MODELS])])

def tie_diagnostics(ev,roll,body,appendix):
    from report import MODELS, B, SFT, RFT, table, save_csv
    ids=[k for k,r in ev[B].items() if r['branch']]
    def tied(z):
        return z['logits'].count(max(z['logits']))>1
    strict=[k for k in ids if not any(tied(ev[m][k]['branch']) for m in (SFT,RFT))]
    stats={}
    for m in MODELS:
        b=[ev[m][k]['branch'] for k in ids]
        for k,x in zip(ids,b):
            ids_at_top=[a for a,z in zip(x['action_ids'],x['logits']) if z==max(x['logits'])]
            assert x['selected']==ids_at_top[0]
            if x['full_in']:assert x['full_argmax']==min(ids_at_top)
        stats[m]=dict(model=m,n=len(ids),ties=sum(map(tied,b)),restricted=sum(x['best'] for x in b),
            full=sum(x['full_best'] for x in b),mismatch=sum(x['selected']!=x['full_argmax'] for x in b),
            restricted_changes=sum(x['top_changed'] for x in b),
            full_changes=sum(x['full_argmax']!=ev[B][k]['branch']['full_argmax'] for k,x in zip(ids,b)),
            strict_n=len(strict),strict_best=sum(ev[m][k]['branch']['best'] for k in strict))
    save_csv('argmax_ties',list(stats.values()))
    a,b=stats[SFT],stats[RFT]
    n=len(ids)
    body.extend(['## 1위 동률과 실제 greedy 선택',
        '후보 내 argmax는 logit이 동률이면 목록에서 먼저 나오는 행동을 택한다. 목록 맨 앞은 Base의 greedy다. '
        '전 어휘 argmax는 동률이면 token ID가 가장 작은 행동을 택한다. 이는 보상 동률과 구분된다.',
        table(['조건','최고 logit 동률','후보 내 최적','전 어휘 최적','후보 1위 변경','전 어휘 1위 변경'],
              [[m,*[f"{r[k]}/{n}" for k in ('ties','restricted','full','restricted_changes','full_changes')]] for m,r in stats.items()]),
        f"Branch-RFT와 Branch-SFT의 후보 내 최적 선택 수는 각각 {b['restricted']}개와 {a['restricted']}개다. "
        f"실제 greedy 규칙에서는 각각 {b['full']}개와 {a['full']}개다. "
        f"두 모델 모두 1위가 유일한 {len(strict)}개만 보면 각각 {b['strict_best']}개와 {a['strict_best']}개다. "
        "동률 처리에 따라 결과가 달라지므로 후보 내 수치만으로 시작 선택이 개선됐다고 볼 수 없다."])

def timeline(body,appendix):
    from datetime import datetime
    import json
    from report import R,table,save_csv
    p=R/'logs/progress.log'
    if not p.exists():return
    records=[json.loads(line) for line in p.read_text().splitlines() if line.startswith('{"timestamp":')]
    ends=[r for r in records if r['completed']==r['total'] and
          r['stage'].startswith(('Base ','train ','evaluation ','patch ')) and r.get('peak_gib')]
    if len(ends)!=13 or len(set(e['stage'] for e in ends))!=13:return
    t0=next((r for r in reversed(records) if r['stage']=='loading' and r['timestamp']<ends[0]['timestamp']),None)
    if not t0:return
    elapsed=(datetime.fromisoformat(ends[-1]['timestamp'])-datetime.fromisoformat(t0['timestamp'])).total_seconds()
    peak=max(r.get('peak_gib',0) for r in records)
    # The live status contains the peak since a query or stage reset. For
    # collection, compute the maximum across the individual saved rows.
    schedule=[]
    for e in ends:
        phase,m=e['stage'].split()
        directory={'Base':'rollouts','train':'training','evaluation':'evaluation','patch':'mechanism'}[phase]
        data=[json.loads(row) for row in (R/directory/(m+'.jsonl')).read_text().splitlines()]
        high=max(x['peak_gib'] for x in data)
        peak=max(peak,high)
        schedule.append(dict(stage=e['stage'],count=len(data),seconds=e['elapsed'],peak_gib=high))
    save_csv('timing',schedule)
    body.extend(['## H200 한 장의 실행 비용',
        f"본 실험의 모델 로딩 시작부터 마지막 patch 측정까지 {elapsed/60:.2f}분이 걸렸다. "
        f"기록된 최대 GPU 할당 메모리는 {peak:.2f} GiB였다. frame 준비, 별도 smoke test와 보고서 검증 시간은 제외했다. "
        "단계별 경과 시간과 메모리는 부록에서 확인할 수 있다."])
    appendix.extend(['## 단계별 경과 시간',
        '경과 시간은 단계 시작부터 마지막 기록까지의 벽시계 시간이다. step 및 query별 측정값의 단순 합과 다를 수 있다. '
        'GPU 할당 메모리는 torch.cuda.max_memory_allocated를 2³⁰으로 나눈 GiB 단위 최댓값이며 캐시 예약량은 제외한다. '
        'train 단계 수는 optimizer step, 그 밖의 수는 query 기준이다.',
        table(['단계','건수','시간 s','peak GiB'],[[x['stage'],x['count'],f"{x['seconds']:.2f}",f"{x['peak_gib']:.2f}"] for x in schedule])])
