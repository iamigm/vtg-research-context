import math, os, json, random, re, sys, itertools, time
from pathlib import Path
from provenance import ROOT, LIB, ART, COM, MODEL, REV, read, save, fixed, sha, digest, log, stamp, write, encode
from voi import core
FAMILY='observation-bias'
SCOPE=Path('charades-timelens')/FAMILY/'pilot/96'
RUN=ART/'runs'/SCOPE
OUT=ROOT/'results'/SCOPE
HERE=Path(__file__).resolve().parent
META=RUN/'metadata'
PRE=core.RUN
SPEC=ROOT.parent.parent/'experiments_specs/finetuning_Cha-TimeLens_96_ObservationBias.md'
def progress(event,**kw):
    save(META/'progress.json',log(event,pid=os.getpid(),**kw))
def val():
    assert sha(core.MANIFEST)==read(COM/'protocol.json')['split']
    samples=read(core.MANIFEST)['val']
    assert len(samples)==len({s['video_id'] for s in samples})==96 and not any('gt' in s or 'span' in s for s in samples)
    return samples

def parse(text,width,last,k):
    if not re.fullmatch(r'[0-9]{%d}(?:,[0-9]{%d})*'%(width,width),text):return None,'syntax'
    ticks=list(map(int,text.split(',')))
    if len(ticks)!=k:return None,'count'
    if max(ticks)>last:return None,'range'
    return ticks,None

def mapped(p,ticks):
    from voi import video
    # Extend only the count check. Same integer distances, ties, exclusion and ordering.
    choices=set(video._candidates(p))
    rate=p['units_per_second']; t=p['pts_units']
    pairs=[]
    for tick in ticks:
        assert 0<=tick<=10*p['end_units']//rate
        i,j=min(choices,key=lambda ij:(abs(5*(t[ij[0]]+t[ij[1]])-tick*rate),ij))
        choices.difference_update([(i-1,i),(i,j),(j,j+1)])
        pairs.append([i,j])
    if len(ticks)==p['K']:assert video.select(p,ticks)['requested_pairs']==pairs
    return mapping(p,ticks,pairs)

def mapping(p,ticks,pairs):
    pts=[[p['pts_units'][i]/p['units_per_second'] for i in pair] for pair in pairs]
    order=sorted(range(len(pairs)),key=pairs.__getitem__)
    flat=sum(pairs,[])
    assert len(set(flat))==2*len(ticks) and not set(flat).intersection(p['conditions']['B']['frame_ids'])
    return dict(seconds=[v/10 for v in ticks],ticks=ticks,requested_pairs=pairs,pair_pts=pts,
        centers=[sum(x)/2 for x in pts],chronological_request_indices=order,
        repeated=[i for i,x in enumerate(ticks) if x in ticks[:i]],
        merged_ids=sorted(flat+p['conditions']['B']['frame_ids']))

def record(p,k,text,ids,**kwargs):
    from voi import policy
    width,last=policy.grammar(p['D'])
    ticks,err=parse(text,width,last,k)
    if kwargs.get('stop')=='limit':err='truncated'
    return dict(k=k,text=text,ids=ids,error=err,parsed_ticks=ticks,
                mapping=None if err else mapped(p,ticks),**kwargs)

def initial(s):
    k=s['sample_key']
    f=PRE/'cache/grounder'/k/'B.json'
    d=read(f)
    assert d['sha256']==digest(d['answer'])
    return d

