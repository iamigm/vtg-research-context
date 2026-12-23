"""Publish only the complete December 23 Val checkpoints and matching Train epochs on CPU."""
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
AVAIL={'val':{'A':[0,1,2,3],'B':[0]},'train':{'A':[1,2,3]}}
CSV={'performance':'Val 성능과 95% 신뢰구간','paired':'같은 영상의 성능 변화','samples':'Val 영상별 예측','turns':'Val 회차별 선택과 문답',
     'behavior':'관측 위치와 반복','positions':'영상 길이 10% 단위 분포','train':'Train 학습 통계','cost':'실행 시간과 생성량'}
NICK={'A':'Post','B':'Pre'}
REFS={'B':'Zero-shot · 2 FPS','U':'Zero-shot · 약 3 FPS','GT-SFT-B':'GT-SFT · 2 FPS','GT-SFT-U':'GT-SFT · 약 3 FPS',
      'entropy-rl':'Entropy RL','tiou-rl':'tIoU RL'}
def name(a,e):
    return NICK[a]+(' · 학습 전' if not e else f' · epoch {e}')

def collect():
    cfg=read(META/'run.json')
    assert cfg['code']==signature() and cfg['split_sha256']==sha(MANIFEST)
    assert read(VALID/'smoke.json')['passed']
    manifest=cohort.get_split()
    samples={s:cohort.annotated(manifest,s) for s in AVAIL}
    t=defaultdict(list);scores={};initial=None
    log=[json.loads(v) for v in (RUN/'logs/events.jsonl').read_text().splitlines() if v.endswith('}')]
    orders=order(manifest)
    proof={'run_id':cfg['run_id'],'source_sha256':digest(cfg),'split_sha256':cfg['split_sha256'],
           'selection':AVAIL,'verified':{},'code':sha(Path(__file__))}
    ends=[]; seen_images=set()
    for scope,arms in AVAIL.items():
        actual={x['sample_key']:x for x in samples[scope]}
        plans={k:cohort.load_plan(v) for k,v in actual.items()}
        for a,epochs in arms.items():
            if scope=='train':
                folder=RUN/'training'/a
                complete=read(folder/'complete.json')
                steps=[read(folder/'steps'/f'{i:04d}.json') for i in range(1,193)]
                assert complete['config_sha256']==digest(cfg) and complete['checksums']==digest(steps)
            for ep in epochs:
                weights=sha(checkpoint(a,ep))
                if scope=='val':
                    head=read(group_path(scope,a,ep,'x').parents[1]/'complete.json')
                    assert head['config_sha256']==digest(cfg) and head['weights_sha256']==weights
                    hashes=head['groups']
                    ends.append(next(v['at'] for v in log if v['event']=='greedy evaluation verified'
                                     and v['split']==scope and v['arm']==a and v['epoch']==ep))
                else:
                    assert complete['checkpoints'][str(ep)]==weights
                    updates=[v for v in steps if v['epoch']==ep]
                    assert len(updates)==64 and sum([v['order'] for v in updates],[])==orders[ep-1]
                    hashes={k:h for st in updates for k,h in st['groups'].items()}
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
                else:
                    assert len(y)==1024 and sum(u['tied'] for u in updates)==v['tied']
                    v.update(update_seconds=sum(u['seconds'] for u in updates),updates=64,peak_gib=max(u['peak_gib'] for u in updates))
                    t['train'].append(v)
                    t['cost'][-1]['update_seconds']=v['update_seconds']
                print(scope,a,ep,len(y),round(v['mIoU'],3),flush=True)
    proof['through']=max(ends)
    proof['images']=len(seen_images)
    proof['validation_queries']=len(actual) if scope=='val' else len(samples['val'])
    assert len(t['samples'])==480 and len(t['turns'])==1440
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
        if r['condition'] in ['B','U'] and r['tag'] in ['Base','epoch_5']:
            add(('GT-SFT-' if r['tag']=='epoch_5' else '')+r['condition'],r)
    for method in read(view.REGISTRY)['methods']:
        if method['id'] not in ['entropy-rl','tiou-rl']:continue
        f=ROOT/method['run']/'evaluation/val'/method['files']['val']
        assert sha(f)==method['splits']['val']
        for r in shared.lines(f):add(method['id'],r)
    assert set(found)==set(REFS) and all(set(lookup)==set(sample_map) for lookup in found.values())
    return {REFS[k]:np.array([found[k][key] for key in sample_map]) for k in REFS}

