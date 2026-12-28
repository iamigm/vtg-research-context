"""GT-blind, measured-PTS video inputs for the two timestamp-list policies.

Use the original TimeLens decoder, spatial preprocessing, pair packing, time
labels and grounding prompt. The only extra disk cache holds resized RGB frames
not already available in the fixed-input cache. No answer ledger is opened.
"""
from __future__ import annotations

import fcntl
from functools import lru_cache
import hashlib
import numbers
from pathlib import Path

import inputs
import numpy as np
import sampling
import torch
from provenance import COM, read, save, sha

POLICY_TEMPLATE = (
    "The video lasts {duration:.6f} seconds. Localize the event described by this query: {query}\n"
    "Your initial prediction was: {answer}\n"
    "Choose {K} timestamps anywhere in the full video to observe in more detail and improve the "
    "predicted start and end times. Each timestamp requests a pair of additional frames. "
    "Use integer ticks in tenths of a second, from {minimum} through {maximum} inclusive. "
    "Write exactly {K} zero-padded {width}-digit tick values, separated by commas. "
    "Output the list only, with no spaces or explanation."
)


def _check(ok, reason):
    if not ok:
        raise ValueError("VoI video: "+reason)


def _candidates(plan):
    """All adjacent pairs whose insertion leaves each original pair intact."""
    ids=plan["conditions"]["B"]["frame_ids"]
    for left,right in zip([-1]+ids[1::2],ids[::2]+[plan["N"]]):
        for i in range(left+1,right-1):
            yield (i,i+1)


