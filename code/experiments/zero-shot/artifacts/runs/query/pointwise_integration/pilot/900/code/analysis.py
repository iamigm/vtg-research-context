"""Evaluate the frozen 900 queries, retain the full answer table and audit the export."""
from study import *
from scoring import evaluated,rescore,score_fields
import numpy as np
from pointwise_probe_analysis import DATASETS,DATASET_LABEL
from collections import Counter, defaultdict
from statistics import mean
BASE='V+none'
SAVED='A (stored)'
THRESH=[.3,.5,.7]
FLIPS=['truth','flip10','flip20','flip30','flip40']
def bounds(pair):
    return pair if pair else ('','')
def one(q,r,m):
    mode,c=m.split('+');k=q['sample_key']
    assert r['method']==m and r['sample_key']==k and r['config']==digest(CONFIG)
    r=evaluated(r)
    pair=r['pair'];rule=q['rules'].get(c)
    start,end=bounds(pair);s,e=bounds(rule and rule['pair'])
    return dict(sample_key=k,dataset=q['dataset'],input_mode=mode,condition=c,model_output=r['raw'],
        start=start,end=end,iou=iou(pair,q['gt']),decoy_start=q['decoy'][0],decoy_end=q['decoy'][1],iou_decoy=iou(pair,q['decoy']),
        rule_start=s,rule_end=e,rule_iou=rule['iou'] if rule else '',model_rule_iou=iou(pair,rule['pair']) if rule else '',
        input_tokens=r['input_tokens'],seconds=r['seconds'],query=q['query'],duration=q['duration'],gt_start=q['gt'][0],gt_end=q['gt'][1],
        stored_greedy_iou=q['greedy_iou'],parse_ok=int(r['parse_ok']),stopped_on_eos=int(r['eos']),valid=int(r['valid']),
        visual_tokens=r['visual_tokens'],output_tokens=len(r['ids']),batch_size=r['batch_size'],computed_input_tokens=r['computed_input_tokens'],
        label_errors=rule['errors'] if rule else '',sample_order=q['order'],scoring=r['scoring'],
        decoder=r.get('decoder','eager'),readable_without_eos=int(r['valid'] and not r['eos']))
def scores(v):
    v=np.asarray(v)
    return dict(n=len(v),mIoU=float(v.mean()),R03=float(100*(v>=.3).mean()),R05=float(100*(v>=.5).mean()),
                R07=float(100*(v>=.7).mean()),sd=float(v.std()),quartiles=np.percentile(v,[25,50,75]).tolist())
def gains(a,b):
    diff=a-b
    high=int(np.sum(diff>=.05-1e-12));low=int(np.sum(diff<=-.05+1e-12))
    return dict(delta_pp=float(diff.mean()*100),up_5pp=high,down_5pp=low,within_5pp=len(diff)-high-low,
                higher=int((diff>0).sum()),lower=int((diff<0).sum()),ties=int((diff==0).sum()))
def crossings(xs,ys,l):
    ans=[]
    for i,(x,y) in enumerate(zip(xs,ys)):
        if y==l:ans.append(float(x))
        if i and (ys[i-1]-l)*(y-l)<0:
            ans.append(float(xs[i-1]+(l-ys[i-1])*(x-xs[i-1])/(y-ys[i-1])))
    return ans
def bootstrap(rows,values):
    ids={x:i for i,x in enumerate(sorted({q['video_path'] for q in rows}))}
    ix=np.array([ids[q['video_path']] for q in rows]);n=len(ids)
    weights=np.bincount(ix)
    labels=[(m,a) for a in (BASE,SAVED) for m in PRIMARY]
    dif=np.stack([(values[m]-values[a])*100 for m,a in labels],axis=1)
    sums=np.zeros((n,len(labels)));np.add.at(sums,ix,dif)
    randoms=np.random.default_rng(42)
    draws=[]
    for _ in range(100):
        select=randoms.integers(0,n,size=(100,n))
        draws.append(sums[select].sum(1)/weights[select].sum(1)[:,None])
    lo,hi=np.percentile(np.vstack(draws),[2.5,97.5],axis=0)
    return [dict(test='P'+str(PRIMARY.index(m)+1),method=m,baseline=a,delta_pp=float(dif[:,j].mean()),
                 lower_pp=float(lo[j]),upper_pp=float(hi[j]),queries=len(rows),videos=n) for j,(m,a) in enumerate(labels)]