def export_data():
    t,proof,samples=collect()
    for k in CSV:save_csv(DATA/'metrics'/f'{k}.csv',t[k])
    proof['tables']={k:sha(DATA/'metrics'/f'{k}.csv') for k in CSV}
    save(DATA/'validation/interim.json',proof)
    return t,proof,samples


def load_checked():
    proof=read(DATA/'validation/interim.json')
    assert proof['selection']==AVAIL and proof['source_sha256']==digest(read(META/'run.json'))
    assert sha(MANIFEST)==proof['split_sha256'] and signature()==read(META/'run.json')['code']
    def decode(x):
        if not x:return None
        if x in ['True','False']:return x=='True'
        if x.startswith('[') or (x[:1] in '0123456789-' and x[-1:].isdigit()):
            try:return json.loads(x)
            except ValueError:pass
        return x
    t={}
    for k in CSV:
        path=DATA/'metrics'/f'{k}.csv'
        assert proof['tables'][k]==sha(path)
        with path.open() as f:t[k]=[{j:decode(v) for j,v in r.items()} for r in csv.DictReader(f)]
    t['validation']=[v for v in t['behavior'] if v['split']=='val']
    t['initial']=[dict(t['performance'][0],method='Zero-shot')]
    samples={s:cohort.annotated(cohort.get_split(),s) for s in AVAIL}
    return t,proof,samples

