"""Frozen design, input reconstruction and deterministic note generation."""
import sys, os, csv, gzip, random, json, hashlib, time, math, collections
from pathlib import Path
CODE=Path(__file__).resolve().parent
A=CODE.parent
Z=next(p for p in A.parents if p.name=='zero-shot')
E=Z.parent
D=Z/'results/query/pointwise_integration/pilot/900'
P=Z/'artifacts/runs/query/pointwise_probe/pilot/900'
sys.path[:0]=[str(Z/'_lib'),str(E/'_lib')]
from pointwise_probe_core import (read,write,sha,stamp,digest,truth,iou,segment,probe_times,
                                   MODEL,SOURCE,COHORT,COHORT_SHA256,PUBLIC)
from pointwise_probe_analysis import greedy_rows
from deterministic_rollout300 import parse, CONFIG as original
META=A/'metadata'
VALID=A/'validation'
ANS=A/'analyses'
COST=A/'compute_cost'
NOTES=A/'notes'
PROBE=P/'analyses/probe_table.csv.gz'
LABELS=['truth','own-single','own-B','own-single-prob','decoy','flip10','flip20','flip30','flip40']
METHODS=['V+none']+[m+'+'+c for m in 'VT' for c in LABELS]
PRIMARY=['V+own-single','V+truth','V+decoy']
FORMAT="The format should be: 'The event happens in <start time> - <end time> seconds'."
VIDEO="Please find the visual event described by the sentence '{}', determining its starting and ending times. "+FORMAT
TEXT="A video is {D:.1f} seconds long.\n{block}Based only on these notes, when does the event '{query}' happen? "+FORMAT
HEADER='Notes from a separate frame-by-frame check. Each line gives a time and whether the event was judged to be in progress at that time.\n'
PROB_HEADER='Notes from a separate frame-by-frame check. Each line gives a time and the estimated probability that the event is in progress at that time.\n'
CONFIG=dict(family='query/pointwise_integration',scope='pilot',queries=900,methods=METHODS,answers=17100,
            cohort_sha256=COHORT_SHA256,model=MODEL.name,dtype='bfloat16',attention='flash_attention_2',
            max_new_tokens=original['max_new_tokens'],decoding='greedy',seed=42,probe_sha256=sha(PROBE),
            prompts=dict(V='{block}'+VIDEO,T=TEXT,labels=HEADER,probabilities=PROB_HEADER),
            notes='64 times from phase one, round-half-up to 0.1s',R1_probability='displayed %: >50 yes, <50 no, =50 unclear',
            rng='Random(int(sha256(42|stream|sample_key),16)), stream flip or decoy',
            primary=PRIMARY,bootstrap=dict(draws=10000,seed=42,unit='video',paired=True,percentiles=[2.5,97.5]),
            smoke=dict(queries=20,answers=380,min_parse=.95,max_errors=0,attempts=2),
            batch_check=dict(n=50,max_difference=.02),A_warning_pp=1.0)
assert CONFIG['max_new_tokens']==512
def atomic(p,s):
    p.parent.mkdir(exist_ok=True,parents=True)
    q=p.with_name(p.name+'.tmp.'+str(os.getpid()))
    q.write_text(s);q.replace(p)
def frozen(p,v):
    if p.exists():
        if v!=read(p):raise ValueError(f'Changed run identity: {p}')
    else:write(p,v)
def rng(key,which):
    return random.Random(int(hashlib.sha256(f'42|{which}|{key}'.encode()).hexdigest(),16))
def decoy(key,gt,d):
    a,b=gt; w=b-a;hi=d-w
    assert 0<w<=d
    r=rng(key,'decoy')
    # For nonzero continuous support use length-weighted union sampling.
    lengths=[max(0.,a-w),max(0.,hi-b)]
    if sum(lengths)>0:
        u=r.random()*sum(lengths)
        x=u if u<lengths[0] else b+u-lengths[0]
    else:
        overlap=lambda x:max(0., min(b,x+w)-max(a,x))
        x=r.choice([x for x in (0.,hi) if overlap(x)<=min(overlap(0.),overlap(hi))+1e-12])
    assert -1e-10<=x<=hi+1e-10
    return [x,x+w]
def block(key,c):
    return '' if c=='none' else (NOTES/c/(key+'.txt')).read_text()
def user_text(row,method):
    m,c=method.split('+'); notes=block(row['sample_key'],c)
    return notes+VIDEO.format(row['query']) if m=='V' else TEXT.format(D=row['duration'],block=notes,query=row['query'])
def parse_result(text,eos):
    r=parse(text)
    valid=bool(r and eos and r['positive'] and math.isfinite(r['end']))
    return dict(pair=[r['start'],r['end']] if valid else None,parse_ok=r is not None,
                eos=eos,valid=valid,format=r and r['format'])
def readqueries():
    return read(META/'queries.json')
def choose_smoke(rows):
    by=collections.defaultdict(list)
    for row in rows:by[row['dataset']].append(row)
    out=[]
    for n,k in zip([7,7,6],sorted(by)):
        rr=sorted(by[k],key=lambda r:(r['greedy_input_tokens'],r['sample_key']))
        out.extend(rr[round(i*(len(rr)-1)/(n-1))]['sample_key'] for i in range(n))
    return out