def summarize(rows,records):
    vals={m:np.array([r['iou'] for r in records[m]]) for m in METHODS}
    vals[SAVED]=np.array([q['greedy_iou'] for q in rows])
    labels={c:np.array([q['rules'][c]['iou'] for q in rows]) for c in LABELS}
    tests=bootstrap(rows,vals)
    masks={'all':np.arange(len(rows)),**{ds:np.array([i for i,q in enumerate(rows) if q['dataset']==ds]) for ds in DATASETS}}
    masks.update({f'pilot{n}':np.arange(n) for n in [300,600] if n<len(rows)})
    groups={}
    for g,ix in masks.items():
        if not len(ix):continue
        methods={}
        for m,v in vals.items():
            arr=v[ix]
            summary=scores(arr)
            if m!=SAVED:
                sub=[records[m][j] for j in ix]
                summary.update(parse_failures=sum(1-r['parse_ok'] for r in sub),invalid=sum(1-r['valid'] for r in sub),
                     readable_without_eos=sum(r['readable_without_eos'] for r in sub),
                     missing_eos=sum(1-r['stopped_on_eos'] for r in sub),iou_decoy=mean(r['iou_decoy'] for r in sub),
                     comparisons={a:gains(arr,vals[a][ix]) for a in (BASE,SAVED)})
                if m!=BASE:
                    summary.update(rule_iou=mean(r['rule_iou'] for r in sub),model_rule_iou=mean(r['model_rule_iou'] for r in sub))
            methods[m]=summary
        rules={c:dict(**scores(v[ix]),missing=sum(rows[i]['rules'][c]['pair'] is None for i in ix),
                      errors=sum(rows[i]['rules'][c]['errors'] for i in ix)) for c,v in labels.items()}
        groups[g]=dict(n=len(ix),videos=len({rows[i]['video_path'] for i in ix}),methods=methods,rules=rules,
                       V_minus_T={c:gains(vals['V+'+c][ix],vals['T+'+c][ix]) for c in LABELS})
    all_=groups['all'];a=all_['methods'][BASE]['mIoU'];stored=all_['methods'][SAVED]['mIoU']
    series={m:[float((labels[c] if m=='R1' else vals[m+'+'+c]).mean()) for c in FLIPS] for m in ['V','T','R1']}
    xs=[0,10,20,30,40]
    flip=dict(x_percent=xs,series=series,actual_error_pct={c:100*all_['rules'][c]['errors']/(64*len(rows)) for c in LABELS},
              intersections={b:{m:crossings(xs,ys,all_['methods'][b]['mIoU']) for m,ys in series.items()} for b in [BASE,SAVED]})
    check=dict(rerun=a,stored=stored,delta_pp=100*(a-stored),warning=abs(a-stored)>.01,
               changed_intervals=sum((list(bounds(q['greedy']))!=[r['start'],r['end']]) for q,r in zip(rows,records[BASE])))
    warn=[f"1차에 저장한 A 대비 V+none 차이가 {check['delta_pp']:+.2f} pp로 경고 기준 1.0 pp를 넘었습니다."] if check['warning'] else []
    ex={}
    for name,d in [('gain',vals[PRIMARY[0]]-vals[BASE]),('loss',vals[BASE]-vals[PRIMARY[0]]),
            ('decoy',np.array([r['iou_decoy'] for r in records['V+decoy']])-vals['V+decoy'])]:
        ex[name]=rows[int(np.argmax(d))]['sample_key']
    return dict(scope='pilot',queries=len(rows),answers=sum(len(x) for x in records.values()),warnings=warn,
                groups=groups,flip=flip,A_check=check,examples=ex),dict(bootstrap=CONFIG['bootstrap'],primary=tests,
                secondary=all_['V_minus_T'],by_baseline={m:v['comparisons'] for m,v in all_['methods'].items() if m!=SAVED}),vals