def documents(t,proof,figs):
    def img(k,title):return diagram(figs,DEST,k,title)
    def link(key,left='A0',right='A1'):
        return f'detail.html#sample=charades-timelens_{key}&split=val&left={left}&right={right}'
    def metrics(r):return [f"{r[k]:.2f}" for k in METRICS]
    def conf(r):return f"{r['mIoU']:+.2f} [{r['mIoU_lo']:+.2f}, {r['mIoU_hi']:+.2f}]"
    def short(v):return ('Post' if v['method']==NAMES['A'] else 'Pre')+(' · 학습 전' if not v['epoch'] else ' · '+str(v['epoch']))
    def pct(a,b):return f'{a:,}/{b:,} ({100*a/b:.1f}%)' if b else '해당 없음'
    def time(s):
        m,sec=divmod(round(s),60)
        return f'{m}분 {sec:02d}초'
    val=t['validation'];train=t['train'];cost=t['cost']
    p0,p1,p2,p3,h0=val
    scores={r['method']:r for r in t['performance']}
    initial=t['initial'][0];zero=REFS['B']
    pair={(r['before'],r['after']):r for r in t['paired']}
    best=max(val[:4],key=lambda x:x['mIoU'])
    assert best['epoch']==1 and [r['epoch'] for r in val]==[0,1,2,3,0]
    a0,a1,a3,b0=name('A',0),name('A',1),name('A',3),name('B',0)
    gain=pair[a0,a1];base_gap=pair[zero,a1];pre_gap=pair[a0,b0]
    # Freeze the narrative to the checked interim dataset, including the linked case studies.
    bykey={(r['label'],str(r['video'])):r for r in t['samples']}
    assert bykey[a1,'LKNZD']['failure']=='nonpositive' and bykey[a0,'LKNZD']['iou']==1
    assert bykey[a1,'BQZ52']['iou']>.92 and bykey[a1,'D04GX']['prediction']==[0.,12.3]
    assert bykey[a1,'C6N6Y']['prediction']==[0.,1.] and h0['observations']==288
    assert all(v['added_frames']>0 for v in t['samples'])
    stats=[r for r in t['samples'] if r['label']==a1]
    stamp_at=proof['through'][:16].replace('T',' ')
    board=shared.href(view.BOARD.parent.parent/'viewer.html',DEST)
    report=['# Image Reasoning · Frozen | Charades-TimeLens pilot · Val 96개 중간 보고서',
        f"영상에서 질문에 해당하는 행동의 시작과 끝을 찾는 실험이다. 같은 영상 96개에서 **처음에 초당 두 장씩 보고 답했을 때 평균 구간 겹침 점수는 {initial['mIoU']:.2f}점**이었다. "
        f"모델이 궁금한 점을 스스로 묻고 세 번 더 관찰하는 방식은 가장 높은 검증 점수도 **{best['mIoU']:.2f}점**이었다. 처음보다 {abs(base_gap['mIoU']):.2f}점 낮았다.",
        f"**{stamp_at} KST까지 완료한 평가**를 담았다. 질문을 만드는 방식(Post-observation, 이하 Post)은 3 epoch 학습과 네 번의 검증을 마쳤다. 가설을 확인하는 방식(Pre-observation, 이하 Pre)은 학습 전 검증만 마쳤다. 두 정책을 모두 학습한 뒤의 비교와 Test 평가는 남아 있다.",
        '## 추가로 본 화면을 어떻게 사용했나',
        '처음에는 영상 전체에서 2 FPS로 고르게 뽑은 화면을 보고 사건 구간을 예측했다. 다음에는 모델이 한 번에 시각 하나를 골랐다. 처음 본 장수의 약 절반을 세 회차로 나눠 매번 그 근처에서 아직 보지 않은 화면을 가져왔다.',
        'Post는 새 화면에서 확인할 질문을 만든다. Pre는 화면으로 확인할 가설을 세운다. 같은 모델이 새 화면과 그 질문 또는 가설만 받아 답한다. 마지막에는 처음과 추가로 본 모든 화면을 시간순으로 합치고 원래 질문과 세 차례의 시각·문답을 함께 읽고 구간을 다시 찾는다. 무엇을 묻고 언제 볼지 정하는 부분만 학습했다.',
        '## 어떤 방법이 구간을 가장 잘 찾았나',
        '정답 구간과 예측 구간이 겹치는 길이를 두 구간의 합집합 길이로 나누면 tIoU다. mIoU는 96개 tIoU 평균을 100점으로 환산한 값이다. R@0.5는 반올림 전 tIoU가 0.5 이상인 영상의 비율이다. 나머지 R도 같은 방식으로 계산하며 모두 높을수록 좋다.',
        table(['방법과 학습 시점','mIoU (점)','R@0.3 (%)','R@0.5 (%)','R@0.7 (%)'],
          [[k,*metrics(v)] for k,v in scores.items()]),
        'Zero-shot은 원본 모델, GT-SFT는 정답 구간으로 학습한 모델이다. 두 방법의 약 3 FPS 조건은 영상 전체에 추가 화면을 균등하게 배분했다. Entropy RL과 tIoU RL은 관찰할 시각 목록을 한 번에 생성했다. 기존 방법은 동일한 Val 96개의 저장 결과를 사용했다. GT-SFT와 기존 두 RL은 5 epoch, 이번 Post는 최대 3 epoch다.',
        f'같은 예산으로 화면을 고르게 더 본 Zero-shot은 {scores[REFS["U"]]["mIoU"]:.2f}점이었다. 이번 Post의 최고점보다 {scores[REFS["U"]]["mIoU"]-best["mIoU"]:.2f}점 높다. 두 조건은 관찰 위치와 마지막에 제공하는 문답이 함께 다르므로 격차가 어디에서 생겼는지는 구분할 수 없다.',
        img('learning','학습 전과 각 epoch의 Val mIoU'),
        '## 질문을 고르는 정책이 학습하면서 나아졌나',
        f"Post는 학습 전 {p0['mIoU']:.2f}점에서 첫 epoch에 {p1['mIoU']:.2f}점으로 올랐지만 3 epoch에는 {p3['mIoU']:.2f}점으로 내려갔다. 학습 전과 첫 epoch를 영상별로 비교하면 {gain['better']}개에서 좋아지고 {gain['worse']}개에서 나빠졌다. {gain['same']}개는 동점이었다.",
        table(['기준 → 비교 대상','mIoU 차이와 95% 신뢰구간 (점)','개선','악화','동점'],
           [[f'{l} → {r}',conf(d),d['better'],d['worse'],d['same']] for l,r in [(a0,a1),(a0,a3),(zero,a1),(zero,b0),(a0,b0)] for d in [pair[l,r]]]),
        f"학습 전 대비 첫 epoch 차이의 신뢰구간은 {gain['mIoU_lo']:+.2f}~{gain['mIoU_hi']:+.2f}점으로 0을 포함한다. 이번 표본에서 학습 효과가 뚜렷하다고 보기 어렵다. Pre는 학습 전부터 Post보다 {pre_gap['mIoU']:.2f}점 높았지만 이 차이도 0을 포함하는 범위다. 학습을 마친 두 방법의 순위는 아직 알 수 없다.",
        '## 처음에 맞힌 답을 얼마나 지켰나',
        f"tIoU 0.5를 기준으로 첫 예측에서 96개 중 {p1['hits']}개를 맞혔다. Post 첫 epoch는 처음 틀린 {p1['misses']}개 중 {p1['corrected']}개를 고쳤지만, 처음 맞힌 {p1['hits']}개 중 {p1['damaged']}개를 놓쳤다. 정답은 {p1['hits']}개에서 {p1['hits']+p1['corrected']-p1['damaged']}개로 줄었다.",
        img('corrections','첫 예측과 비교한 오답 교정과 정답 훼손'),
        table(['방법 · epoch','오답 → 정답','정답 → 오답','처음과 같은 구간','무효 예측'],
              [[short(r),pct(r['corrected'],r['misses']),pct(r['damaged'],r['hits']),pct(r['unchanged'],96),r['invalid']] for r in val]),
        'Pre 학습 전에는 정답 수가 2개 늘었지만 mIoU는 첫 예측보다 낮았다. 0.5를 넘은 개수와 전체 구간의 겹침 정도는 서로 다른 지표다. 시작과 끝이 같은 무효 예측도 분모에 포함해 0점으로 처리했다.',
        '## 영상을 더 볼 때 어디에 집중했나',
        '각 영상에서 시각을 세 번씩 골랐으므로 한 조건의 선택은 288번이다. 30초 영상의 첫 10%는 0초 이상 3초 미만이다. 실제로 가져온 화면은 한 번에 여러 장이다. 같은 시각을 다시 골라도 앞서 본 프레임을 제외하므로 선택한 시각과 실제로 본 화면의 분포는 다를 수 있다.',
        f"Post 첫 epoch에서 모델이 영상 첫 10%를 고른 횟수는 {pct(p1['early10'],288)}였다. 이 조건에서 실제로 추가한 프레임 중 첫 10%에 찍힌 것은 {pct(p1['frame_first10'],p1['extra_frames'])}였다. 긴 영상은 더 많은 화면을 가져오므로 프레임 비율에 더 큰 영향을 준다.",
        img('positions','선택 시각과 추가 프레임의 상대 위치'),
        table(['방법 · epoch','첫 10% 선택','첫 10% 추가 프레임','정답 구간 속 추가 프레임','하위 문제 반복'],
          [[short(r),pct(r['early10'],r['observations']),pct(r['frame_first10'],r['extra_frames']),pct(r['extra_in_gt'],r['extra_frames']),pct(r['repeated'],r['repeat_denominator'])] for r in val]),
        f"Post에서 첫 10%를 선택한 비율은 학습 전 {p0['early10']/2.88:.1f}%에서 마지막 epoch {p3['early10']/2.88:.1f}%로 바뀌었다. 초반에 집중하는 경향은 줄지 않았다. 반복 비율은 2·3회차 총 192번 중 앞에서 쓴 질문이나 가설과 같은 문장을 다시 낸 비율이다.",
        f"Pre 학습 전에는 가설 288개 중 모델이 화면이 뒷받침한다고 답한 경우가 {h0['Supported']}개, 어긋난다고 답한 경우가 {h0['Contradicted']}개, 판단하기 어렵다고 답한 경우가 {h0['Unclear']}개였다. 이는 모델의 판단 분포이며 가설 검증의 정확도는 따로 채점하지 않았다.",
        '## 같은 영상에서 직접 확인하기',
        '학습 전 Post와 첫 epoch를 비교했다. 아래 두 영상은 96개 중 tIoU가 가장 크게 오른 사례와 가장 크게 떨어진 사례다. 링크에서 실제 영상, 선택한 시각, 추가한 프레임과 답변 원문을 함께 볼 수 있다.',
        f"**[옷을 꺼내 입는 장면 · BQZ52]({link('01330')})**의 정답은 3~40초다. 학습 전에는 15초를 세 번 고르고 13.5~16.5초로 답했다. 첫 epoch에는 0초를 세 번 고르고 셔츠 색깔을 묻는 같은 질문을 반복했는데도 답이 0~40.1초로 넓어졌다. 점수가 올랐다는 사실만으로 유용한 위치를 찾는 법을 배웠다고 판단하기 어려운 사례다.",
        f"**[옷더미를 바닥에 던지는 장면 · LKNZD]({link('00259')})**의 정답은 2~3초다. 학습 전에는 정확히 맞혔지만 첫 epoch에는 0~0초를 출력해 0점이 됐다. 두 번째 선택이 1초에서 2초로 바뀌었고, 세 회차의 하위 질문과 답변 문장은 같았다.",
        f"**[카메라를 들고 들어오는 장면 · D04GX]({link('03167')})**에서는 학습 전 0초를 세 번 골랐다. 첫 epoch에는 12초를 세 번 고르고 카메라를 들고 있다는 답을 얻었다. 정답 4~13초에 대해 예측은 2~4초에서 0~12.3초로 바뀌었다. [세 번째 epoch와도 비교할 수 있다]({link('03167','A1','A3')}).",
        '## 현재 판단과 다음 확인 사항',
        'Post에서 학습 효과가 지속된다는 근거는 부족하다. 특히 정답을 바꿔 틀린 경우가 교정한 경우보다 많다. 학습된 Pre도 같은 기준으로 평가한 뒤 교정과 훼손이 함께 줄거나 늘었는지 확인해야 한다. 이번 실험은 추가 프레임과 문답을 함께 바꾸므로 둘 중 어느 쪽이 원인인지 단정할 수 없다.',
        f'[샘플별 결과](detail.html) · [기존 방법과 같은 영상 비교]({board}#split=val&ref=B&vs=GT-SFT-B) · [부록에서 학습 경로·시간·메모리·재현 방법 보기](APPENDIX.md)',
        ' · '.join(ref(DATA/'metrics'/f'{k}.csv',DEST,v+' CSV') for k,v in CSV.items())]
    write(DEST/'REPORT.md','\n\n'.join(report)+'\n')


    def span(k):
        vals=[r[k] for r in stats]
        return f'{np.mean(vals):.2f}',f'{min(vals):.2f}~{max(vals):.2f}'
    def clock(r):
        return r.get('update_seconds') or r['seconds']
    total=sum(clock(v) for v in cost)
    tr_time=sum(v['update_seconds'] for v in train)
    app=['# Image Reasoning · Frozen | Val 96개 중간 보고서 부록',
        f'[본문](REPORT.md) · [영상별 문답과 예측](detail.html) · {stamp_at} KST 평가분',
        '## 어떤 기록을 검증했나',
        f"Charades-TimeLens pilot의 Train 256개, Val 96개, Test 256개를 고정했다. 영상마다 질문은 하나다. Post 학습의 256개 질문에 대해 3 epoch, 매번 네 경로씩 총 3,072개 경로를 확인했다. Val은 같은 96개에 다섯 가지 설정을 적용해 총 480개 경로가 있다. {proof['images']:,}개의 고유 프레임 이미지 파일과 경로별 원본 시각, 모델 입력, 생성 token의 학습 범위, 정답과 점수를 검산했다. 진행 중인 Pre 학습과 Test는 이 집계에서 제외했다.",
        '처음에는 영상 전체에서 2 FPS를 목표로 고르게 뽑았다. 영상 길이와 두 장씩 묶는 입력 방식에 따라 실제 장수와 FPS가 조금 다르다. 모델이 고른 시각에 가장 가까운 미사용 프레임 두 장 단위로 추가하며 세 회차에 최대한 균등하게 나눈다. 같은 경로에서는 한 프레임을 두 번 넣지 않았다.',
        table(['Val 영상별 값','평균','범위'],[[title,*span(k)] for k,title in [('duration_s','길이 (초)'),('source_fps','원본 FPS'),('initial_frames','처음 본 장수'),('added_frames','추가로 본 장수'),('initial_fps','처음 입력 FPS'),('final_fps','최종 입력 FPS'),('visual_tokens','최종 visual token 수')]]),
        '입력 FPS는 장수를 영상 길이(초)로 나눈 값이다. 정책이 고른 프레임을 더한 후에는 영상 전체의 평균으로 해석한다. 입력 해상도(높이×너비, 픽셀)와 프레임 수는 영상별 CSV에 기록했다. 모델에는 인접 두 프레임의 평균 시각을 표시하고 최종 문답에 실제 프레임별 PTS도 포함했다.',
        '## 세 번의 관찰에서 선택이 어떻게 바뀌었나',
        table(['방법 · epoch','1회 (%)','2회 (%)','3회 (%)','평균 이동 (%p)','첫 20% 선택','첫 20% 추가 프레임'],
          [[short(r),*[f'{r[k]:.1f}' for k in ['turn1_pct','turn2_pct','turn3_pct','mean_shift_pct']],pct(r['early20'],288),pct(r['frame_first20'],r['extra_frames'])] for r in val]),
        '상대 위치는 영상 시작이 0%, 끝이 100%다. 매회 선택한 초를 해당 영상 길이로 나눠 100을 곱하고 96개 영상에서 평균했다. 평균 이동은 같은 영상에서 연속 두 선택의 상대 위치 차이를 절댓값으로 계산한 평균이다. 첫 20%는 상대 위치 20% 미만이다. 실제 프레임이 정답에 들어갔는지는 원본 PTS가 정답 시작과 끝 사이인지로 판단한다.',
        '## 학습 중 얼마나 다양한 경로를 탐색했나',
        '질문마다 현재 정책으로 네 개의 경로를 독립적으로 생성한다. 마지막 예측의 tIoU가 네 경로에서 모두 같으면 해당 질문의 학습 기여는 0이다. 각 epoch에는 256개 질문이 한 번씩 들어갔다.',
        img('ties','학습 신호를 얻지 못한 질문의 비율'),
        table(['epoch','보상 동률','학습 중 평균 보상','경로 간 시각 차이 (%p)','서로 다른 질문 (%)','질문 반복'],
          [[r['epoch'],pct(r['tied'],r['queries']),f"{r['mIoU']/100:.3f}",f"{r['mean_distance_pct']:.1f}",f"{r['distinct_task_pct']:.1f}",pct(r['repeated'],r['repeat_denominator'])] for r in train]),
        '평균 보상은 학습 중 생성한 1,024개 경로의 최종 tIoU 평균이다. 시각 차이는 같은 질문의 네 경로를 둘씩 짝지어 같은 회차의 상대 위치가 얼마나 다른지 본 값이다. 한 epoch에서 256개 질문 × 세 회차 × 여섯 쌍으로 4,608쌍을 비교했다. 질문 문장을 비교할 때 대소문자와 연속 공백, 끝 문장부호 등을 정리했다. 뜻이 같은 문장도 표현이 다르면 서로 다른 질문으로 센다.',
        f"세 epoch에서 동률 질문은 {train[0]['tied']}개에서 {train[-1]['tied']}개로 늘었다. 서로 다른 문장을 자주 생성했지만 Val의 평균 점수가 꾸준히 오르지는 않았다. [학습 영상의 네 경로 비교](detail.html#split=train&left=A1&right=A3)에서 선택한 위치와 질문이 달라졌을 때 결과를 확인할 수 있다.",
        '## 학습과 평가에 얼마나 걸렸나',
        f"Post의 학습 시간 합계는 {time(tr_time)}이다. Post의 Val 네 번과 Pre 학습 전 Val 한 번에는 합계 {time(total-tr_time)}이 걸렸다. Train 시간은 64회 optimizer update의 처리 시간을 더했다. Val은 질문별 입력 준비부터 최종 채점까지의 시간 합이다. 모델 시작, 별도 검증, 보고서 생성 시간은 제외했다.",
        table(['구분','방법 · epoch','경로 수','시간','초/질문','최대 메모리 (GiB)'],
            [[r['split'].title(),short(r),r['paths'],time(clock(r)),f"{clock(r)/r['queries']:.2f}",f"{r['peak_gib']:.2f}"] for r in cost]),
        'Train은 한 질문에서 네 경로를 만들고 Val은 greedy로 한 경로만 생성한다. 메모리는 PyTorch의 최대 할당량이다. 첫 입력의 영상 특징과 구간 예측은 검증한 뒤 재사용하므로 실행 순서에 따라 소요 시간이 달라질 수 있다.',
        table(['구분','방법 · epoch','관측 수','정책 token/회','답변 token/회','정책 잘림','답변 잘림'],
          [[r['split'].title(),short(r),r['observations'],f"{r['policy_tokens']/r['observations']:.1f}",f"{r['reasoner_tokens']/r['observations']:.1f}",r['policy_truncated'],r['reasoner_truncated']] for r in cost]),
        '정책은 회차마다 하위 문제 36 token과 시각 12 token을 배정하고, 이미지 답변은 최대 48 token을 쓴다. 종료 기호 없이 한도에 이른 회차를 잘림으로 센다. 정책은 두 출력 중 하나라도 한도에 이르면 해당 회차를 한 번 센다. 관찰 시각의 첫 token은 숫자 중 선택하며 이후 자유 생성한 선두 십진수를 초로 읽는다.',
        '## 계산과 재현',
        'Qwen3-VL-8B-Instruct를 H200 한 장에서 BF16과 FlashAttention 2로 실행했다. 입력 순서는 Video → Query다. 두 정책은 각각 원본에서 시작한다. decoder q_proj·v_proj의 LoRA만 학습한다. rank 8, alpha 16, dropout 0, AdamW 학습률 0.00001, seed 42다. 한 번의 갱신에 네 질문과 질문당 네 경로를 사용한다.',
        'GRPO는 같은 질문에서 네 경로의 최종 보상 평균을 빼고 모집단 표준편차에 0.000001을 더해 나눈 값을 해당 경로의 모든 정책 행동에 적용한다. 하위 문제와 시각을 생성한 token만 학습하며 강제 형식과 이미지 모델의 답변, 구간 예측은 제외한다. 평가 시 이미지 해석과 구간 예측은 모두 LoRA를 끈 같은 모델이 수행한다.',
        '표의 차이는 비교 대상에서 기준 값을 뺀 것이다. mIoU는 점, R은 %p로 비교한다. 96개 영상 번호를 복원추출해 두 방법에 같은 목록을 적용하고 seed 42로 2,000번 반복했다. 차이의 2.5·97.5 백분위수가 95% 신뢰구간이다. 한 번 학습한 모델에 대한 표본 변동만 반영한다. 최고점 선택과 여러 비교에 대한 추가 보정은 하지 않았다.',
        '중간 보고서는 전체 평가가 끝난 시점만 사용한다. 아래 명령은 저장된 기록을 검증하고 같은 범위로 다시 게시한다. 모델을 실행하거나 학습 상태를 변경하지 않는다.',
        '~~~bash\ncd /home/irteam/experiments/fine-tuning\nsource env.sh\nCUDA_VISIBLE_DEVICES="" "$PY" -B -m image_reasoning_frozen.interim\n~~~'.replace('~~~',chr(96)*3),
        ' · '.join(ref(p,DEST,label) for p,label in [(META/'protocol.md','실험 명세'),(META/'run.json','학습 설정'),(META/'environment.json','실행 환경'),(RUN/'logs/campaign.log','실행 로그'),(DATA/'validation/interim.json','전수 검증 기록'),(DATA/'metrics/cost.csv','비용 CSV')])]
    write(DEST/'APPENDIX.md','\n\n'.join(app)+'\n')


