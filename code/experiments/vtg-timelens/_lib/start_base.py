import time,sys
from runtime import *
import confidence_analysis
from transformers import AutoTokenizer

def main(smoke_only=False):
    split=cohort.get_split();configure()
    c=setup(CONF);setup(GT)
    r=run(CONF); test=split['test']
    assert len(test)==256 and test[0]['D']!=test[1]['D']
    checks=dict(sampling=sampling.unit_tests(),statistics=confidence_analysis.self_test(),
                decoding=decoding.self_test(AutoTokenizer.from_pretrained(MODEL,local_files_only=True)))
    save(r/'validation/unit.json',checks)
    stage(r,'loading base',run_id=c['run_id'],test=len(test),checks=checks)
    t=time.monotonic();engine=decoding.load()
    stage(r,'base ready',load_seconds=time.monotonic()-t)
    smoke=[]; t=time.monotonic()
    for s in test[:2]:
        rows=generate(engine,s,sampling.CONDITIONS,r,verify=True)
        assert all(x['shift_check'] for x in rows.values())
        sm=read(r/'validation/inputs/Base'/(s['sample_key']+'.json'))
        assert sm['pilot_complete'] and sm['all_pts_matched']
        sm.update(D=s['D'],n0=rows['B']['n0'],nadd=rows['B']['nadd'],
                  shift={k:v['shift_check'] for k,v in rows.items()},peak_gib=max(v['peak_gib'] for v in rows.values()),
                  input_records=[str(paths(s,k)[1].relative_to(ROOT)) for k in rows])
        smoke.append(sm)
        log('smoke video',id=s['video_id'],D=s['D'],frames=[sm['n0'],sm['nadd']],tokens=sm['visual_tokens'],
            max_entropy_mae=max(v['mean_abs'] for v in sm['shift'].values()))
    elapsed=time.monotonic()-t
    rec=dict(passed=True,videos=smoke,sign=configure(),elapsed=elapsed,generated=14,smoke_includes_replay=True)
    if not (r/'validation/smoke.json').exists():save(r/'validation/smoke.json',rec)
    stage(r,'smoke passed',elapsed=elapsed,observations=14,all_timestamps_checked=True)
    if smoke_only:return
    g=run(GT)
    batch(engine,test,['B'],g,'zero-shot test')
    batch(engine,split['val'],['B'],g,'zero-shot val')
    stage(g,'zero-shot complete',val=96,test=len(test))
if __name__=='__main__':main('--smoke-only' in sys.argv)
