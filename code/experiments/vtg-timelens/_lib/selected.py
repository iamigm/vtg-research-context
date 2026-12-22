"""Paired verifier study. Pilot decisions are frozen before scoring or opening Pa answers."""
import math
from runtime import *
import runtime as rt
import policy
import decoding as dec

ACTIONS=('U','L1','L2','L3','L4')
ORIG=('B',)+ACTIONS
def placebo(a):return 'P' if a=='U' else 'P_'+a
def pair_sha(b,a):
    return digest([{k:x[k] for k in ('sample_key','video_id','condition','input_hash','frame_ids','answer','ids')} for x in (b,a)])
def light(x):
    return {k:v for k,v in x.items() if k not in ('steps','shift_check')}
def get(s,c):
    x=light(cached(public(s),c))
    assert not {'gt','span','iou','reward'}&x.keys()
    return x
def gen_cost(row):
    return dict(peak_gib=row['peak_gib'],seconds=row['seconds'],input_tokens=row['input_tokens'],
        output_tokens=len(row['ids']),teacher_tokens=0,forwards=len(row['ids']))
def plus(*costs):
    return {k:(max if k=='peak_gib' else sum)(c[k] for c in costs) for k in costs[0]}
def avg(lp,x):
    return .5*sum(math.fsum(lp[i] for i in x[z+'_indices'])/len(x[z+'_indices']) for z in ('start','end'))
def margins(self0,selfa,ya_on_b,yb_on_a,yb_on_p,ya_on_p):
    m0=ya_on_b-self0
    ma=selfa-yb_on_a
    mp=ya_on_p-yb_on_p
    return dict(m0=m0,ma=ma,mp=mp,v=ma-mp)

def force(engine,x,cands):
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    start=time.monotonic()
    kw={k:t.to('cuda') for k,t in x.items()}
    results={}
    for y in cands:
        tf=dec.teacher(engine.model,kw,y['ids'])
        lp=tf['logp']
        results[y['condition']]=dict(mean=avg(lp,y),token_logp=lp)
    torch.cuda.synchronize()
    return dict(scores=results,cost=dict(seconds=time.monotonic()-start,peak_gib=torch.cuda.max_memory_allocated()/2**30,
           input_tokens=int(x['input_ids'].shape[1])*len(cands),output_tokens=0,
           teacher_tokens=sum(len(y['ids'])-1 for y in cands),forwards=len(cands)))
def evidence(engine,s,b,a,r,probe=False):
    # No other prediction enters this function. Pa is visual input only.
    s=public(s); action=a['condition'];pa=placebo(action)
    identity=pair_sha(b,a)
    fp=digest([identity,b['key'],a['key'],sha(__file__),rt.SIGNATURE])
    f=r/'scoring'/s['sample_key']/(action+'.json')
    if f.exists():
        row=read(f)
        assert fp==row['key'] and row['candidate_sha256']==identity
        return row
    rec=dict(key=fp,candidate_sha256=identity,action=action,sample_key=s['sample_key'],pa=pa,
             m0=None,ma=None,v=None,mp=None,teacher={})
    if policy.deterministic(b,a) is not None and not probe:
        save(f,rec);return rec
    assert b['integer_logp'] is not None and a['integer_logp'] is not None
    plan=cohort.load_plan(s);vid=prepared(s,plan,engine.proc)
    metas={}
    for c,targets in (('B',[a]),(action,[b]),(pa,[b,a])):
        cpu,meta=inputs.build_input(vid,c,engine.proc)
        fixed(paths(s,c)[1],meta);metas[c]=meta
        if c=='B':assert b['input_hash']==meta['input_hash']
        if c==action:assert a['input_hash']==meta['input_hash']
        rec['teacher'][c]=force(engine,cpu,targets)
        rec['teacher'][c]['input_hash']=meta['input_hash']
        del cpu
    rec['checked']=inputs.cross_check(plan,metas)
    assert rec['checked']['passed'] and metas[action]['time_strings']==metas[pa]['time_strings']
    by=rec['teacher']
    ls=lambda c,y:by[c]['scores'][y]['mean']
    rec.update(margins(b['integer_logp'],a['integer_logp'],ls('B',action),ls(action,'B'),ls(pa,'B'),ls(pa,action)))
    if probe:
        # Identical Xa and Pa score streams give v=0 before scaling.
        assert margins(b['integer_logp'],ls(pa,action),ls('B',action),ls(pa,'B'),ls(pa,'B'),ls(pa,action))['v']==0.
        assert abs(avg([v['logp'] for v in cached(s,'B')['steps']],b)-b['integer_logp'])<1e-6
        assert abs(avg([v['logp'] for v in cached(s,action)['steps']],a)-a['integer_logp'])<1e-6
        rec['causal_shift_verified']=True
    assert all(math.isfinite(rec[k]) for k in ['ma','m0','v','mp'])
    save(f,rec)
    return rec