def compute(rows,records,partial=False):
    history=defaultdict(Counter);peaks=Counter()
    for line in (COST/'events.jsonl').read_text().splitlines():
        e=json.loads(line)
        if partial and e['stage'] not in ('smoke_1','load'):continue
        stats=history[e['stage']];event=e['event']
        stats[event]+=1
        for f in ['load_seconds','preprocess_seconds','transfer_seconds','forward_seconds','vision_seconds','input_tokens','computed_tokens','output_tokens']:
            stats[f]+=e.get(f,0)
        if event=='query':stats['query_wall_seconds']+=e['wall_seconds']
        for f in ['peak_allocated_bytes','peak_reserved_bytes','peak_rss_kib']:peaks[f]=max(peaks[f],e.get(f,0))
    inputs=[read(COST/'inputs'/(q['sample_key']+'.json')) for q in rows]
    for q,meta in zip(rows,inputs):
        assert meta['sample_key']==q['sample_key'] and meta['hw']==q['hw']
        assert len(set(meta['frame_ids']))==meta['unique'] and len(meta['pts'])==meta['packed']
        assert meta['packed']-meta['unique'] in (0,1)
        assert not meta['packed']%2 and meta['visual']==meta['packed']//2*math.prod(q['hw'])//1024
    def describe(seq):
        arr=list(seq)
        return dict(min=min(arr),mean=mean(arr),max=max(arr),total=sum(arr))
    sampling=dict(source_fps=describe(x['fps'] for x in inputs),unique_fps=describe(x['unique']/x['duration'] for x in inputs),
             packed_fps=describe(x['packed']/x['duration'] for x in inputs),frames=describe(x['unique'] for x in inputs),
             packed=describe(x['packed'] for x in inputs),visual=describe(x['visual'] for x in inputs),
             area=describe(math.prod(x['hw']) for x in inputs),padding=sum(x['packed']-x['unique'] for x in inputs))
    costs={m:dict(input_tokens=sum(r['input_tokens'] for r in recs),computed_input_tokens=sum(r['computed_input_tokens'] for r in recs),
             visual_tokens=sum(r['visual_tokens'] for r in recs),output_tokens=sum(r['output_tokens'] for r in recs),
             forward_seconds=sum(r['seconds'] for r in recs),batch_sizes=dict(Counter(r['batch_size'] for r in recs))) for m,recs in records.items()}
    return dict(methods=costs,stages=dict(history),peaks=peaks,sampling=sampling,inference=read(COST/'inference.json') if not partial else dict(smoke_attempt=1),
                elapsed_until_inference=read(META/('status.json' if partial else 'inference_complete.json'))['elapsed_seconds'])
def write_csv(records):
    path=ANS/'answer_table.csv.gz';tmp=path.with_suffix('.tmp')
    with gzip.open(tmp,'wt',encoding='utf-8',newline='',compresslevel=6) as f:
        w=csv.DictWriter(f,fieldnames=list(records[BASE][0]));w.writeheader()
        for group in zip(*(records[m] for m in METHODS)):w.writerows(group)
    tmp.replace(path)