def test_pages(browser,entry,entries):
    from baseline_validate import fits
    import report_downloads
    path=urljoin(shared.BASE,entry['href'])
    sizes=[]
    for width,height in [(1440,1050),(390,844)]:
        page=browser.new_page(viewport=dict(width=width,height=height))
        issues=[]
        page.on('pageerror',lambda x:issues.append(str(x)))
        page.on('response',lambda r:issues.append([r.status,r.url]) if r.status>=400 and 'favicon' not in r.url else None)
        page.goto(shared.BASE)
        link=page.locator('nav.tuning-links a[href="'+entry['href']+'"]')
        assert link.count()==1 and link.get_attribute('target')=='_blank'
        if entries:
            for e in entries:
                el=page.locator('article[data-method="'+e['id']+'"]')
                assert el.count()==1 and 'split=val' in el.locator('.family-name a').get_attribute('href')
                assert el.locator('.method-report').get_attribute('href').endswith('?view=pilot/96/REPORT.md')
            selected=page.evaluate("""id=>{
                document.querySelector('input[data-method="B"]').click();
                document.querySelector('input[data-method="'+id+'"]').click();
                return document.querySelector('#open-comparison').href
            }""",entries[1]['id'])
            assert 'split=val' in selected and entries[1]['id'] in selected,selected
        page.goto(path+'?view=pilot%2F96%2FREPORT.md')
        for fname in ('REPORT.md','APPENDIX.md'):
            if fname=='APPENDIX.md':
                page.locator('#reference-menu>summary').click()
                page.locator('#reference-list a[data-view="pilot/96/APPENDIX.md"]').click()
            page.locator('#source-md[href$="'+fname+'"]').wait_for()
            page.locator('#report h1').wait_for()
            report_downloads.check_downloads(page,DEST,fname)
            pics=page.locator('#report img').evaluate_all("""async imgs=>{
             await Promise.all(imgs.map(i=>{i.loading='eager';return i.decode()}));
             return imgs.map(i=>i.naturalWidth)}""")
            assert len(pics)==(DEST/fname).read_text().count('![') and all(pics),pics
            fits(page)
            hrefs=page.locator('#report a').evaluate_all('aa=>aa.map(a=>a.href)')
            for u in hrefs:
                from urllib.request import urlopen
                assert u.startswith(shared.BASE),u
                with urlopen(u.split('#')[0],timeout=10) as reply:assert reply.status==200,u
            sizes.append(dict(width=width,file=fname,links=len(hrefs),pictures=len(pics)))
        page.locator('#tab-report').click()
        page.locator('#source-md[href$="REPORT.md"]').wait_for()
        page.locator('#report a[href*="01330"]').first.click()
        page.frame_locator('#detail-frame').locator('body[data-sample="charades-timelens_01330"]').wait_for()
        assert not issues,issues
        page.close()
    return sizes

