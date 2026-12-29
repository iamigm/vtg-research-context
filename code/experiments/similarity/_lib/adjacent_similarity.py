"""Integrate query-independent adjacent-frame cosine into existing score files."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F

_CACHE={}

def precompute_many(specs,progress=None):
    """Parallel ZIP reads followed by CUDA batches spanning eight videos."""
    def load(spec):
        with np.load(spec[0]) as saved:return spec,saved['embeddings'],saved['timestamps']
    todo=[spec for spec in specs if spec not in _CACHE]
    with ThreadPoolExecutor(max_workers=4) as readers:
        for start in range(0,len(todo),8):
            batch=list(readers.map(load,todo[start:start+8]))
            if not batch:continue
            device=os.environ.get('SIMILARITY_ADJACENT_DEVICE','cuda' if torch.cuda.is_available() else 'cpu')
            assert len({x.shape[1] for spec,x,ts in batch})==1
            with torch.inference_mode():
                vectors=torch.from_numpy(np.concatenate([x for spec,x,ts in batch])).to(device)
                unit=F.normalize(vectors.float(),dim=-1)
                all_scores=torch.clamp((unit[:-1]*unit[1:]).sum(-1),-1,1).cpu().numpy()
            offset=0
            for spec,x,ts in batch:
                result=all_scores[offset:offset+len(x)-1].copy();offset+=len(x)
                assert len(x)==len(ts) and np.isfinite(result).all()
                for i in {0,len(result)//2,len(result)-1}:
                    if i<0:continue
                    a=x[i].astype(np.float64);b=x[i+1].astype(np.float64)
                    expected=np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b))
                    assert abs(float(result[i])-expected)<1e-6
                _CACHE[spec]=(result,ts)
            if progress:progress(min(start+8,len(todo)),len(todo))

def _compute(path,size,mtime):
    spec=(path,size,mtime)
    if spec not in _CACHE:precompute_many([spec])
    return _CACHE[spec]

def attach(out,model,video_key,sample_key,timestamps):
    out=Path(out)
    dense=(out/'embeddings'/model/f'{video_key}.npz').exists()
    embedding=out/'embeddings'/model/f'{video_key}.npz' if dense else out/model/'video_embeddings'/f'{video_key}.npz'
    target=out/'scores'/model/f'{sample_key}.npz' if dense else out/model/'scores'/f'{sample_key}.npz'
    stat=embedding.stat()
    with np.load(target) as saved:values={k:saved[k] for k in saved.files}
    ts=np.asarray(timestamps)
    np.testing.assert_array_equal(values['timestamps'],ts)
    valid=('adjacent_scores' in values and int(values.get('adjacent_source_size',-1))==stat.st_size
           and int(values.get('adjacent_source_mtime_ns',-1))==stat.st_mtime_ns)
    if valid:
        result=values['adjacent_scores']
        np.testing.assert_array_equal(values['adjacent_start_timestamps'],ts[:-1])
        np.testing.assert_array_equal(values['adjacent_end_timestamps'],ts[1:])
    else:
        result,source_ts=_compute(str(embedding),stat.st_size,stat.st_mtime_ns)
        np.testing.assert_array_equal(source_ts,ts)
        values.update(adjacent_scores=result,adjacent_start_timestamps=ts[:-1],adjacent_end_timestamps=ts[1:],
                      adjacent_source_size=np.asarray(stat.st_size),adjacent_source_mtime_ns=np.asarray(stat.st_mtime_ns))
        temp=target.with_suffix(f'.{os.getpid()}.tmp')
        with temp.open('wb') as f:np.savez_compressed(f,**values)
        temp.replace(target)
    assert len(result)==max(0,len(ts)-1) and np.isfinite(result).all() and np.all(np.abs(result)<=1)
    summary=dict(n_pairs=len(result),mean_cosine=float(result.mean()) if len(result) else None,
                 min_cosine=float(result.min()) if len(result) else None,
                 max_cosine=float(result.max()) if len(result) else None)
    return result.tolist(),summary

def markdown(records):
    from adjacent_report import markdown as render
    return render(records)
