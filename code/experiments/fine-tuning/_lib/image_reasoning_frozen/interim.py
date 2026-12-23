"""Rebuild the retained Pre-observation Val results from verified raw records."""
from __future__ import annotations
import csv, json, itertools, math, os, fcntl, subprocess, sys
from pathlib import Path
from collections import defaultdict, Counter
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import cohort
import publish as shared
from .core import (RUN, OUT, META, VALID, MANIFEST, MOD, ROOT, SHARED, COM, read, write, save,
    keys, checkpoint, group_path, digest, signature, sha, stamp, order)
from . import report, view, audit
from .train import validate
from .report import NAMES, METRICS, matrix, summarize, normalize
from confidence_analysis import save_csv, boot_weights, clean
from confidence_text import table, frac, ref, diagram

DATA=RUN.parent/'96'
DEST=OUT.parent/'96'
AVAIL={'val':{'B':[0]}}
CSV={'performance':'성능과 95% 신뢰구간','paired':'첫 예측과 최종 예측 비교','samples':'영상별 예측','turns':'회차별 가설과 답변',
     'behavior':'관측 위치와 반복','positions':'시각 분포','cost':'처리 시간과 생성량'}
REFS={'B':'Zero-shot (2 FPS)'}
def name(a,e):
    assert (a,e)==('B',0)
    return 'Pre-observation (학습 전)'

def collect():
    cfg=read(META/'run.json')
    assert cfg['code']==signature() and cfg['split_sha256']==sha(MANIFEST)
    assert read(VALID/'smoke.json')['passed']
    manifest=cohort.get_split()
    samples={s:cohort.annotated(manifest,s) for s in AVAIL}
    t=defaultdict(list);scores={};initial=None
    log=[json.loads(v) for v in (RUN/'logs/events.jsonl').read_text().splitlines() if v.endswith('}')]

    proof={'run_id':cfg['run_id'],'source_sha256':digest(cfg),'split_sha256':cfg['split_sha256'],
           'selection':AVAIL,'verified':{},'code':sha(Path(__file__))}
    ends=[]; seen_images=set()
    for scope,arms in AVAIL.items():
        actual={x['sample_key']:x for x in samples[scope]}
        plans={k:cohort.load_plan(v) for k,v in actual.items()}
        for a,epochs in arms.items():
            for ep in epochs:
                weights=sha(checkpoint(a,ep))
                if scope=='val':
                    head=read(group_path(scope,a,ep,'x').parents[1]/'complete.json')
                    assert head['config_sha256']==digest(cfg) and head['weights_sha256']==weights
                    hashes=head['groups']
                    ends.append(next(v['at'] for v in log if v['event']=='greedy evaluation verified'
                                     and v['split']==scope and v['arm']==a and v['epoch']==ep))
                assert set(hashes)==set(actual)
                count=Counter()
                def groups():
                    for key,s in actual.items():
                        path=group_path(scope,a,ep,key)
                        assert sha(path)==hashes[key]
                        g=read(path)
                        assert g['config_sha256']==digest(cfg)
                        validate(g,s,a,scope,ep,s['span'][0])
                        view.inspect(g,s,plans[key],seen_images)
                        count.update(audit.check(g))
                        if scope=='val':
                            assert g['weights_sha256']==weights
                            r=g['rollouts'][0];f=r['final'];first=g['initial'];base=g['initial_input'];full=r['merged_input'];d=g['duration']
                            tag=dict(method=NAMES[a],epoch=ep,label=name(a,ep),key=key,video=s['video_id'])
                            t['samples'].append(dict(**tag,query=s['query'],gt=g['gt'],initial=first['interval'],prediction=f['interval'],
                                initial_iou=first['iou'],iou=f['iou'],difference=f['iou']-first['iou'],failure=f['failure'],
                                unchanged=first['interval']==f['interval'],duration_s=d,source_fps=g['source_fps'],
                                initial_frames=base['frames'],added_frames=full['frames']-base['frames'],final_frames=full['frames'],
                                initial_fps=base['frames']/d,final_fps=full['frames']/d,hw=full['hw'],visual_tokens=full['visual_tokens'],
                                **{f'R@{q}':int(f['iou']>=q) for q in (.3,.5,.7)}))
                            for j,h in enumerate(r['rounds'],1):
                                obs=h['observation']
                                t['turns'].append(dict(**tag,round=j,seconds=h['requested'],position_pct=100*h['requested']/d,
                                    raw_time=h['timestamp_raw'],actual_pts=obs['source_pts'],frame_ids=obs['frame_ids'],
                                    task=h['task'],answer=h['answer'],verdict=h['verdict'],policy_tokens=h['policy_tokens'],
                                    answer_tokens=h['answer_tokens'],policy_truncated=h['policy_truncated'],answer_truncated=h['answer_truncated']))
                        yield g
                v,y,b=summarize(groups(),scope,a,ep,t)
                proof['verified'][f'{scope}-{a}-{ep}']=dict(hashes=digest(hashes),weights=weights,**count)
                assert count['paths']==len(y) and count['rounds']==len(y)*3
                if scope=='val':
                    if initial is None:initial=b
                    assert np.array_equal(b,initial)
                    assert len(y)==head['queries']==96 and abs(np.mean(y)-head['miou'])<1e-9
                    assert all(np.mean(y>=q)==head['recall'][str(q)] for q in (.3,.5,.7))
                    scores[name(a,ep)]=y
                    v.update(unchanged=sum(row['unchanged'] for row in t['samples'] if row['label']==name(a,ep)))
                    t['validation'].append(v)
                print(scope,a,ep,len(y),round(v['mIoU'],3),flush=True)
    proof['through']=max(ends)
    proof['images']=len(seen_images)
    proof['validation_queries']=len(actual) if scope=='val' else len(samples['val'])
    assert len(t['samples'])==96 and len(t['turns'])==288
    reference=references(samples['val'])
    assert np.allclose(reference[REFS['B']],initial,rtol=0,atol=1e-7)
    scores={**reference,**scores}
    weights=boot_weights(96,draws=2000)/96
    def metric(values):
        lo,hi=np.percentile(weights@values,[2.5,97.5],axis=0)
        return {k+post:float(arr[j]) for j,k in enumerate(METRICS) for post,arr in [('',values.mean(0)),('_lo',lo),('_hi',hi)]}
    for label,x in scores.items():
        t['performance'].append(dict(method=label,n=96,**metric(matrix(x))))
    t['initial']=[dict(t['performance'][0],method='Zero-shot')]
    for left,right in itertools.permutations(scores,2):
        x,y=scores[left],scores[right]
        t['paired'].append(dict(before=left,after=right,n=96,**metric(matrix(y)-matrix(x)),
            better=int((y>x).sum()),worse=int((y<x).sum()),same=int((x==y).sum()),
            fixed=int(((x<.5)&(y>=.5)).sum()),damaged=int(((x>=.5)&(y<.5)).sum())))
    return t,proof,samples