def safe_evidence(*args,**kwargs):
    for attempt in range(3):
        try:return evidence(*args,**kwargs)
        except (RuntimeError,OSError) as e:
            log('retry fixed score',error=str(e),attempt=attempt+1)
            if attempt==2:raise
            cleanup()

def make_features(engine,ss,actions,r,scope):
    rows={};details={};t=time.monotonic()
    for i,sample in enumerate(ss,1):
        s=public(sample);k=s['sample_key']
        if k not in actions:continue
        action=actions[k]
        assert action in ACTIONS
        b=get(s,'B');a=get(s,action)
        z=safe_evidence(engine,s,b,a,r)
        rows[k]=dict(b=b,a=a,action=action,m0=z['m0'],ma=z['ma'],v=z['v'])
        details[k]=z
        if i%8==0 or i==len(ss):stage(r,scope+' fixed candidate scoring',processed=i,total=len(ss),
                                         elapsed=time.monotonic()-t)
    return rows,details

def accounting(b,u,a,p,z):
    cb,cu,cs,cp=map(gen_cost,[b,u,a,p])
    out=dict(B=cb,U=plus(cb,cu),S=plus(cb,cs),Pa=plus(cb,cp))
    tf=z['teacher']
    out['V']=plus(out['S'],tf['B']['cost'],tf[a['condition']]['cost']) if tf else out['S']
    out['E']=plus(out['V'],tf[z['pa']]['cost']) if tf else out['V']
    return out

def final_row(sample,x,z,choice):
    k=sample['sample_key'];c=x['action'];b=x['b'];a=x['a']
    assert c==choice['action']==a['condition'] and pair_sha(b,a)==z['candidate_sha256']
    assert all(choice[name] in ['B',c] for name in ('V','E','E_shuffle'))
    u=get(sample,'U');p=get(sample,placebo(c))
    assert p['frame_ids']==a['frame_ids']
    y=dict(B=b,U=u,S=a,Pa=p)
    for label in ('V','E','E_shuffle'):
        y[label]=b if choice[label]=='B' else a
    scored={m:dec.evaluate(row,sample) for m,row in y.items()}
    return dict(sample_key=k,video_id=sample['video_id'],query=sample['query'],gt=sample['span'][0],
                duration=b['duration'],n0=b['n0'],nadd=b['nadd'],action=c,confidence=b['confidence'],c_int=b['c_int'],
                start_digits=b['start_digits'],end_digits=b['end_digits'],m0=z['m0'],ma=z['ma'],v=z['v'],mp=z['mp'],
                decision=choice,scores={m:q['iou'] for m,q in scored.items()},
                failures={m:q['failure'] for m,q in scored.items()},cost=accounting(b,u,a,p,z),
                b_key=b['key'],a_key=a['key'],p_key=p['key'],candidate_sha256={m:pair_sha(b,a) for m in ('S','V','E')})
def dev_eval(samples,selector,verifiers):
    for i,chosen in enumerate(selector['dev_epochs'],1):
        for s in samples:
            k=s['sample_key'];c=chosen[k];q=dec.evaluate(get(s,c),s)
            yield dict(epoch=i,sample_key=k,module='S',iou=q['iou'],failure=q['failure'],action=c)
    for i,pred in enumerate(verifiers['dev_epochs'],1):
        for s in samples:
            k=s['sample_key']
            for name in ('V','E'):
                c=pred[k][name] or 'B';q=dec.evaluate(get(s,c),s)
                yield dict(epoch=i,sample_key=k,module=name,iou=q['iou'],failure=q['failure'],action=selector['dev'][k],choice=c)
