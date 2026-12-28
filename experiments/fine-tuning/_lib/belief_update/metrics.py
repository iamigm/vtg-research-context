"""Publish only atomically committed query groups. Evaluation and reward data stay off the policy process."""
from __future__ import annotations

import csv
import io
import json
import math
import re
from functools import lru_cache
from collections import defaultdict

import publish as shared
from provenance import encode
from free_single_grid import metrics as prior
from free_single_grid.core import RUN as SINGLE
from free_single_grid.vision import select
import cohort
from .core import ARM, FAMILY, RUN, OUT, META, VALID, COM, MANIFEST, SPLIT as EXPECTED, read, write, sha, group_path

WEB=RUN/'web'
SIZES={'val':96,'test':256,'train':256}
REGISTRY=COM/'fine_tuning_methods.json'
def optional(p):
    return read(p) if p.is_file() else {}

def export(name,rows):
    if not rows:return
    buf=io.StringIO(newline='')
    cols=list(dict.fromkeys(k for row in rows for k in row))
    writer=csv.DictWriter(buf,fieldnames=cols)
    writer.writeheader()
    for row in rows:
        writer.writerow({k:encode(x) if isinstance(x,(dict,list)) else x for k,x in row.items()})
    write(RUN/'metrics'/(name+'.csv'),'\ufeff'+buf.getvalue())

def events():
    p=META/'updates.jsonl'
    if not p.exists():return []
    return [json.loads(line) for line in p.read_bytes().splitlines(True) if line.endswith(b'\n')]

@lru_cache(None)
def reference(scope):
    if scope=='test':assert (META/'selection.json').is_file()
    assert sha(MANIFEST)==EXPECTED==read(SINGLE/'metadata/run.json')['split_sha256']
    assert read(SINGLE/'metadata/run.json')['run_id']=='charades-free-single-grid-03d9b5bd17ec'
    samples=prior.samples(scope)
    zero=prior.baseline(scope)
    media=shared._media(list(samples.values()),OUT)
    previous={}
    if scope!='train':
        item,=[m for m in read(REGISTRY)['methods'] if m['id']=='free-single']
        assert item['run_id']=='charades-free-single-grid-03d9b5bd17ec'
        source=SINGLE/'web/comparison'/scope/'Single.jsonl'
        assert sha(source)==item['splits'][scope]
        for r in shared.lines(source):
            key=r['sample_key'];shared._match(r,samples[key])
            assert r['scope']==scope and r['method']=='Single' and key not in previous
            prior.score(r,r['gt'])
            previous[key]=r
        assert list(previous)==list(samples)
    result={}
    for key,s in samples.items():
        b=zero[key]
        z=dict(key=key,id=s['video_id'],query=s['query'],gt=b['gt'],duration=s['D'],src=s['source_fps'],
               media=media[s['video_id']],base=b['iou'],interval=b['interval'])
        if key in previous:
            a=previous[key]
            z.update(single=a['iou'],single_interval=None if a['failure'] else a['interval'],single_failure=bool(a['failure']),single_path=shared.href(SINGLE/a['conversation']['path'],OUT),
                     single_epoch=a['epoch'])
        result[key]=z
    return result

@lru_cache(4000)
def image_hash(path,mtime,size):
    return sha(path)

def category(text,choices):
    text=str(text or '').strip().lower().strip('*[] :')
    for group,words in choices.items():
        if any(re.match(re.escape(w)+r'(?:\W|$)',text) for w in words):return group
    return 'other'

ANSWERS={'yes':['yes','예','네'],'no':['no','아니오'],'unclear':['unknown','unclear','cannot tell','cannot determine','indeterminate','uncertain','unsure','unanswerable','inconclusive','판별불가','판단불가']}
DECISIONS={'keep':['keep','maintain','retain','유지'],'revise':['revise','modify','update','change','수정'],'defer':['defer','hold','suspend','uncertain','보류']}

@lru_cache(640)
def input_plan(scope,key):
    return cohort.load_plan(prior.samples(scope)[key])

