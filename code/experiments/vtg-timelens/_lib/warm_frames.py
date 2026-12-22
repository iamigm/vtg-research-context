"""Prefetch GT-blind RGB unions on CPU. Publish entire directories atomically."""
import multiprocessing,functools,shutil,tempfile
from concurrent.futures import ProcessPoolExecutor
import runtime as rt
from provenance import *
@functools.lru_cache(None)
def processor():
    rt.torch.set_num_threads(1)
    return rt.inputs.load_processor(MODEL)
def warm(s):
    target=COM/'pixels'/s['sample_key']
    if target.exists():return 'already active'
    tmp=Path(tempfile.mkdtemp(prefix='.preparing-',dir=target.parent))
    try:
        vid=rt.inputs.prepare_video(s,rt.cohort.load_plan(s),processor())
        if target.exists():return 'already active'
        rt.np.save(tmp/'rgb.npy',vid['rgb'],allow_pickle=False)
        rec={k:vid[k] for k in ('public','loc','prompt','decoder_pts_max_error','decoder_pts_tolerance','rgb_sha')}
        save(tmp/'layout.json',dict(key=digest([rt.SIGNATURE,s]),sha256=sha(tmp/'rgb.npy'),data=rec))
        if not target.exists():tmp.rename(target)
        return 'ok'
    except Exception as e:
        print('defer to on-demand loader',s['sample_key'],repr(e),flush=True)
        return 'deferred'
    finally:
        if tmp.exists():shutil.rmtree(tmp)
if __name__=='__main__':
    rt.configure()
    split=rt.cohort.get_split()
    data=[rt.public(s) for scope in ('test','val','train') for s in split[scope]]
    (COM/'pixels').mkdir(exist_ok=True)
    with ProcessPoolExecutor(3,mp_context=multiprocessing.get_context('fork')) as pool:
        for i,res in enumerate(pool.map(warm,data),1):
            if i%32==0 or i==len(data):log('CPU prefetch',processed=i,total=len(data))