def conduct(split):
    r=run(ABL);cfg=read(r/'metadata/run.json');start=time.monotonic()
    train,dev,pilot=(split[n] for n in ('train','val','test'))
    fixed(r/'metadata/experiment.json',dict(protocol=rt.SIGNATURE,driver=sha(__file__),policy=sha(policy.__file__),
          actions=list(ACTIONS),fixed_epoch=5,seed=42,folds=4,split_sha256=sha(cohort.MANIFEST)))
    smoke=policy.unit_tests()
    assert (run(CONF)/'validation/smoke.json').exists()
    engine=dec.load()
    examples=[]
    for sample,action in zip(train[:2],['U','L3']):
        s=public(sample)
        assert s==public(dict(sample,span=[[-1,0]]))
        generate(engine,s,ORIG,r)
        b,a=get(s,'B'),get(s,action)
        z=safe_evidence(engine,s,b,a,r,probe=True)
        examples.append(dict(sample_key=s['sample_key'],sha=z['candidate_sha256'],v=z['v'],
                             deterministic=policy.deterministic(b,a),check=z.get('causal_shift_verified',False)))
    assert all(x['check'] for x in examples)
    save(r/'validation/smoke.json',dict(passed=True,modules=smoke,samples=examples))
    stage(r,'ablation smoke passed',examples=examples)
    batch(engine,train,ORIG,r,'train six actions',allow_missing=True)
    rewards={};train_b={};omitted=[]
    for s in train:
        k=s['sample_key']
        rows={c:cached(public(s),c,mandatory=False) for c in ORIG}
        if not all(rows.values()):omitted.append(k);continue
        base=dec.evaluate(rows['B'],s)['iou']
        train_b[k]=light(rows['B'])
        rewards[k]={c:dec.evaluate(rows[c],s)['iou']-base for c in ACTIONS}
    save(r/'validation/technical.json',dict(incomplete_train=omitted,complete=len(train_b)))
    # Dev and Pilot GT plus unselected observations cannot enter selector fitting.
    sel=policy.train_selector(r,train_b,rewards,
                  {s['sample_key']:get(s,'B') for s in dev},{s['sample_key']:get(s,'B') for s in pilot})
    assert sel==read(r/'policy/S/actions.json')
    stage(r,'frozen selector',train=len(sel['train']),test=len(sel['pilot']))
    # Only evaluate the distinct actions already chosen for this validation video.
    batch(engine,dev,lambda s:list(dict.fromkeys(e[s['sample_key']] for e in sel['dev_epochs'])),r,'val selected')
    batch(engine,pilot,lambda s:[sel['pilot'][s['sample_key']]],r,'test selected cache')
    tr,dt=make_features(engine,train,sel['train'],r,'train')
    dv,dd=make_features(engine,dev,sel['dev'],r,'val')
    te,de=make_features(engine,pilot,sel['pilot'],r,'test')
    target={k:rewards[k][row['action']] for k,row in tr.items()}
    ver=policy.train_verifiers(r,tr,target,dv,te)
    # Lock predictions before reading any placebo answers, other test actions or test GT.
    locked=dict(actions=sel['pilot'],decisions=ver['pilot'],pairs={k:de[k]['candidate_sha256'] for k in te})
    fixed(r/'validation/frozen_decisions.json',locked)
    stage(r,'decisions frozen',pairs=len(te),verified=digest(locked))
    batch(engine,pilot,lambda s:[placebo(sel['pilot'][s['sample_key']])],r,'test Pa diagnostic')
    end=[]
    for s in pilot:
        k=s['sample_key'];choice=ver['pilot'][k]
        if not ver['summary']['trainable']:
            choice={**choice,**{m:choice[m] or 'B' for m in ('V','E','E_shuffle')}}
        end.append(final_row(s,te[k],de[k],choice))
    write(r/'evaluation/decisions.jsonl',''.join(encode(t)+'\n' for t in end))
    write(r/'evaluation/dev.jsonl',''.join(encode(t)+'\n' for t in dev_eval(dev,sel,ver)))
    save(r/'metadata/study.json',dict(run_id=cfg['run_id'],selector_summary=sel['summary'],
         verifier_summary=ver['summary'],seconds=time.monotonic()-start,incomplete_train=omitted,
         scored={name:sum(bool(t['teacher']) for t in table.values()) for name,table in [('train',dt),('val',dd),('test',de)]},
         test_greedy_pa=sum(v!='U' for v in sel['pilot'].values()),decisions_sha256=digest(locked)))
    stage(r,'evaluation complete',test=len(end),elapsed=time.monotonic()-start)