def checked_group(g,path):
    scope,k=g['split'],g['sample_key']
    sample=prior.samples(scope)[k]
    shared._match(g,sample)
    initial,inp=g['initial'],g['initial_input']
    b=prior.baseline(scope)[k]
    assert all(initial[x]==b[x] for x in ('interval','answer','ids')) and inp['frame_ids']==b['frame_ids']
    assert inp['input_hash']==b['input_hash'] and inp['hw']==b['hw']
    assert len(inp['frame_ids'])==2*len(inp['centers'])==len(inp['images'])
    plan=input_plan(scope,k)
    assert inp['frame_ids']==plan['conditions']['B']['frame_ids']
    assert all((RUN/img).is_file() for img in inp['images'])
    base=prior.score(initial,g['gt'])
    assert abs(b['iou']-base)<1e-7
    assert len(g['rollouts'])==(4 if scope=='train' else 1)
    outputs=[]
    for n,r in enumerate(g['rollouts']):
        assert [h['turn'] for h in r['rounds']]==[1,2,3]
        final=prior.score(r['final'],g['gt'])
        scores=[base];turns=[]
        prev=initial
        for h in r['rounds']:
            pred=h['prediction']
            scores.append(prior.score(pred,g['gt']))
            m=h['observation']
            img=(RUN/m['image']).resolve()
            if path.parent==VALID and scope=='train':
                assert re.fullmatch(r'probe-[a-zA-Z0-9_-]+/media/observations/[0-9a-f]{2}/[0-9a-f]{64}\.png',
                                    img.relative_to(VALID.resolve()).as_posix())
            else:
                assert img.is_relative_to((RUN/'media').resolve())
            assert len(m['frame_ids'])<=1
            expected=select(plan,h['requested'],'Single')
            assert all(m[k]==v for k,v in expected.items())
            st=img.stat()
            assert image_hash(img,st.st_mtime_ns,st.st_size)==m['image_sha256']
            assert len(m['source_pts'])==len(m['frame_ids'])
            assert m['hw']==[2*x for x in inp['hw']]
            turns.append(dict(turn=h['turn'],request=h['requested'],pts=m['source_pts'],ids=m['frame_ids'],
                g_complete=all(h['G'].get(k,'').strip() for k in ('C','U','H1','H2')),
                g_time=bool(re.search(r'\d+(?:\.\d+)?\s*(?:seconds?|sec\b|s\b)',h['G_raw'],re.I)),
                g_same=bool(h['G'].get('H1')) and h['G']['H1'].strip().casefold()==h['G']['H2'].strip().casefold(),
                answer=category(h.get('verdict') or h['answer'],ANSWERS),
                decision=category(h.get('decision') or h['assessment'],DECISIONS),
                changed=pred['interval']!=prev['interval'],iou=scores[-1],tokens=m['visual_tokens']))
            prev=pred
        assert scores[-1]==final and prev['interval']==r['final']['interval']
        ids=[x for t in turns for x in t['ids']]
        pts=[x for t in turns for x in t['pts']]
        outputs.append(dict(split=scope,epoch=g['epoch'],sample_key=k,video_id=g['video_id'],route=n+1,initial=base,
            iou=final,interval=r['final']['interval'],failure=bool(r['final']['failure']),scores=scores,turns=turns,
            recovered=base<.5 and max(scores[1:3])>=.5,
            input_fps=len(inp['frame_ids'])/g['duration'],source_fps=g['source_fps'],frame_count=len(inp['frame_ids']),
            visual_tokens=inp['visual_tokens'],image_tokens=sum(t['tokens'] for t in turns),
            valid_images=len(ids),gt_images=sum(g['gt'][0]<=x<=g['gt'][1] for x in pts),
            reused=sum(i in inp['frame_ids'] for i in ids),repeated=len(ids)-len(set(ids)),
            normalized_pts=[t/g['duration'] for t in pts],path=path.relative_to(RUN).as_posix()))
    nodes=[]
    cand={}
    if scope=='train':
        assert len(g['nodes'])==len({v['id'] for v in g['nodes']})==6
        for v in g['nodes']:
            for a in ('reward','advantage'):
                assert v.get(a) is None or math.isfinite(v[a])
            nodes.append(dict(epoch=g['epoch'],step=g.get('step'),sample_key=k,turn=g['branch_turn'],
                        branch=g['branch_type'],premise=(v.get('gate') or {}).get('premise'),
                        interpretation=(v.get('gate') or {}).get('interpretation'),
                        **{j:v.get(j) for j in ('field','id','parent','reward','advantage','comparison','reason','tokens','evpi','eig','jsd')}))
        c=g.get('candidates') or {}
        cand=dict(epoch=g['epoch'],sample_key=k,turn=g['branch_turn'],branch=g['branch_type'],
            count=len(c.get('intervals') or []),mass=c.get('mass'),reason=c.get('reason'),
            verify_fps=(c.get('verification_input') or {}).get('actual_fps'),
            empty=not any(v['advantage'] for v in nodes))
    return outputs,nodes,cand

@lru_cache(1500)
def cached(path,mtime,size,scope,ep,key,expected):
    if expected:assert sha(path)==expected
    g=read(path)
    assert (g['split'],g['epoch'],g['sample_key'])==(scope,ep,key)
    return checked_group(g,path)