def references(samples):
    found=defaultdict(dict)
    sample_map={s['sample_key']:s for s in samples}
    def add(kind,row):
        key=row['sample_key']
        shared._match(row,sample_map[key])
        assert key not in found[kind] and abs(shared._iou(row,row['gt'])-row['iou'])<1e-7
        found[kind][key]=row['iou']
    for r in shared.lines(view.BASE/'evaluation/val/responses.jsonl'):
        if r['condition']=='B' and r['tag']=='Base':add('B',r)
    assert set(found)==set(REFS) and all(set(lookup)==set(sample_map) for lookup in found.values())
    return {REFS[k]:np.array([found[k][key] for key in sample_map]) for k in REFS}

def documents(t):
    from image_reasoning.report_figures import chart,axes,legend,save as savefig,FONT
    before,after=t['performance']
    p=t['paired'][0]
    v=t['validation'][0]
    rows=t['samples']
    cost=t['cost'][0]
    fig=chart(5.3,'가설을 세 번 확인한 뒤 예측이 어떻게 바뀌었나?', '같은 영상에서 첫 예측과 최종 예측을 비교했습니다.',96,'Val')
    ax=axes(fig,[.105,.29,.85,.5],'평가 지표','점수 (0–100)')
    for i,(r,label,color) in enumerate([(before,'첫 예측 (2 FPS)','#26668e'),(after,'Pre-observation (학습 전)','#af512b')]):
        bars=ax.bar(np.arange(4)+.19*(2*i-1),[r[k] for k in METRICS],.36,color=color,label=label)
        ax.bar_label(bars,fmt='%.2f',padding=3,fontsize=9)
    ax.set_xticks(range(4),METRICS)
    ax.set_ylim(0,100)
    legend(fig,ax,2)
    dest=DATA/'figures'
    dest.mkdir(exist_ok=True,parents=True)
    savefig(dest,fig,'pre-observation')
    def example(fn):
        r=fn(rows,key=lambda r:r['difference'])
        return f"[{r['video']}](../../viewer.html#split=val&sample={r['key']}) 영상은 첫 예측의 tIoU가 {r['initial_iou']:.3f}이고 최종 tIoU는 {r['iou']:.3f}입니다."
    def pct(key,base):
        return frac(v[key],v[base])
    def avg(k):
        return np.mean([r[k] for r in rows])
    def refpath(path):
        return shared.href(path,DEST)
    links=' / '.join(f'[{label} CSV]({refpath(DATA/"metrics"/(k+".csv"))})' for k,label in CSV.items())
    metrics=table(['예측',*METRICS],[[r['method'],*[f'{r[k]:.2f}' for k in METRICS]] for r in [before,after]]+[['최종 − 처음',*[f'{p[k]:+.2f}' for k in METRICS]]])
    write(DEST/'REPORT.md',f"""# Image Reasoning Frozen / Pre-observation

Charades-TimeLens pilot의 **Val 96개**에서 학습 전 모델이 가설을 세 번 검증한 뒤 mIoU가 **{before['mIoU']:.2f}에서 {after['mIoU']:.2f}로 낮아졌습니다.** 같은 영상에서 처음 예측한 구간보다 GT에 가까워진 경우는 {p['better']}개, 멀어진 경우는 {p['worse']}개, 점수가 같은 경우는 {p['same']}개입니다.

이 실험은 중단됐습니다. 고정 분할은 Train 256개, Val 96개, Test 256개입니다. 이 화면에는 학습 전 Val 결과만 포함됩니다. 학습 효과나 Test 성능은 판단할 수 없습니다.

## 무엇을 비교했나

모델이 2 FPS로 영상을 보고 사건의 시작과 끝을 예측했습니다. 이후 화면에서 확인할 가설과 시각을 세 번 정했습니다. 각 회차에 동결된 모델이 새 화면에서 가설을 검증했습니다. 마지막에는 추가 프레임을 영상에 합치고 세 번의 검증 기록과 함께 구간을 다시 예측했습니다.

![첫 예측과 가설 검증 후 점수]({refpath(dest/'pre-observation.png')})

{metrics}

tIoU는 예측과 GT가 겹친 시간을 두 구간의 합집합 길이로 나눈 값입니다. mIoU는 전체 96개의 평균 tIoU에 100을 곱한 값입니다. R@τ는 반올림 전 tIoU가 τ 이상인 query의 비율(%)입니다. 모두 높을수록 좋습니다.

mIoU 차이는 {p['mIoU']:+.2f}점이고 영상 단위 paired bootstrap 2,000회의 95% 신뢰구간은 [{p['mIoU_lo']:+.2f}, {p['mIoU_hi']:+.2f}]점입니다. 추가 영상과 검증 기록을 함께 제공했으므로 각각의 효과를 분리할 수 없습니다.

처음 tIoU가 0.5 미만인 경우 중 {pct('corrected','misses')}가 0.5 이상으로 올라갔습니다. 처음 0.5 이상인 경우 중 {pct('damaged','hits')}는 0.5 아래로 떨어졌습니다.

- 가장 크게 개선된 {example(max)}
- 가장 크게 악화된 {example(min)}

## 어느 시각을 확인했나

96개 영상에서 모델이 고른 시각은 총 {v['observations']}개입니다. 이 중 {pct('early10','observations')}가 각 영상의 첫 10%에 있었습니다. 실제로 추가한 프레임은 총 {v['extra_frames']:,}장입니다. 원본 표시 시각(PTS)이 GT 구간 안에 있는 프레임은 {pct('extra_in_gt','extra_frames')}입니다.

원본은 평균 {avg('source_fps'):.2f} FPS입니다. 초기 uniform sampling의 목표는 2 FPS이고 실제 평균은 {avg('initial_fps'):.2f} FPS입니다. 각 영상의 프레임 수를 영상 길이로 나눴습니다. 기존 프레임과 겹치지 않게 평균 {avg('added_frames'):.1f}장을 추가했고, 추가 후 {avg('final_fps'):.2f} FPS는 비균일 sampling의 영상 전체 평균입니다. 모델은 인접한 두 장을 시간축에서 묶어 처리했습니다.

가설 검증 결과는 Supported {v['Supported']}건, Contradicted {v['Contradicted']}건, Unclear {v['Unclear']}건입니다. Val 처리 시간의 합은 {cost['seconds']:.1f}초이고 최대 GPU 메모리 할당량은 {cost['peak_gib']:.2f} GiB입니다.

[그림 PDF]({refpath(dest/'pre-observation.pdf')}) / [다른 방법과 비교](../../../method-comparison/viewer.html#split=val&ref=B&vs=frozen-pre-val-epoch-0)

{links}
""")

def publish_interim():
    from . import interim_view
    import report_downloads
    t,proof,samples=collect()
    with (COM/'publication.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        for k in CSV:
            save_csv(DATA/'metrics'/f'{k}.csv',t[k])
        proof['tables']={k:sha(DATA/'metrics'/f'{k}.csv') for k in CSV}
        save(DATA/'validation/interim.json',proof)
        documents(t)
        page=interim_view.render(samples,AVAIL,DEST,DATA,CSV)
        assert page['images']==proof['images']
        families=shared.build_index.build(project='fine-tuning')
        entry=next(e for e in families if e['project']=='fine-tuning' and e['family']==view.FAMILY)
        report_downloads.export(entry,DEST)
        save(DATA/'validation/publication.json',dict(run_id=proof['run_id'],queries=96,report=sha(DEST/'REPORT.md'),sources=sha(DATA/'web/sources.json')))

if __name__=='__main__':
    publish_interim()
