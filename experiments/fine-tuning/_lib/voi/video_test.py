"""CPU-only equivalence tests. Opens only public Train plans and RGB inputs."""
from pathlib import Path
import argparse
import time

import torch
import inputs
from voi import video


def validate(vid):
    p=vid.plan
    last=10*p["end_units"]//p["units_per_second"]
    x=vid.initial()
    y=vid.uniform()
    q=vid.policy("The event happens in 0.0 - 1.0 seconds.")
    prompt=vid.processor.apply_chat_template([dict(role="user",content=[
        dict(type="video",video=vid.sample["video_path"]),dict(type="text",text=q[1]["request_prompt"])])],
        tokenize=False,add_generation_prompt=True)
    pairs=[(x,vid._video,"B"),(y,vid._video,"U"),(q,dict(vid._video,prompt=prompt),"B")]
    for ticks in ([last]*p["K"],[0]*p["K"],[int((j*43+7)%(last+1)) for j in range(p["K"])]):
        start=time.monotonic()
        a=vid.observe(ticks)
        print(vid.sample["video_id"],p["Ntotal"],"observe",round(time.monotonic()-start,4),flush=True)
        ids=video.select(p,ticks)
        available=set(video._candidates(p))
        for v,pair in zip(ticks,ids['requested_pairs']):
            target=v/10
            best=min(available,key=lambda z:(round(abs((p['pts'][z[0]]+p['pts'][z[1]])/2-target),10),z))
            assert list(best)==pair
            available={z for z in available if set(z).isdisjoint(pair)}
        plan=dict(p,conditions=dict(p["conditions"],U=ids))
        pairs.append((a,dict(vid._video,plan=plan),"U"))
    for (cpu,meta),raw,key in pairs:
        control,b=inputs.build_input(raw,key,vid.processor)
        assert all(torch.equal(cpu[k],control[k]) for k in inputs.MODEL_KEYS)
        assert all(meta[k]==v for k,v in b.items() if k!="condition"),[k for k,v in b.items() if meta.get(k)!=v]
    assert len(set(ids["frame_ids"]))==p["Ntotal"]
    return dict(video_id=p["video_id"],key=vid.sample["sample_key"],duration=p['D'],n0=p["N0"],K=p["K"],
                byte_identical_inputs=len(pairs),initial=x[1]['input_hash'],uniform=y[1]['input_hash'])


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--run",type=Path,required=True)
    args=parser.parse_args()
    torch.set_num_threads(1)
    proc=inputs.load_processor()
    samples=video.read(video.COM/"split_manifest.json")["train"][:2]
    tests=[validate(video.prepare(s,proc,args.run/"cache"/"pixels")) for s in samples]
    print(tests,flush=True)
