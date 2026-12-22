"""Run a bounded stage or reproduce a report. Predictions are shared by validated input identity."""
import argparse
import runtime as rt
from runtime import *
import decoding as dec

def compact(row):
    return {k:v for k,v in row.items() if k not in ('shift_check','steps','frame_ids','model_sha256')}
def evaluation(r,rows):
    p=r/'evaluation/responses.jsonl'
    payload=''.join(encode(row)+'\n' for row in rows)
    if p.exists() and p.read_text()!=payload:raise ValueError('stored evaluation conflicts with current inputs')
    if not p.exists():write(p,payload)
    return sha(p)
def check_base(split):
    sm=run(CONF)/'validation/smoke.json'
    if not sm.exists():return False
    audit=read(sm)
    assert audit['passed'] and audit['sign']==rt.SIGNATURE
    return all(cached(s,'B',mandatory=False) for group in ['test','val'] for s in split[group])
def save_elapsed(r,stage_name,start):
    append(r/'metadata/elapsed.jsonl',dict(stage=stage_name,seconds=time.monotonic()-start,at=stamp()))
def base():
    split=cohort.get_split()
    if not check_base(split):
        import start_base
        start_base.main()
    assert check_base(split)
    log('verified zero-shot',samples=352)
def sft(split):
    import train_sft as train
    base(); cfg=setup(GT)
    r=run(GT);t=time.monotonic()
    stage(r,'start GT-SFT',run_id=cfg['run_id'])
    engine=dec.load()
    train.train(engine,split)
    train.verify_training(split)
    cleanup()
    save_elapsed(r,'training_including_model_load',t)
    t=time.monotonic()
    rows=[]
    for epoch in range(6):
        tag='Base' if not epoch else 'epoch_'+str(epoch)
        weights=train.load_epoch(engine,epoch)
        for scope in (['val','test'] if epoch in (0,5) else ['val']):
            ss=split[scope]
            if epoch:batch(engine,ss,['B'],r,tag+' '+scope,tag=tag,weights=weights)
            for s in ss:
                rec=cached(s,'B',tag,weights)
                assert rec['input_hash']==cached(s,'B')['input_hash']
                rows.append(dict(compact(dec.evaluate(rec,s)),scope=scope))
    train.load_epoch(engine,0)
    assert len(rows)==1088
    token=evaluation(r,rows)
    save_elapsed(r,'evaluation_after_sft',t)
    stage(r,'evaluation complete',responses=len(rows),sha256=token)
def observe(split,n):
    r=run(CONF,n);cfg=setup(CONF,n)
    t=time.monotonic()
    if not (run(CONF)/'validation/smoke.json').is_file():
        import start_base
        start_base.main(smoke_only=True)
    sm=read(run(CONF)/'validation/smoke.json')
    assert sm['passed'] and sm['sign']==rt.SIGNATURE
    samples=split['test'][:n]
    stage(r,'pilot start',run_id=cfg['run_id'],queries=n)
    if not all(paths(s,c)[0].exists() for s in samples for c in sampling.CONDITIONS):
        engine=dec.load()
        batch(engine,samples,sampling.CONDITIONS,r,'seven observations',allow_missing=True)
        del engine
        cleanup()
    rows=[];checks=[]
    for s in samples:
        metas={}
        for c in sampling.CONDITIONS:
            rec=cached(s,c,mandatory=False)
            if rec is None:
                assert (r/'validation/missing/Base'/s['sample_key']/(c+'.json')).exists()
                continue
            metas[c]=read(paths(s,c)[1])
            rows.append(dict(compact(dec.evaluate(rec,s)),scope='test'))
        if metas:checks.append(inputs.cross_check(cohort.load_plan(s),metas))
    summary=dict(checked_videos=len(checks),all_seven=sum(v['pilot_complete'] for v in checks),
       input_count=len(rows),missing=n*7-len(rows),max_time_rounding=max(k['max_time_rounding'] for k in checks),
       max_decoder_pts_error=max(k['max_decoder_pts_error'] for k in checks),passed=all(v['passed'] for v in checks))
    assert summary['passed'] and summary['max_time_rounding']<.050001
    save(r/'validation/timestamp.json',summary)
    token=evaluation(r,rows)
    save_elapsed(r,'observations',t)
    stage(r,'evaluation complete',responses=len(rows),sha256=token,time_checks=summary)

def report(family,n,split):
    r=run(family,n);o=out(family,n)
    cfg=read(r/'metadata/run.json')
    assert cfg['protocol_sha256']==rt.SIGNATURE
    stage(r,'reporting',run_id=cfg['run_id'])
    from documentation import describe
    metadata=describe(family,n,split)
    if family==GT:
        import sft_report
        sft_report.generate(r,o,split)
    elif family==CONF:
        import confidence_analysis
        confidence_analysis.analyze(r,o,metadata)
    elif family==ABL:
        import ablation_report
        ablation_report.generate(r,o,split)
    elif family==HIST:
        import historical
        historical.generate(r,o,split)
    assert (o/'REPORT.md').stat().st_size>500
    files=[*sorted(LIB.glob('*.py')),*sorted(LIB.glob('*.js')),*sorted(LIB.glob('*.css')),ROOT/'run.sh',ROOT/'env.sh']
    save(r/'validation/source.json',{str(p.relative_to(ROOT)):sha(p) for p in files})
    import publish
    audit=publish.publish(family,n)
    assert audit['complete']
    stage(r,'published',run_id=cfg['run_id'],report=str(o/'REPORT.md'),viewer=str(o.parent.parent/'viewer.html'))
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('stage',choices=['base','sft','observe','policy','entropy','report'])
    parser.add_argument('family',nargs='?',choices=[GT,CONF,ABL,HIST])
    parser.add_argument('--limit',type=int,choices=(96,256),default=256)
    args=parser.parse_args()
    if args.limit!=256 and args.stage!='observe' and args.family!=CONF:raise ValueError('96 is an observation prefix only')
    split=cohort.get_split();configure()
    if args.stage=='base':base()
    elif args.stage=='sft':sft(split)
    elif args.stage=='observe':observe(split,args.limit)
    elif args.stage=='policy':
        import selected
        setup(ABL)
        selected.conduct(split)
    elif args.stage=='entropy':
        setup(HIST)
        for family in (GT,CONF,ABL):
            assert (run(family)/'evaluation'/('decisions.jsonl' if family==ABL else 'responses.jsonl')).is_file()
    else:report(args.family,args.limit,split)
if __name__=='__main__':main()
