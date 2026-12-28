"""CPU-only input audit. Run from fine-tuning with env.sh sourced."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from PIL import Image
import torch
import av

import cohort
import inputs
from provenance import sha
from .vision import ObservationPool, select, verify_observation


def check_clock():
    # 2 FPS, exact midpoint ties, one candidate colliding with several cells.
    p=dict(hw=[224,416],source_hw=[720,1280],pts_units=[0,500,1000,1500,2000],units_per_second=1000,end_units=2500)
    assert select(p,.25,'Single')['center_frame_id']==0
    assert select(p,.75,'Single')['center_frame_id']==1
    assert select(p,.500001,'Grid')['center_frame_id']==1
    assert select(p,None,'Grid')['frame_ids']==[]
    assert select(p,-.25,'Grid')['center_frame_id'] is None
    assert select(p,-.25,'Grid')['frame_ids']==[0]
    assert select(p,-.25,'Single')['frame_ids']==[]
    assert select(p,3,'Grid')['frame_ids']==[]
    assert select(p,1.,'Grid')['frame_ids']==[1,2,3]
    a=select(p,1.,'Grid')
    assert sum(c['reason']=='duplicate' for c in a['cells'])==6
    assert a['cells'][4]['frame_id']==2
    for arm in ('Single','Grid'):
        for t in (None,float('nan'),-.5,-.25,0.,.25,.375,1.,1.007,2.,2.5,2.501,4.):
            assert verify_observation(select(p,t,arm),p)


def audit():
    torch.set_num_threads(1)
    check_clock()
    proc=inputs.load_processor()
    samples=cohort.get_split()['train'][:2]
    with TemporaryDirectory(prefix='observation-cpu-') as td:
        pool=ObservationPool(proc,run=td)
        records=[]
        try:
            for sample in samples:
                plan=cohort.load_plan(sample)
                start=perf_counter()
                base=plan['conditions']['B']['frame_ids']
                times=[0.,-.125,plan['pts'][base[3]],plan['D']*.7,plan['D']-.002,plan['D']+1,None]
                jobs=[(t,arm,pool.submit(sample,plan,t,arm)) for t in times for arm in ('Single','Grid')]
                observations=[job.result() for _,_,job in jobs]
                elapsed=perf_counter()-start
                for (meta,cpu),(t,arm,_) in zip(observations,jobs,strict=True):
                    path=Path(td)/meta['image']
                    assert sha(path)==meta['image_sha256']
                    pil=Image.open(path).convert('RGB')
                    assert verify_observation(meta,plan,pil)
                    actual=proc(images=[pil],text=['<|vision_start|><|image_pad|><|vision_end|>'],
                                return_tensors='pt',do_resize=False)
                    assert actual['input_ids'][0].tolist()==([proc.vision_start_token_id]+
                            [proc.image_token_id]*meta['visual_tokens']+[proc.vision_end_token_id])
                    assert 'pixel_values_videos' not in actual and 'video_grid_thw' not in actual
                    for key in ('pixel_values','image_grid_thw'):
                        assert torch.equal(actual[key],cpu[key])
                    assert meta['image_grid_thw']==cpu['image_grid_thw'][0].tolist()
                    assert meta['visual_tokens']==int(cpu['image_grid_thw'].prod())//4
                    if t==times[2]:assert meta['center_frame_id']==base[3]
                    if arm=='Single':
                        ctr=meta
                    else:
                        assert meta['center_pts']==ctr['center_pts'] and meta['center_frame_id']==ctr['center_frame_id']
                        assert meta['hw']==ctr['hw'] and meta['visual_tokens']==ctr['visual_tokens']
                # A chronological decode independently checks the actual source pixels
                # for one reused initial frame, including the center of the Grid.
                with av.open(sample['video_path']) as movie:
                    stream=movie.streams.video[0]
                    stream.thread_count=1
                    original=next(f.to_image() for j,f in enumerate(movie.decode(stream)) if j==base[3])
                for i,j in ((4,0),(5,4)):
                    meta=observations[i][0]
                    box=meta['cells'][j]['padded_box']
                    crop=Image.open(Path(td)/meta['image']).crop(box)
                    assert crop.tobytes()==original.resize(crop.size,Image.Resampling.BICUBIC).tobytes()
                duplicate,_=pool.submit(sample,plan,times[2],'Grid').result()
                assert duplicate['image']==observations[5][0]['image']
                records.append(dict(sample=sample['sample_key'],duration=plan['D'],hw=ctr['hw'],n=ctr['visual_tokens'],
                                    cases=len(jobs),seconds=elapsed))
            print(json.dumps(dict(passed=True,records=records,cache=pool.stats)))
        finally:
            pool.close()


if __name__=='__main__':
    audit()