def stats(scope,label,rows):
    n=len(rows)
    values=prior.values([v['iou'] for v in rows])
    z=dict(split=scope,method=label,n=n,**values)
    for t in (3,5,7):z['count_r0'+str(t)]=sum(v['iou']>=t/10 for v in rows)
    return z

def analyze(scope,ep,rows):
    z=stats(scope,('epoch '+str(ep) if ep else '학습 전'),rows)
    a=[x['initial'] for x in rows]
    b=[x['iou'] for x in rows]
    single=[reference(scope)[x['sample_key']]['single'] for x in rows]
    z.update(epoch=ep,wrong=sum(x<.5 for x in a),correct=sum(x>=.5 for x in a),failed=sum(r['failure'] for r in rows),
        corrected=sum(x<.5<=y for x,y in zip(a,b)),damaged=sum(y<.5<=x for x,y in zip(a,b)),
        recovered=sum(r['recovered'] for r in rows),relapsed=sum(r['recovered'] and r['iou']<.5 for r in rows),
        up=sum(x<y for x,y in zip(a,b)),same=sum(x==y for x,y in zip(a,b)),down=sum(x>y for x,y in zip(a,b)),
        vs_zero=z['miou']-100*math.fsum(a)/len(a),vs_single=z['miou']-100*math.fsum(single)/len(a))
    assert z['correct']-z['damaged']+z['corrected']==z['count_r05']
    return z

def collect(logs):
    selection=optional(META/'selection.json')
    final=bool(optional(META/'scored.json').get('complete'))
    buckets=defaultdict(dict)
    steps={}
    for e in logs:
        split=e['split'];ep=e['epoch']
        if split=='test':assert selection and selection[ARM]['epoch']==ep
        known={}
        if split=='train':
            n=e['step'];step=read(RUN/'training/steps'/f'{n:04d}.json')
            assert step['order']==e['keys'] and len(step['order'])==4 and step['epoch']==ep
            known=step['groups']
            steps[n]=step
        for key in e['keys']:buckets[split,ep][key]=known.get(key)
    assert sorted(steps)==list(range(1,len(steps)+1))
    assert all(v['trajectories']==16 and v['active_nodes']+v['masked']+v['tied']==24 for v in steps.values())
    result=dict(steps=list(steps.values()),samples=[],nodes=[],candidates=[],summary=[],rows={},selection=selection,final=final)
    for scope in ('val','test','train'):
        if scope=='test' and not selection:continue
        if scope=='train' and not steps:continue
        idx={k:dict(item,groups={}) for k,item in reference(scope).items()}
        if scope!='train':
            for method,key in [('Zero-shot','base'),('Single','single')]:
                measure=stats(scope,method,[dict(iou=v[key]) for v in idx.values()])
                if key=='single':
                    ab=[(v['base'],v['single']) for v in idx.values()]
                    measure.update(wrong=sum(x<.5 for x,y in ab),correct=sum(x>=.5 for x,y in ab),
                        corrected=sum(x<.5<=y for x,y in ab),damaged=sum(y<.5<=x for x,y in ab),
                        up=sum(x<y for x,y in ab),down=sum(x>y for x,y in ab),same=sum(x==y for x,y in ab),
                        failed=sum(v['single_failure'] for v in idx.values()))
                result['summary'].append(measure)
        epochs=([selection[ARM]['epoch']] if scope=='test' else range(1 if scope=='train' else 0,4))
        for ep in epochs:
            keys=buckets[scope,ep]
            assert keys.keys()<=idx.keys()
            if scope!='train':
                header=optional(group_path(scope,ep,next(iter(idx))).parent.parent/'complete.json')
                if header:
                    assert header['groups'].keys()==idx.keys()
                    keys=header['groups']
            if final:assert len(keys)==SIZES[scope]
            rows=[]
            for k,item in idx.items():
                if k not in keys:continue
                p=group_path(scope,ep,k);st=p.stat()
                out,nodes,c=cached(p,st.st_mtime_ns,st.st_size,scope,ep,k,keys[k])
                item['groups'][str(ep)]=dict(path=shared.href(p,OUT),scores=[r['iou'] for r in out],
                        failures=[r['failure'] for r in out],over=[max(r['interval'] or [0])>item['duration'] for r in out])
                rows.extend(out)
                result['nodes'].extend(nodes)
                if c:result['candidates'].append(c)
            if scope!='train' and rows:result['summary'].append(analyze(scope,ep,rows))
            result['samples'].extend(rows)
        result['rows'][scope]=[v for v in idx.values() if v['groups'] or scope!='train']
    if final:
        assert len(steps)==192 and len(result['samples'])==96*4+256+256*3*4 and len(result['summary'])==9
    for name in ('summary','samples','nodes','candidates','steps'):export(name,result[name])
    return result