def publish_interim(t,proof,samples):
    from . import interim_view,interim_figures,interim_board
    from baseline_validate import fetch,check_media,sync_playwright
    import report_downloads
    assert not (META/'scored.json').exists(),'Use final publication after scoring'
    figs=interim_figures.figures(DATA/'figures',t)
    documents(t,proof,figs)
    page=interim_view.render(samples,AVAIL,DEST,DATA,CSV)
    assert page['images']==proof['images']
    if not view.shared.INDEX.exists():raise FileNotFoundError(shared.INDEX)
    try:assert fetch(shared.BASE)==shared.INDEX.read_bytes()
    except (AssertionError,OSError,ValueError):
        subprocess.run([sys.executable,str(SHARED/'_lib/refresh_result_servers.py')],check=True)
    url=urljoin(shared.BASE,(DEST/'detail.html').relative_to(SHARED).as_posix())
    with ThreadPoolExecutor(max_workers=5) as workers:
        list(workers.map(check_media,[urljoin(url,rel) for rel in page['media'].values()]))
    print('Matched all source media',len(page['media']),flush=True)
    with (COM/'publication.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        before={f['href'] for f in read(shared.CATALOG)['families']}
        marker=shared.marker(view.FAMILY)
        files=[view.REGISTRY,marker,shared.marker(shared.FAMILY),view.BOARD/'detail.html',
               *(view.BASE/'web'/k for k in ('registry.json','sources.json','compare.js','compare.css'))]
        backup={p:p.read_text() if p.exists() else None for p in files}
        try:
            # Existing Test methods are replayed from the published registry, never from the live run.
            bundle,entries=interim_board.register(dict(samples,test=cohort.annotated(cohort.get_split(),'test')),AVAIL)
            save(marker,dict(open_in_new_tab=True,report_only_appendix=True))
            families=shared.build_index.build(project=ROOT.name)
            assert before<={f['href'] for f in families}
            [entry]=[f for f in families if f['project']==ROOT.name and f['family']==view.FAMILY]
            report_downloads.export(entry,DEST)
            print('Reports exported',flush=True)
            assert fetch(shared.BASE)==shared.INDEX.read_bytes()
            base=urljoin(shared.BASE,entry['href'])
            assert fetch(base)==(DEST.parent.parent/'viewer.html').read_bytes()
            with sync_playwright() as pw:
                browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
                try:
                    checks=test_pages(browser,entry,entries)
                    print('Verified report and appendix',checks,flush=True)
                    detail=interim_view.check_detail(browser,base+'?view=pilot%2F96%2Fdetail.html')
                    print('Verified samples',detail,flush=True)
                    board=interim_board.check_board(browser,bundle,entries)
                    print('Verified Val comparisons',board,flush=True)
                finally:browser.close()
        except BaseException:
            for p,text in backup.items():
                if text is None:p.unlink(missing_ok=True)
                else:write(p,text)
            shared.build_index.build(project=ROOT.name)
            raise
    save(DATA/'validation/publication.json',dict(verified=stamp(),report=sha(DEST/'REPORT.md'),
        appendix=sha(DEST/'APPENDIX.md'),entry=entry['href'],media=len(page['media']),detail=detail,checks=checks,
        board=board,source=sha(DATA/'validation/interim.json'),implementation={p.name:sha(p) for p in MOD.glob('interim*') if p.is_file()}))

if __name__=='__main__':
    publish_interim(*(load_checked() if '--use-verified' in sys.argv else export_data()))