def restore():
    import torch, sampling, inputs, inspect, importlib.metadata
    from provenance import verify_model
    from voi import video,policy
    cfg=core.check_inputs()
    assert cfg['model_sha256']==verify_model()['sha256'] and cfg['revision']==REV
    assert core.signature()==read(core.VALID/'smoke.json')['code']
    assert sha(core.META/'predictions_frozen.json')==read(core.META/'scored.json')['predictions_sha256']
    frozen=read(core.META/'predictions_frozen.json')
    assert sha(core.META/'evaluation_lock.json')==frozen['evaluation_lock_sha256']
    lock=read(core.META/'evaluation_lock.json')['val']
    for s in val():
        key=s['sample_key']
        rel='cache/grounder/'+key+'/B.json'
        assert sha(PRE/rel)==frozen['initial'][rel]
        rel='predictions/val/A/epoch_1/'+key+'.json'
        assert sha(PRE/rel)==lock[rel]
        assert read(PRE/rel)['initial_sha256']==initial(s)['sha256']
        assert all((PRE/'cache/pixels'/key/f).exists() for f in ('cache.lock','extra.json','extra.npy'))
    spec=META/'specification.md'
    if not spec.exists():write(spec,SPEC.read_text())
    if SPEC.exists():assert sha(spec)==sha(SPEC)
    proc=inputs.load_processor()
    tokenizer=proc.tokenizer
    tokens=policy._tokens(tokenizer)
    fixed(META/'templates.json',dict(grounder=inputs.GROUNDER_PROMPT,policy=video.POLICY_TEMPLATE,
          tokenizer_template=tokenizer.chat_template,processor_template=proc.chat_template,
          ids=dict(zip('0123456789,',tokens)),chat_template_file=read(MODEL/'chat_template.json')))
    for obj in [policy,video.select,video._candidates,video.Video.policy,sampling._pack,parse,mapped]:
        path=META/'source'/(obj.__name__.split('.')[-1]+('_method' if obj is video.Video.policy else '')+'.py')
        source=inspect.getsource(obj)
        if not path.exists():write(path,source)
        assert path.read_text()==source
    # Exercise actual mask, including syntax at every decimal position, without a model.
    p=sampling.make_plan(list(range(900)),30,900)
    ticks=[0,99,100,240,299]
    text=','.join(f'{v:03d}' for v in ticks)
    allowed=[]
    for n in ticks:
        prefix=0
        for j,c in enumerate(f'{n:03d}'):
            lp=policy._log_distribution(torch.zeros(10),torch.tensor(prefix),300//10**(2-j),torch.arange(10))
            assert torch.isfinite(lp[int(c)])
            allowed.append(torch.where(lp.isfinite())[0].tolist())
            prefix=prefix*10+int(c)
    z=record(p,5,text,tokenizer.encode(text,add_special_tokens=False))
    assert z['parsed_ticks']==ticks and z['mapping']['requested_pairs']==video.select(p,ticks*3)['requested_pairs'][:5]
    for bad in ['','000,','301','abc']:assert parse(bad,3,300,1)[0] is None
    fixed(RUN/'validation/grammar.json',dict(source='synthetic 30 s, 30 FPS',raw=z,allowed=allowed,
            reversed_repeat=mapped(p,[299,0,0,99,100])))
    # Test is read-only. Check the exact historical sampled list and PTS without generating anything.
    count=total=early=req=0
    for rel,h in frozen['files'].items():
        if not rel.startswith('predictions/test/untrained/'):continue
        f=PRE/rel
        assert sha(f)==h
        r=read(f);q=r['request'];m=r['policy_input'];v=r['observation']
        assert r['weights_sha256']==cfg['initial_sha256'] and r['epoch']==0
        assert parse(q['text'],m['width'],m['max_tick'],m['K'])==(q['ticks'],None)
        assert tokenizer.decode(q['ids'])==q['text']
        a=[x for i,x in enumerate(v['source_pts']) if v['added'][i//2]]
        assert len(a)==2*m['K']
        count+=1;total+=len(a);early+=sum(t<r['duration']*.1 for t in a)
        req+=sum(t<r['duration']*.1 for t in q['timestamps'])
    assert (count,total,early)==(256,7340,5912)
    fixed(META/'historical_test.json',dict(queries=count,added=total,first10=early,request_first10=req,
            requests=total//2,source=str(PRE),ledger_sha256=sha(core.META/'predictions_frozen.json')))
    cfg2=dict(run_id='charades-observation-bias-'+sha(spec)[:12],spec=sha(spec),model=str(MODEL),revision=REV,
        model_hash=cfg['model_sha256'],split_sha256=sha(core.MANIFEST),order=[s['sample_key'] for s in val()],
        template_hash=sha(META/'templates.json'),base_run=cfg['run_id'],source=core.signature(),seed=42,
        decoder_blocks=list(range(8,22)),bias=-math.log(4),bootstrap=2000,dtype='BF16',device='H200',
        backend='flash_attention_2 + FP32 selected query rows',versions={k:importlib.metadata.version(k) for k in ('torch','transformers','flash-attn','numpy')})
    fixed(META/'run.json',cfg2)
    progress('historical prompt, grammar and ledger verified',test=count,early=early,added=total,grammar=text)

if __name__=='__main__':restore()