def prepare():
    assert sha(COHORT)==COHORT_SHA256
    public=read(PUBLIC);baseline=greedy_rows()
    assert len(public)==len(baseline)==900 and len({q['sample_key'] for q in public})==900
    assert collections.Counter(r['dataset'] for r in public)==dict.fromkeys(set(r['dataset'] for r in public),300)
    assert abs(sum(r['greedy_iou'] for r in baseline)/900-.5193)<5e-5
    model=read(P/'metadata/model.json')
    assert Path(model['model']).resolve()==MODEL.resolve()
    for f,k in [('config.json','config'),('tokenizer.json','tokenizer'),('model.safetensors.index.json','index')]:
        assert sha(MODEL/f)==model[k+'_sha256']
    for f in model['weight_files']:
        assert (MODEL/f['name']).stat().st_size==f['bytes']
    frozen(META/'config.json',CONFIG)
    gg={x['key']:x for x in read(P/'web/sources.json')['rows']}
    pts=collections.defaultdict(lambda:collections.defaultdict(dict))
    with gzip.open(PROBE,'rt') as f:
        for x in csv.DictReader(f):
            if x['condition'] not in ['C-single','B']:continue
            dst=pts[x['sample_key']][x['condition']]; idx=int(x['probe_index'])
            assert idx not in dst and 1<=idx<=64 and x['answer_parsed'] in ('yes','no','unclear')
            dst[idx]=(float(x['t']),x['truth'],x['answer_parsed'],float(x['p_yes']),x['dataset'])
    assert len(pts)==900
    rows=[];file_hashes={};error=collections.Counter()
    for q,g in zip(public,baseline):
        k=q['sample_key'];d=q['duration'];gt=g['gt']
        assert all(q[t]==g[t] for t in ['sample_key','query','dataset']) and q['video_path']==g['video']
        assert gg[k]['gt']==gt and gg[k]['query']==q['query'] and gg[k]['media']
        assert (D/gg[k]['media']).resolve().is_file()
        t=probe_times(d); y=[truth(x,gt) for x in t];z=decoy(k,gt,d)
        labels={'truth':y,'decoy':[truth(x,z) for x in t]}
        for old,new in [('C-single','own-single'),('B','own-B')]:
            src=[pts[k][old][i] for i in range(1,65)]
            assert [x[0] for x in src]==t and [x[1] for x in src]==y and {x[4] for x in src}=={q['dataset']}
            labels[new]=[x[2] for x in src]
            if old=='C-single':labels['own-single-prob']=[f'{x[3]*100:.0f}%' for x in src]
        rand=rng(k,'flip');u=[rand.random() for _ in t];last=set()
        for p in [10,20,30,40]:
            changed={i for i,v in enumerate(u) if v<p/100}
            assert last<=changed;last=changed
            labels[f'flip{p}']=[('no' if a=='yes' else 'yes') if i in changed else a for i,a in enumerate(y)]
        rules={}
        for c in LABELS:
            prob=c=='own-single-prob'
            b=(PROB_HEADER if prob else HEADER)+''.join(f'{x:.1f}s: {a}\n' for x,a in zip(t,labels[c]))
            assert len(b.splitlines())==65
            dest=NOTES/c/(k+'.txt')
            if dest.exists():assert dest.read_text()==b
            else:atomic(dest,b)
            file_hashes[c,k]=hashlib.sha256(b.encode()).hexdigest()
            a=labels[c] if not prob else [('yes' if int(s[:-1])>50 else 'no' if int(s[:-1])<50 else 'unclear') for s in labels[c]]
            pair=segment('R1',t,a,[],[],d)[0]
            wrong=sum(v!=w for v,w in zip(a,y));error[c]+=wrong
            rules[c]=dict(pair=pair,iou=iou(pair,gt),errors=wrong)
        rows.append(dict(**q,gt=gt,decoy=z,greedy=g['greedy'],greedy_iou=g['greedy_iou'],
                         greedy_answer=g['greedy_answer'],rules=rules,media=gg[k]['media']))
    counts={c:sum(q['rules'][c]['iou'] for q in rows)/900 for c in LABELS}
    for c,expected in [('truth',.8993),('own-single',.3607),('own-B',.3872)]:assert abs(counts[c]-expected)<5e-5
    frozen(META/'queries.json',rows)
    info=dict(config_sha256=sha(META/'config.json'),queries_sha256=sha(META/'queries.json'),cohort=str(COHORT),
              cohort_sha256=sha(COHORT),source_table=str(PROBE),public_manifest_sha256=sha(PUBLIC),model=model,
              source_code={f:sha(Z/'_lib'/f) for f in ('pointwise_probe_core.py','pointwise_probe_runtime.py','probability_budget_inputs.py','deterministic_rollout300.py','shared_selected_frames.py')},
              sample_keys=[q['sample_key'] for q in rows],unique_videos=len(set(r['video_path'] for r in rows)),
              notes_count=len(file_hashes),notes_sha256=digest(sorted(file_hashes.items())),
              smoke_keys=choose_smoke(rows),rule_mIoU=counts,label_errors=error,decoy_overlaps=sum(iou(q['gt'],q['decoy'])>1e-12 for q in rows))
    frozen(META/'manifest.json',info)
    write(VALID/'design.json',dict(rule_mIoU=counts,errors=error,notes=len(file_hashes),decoy_overlaps=info['decoy_overlaps'],
                                 truth_yes=sum(block(r['sample_key'],'truth').count('s: yes\n') for r in rows),
                                 nested=True,verified_at=stamp()))
    print(read(VALID/'design.json'),flush=True)
    return rows
if __name__=='__main__':prepare()
