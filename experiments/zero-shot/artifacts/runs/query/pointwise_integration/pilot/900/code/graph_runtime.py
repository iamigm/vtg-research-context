"""Validated CUDA graph adapter for the original checkpointed workload."""
from study import *
from scoring import evaluated,rescore
from decode_graph import GraphDecoder
import inference as inf
import pointwise_probe_runtime as runtime
import gc,traceback
from collections import Counter
def verification():
    v=read(VALID/'cuda_graph.json')
    assert len(v['rows'])==50 and v['code']==sha(CODE/'decode_graph.py')
    assert all(r['new_tokens']==r['old_tokens'] and r['same_parsed'] for r in v['rows'] if v['passed'][r['method'][0]])
    assert v['passed']['T']
    return v
def execute(progress):
    v=verification()
    start=time.monotonic()
    rc=rescore()
    old_gen=inf.generate;old_run=inf.run_query;old_save=inf.save_cost
    active=dict(v['passed'])
    graphs=None
    calls=0;start_capture=0.
    def cost(row):
        if row['stage']=='main':row['stage']='accelerated'
        old_save(row)
    def generate(engine,methods,seqs,item,state):
        nonlocal graphs,calls
        mode=methods[0][0]
        assert len(methods)==1
        if active[mode]:
            try:
                if graphs is None:graphs=GraphDecoder(engine)
                predictions=graphs.generate(engine,methods,seqs,item,state)
                calls+=1
            except Exception as exc:
                msg=traceback.format_exc()
                print(msg,flush=True)
                cost(dict(stage='main',event='graph_fallback',method=methods[0],error=msg))
                active[mode]=False
                progress.update(graph_modes=dict(active),fallback=msg)
        if not active[mode]:
            gc.collect() if graphs is None else None
            predictions=old_gen(engine,methods,seqs,item,state)
        return {m:evaluated(r) for m,r in predictions.items()}
    def query(engine,q,methods,folder,limit,stage,pg):
        nonlocal start_capture
        assert stage=='main' and limit==1
        if not start_capture:start_capture=time.monotonic()
        result=old_run(engine,q,methods,folder,limit,stage,pg)
        if graphs:
            info=dict(captures=graphs.captures,capture_seconds=graphs.capture_seconds,generated=calls,active=dict(active))
            write(COST/'graph.json',info)
            pg.data.update(graph_generated=calls,graph_captures=graphs.captures,graph_capture_seconds=graphs.capture_seconds)
        return result
    progress.update(graph_modes=active,scoring='readable_interval',restored_without_eos=rc['restored_prechange'],
                    revised_batch_different=rc['batch_different'],revised_smoke_valid=rc['smoke_valid'],
                    graph_verified=len(v['rows']),resume_count=rc['totals']['total'])
    inf.generate=generate;inf.run_query=query;inf.save_cost=cost
    try:
        inf.execute(progress)
    finally:
        inf.generate=old_gen;inf.run_query=old_run;inf.save_cost=old_save
        graphs=None
        gc.collect()
        if 'torch' in sys.modules:sys.modules['torch'].cuda.empty_cache()

