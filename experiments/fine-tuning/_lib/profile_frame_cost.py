"""CPU-only replay for warm Train frame construction, one query per duration quantile."""
import collections, functools, json, time
from pathlib import Path
import torch
import inputs
from image_reasoning import core as cc, frames as cf
from voi import core as vc, video
from provenance import read, save, sha, COM
from profile_training_cost import OUT, install

def main():
    install()
    assert not torch.cuda.is_available()
    torch.set_num_threads(1)
    proc=inputs.load_processor()
    data=sorted(read(vc.MANIFEST)['train'],key=lambda x:(x['D'],x['sample_key']))
    assert len(data)==256
    records=[]
    times=collections.Counter()
    counts=collections.Counter()
    def track(obj,name):
        original=getattr(obj,name)
        @functools.wraps(original)
        def timed(*a,**kw):
            t=time.perf_counter()
            result=original(*a,**kw)
            times[name]+=time.perf_counter()-t
            counts[name]+=1
            return result
        setattr(obj,name,timed)
    for obj,names in [(cf.Frames,['take','merge','_images','_fixed']), (video.Video,['_pixels']),
                      (inputs,['_hash','_check_pixels']), (cf,['closest']), (video._Union,['__getitem__'])]:
        for name in names:track(obj,name)
    for s in data[8::16]:
        key=s['sample_key']
        g=read(cc.group_path('train','C',2,key))
        assert g['sample_key']==key
        # Check existing, immutable pixels and prime the original process-local verification caches.
        f=cf.Frames(s,proc,cc.RUN)
        ids=set(g['uniform_input']['frame_ids'])
        for rr in g['rollouts']:ids.update(rr['merged_input']['frame_ids'])
        assert all((f.folder/f'{i:06d}.png').is_file() for i in ids)
        f._images(sorted(ids))
        times.clear();counts.clear()
        t=time.perf_counter()
        f=cf.Frames(s,proc,cc.RUN)
        assert f.initial()[1]['input_hash']==g['initial_input']['input_hash']
        assert f.uniform()[1]['input_hash']==g['uniform_input']['input_hash']
        history=[[] for _ in range(4)]
        for turn in range(3):
            for i,rr in enumerate(g['rollouts']):
                obs=rr['rounds'][turn]['observation']
                cpu,meta=f.take(obs['seconds'],history[i])
                assert meta['input_hash']==obs['input_hash']
                history[i].append(meta)
        merged=[f.merge(h) for h in history]
        dt=time.perf_counter()-t
        assert all(meta['input_hash']==rr['merged_input']['input_hash'] for (_,meta),rr in zip(merged,g['rollouts']))
        assert counts['take']==12 and counts['merge']==4 and counts['_pixels']==18
        row=dict(key=key,seconds=dt,duration=s['D'],timing=dict(times),calls=dict(counts),input_hashes_verified=18)
        print(json.dumps(row),flush=True)
        records.append(row)
        del merged
    save(OUT/'cpu_frames.json',dict(code_sha=sha(Path(__file__)),records=records,complete=len(records)==16))
if __name__=='__main__':main()