def select(plan, ticks):
    """Map integer deciseconds in request order, then merge by source time.

    Both extra frames must be unused in this rollout. Ties go to the earlier
    pair. A repeated request still consumes a fresh pair. No quarter boundaries.
    """
    ticks=list(ticks)
    _check(len(ticks)==plan["K"]==(plan["N0"]+2)//4,"incorrect request count")
    last=10*plan["end_units"]//plan["units_per_second"]
    _check(all(isinstance(v,numbers.Integral) and not isinstance(v,bool) and 0<=v<=last for v in ticks),
           "requests must be integer deciseconds within the video")
    ticks=[int(v) for v in ticks]
    clock,rate=plan["pts_units"],plan["units_per_second"]
    initial=plan["conditions"]["B"]
    base=inputs._pairs(initial["frame_ids"])
    pool={p:5*(clock[p[0]]+clock[p[1]]) for p in _candidates(plan)}
    rows=[(p,target,False) for p,target in zip(base,initial["targets"])]
    requested=[]
    for v in ticks:
        _check(pool,"not enough unused consecutive frames")
        goal=v*rate
        p=min(pool,key=lambda item:(abs(pool[item]-goal),item))
        i,j=p
        for k in (i-1,i,j):
            pool.pop((k,k+1),None)
        rows.append((p,[v/10],True))
        requested.append([i,j])
    result=sampling._pack(rows,clock,rate,base)
    ids=result["frame_ids"]
    _check(len(ids)==plan["Ntotal"] and sorted(set(ids))==ids,"non-monotonic or reused frames")
    _check([pair for pair,add in zip(inputs._pairs(ids),result["added"]) if not add]==base,
           "initial observation changed")
    return dict(result,requested_pairs=requested,request_ticks=ticks)


@lru_cache(maxsize=4096)
def _digest(path,signature):
    return sha(path)


def _checked(path, expected):
    path=Path(path)
    stat=path.stat()
    _check(_digest(path,(stat.st_ino,stat.st_size,stat.st_mtime_ns,stat.st_ctime_ns))==expected,
           "data digest mismatch "+str(path))


def _public(sample):
    return {k:sample[k] for k in ("sample_key","video_id","video_path","query","source_sha256","plan_sha256","D")}


def _load(sample):
    s=_public(sample)
    key=s["sample_key"]
    p=COM/"plans"/(key+".json")
    _checked(p,s["plan_sha256"])
    plan=read(p)
    _check(all(plan[x]==s[x] for x in ("sample_key","video_id","video_path","D","source_sha256")),"plan mismatch")
    _checked(s["video_path"],s["source_sha256"])
    folder=COM/"pixels"/key
    reg=read(folder/"layout.json")
    _checked(folder/"rgb.npy",reg["sha256"])
    base=reg["data"]
    _check(base["public"]=={k:s[k] for k in ("sample_key","video_id","video_path","query")},"changed query")
    _check(inputs.GROUNDER_PROMPT.format(s["query"]) in base["prompt"],"grounding prompt mismatch")
    for field in ("loc","rgb_sha"):
        base[field]={int(i):v for i,v in base[field].items()}
    return plan,base,folder/"rgb.npy"


def _extras(s,plan,base,processor,cache_dir):
    missing=sorted({i for pair in _candidates(plan) for i in pair}.difference(base["loc"]))
    if not missing:
        return {},{},None
    def decode():
        # prepare_video only needs the set of RGB ids for its decode pass.
        union=dict(plan,conditions={"U":{"rgb_ids":missing}})
        vid=inputs.prepare_video(s,union,processor,conditions="U")
        _check(vid["prompt"]==base["prompt"] and sorted(vid["loc"])==missing,"supplemental RGB identity")
        return vid
    if cache_dir is None:
        vid=decode()
        return vid["loc"],vid["rgb_sha"],vid["rgb"]
    folder=Path(cache_dir)/s["sample_key"]
    folder.mkdir(parents=True,exist_ok=True)
    array=folder/"extra.npy"
    record=folder/"extra.json"
    with (folder/"cache.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if not record.is_file():
            vid=decode()
            pending=folder/"extra.pending"
            with pending.open("wb") as fh:
                np.save(fh,vid["rgb"],allow_pickle=False)
            pending.replace(array)
            save(record,dict(plan_sha256=s["plan_sha256"],source=s["source_sha256"],ids=missing,
                             rgb_sha=vid["rgb_sha"],sha256=sha(array),hw=plan["hw"]))
        rec=read(record)
        _check(rec["ids"]==missing and rec["plan_sha256"]==s["plan_sha256"] and
               rec["source"]==s["source_sha256"] and rec["hw"]==plan["hw"],"supplemental cache metadata")
        _checked(array,rec["sha256"])
    return {i:j for j,i in enumerate(missing)},{int(i):v for i,v in rec["rgb_sha"].items()},array


def warm(sample,processor,cache_dir):
    """CPU prefetch, safe to race with on-demand preparation."""
    plan,base,_=_load(sample)
    loc,_,_=_extras(_public(sample),plan,base,processor,cache_dir)
    return len(loc)


class _Union:
    """Gather just the requested frames from two independent, read-only arrays."""
    def __init__(self,primary,secondary):
        self.primary=np.load(primary,mmap_mode="r",allow_pickle=False)
        self.secondary=(np.load(secondary,mmap_mode="r",allow_pickle=False)
                        if isinstance(secondary,Path) else secondary)

    def __getitem__(self,indices):
        ids=np.asarray(indices)
        n=len(self.primary)
        if np.all(ids<n):
            return self.primary[ids]
        out=np.empty((len(ids),*self.primary.shape[1:]),dtype=np.uint8)
        for j,i in enumerate(indices):
            out[j]=self.primary[i] if i<n else self.secondary[i-n]
        return out


class Video:
    def __init__(self,sample,processor,cache_dir=None):
        self.sample=_public(sample)
        self.processor=processor
        plan,base,primary=_load(self.sample)
        self.plan=plan
        loc,hashes,secondary=_extras(self.sample,plan,base,processor,cache_dir)
        offset=len(base["loc"])
        base["loc"].update({i:j+offset for i,j in loc.items()})
        base["rgb_sha"].update(hashes)
        self._video=dict(base,plan=plan,rgb=_Union(primary,secondary))
        self._initial=None

    def _pixels(self,ids):
        # Same Qwen3-VL (T/2,H/16,W/16) grid and spatial merge order as
        # video_processor._preprocess. Avoid two full float32 stack copies
        # and a cat when the input consists of exactly one unpadded video.
        vp=self.processor.video_processor
        inputs._processor_check(self.processor)
        h,w=self.plan["hw"]
        blocks=len(ids)//2
        v=self._video
        rgb=v["rgb"][[v["loc"][i] for i in ids]]
        raw=torch.from_numpy(rgb).view(blocks,2,3,h//32,2,16,w//32,2,16)
        ordered=raw.permute(0,3,6,4,7,2,1,5,8)
        patches=ordered.to(dtype=torch.float32,memory_format=torch.contiguous_format)
        patches=patches.view(-1,3,32,16)
        # Pair packing is a permutation, so channel-wise normalization commutes
        # with it. Use the installed processor's fused scaling constants.
        mean,std,rescale=vp._fuse_mean_std_and_rescale_factor(
            do_normalize=vp.do_normalize,image_mean=tuple(vp.image_mean),
            image_std=tuple(vp.image_std),do_rescale=vp.do_rescale,
            rescale_factor=vp.rescale_factor,device=patches.device)
        _check(not rescale and vp.do_normalize,"unexpected normalization")
        patches.sub_(mean.view(1,3,1,1)).div_(std.view(1,3,1,1))
        return patches.view(-1,1536)

    def _build(self,row,text,meta,pixels=None):
        t=len(row["centers"])
        h,w=self.plan["hw"]
        tokens_per_pair=h*w//1024
        labels=[f"<{ts:.1f} seconds>" for ts in row["centers"]]
        span="<|vision_start|>"+"<|video_pad|>"*tokens_per_pair+"<|vision_end|>"
        rendered=text.replace("<|vision_start|><|video_pad|><|vision_end|>",
                              "".join(ts+span for ts in labels),1)
        tokens=self.processor.tokenizer(rendered,padding=False,return_tensors="pt")
        if pixels is None:
            pixels=self._pixels(row["frame_ids"])
            pixel_sha=inputs._hash(pixels)
        else:
            pixel_sha=meta["hashes"]["pixel_values_videos"]
        cpu=dict(input_ids=tokens["input_ids"],attention_mask=tokens["attention_mask"],
                 pixel_values_videos=pixels,video_grid_thw=torch.tensor([[t,h//16,w//16]]))
        seq=cpu["input_ids"][0].tolist()
        labels,positions=inputs._timestamps_from_ids(seq,self.processor,text,row["centers"],tokens_per_pair)
        hashes={k:(pixel_sha if k=="pixel_values_videos" else inputs._hash(v)) for k,v in cpu.items()}
        composite={k:[hashes[k],str(v.dtype),list(v.shape)] for k,v in cpu.items()}
        meta=dict(meta,hashes=hashes,input_hash=inputs.fps.objhash(composite),
                  input_tokens=len(seq),prompt_sha256=hashlib.sha256(text.encode()).hexdigest(),
                  visual_tokens=t*tokens_per_pair,grid=cpu["video_grid_thw"][0].tolist(),
                  video_grid_thw=cpu["video_grid_thw"].tolist(),time_strings=labels,
                  timestamp_rounding_max=max(abs(float(ts[1:-9])-c) for ts,c in zip(labels,row["centers"])),
                  vision_start_positions=positions)
        return cpu,meta

    def _fixed(self,key):
        old=read(COM/"inputs"/self.sample["sample_key"]/(key+".json"))
        row=self.plan["conditions"][key]
        cpu,meta=self._build(row,self._video["prompt"],old)
        _check(meta==old and all(old[k]==row[k] for k in row),"different "+key+" tensors from frozen baseline")
        return cpu,meta

    def initial(self):
        if self._initial is None:
            self._initial=self._fixed("B")
        return self._initial

    def uniform(self):
        return self._fixed("U")

    def policy(self,initial_answer,prompt=None):
        p=self.plan
        max_tick=10*p["end_units"]//p["units_per_second"]
        width=len(str(max_tick))
        request=(prompt or POLICY_TEMPLATE).format(duration=p["D"],query=self.sample["query"],
                 answer=initial_answer,K=p["K"],minimum="0"*width,maximum=max_tick,width=width)
        content=[dict(type="video",video=self.sample["video_path"]),dict(type="text",text=request)]
        text=self.processor.apply_chat_template([dict(role="user",content=content)],tokenize=False,
                                                 add_generation_prompt=True)
        # The prefix is the exact initial video. Reuse its pixels and time labels.
        initial,base=self.initial()
        cpu,meta=self._build(p["conditions"]["B"],text,base,initial["pixel_values_videos"])
        _check(meta["time_strings"]==base["time_strings"] and meta["vision_start_positions"]==base["vision_start_positions"],
               "policy changed video prefix")
        meta.update(condition="request",request_prompt=request,K=p["K"],max_tick=max_tick,width=width)
        return cpu,meta

    def observe(self,ticks):
        addition=select(self.plan,ticks)
        base=self.initial()[1]
        cpu,meta=self._build(addition,self._video["prompt"],base)
        p=self.plan
        blocks=cpu["pixel_values_videos"].view(-1,base["visual_tokens_per_pair"]*4,1536)
        hashes=iter(base["packed_pair_sha256"])
        packed=[inputs._hash(block) if new else next(hashes) for block,new in zip(blocks,addition["added"])]
        meta.update(addition,condition="requested",new_frames=p["Nadd"],nadd=p["Nadd"],frames=p["Ntotal"],
                    real_frames=p["Ntotal"],rgb_pts=addition["source_pts"],packed_pair_sha256=packed,
                    rgb_sha256=[self._video["rgb_sha"][i] for i in addition["frame_ids"]])
        return cpu,meta


def prepare(sample,processor,cache_dir=None):
    return Video(sample,processor,cache_dir)


if __name__=="__main__":
    import argparse,concurrent.futures,time
    parser=argparse.ArgumentParser(description="CPU-only supplemental pixel prefetch")
    parser.add_argument("--run",type=Path,required=True)
    parser.add_argument("--scope",choices=("train","val","test"),required=True)
    parser.add_argument("--threads",type=int,default=3)
    args=parser.parse_args()
    torch.set_num_threads(1)
    proc=inputs.load_processor()
    samples=read(COM/"split_manifest.json")[args.scope]
    started=time.monotonic()
    def one(s):
        return warm(s,proc,args.run/"cache"/"pixels")
    print("CPU cache",args.scope,len(samples),flush=True)
    with concurrent.futures.ThreadPoolExecutor(args.threads) as workers:
        for i,n in enumerate(workers.map(one,samples),1):
            print(i,len(samples),samples[i-1]["sample_key"],n,round(time.monotonic()-started,2),flush=True)
