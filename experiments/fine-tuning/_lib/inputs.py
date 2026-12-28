"""Measured-PTS Qwen3-VL inputs. No annotations or generated answers enter this module.

The resize, prompt and timestamp override follow zero-shot/_lib/fps_spatial_control.py.
One sequential decode builds an in-memory union of requested RGB frames. A copied
pair has two sets of source IDs: its U/L time slots and the B image IDs.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import re
import sys
from pathlib import Path
from types import MethodType

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT.parent / "_lib", ROOT.parent / "zero-shot/_lib"):
    if str(p) not in sys.path:
        sys.path.append(str(p))
import fps_spatial_control as fps
import numpy as np
import torch
from torchvision.transforms import functional as TF, InterpolationMode
from evaluation.utils import GROUNDER_PROMPT

MODEL = "/home/irteam/backbones/models/Qwen3-VL-8B-Instruct"
CONDITIONS = ("B", "U", "P", "L1", "L2", "L3", "L4")
MODEL_KEYS = ("input_ids", "attention_mask", "pixel_values_videos", "video_grid_thw")


def _need(ok, why):
    if not ok:
        raise ValueError("Invalid VTG input: " + why)


def _hash(x):
    a = x.detach().cpu().contiguous().numpy() if torch.is_tensor(x) else np.ascontiguousarray(x)
    return hashlib.sha256(memoryview(a).cast("B")).hexdigest()


def _processor_check(processor):
    vp = processor.video_processor
    _need((vp.temporal_patch_size, vp.patch_size, vp.merge_size) == (2,16,2), "unexpected Qwen3 video packing")
    _need(hasattr(processor,"_calculate_timestamps"), "missing measured timestamp hook")


def load_processor(model_path=None):
    from transformers import AutoProcessor
    p = AutoProcessor.from_pretrained(model_path or os.environ.get("VTG_MODEL", MODEL),
                                     padding_side="left", do_resize=False, local_files_only=True)
    _processor_check(p)
    return p


def _pairs(flat):
    _need(len(flat)%2 == 0, "unpaired frames")
    return list(zip(flat[::2],flat[1::2]))


def _source(c):
    return "U" if c in ("P", "P_U") else c[2:] if c.startswith("P_") else c


def _plan(plan,c):
    """Keep target timing even when substituting the nearest original B pair."""
    source = _source(c)
    _need(source in ("B","U","L1","L2","L3","L4"), f"unknown condition {c}")
    rows = plan["conditions"]
    if c == source:
        return rows[c]
    _need(source != "B", "cannot duplicate B")
    base, obs = rows["B"], rows[source]
    ticks = plan["pts_units"]
    bid = _pairs(base["frame_ids"])
    rgb = []
    for add, ids in zip(obs["added"],_pairs(obs["frame_ids"])):
        if add:
            target = ticks[ids[0]] + ticks[ids[1]]
            ids = min(bid, key=lambda x:(abs(ticks[x[0]]+ticks[x[1]]-target),x))
        rgb.extend(ids)
    if c in rows:
        official = rows[c]
        _need(official["frame_ids"] == obs["frame_ids"] and official["rgb_ids"] == rgb, "incorrect copied pair")
        return official
    return dict(obs, rgb_ids=rgb, duplicate=list(obs["added"]))


def prepare_video(sample, plan, processor, conditions=None):
    """Read each original frame once and keep only the requested resized RGB union."""
    import decord
    _processor_check(processor)
    # No sample object survives, so labels and previous outputs cannot leak.
    public = {k:sample[k] for k in ("sample_key","video_id","video_path","query")}
    for field in ("sample_key","video_id","video_path"):
        _need(str(public[field]) == str(plan[field]), "plan/sample mismatch: "+field)
    path = str(public["video_path"])
    _need(fps.sha(path) == plan["source_sha256"], "source file SHA256 changed")
    if "source_sha256" in sample:
        _need(sample["source_sha256"] == plan["source_sha256"], "manifest/source mismatch")
    chosen = list(CONDITIONS if conditions is None else ([conditions] if isinstance(conditions,str) else conditions))
    selected = sorted({i for c in chosen for i in _plan(plan,c)["rgb_ids"]})
    vr = decord.VideoReader(path, num_threads=1)
    n = len(vr)
    _need(n == plan["N"] == len(plan["pts"]) and selected and 0 <= selected[0] <= selected[-1] < n, "frame count")
    source = np.asarray(plan["pts"],dtype=np.float64)
    ts = np.asarray(vr.get_frame_timestamp(list(range(n))),dtype=np.float64)
    _need(np.isfinite(ts).all() and np.isfinite(source).all() and np.all(np.diff(source)>=0), "non-monotone or missing PTS")
    # Decord uses float32 seconds. The planner retains exact source time-base ticks.
    start = float(plan["start_pts"])
    delta = min(np.max(abs(ts[:,0]-source)),np.max(abs(ts[:,0]-(source+start))))
    tol = max(2e-6, float(np.spacing(np.float32(max(1., np.max(abs(ts[:,0]))))))*2)
    _need(delta <= tol and abs(source[0])<1e-6, "decoder and packet PTS disagree")
    _need(abs(source[-1]+float(plan["last_duration"])-plan["D"]) < 1e-6, "inconsistent final PTS")
    h,w = plan["source_hw"]
    hw = list(plan["hw"])
    _need(hw == fps.grid(h,w), "spatial grid mismatch")
    loc = {i:j for j,i in enumerate(selected)}
    frames = np.empty((len(selected),3,*hw),dtype=np.uint8)
    kept = 0
    for first in range(0,n,32):
        batch = list(range(first,min(first+32,n)))
        raw = vr.get_batch(batch).asnumpy()
        _need(raw.shape == (len(batch),h,w,3) and raw.dtype == np.uint8, "source RGB shape or type")
        ids = [i for i in batch if i in loc]
        if ids:
            rgb = torch.from_numpy(raw[[i-first for i in ids]]).permute(0,3,1,2)
            resized = TF.resize(rgb,hw,interpolation=InterpolationMode.BICUBIC,antialias=True)
            frames[kept:kept+len(ids)] = resized.numpy()
            kept += len(ids)
    _need(kept == len(selected), "not all source frames decoded")
    content = [dict(type="video",video=path),dict(type="text",text=GROUNDER_PROMPT.format(public["query"]))]
    text = processor.apply_chat_template([dict(role="user",content=content)],tokenize=False,add_generation_prompt=True)
    return dict(public=public, plan=plan, rgb=frames, loc=loc, prompt=text,
                decoder_pts_max_error=float(delta), decoder_pts_tolerance=tol,
                rgb_sha={i:_hash(frames[j]) for i,j in loc.items()})


def _timestamps_from_ids(ids, processor, text, centers, per_pair):
    # Inspect model-bound IDs, including every video placeholder between the
    # vision delimiters. Compare the full rendered prompt independently.
    tok = processor.tokenizer
    begin, pad, end = map(tok.convert_tokens_to_ids,("<|vision_start|>","<|video_pad|>","<|vision_end|>"))
    starts = [i for i,t in enumerate(ids) if t == begin]
    _need(len(starts) == ids.count(end) == len(centers), "vision boundary count")
    _need(ids.count(pad) == per_pair*len(centers), "visual token count")
    labels = []
    prev = 0
    chunks = []
    for k,(position,ts) in enumerate(zip(starts,centers)):
        segment = ids[position+1:position+per_pair+2]
        _need(segment == [pad]*per_pair+[end], "wrong visual span")
        # The first segment includes the user header, others contain only a timestamp.
        prefix = tok.decode(ids[prev:position],skip_special_tokens=False,clean_up_tokenization_spaces=False)
        label = re.search(r"<(\d+\.\d) seconds>$",prefix)
        _need(label and label.group(0) == f"<{ts:.1f} seconds>", f"pair {k} uses incorrect time label")
        _need(abs(float(label.group(1))-ts) <= .050000001, "excess time rounding")
        labels.append(label.group(0))
        chunks.append(label.group(0)+"<|vision_start|>"+"<|video_pad|>"*per_pair+"<|vision_end|>")
        prev = position + per_pair + 2
    expected = text.replace("<|vision_start|><|video_pad|><|vision_end|>","".join(chunks),1)
    actual = tok.decode(ids,skip_special_tokens=False,clean_up_tokenization_spaces=False)
    _need(expected == actual, "expanded prompt does not match video → query template")
    return labels, starts


def _check_pixels(cpu, rgb, vp):
    """Check actual patch grouping against RGB in all channels of every frame.

    Sample a fixed point in every 16×16 spatial patch. Whole packed blocks are
    additionally hashed for bitwise comparison across B, real and copied inputs.
    """
    t,gh,gw = cpu["video_grid_thw"][0].tolist()
    packed = cpu["pixel_values_videos"]
    _need(tuple(packed.shape) == (t*gh*gw, 3*2*16*16), "packed pixel tensor shape")
    blocks = packed.view(t,gh//2,gw//2,2,2,3,2,16,16)
    probe = blocks[...,7,9].permute(0,6,5,1,3,2,4).reshape(t*2,3,gh,gw)
    std = torch.tensor(vp.image_std).view(1,3,1,1)
    mean = torch.tensor(vp.image_mean).view(1,3,1,1)
    restored = ((probe.float()*std+mean)/vp.rescale_factor).round().to(torch.uint8)
    _need(torch.equal(restored,torch.from_numpy(rgb[:,:,7::16,9::16])), "decoded RGB raster or temporal order changed")
    blocks = packed.view(t,gh*gw,-1)
    return [_hash(block) for block in blocks]


def build_input(video, condition, processor):
    """Return only model-bound CPU tensor keys, plus a JSON-serializable audit."""
    plan, public = video["plan"],video["public"]
    row = _plan(plan,condition)
    ids = list(row["frame_ids"])
    rgb_ids = list(row["rgb_ids"])
    pts = [plan["pts"][i] for i in ids]
    ticks, scale = plan["pts_units"],plan["units_per_second"]
    centers = [(ticks[i]+ticks[j])/(2*scale) for i,j in _pairs(ids)]
    _need(len(ids) == len(rgb_ids) == (plan["N0"] if condition=="B" else plan["Ntotal"]), "frame budget")
    _need(len(set(ids)) == len(ids) and ids == sorted(ids), "time slot order")
    _need(np.allclose(pts,row["source_pts"],rtol=0,atol=1e-9), "plan source PTS mismatch")
    _need(np.allclose(centers,row["centers"],rtol=0,atol=1e-9), "plan pair center mismatch")
    _need(all(i in video["loc"] for i in rgb_ids), "unprepared RGB, request the action in prepare_video")
    rgb = video["rgb"][[video["loc"][i] for i in rgb_ids]]
    _need(len(centers)*2 == len(rgb), "padding would be required")
    # A private processor copy prevents accidental cross-video timestamp reuse.
    p = copy.copy(processor)
    called = []
    def timestamp_hook(self,indices,video_fps,merge_size=2):
        _need(merge_size == 2 and list(indices)==ids, "processor changed source ID order")
        called.append(True)
        return centers
    p._calculate_timestamps = MethodType(timestamp_hook,p)
    metadata = dict(fps=plan["source_fps"],frames_indices=ids[:],total_num_frames=plan["N"],video_backend="decord")
    batch = p(text=[video["prompt"]], videos=[torch.from_numpy(rgb).float()], video_metadata=[metadata],
              do_resize=False, do_sample_frames=False, padding=False, return_tensors="pt")
    _need(called == [True], "timestamp hook not used exactly once")
    cpu = {k:batch[k] for k in MODEL_KEYS}
    _need(all(t.device.type=="cpu" for t in cpu.values()), "processor returned non-CPU tensors")
    grid = cpu["video_grid_thw"].tolist()
    hw = plan["hw"]
    _need(grid == [[len(centers),hw[0]//16,hw[1]//16]], "processor changed spatial or temporal grid")
    seq = cpu["input_ids"][0].tolist()
    _need(cpu["input_ids"].shape == cpu["attention_mask"].shape == (1,len(seq)) and
          bool(cpu["attention_mask"].all()),"token padding or batch dimension")
    per_pair = grid[0][1]*grid[0][2]//4
    labels,positions = _timestamps_from_ids(seq,p,video["prompt"],centers,per_pair)
    packed_sha = _check_pixels(cpu,rgb,p.video_processor)
    hashes = {k:_hash(v) for k,v in cpu.items()}
    composite = {k:[hashes[k],str(v.dtype),list(v.shape)] for k,v in cpu.items()}
    meta = dict(sample_key=public["sample_key"],video_id=public["video_id"],condition=condition,
                input_hash=fps.objhash(composite),hashes=hashes,source_sha256=plan["source_sha256"],
                prompt_sha256=hashlib.sha256(video["prompt"].encode()).hexdigest(),
                frames=len(ids),real_frames=len(set(rgb_ids)),new_frames=len(set(rgb_ids))-plan["N0"],
                n0=plan["N0"],nadd=plan["Nadd"] if condition!="B" else 0,
                frame_ids=ids, rgb_ids=rgb_ids, source_pts=pts,centers=centers,
                rgb_pts=[plan["pts"][i] for i in rgb_ids],rgb_sha256=[video["rgb_sha"][i] for i in rgb_ids],
                packed_pair_sha256=packed_sha,pair_ids=row["pair_ids"],targets=row["targets"],
                added=row["added"],duplicate=row["duplicate"],time_strings=labels,vision_start_positions=positions,
                input_tokens=len(seq),visual_tokens=per_pair*len(centers),visual_tokens_per_pair=per_pair,
                video_grid_thw=grid,grid=grid[0],hw=hw,source_hw=plan["source_hw"],source_fps=plan["source_fps"],
                source_frames=plan["N"],D=plan["D"],start_pts=plan["start_pts"],last_duration=plan["last_duration"],
                timestamp_rounding_max=max(abs(float(s[1:-9])-t) for s,t in zip(labels,centers)),
                decoder_pts_max_error=video["decoder_pts_max_error"],decoder_pts_tolerance=video["decoder_pts_tolerance"],
                temporal_patch_size=2,padding_frames=0,order="video_query",uses_gt=False)
    return cpu, meta


def cross_check(plan, metas):
    """Verify any requested subset and all shared pairs, with full checks for the pilot."""
    from sampling import validate
    validate(plan)
    if not isinstance(metas,dict):
        metas = {row["condition"]:row for row in metas}
    _need(len(metas)>0,"no input records")
    packed, images, expanded, prompts = {}, {}, set(), set()
    base = plan["conditions"]["B"]
    for c,m in metas.items():
        ref = _plan(plan,c)
        _need(m["condition"]==c and m["sample_key"]==plan["sample_key"] and
              m["video_id"]==plan["video_id"] and m["source_sha256"]==plan["source_sha256"],"input record identity")
        for k in ("frame_ids","rgb_ids","source_pts","centers","pair_ids","added","duplicate","targets"):
            _need(m[k] == ref[k], f"{c} incorrect {k}")
        n = plan["N0"] if c=="B" else plan["Ntotal"]
        h,w = plan["hw"]
        _need(m["frames"]==n and m["hw"]==plan["hw"] and m["padding_frames"]==0 and
              m["temporal_patch_size"]==2 and m["video_grid_thw"]==[[n//2,h//16,w//16]],"packed count or resolution")
        _need(m["visual_tokens"]==n//2*(h//32)*(w//32) and m["input_tokens"]>m["visual_tokens"],"tokens")
        _need(m["time_strings"]==[f"<{t:.1f} seconds>" for t in ref["centers"]],"actual timestamp rounding")
        _need(m["rgb_pts"]==[plan["pts"][i] for i in m["rgb_ids"]],"RGB source PTS")
        _need(m["real_frames"]==len(set(m["rgb_ids"])) and
              m["new_frames"] == (plan["Nadd"] if _source(c)==c and c!="B" else 0),"new image count")
        _need(len(m["packed_pair_sha256"])==n//2 and len(m["rgb_sha256"])==n,"source hashes")
        prompts.add(m["prompt_sha256"])
        for i,digest in zip(m["rgb_ids"],m["rgb_sha256"]):
            _need(images.setdefault(i,digest) == digest, "resized image changed between conditions")
        for pair,digest in zip(_pairs(m["rgb_ids"]),m["packed_pair_sha256"]):
            _need(packed.setdefault(pair,digest)==digest, "processor changed an identical RGB pair")
        if c != "B":
            expanded.add(m["visual_tokens"])
            b = [i for i,x in enumerate(m["added"]) if not x]
            _need([m["pair_ids"][i] for i in b]==base["pair_ids"] and
                  [m["time_strings"][i] for i in b]==[f"<{t:.1f} seconds>" for t in base["centers"]],"B pair or time changed")
            if _source(c)!=c and _source(c) in metas:
                orig = metas[_source(c)]
                _need(all(m["hashes"][k] == orig["hashes"][k] for k in ("input_ids","attention_mask","video_grid_thw"))
                      and m["time_strings"]==orig["time_strings"], "copied input changed text or layout")
    _need(len(expanded)<=1 and len(prompts)==1,"visual budget or template mismatch")
    return dict(passed=True,conditions=list(metas),pilot_complete=all(c in metas for c in CONDITIONS),
                sample_key=plan["sample_key"],video_id=plan["video_id"],verified_pairs=len(packed),
                unique_rgb_frames=len(images),all_pts_matched=True,
                max_time_rounding=max(m["timestamp_rounding_max"] for m in metas.values()),
                max_decoder_pts_error=max(m["decoder_pts_max_error"] for m in metas.values()),
                visual_tokens={c:m["visual_tokens"] for c,m in metas.items()},
                input_tokens={c:m["input_tokens"] for c,m in metas.items()})