def audit(rows,summary):
    path=ANS/'answer_table.csv.gz';groups=defaultdict(list);seen=set()
    with gzip.open(path,'rt') as f:
        for row in csv.DictReader(f):
            q=rows[int(row['sample_order'])-1];m=row['input_mode']+'+'+row['condition']
            assert row['sample_key']==q['sample_key'] and row['dataset']==q['dataset']
            ident=(m,row['sample_key']);assert ident not in seen;seen.add(ident)
            def score(a,b,gt):
                if a=='' or b=='' or gt is None:return 0.
                a=float(a);b=float(b);lo,hi=gt
                overlap=max(0,min(b,hi)-max(a,lo))
                return overlap/((b-a)+(hi-lo)-overlap)
            parsed=score_fields(row['model_output'],bool(int(row['stopped_on_eos'])))
            assert int(row['valid'])==parsed['valid'] and int(row['parse_ok'])==parsed['parse_ok']
            assert list(map(str,bounds(parsed['pair'])))==[row['start'],row['end']]
            assert int(row['readable_without_eos'])==int(parsed['valid'] and not parsed['eos'])
            v=score(row['start'],row['end'],q['gt'])
            assert abs(v-float(row['iou']))<1e-11 and abs(score(row['start'],row['end'],q['decoy'])-float(row['iou_decoy']))<1e-11
            if m!=BASE:
                assert abs(score(row['rule_start'],row['rule_end'],q['gt'])-float(row['rule_iou']))<1e-11
                assert abs(score(row['start'],row['end'],q['rules'][row['condition']]['pair'])-float(row['model_rule_iou']))<1e-11
            for g in ('all',row['dataset']):groups[g,m].append(float(row['iou']))
    assert len(seen)==len(rows)*len(METHODS)
    for (g,m),v in groups.items():
        s=summary['groups'][g]['methods'][m]
        assert len(v)==s['n'] and abs(mean(v)-s['mIoU'])<1e-12
        for t,key in zip(THRESH,['R03','R05','R07']):
            assert abs(100*sum(x>=t for x in v)/len(v)-s[key])<1e-10
    return dict(passed=True,answers=len(seen),groups_checked=len(groups),sha256=sha(path),timestamp=stamp())
def main():
    t0=time.monotonic()
    rows=readqueries();rec={m:[] for m in METHODS}
    assert len(rows)==900
    rc=rescore(final=True)
    for i,q in enumerate(rows):
        q['order']=i+1
        for m in METHODS:rec[m].append(one(q,read(A/'checkpoints'/m/(q['sample_key']+'.json')),m))
    write_csv(rec)
    summary,comparisons,vals=summarize(rows,rec)
    summary['scoring']={k:rc[k] for k in ('scoring','totals','restored_prechange','as_of')}
    for m,items in rec.items():
        for name in ('valid','readable_without_eos'):
            assert sum(r[name] for r in items)==rc['by_method'][m].get(name,0)
    assert abs(summary['A_check']['stored']-.5193)<.00005
    write(VALID/'A_check.json',summary['A_check'])
    write(ANS/'summary.json',summary);write(ANS/'comparisons.json',comparisons)
    write(VALID/'answer_audit.json',audit(rows,summary))
    cost=compute(rows,rec)
    if (COST/'graph.json').exists():cost['graph']=read(COST/'graph.json')
    cost['batch_policy']=read(META/'batch_handoff.json')['policy']
    if (COST/'text_batch.json').exists():cost['text_batch']=read(COST/'text_batch.json')
    cost['decoder_rows']=dict(Counter(r['decoder'] for group in rec.values() for r in group))
    assert all(r['batch_size']==1 for m,group in rec.items() if m.startswith('V+') for r in group)
    cost['max_batch_by_mode']={mode:max(r['batch_size'] for m,group in rec.items() if m.startswith(mode+'+') for r in group) for mode in 'VT'}
    write(COST/'summary.json',cost)
    from pointwise_integration.reporting import render
    render(rows,rec,summary,comparisons,vals,cost)
    write(VALID/'report.json',dict(timestamp=stamp(),seconds=time.monotonic()-t0,
                reports={x.name:sha(x) for x in D.glob('*.md')},figures={x.name:sha(x) for x in (A/'figures').glob('*.png')}))
    print('Validated',summary['answers'],'answers, report generated',flush=True)
if __name__=='__main__':main()

