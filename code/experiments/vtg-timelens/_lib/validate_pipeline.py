"""Exercise the pilot's full CPU report path against the real two-video GPU smoke cache, privately."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import runtime as rt
from provenance import *
from experiment import compact
import documentation as docs,confidence_analysis as ca,selected as select
def smoke():
    split=rt.cohort.get_split()
    rt.configure()
    run=rt.run(rt.CONF)
    with TemporaryDirectory(dir=run/'validation') as t:
        tmp=Path(t)
        staged=tmp/'runs';out=tmp/'results'
        staged.mkdir();out.mkdir()
        test=split['test'][:2];checks=[];obs=[]
        for s in test:
            m={c:read(rt.paths(s,c)[1]) for c in rt.sampling.CONDITIONS}
            checks.append(rt.inputs.cross_check(rt.cohort.load_plan(s),m))
            for c in rt.sampling.CONDITIONS:
                v=rt.cached(s,c)
                assert abs(select.avg([x['logp'] for x in v['steps']],v)-v['integer_logp'])<1e-8
                obs.append(dict(compact(rt.decoding.evaluate(v,s)),scope='test'))
        write(staged/'evaluation/responses.jsonl',''.join(encode(x)+'\n' for x in obs))
        for k in ['run','environment']:save(staged/f'metadata/{k}.json',read(run/f'metadata/{k}.json'))
        save(staged/'validation/timestamp.json',dict(checked_videos=2,all_seven=2,input_count=14,missing=0,
           max_time_rounding=max(k['max_time_rounding'] for k in checks),max_decoder_pts_error=max(k['max_decoder_pts_error'] for k in checks)))
        def local(family,n=256):
            if n==2:return staged
            return rt.run(family,n)
        with patch.object(docs,'run',local),patch.object(docs,'out',lambda f,n:out):
            meta=docs.describe(rt.CONF,2,split)
        result=ca.analyze(staged,out,meta)
        assert result['passed']
        print(encode(dict(passed=True,checked_generations=len(obs),figures=len(list((staged/'figures').glob('*'))),
                          files=[p.name for p in out.iterdir()])))
if __name__=='__main__':smoke()
