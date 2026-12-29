"""Continue the one pilot. Leave all V comparisons on single-row decode, group the long text calls."""
from study import *
import run,graph_runtime,inference as inf,resume_graph
from text_batch import TextBatch
import gc,resource,signal,traceback,fcntl

def handover(pid):
    def guard():
        f=Path('/proc')/str(pid)
        assert (f/'cwd').resolve()==A
        assert (f/'cmdline').read_bytes().split(b'\0')[-2]==b'code/resume_graph.py'
        st=read(META/'status.json')
        assert st['pid']==pid and st['stage']=='main' and not st.get('finished')
        return st
    st=guard()
    assert not (META/'batch_handoff.json').exists()
    # Stop only our old decoder, immediately after an atomic T row.
    def n():return sum(len(os.listdir(A/'checkpoints'/m)) for m in METHODS if m.startswith('T+'))
    before=n()
    while n()==before:
        if not Path('/proc',str(pid)).exists():raise RuntimeError('The decoder already stopped')
        time.sleep(.05)
    st=guard();os.kill(pid,signal.SIGTERM)
    with (META/'run.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        saved=[(str(p.relative_to(A)),sha(p)) for p in sorted((A/'checkpoints').glob('*/*.json'))]
        write(META/'batch_handoff.json',dict(time=stamp(),previous=st,old_graph=read(COST/'graph.json'),
            completed=len(saved),checkpoint_sha256=digest(saved),policy='User prioritized throughput. V single, T up to 72. No smoke promotion.'))
        print('Resume all',len(saved),'stored answers',flush=True)

def execute(progress):
    orig=inf.run_query
    waiting={}
    tmethods=[m for m in METHODS if m.startswith('T+')]
    left={q['sample_key'] for q in readqueries() if any(not inf.checkpoint(A/'checkpoints',q['sample_key'],m).is_file() for m in tmethods)}
    sizes=collections.Counter()
    tgraph=None
    disabled=False;generated=0;ng=0
    def flush(engine,folder,pg):
        nonlocal tgraph,disabled,generated,ng
        start=time.monotonic()
        if not waiting:return
        work=[]
        for k,(q,ms) in waiting.items():
            toks=inf.tails(engine,q)
            work.extend((k,m,toks[m]) for m in ms)
        assert 0<len(work)<=72
        if not disabled:
            try:
                if tgraph is None:tgraph=TextBatch(engine)
                res=tgraph.many(work)
            except Exception:
                msg=traceback.format_exc()
                print(msg,flush=True)
                inf.save_cost(dict(stage='text_batch',event='fallback',error=msg))
                disabled=True;tgraph=None
                pg.update(text_batch_fallback=msg,text_batch_limit=1)
        if disabled:
            gc.collect();engine.torch.cuda.empty_cache()
            for k,(q,ms) in waiting.items():orig(engine,q,ms,folder,1,'main',pg)
            waiting.clear()
            return
        b=len(work);ref=next(iter(res.values()))
        assert set(res)=={(k,m) for k,m,ids in work}
        for k,m,ids in work:
            r=res[k,m]
            assert r['input_sha256']==digest(ids) and r['input_tokens']==len(ids)
            assert 0<len(r['ids'])<=512 and (r['eos'] or len(r['ids'])==512)
            assert not inf.checkpoint(folder,k,m).exists()
        for k,m,ids in work:
            r=res[k,m]
            r.update(sample_key=k,config=digest(CONFIG),timestamp=stamp(),stage='main',
                     seconds=r['batch_forward_seconds']/b,prefix_share_seconds=0.,computed_input_tokens=len(ids))
            write(inf.checkpoint(folder,k,m),r)
            pg.add(waiting[k][0],[m])
        generated+=b;ng+=1;sizes[b]+=1
        inf.save_cost(dict(event='generation',stage='text_batch',key=list(waiting),batch=[m for k,m,ids in work],
            forward_seconds=ref['batch_forward_seconds'],wall_seconds=ref['batch_wall_seconds'],
            computed_tokens=sum(len(ids)+ref['decoder_input_tokens'] for k,m,ids in work),
            input_tokens=sum(len(ids) for k,m,ids in work),output_tokens=sum(len(r['ids']) for r in res.values()),
            peak_allocated_bytes=engine.torch.cuda.max_memory_allocated(),peak_reserved_bytes=engine.torch.cuda.max_memory_reserved(),
            peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
        info=dict(time=stamp(),batches=ng,generated=generated,batch_sizes=sizes,latest_queries=len(waiting),
            latest_seconds=time.monotonic()-start,captures=tgraph.captures,capture_seconds=tgraph.capture_seconds)
        write(COST/'text_batch.json',info)
        print('Text batch',info,flush=True)
        waiting.clear()
        pg.update(text_batched=generated,text_batches=ng,text_batch_last=b)
    def dispatch(engine,q,methods,folder,limit,stage,pg):
        assert stage=='main' and folder==A/'checkpoints'
        vm=[m for m in methods if m[0]=='V']
        tm=[m for m in methods if m[0]=='T']
        if vm:orig(engine,q,vm,folder,1,stage,pg)
        if tm:
            k=q['sample_key'];left.remove(k);waiting[k]=(q,tm)
            if len(waiting)>=8 or not left:flush(engine,folder,pg)
        return {}
    inf.run_query=dispatch
    progress.update(batch_policy='V single, T up to 72 after user update',text_batch_limit=72,video_batch_limit=1,
                    smoke_completed=380,check_completed=50,batch_gate='diagnostic only',text_batched=0)
    try:
        graph_runtime.execute(progress)
        assert not waiting and not left
    finally:
        inf.run_query=orig
        tgraph=None
        gc.collect()
        if 'torch' in sys.modules:sys.modules['torch'].cuda.empty_cache()

class Progress(resume_graph.Progress):
    def update(self,**kw):
        if kw.get('stage')=='main':
            kw.update(batch_limit=72,batch_limit_by_mode=dict(V=1,T=72),
                      initial_batch_different=kw['batch_different'],batch_different=self.data['revised_batch_different'],
                      batch_mismatch=self.data['revised_batch_different']/50)
        super().update(**kw)

if __name__=='__main__':
    if len(sys.argv)>1:handover(int(sys.argv[1]))
    run.Progress=Progress
    run.execute=execute
    run.main()
