"""Evaluation-only temporal rotation and intervention on one decoder residual vector.

The tokenized prompt (including all temporal slots and their PTS strings) stays
fixed. Qwen3-VL packs pixel_values_videos in [T, H*W, ...] temporal-pair order.
One intervention is one complete, independent forward without a KV cache.
"""
from __future__ import annotations

import contextlib
import math
import re
import statistics
import time
from collections import Counter

import torch


_UNCERTAIN = re.compile(
    r"\b(first|last|second|third|before|after|then|finally|again|repeatedly|twice|"
    r"multiple times|several times|beginning|end of (?:the )?video|once more|"
    r"returns? (?:back )?to|another time)\b|"
    r"\band (?:puts?|takes?|starts?|begins?|opens?|closes?|moves?|sits?|stands?|goes|leaves?)\b", re.I
)


def _answer(start, end):
    # TimeLens training/data/grounding.py::_format_response, single span.
    return f"The event happens in {start:.1f} - {end:.1f} seconds."


def _encode(tokenizer, start, end):
    text = _answer(start, end)
    ids = tokenizer.encode(text, add_special_tokens=False)
    # Boundaries from the complete response, never by joining separately tokenized parts.
    parts = [tokenizer.decode([i], clean_up_tokenization_spaces=False) for i in ids]
    if "".join(parts) != text:
        raise ValueError("decode_alignment")
    offsets = [0]
    for token in parts:
        offsets.append(offsets[-1] + len(token))
    mark = text.index(" - ")
    try:
        before = offsets.index(len("The event happens in "))
        after = offsets.index(mark)
        end0 = offsets.index(mark + 3)
        stop = offsets.index(text.index(" seconds."))
    except ValueError:
        raise ValueError("token_straddles_boundary") from None
    return ids, (before, after, end0, stop)


def _first_difference(x, y):
    return next((k for k, (a, b) in enumerate(zip(x, y)) if a != b), min(len(x), len(y)))


def _alignment(tokenizer, gt):
    prefixes, pairs, positions, separators, shared_end = [], [], [], [], []
    for start, _ in gt:
        (x, ix), (y, iy) = [_encode(tokenizer, start, e) for _, e in gt]
        begin, after, end0, stop = ix
        fork = _first_difference(x, y)
        if ix[:3] != iy[:3] or not end0 <= fork < min(stop, iy[3]):
            raise ValueError("end_token_alignment")
        prefixes.append(x[:fork])
        pairs.append((x[fork], y[fork]))
        positions.append((begin, after, end0, fork))
        separators.append(x[after:end0])
        shared_end.append(x[end0:fork])
    if positions[0] != positions[1] or any(a != b for a, b in (pairs, separators, shared_end)):
        raise ValueError("start_or_separator_alignment")
    begin, after, end0, fork = positions[0]
    first_start = _first_difference(*prefixes)
    if not begin <= first_start < after or first_start < 1 or after >= end0:
        raise ValueError("start_token_alignment")
    return dict(prefixes=prefixes, actions=list(pairs[0]), separator=separators[0],
                patch_index=end0-1, pre_start_index=first_start-1, end_index=end0,
                prediction_index=fork-1, start_range=[begin, after], shared_end=shared_end[0])


def _rotation(sample, detail, sign, tokenizer):
    start, end = map(float, sample["span"][0])
    pts = list(map(float, detail["plan"]["source_pts"]))
    frames = len(pts)
    if len(pts) != detail["grid"][0]*2 or detail["fps"] != 2 or detail["order"] != "video_query":
        raise ValueError("input_grid_or_sampling")
    if not all(x <= y for x, y in zip(pts, pts[1:])):
        raise ValueError("invalid_pts")
    n = frames // 2
    event = [i for i, t in enumerate(pts) if start <= t < end]
    if not event:
        raise ValueError("no_event_frame")
    duration = float(sample["duration"])
    # Prefer half-duration shifts capped at four seconds, selecting by timing and
    # token alignment alone. An integer shift of one block moves two frames.
    desired = min(4., (end-start)/2)
    candidates = sorted(range(1, min(n, math.ceil(end-start)+1)), key=lambda k: (abs(k-desired), k))
    exclusions = Counter()
    for mag in candidates:
        k = sign*mag
        step = 2*k
        if event[0]+step < 0 or event[-1]+step >= frames:
            exclusions["event_wrap"] += 1
            continue
        cut = pts[frames-step] if step > 0 else pts[-step]
        if start < cut < end:
            exclusions["event_cut"] += 1
            continue
        observed = [pts[i+step]-pts[i] for i in event]
        delta = statistics.median(observed)
        if delta*k <= 0 or max(abs(z-delta) for z in observed) > .05:
            exclusions["irregular_shift"] += 1
            continue
        rotated = [start+delta, end+delta]
        if rotated[0] < 0 or rotated[1] > duration:
            exclusions["out_of_video"] += 1
            continue
        gt = sorted([[start, end], rotated])
        s0, e0 = gt[0]
        s1, e1 = gt[1]
        if not (s0 < s1 < e0 < e1 and round(s0, 1) < round(s1, 1) < round(e0, 1) < round(e1, 1)):
            exclusions["no_strict_overlap"] += 1
            continue
        try:
            alignment = _alignment(tokenizer, gt)
        except ValueError as exc:
            exclusions[str(exc)] += 1
            continue
        # Original input only. Two distant one-pair background blocks, both
        # entirely outside the target and excluding the padded final pair.
        bg = [b for b in range(n-1) if pts[2*b+2] <= start or pts[2*b] >= end]
        swap = [bg[0], bg[-1]] if len(bg) >= 2 else None
        return dict(sample_key=sample["sample_key"], video_id=sample["video_id"],
                    query=sample["query"], gt=gt, original_index=int(k < 0),
                    shift_pairs=k, shift_seconds=abs(delta),
                    measured_delta=[min(observed), delta, max(observed)],
                    event_frames=len(event), cut_pts=cut, background_pair_ids=swap,
                    grid=detail["grid"], input_tokens=detail["input_tokens"], **alignment,
                    review="자동 필터 통과. 반복 사건 및 회전 후 의미 유지 여부는 영상 검토가 필요함.")
    raise ValueError(exclusions.most_common(1)[0][0] if exclusions else "short_video")


def make_plan(samples, tokenizer, detail_fn, limit=16):
    """Use the supplied seed-42 evaluation order, independent of all model outputs."""
    cases, exclusions = [], []
    original_count = [0, 0]
    for sample in samples:
        if len(cases) >= limit:
            break
        if _UNCERTAIN.search(sample["query"]):
            exclusions.append(dict(sample_key=sample["sample_key"], reason="order_or_repeat_cue"))
            continue
        detail = detail_fn(sample)
        prefer = 1 if original_count[0] <= original_count[1] else -1
        reasons = []
        for sign in (prefer, -prefer):
            try:
                case = _rotation(sample, detail, sign, tokenizer)
            except ValueError as exc:
                reasons.append(str(exc))
                continue
            cases.append(case)
            original_count[case["original_index"]] += 1
            break
        else:
            exclusions.append(dict(sample_key=sample["sample_key"], reason=reasons[0],
                                   other_direction_reason=reasons[1]))
    return dict(cases=cases, exclusions=exclusions,
                exclusion_counts=dict(Counter(x["reason"] for x in exclusions)),
                original_counts=original_count, seed=42, inspected=len(cases)+len(exclusions),
                remaining=len(samples)-len(cases)-len(exclusions), limit=limit,
                method="2-frame roll; median event-frame PTS shift; max deviation 0.05 s; list order")


def _permuted(inputs, case, background=False):
    result = dict(inputs)
    grid = inputs["video_grid_thw"][0].tolist()
    x = inputs["pixel_values_videos"]
    if grid != case["grid"] or x.shape[0] != math.prod(grid) or inputs["input_ids"].shape != (1,case["input_tokens"]):
        raise ValueError("grid or token length mismatch")
    packed = x.reshape(grid[0], grid[1]*grid[2], -1)
    if background:
        a, b = case["background_pair_ids"]
        indices = list(range(grid[0]))
        indices[a], indices[b] = b, a
        shifted = packed[indices]
    else:
        shifted = torch.roll(packed, case["shift_pairs"], dims=0)
    result["pixel_values_videos"] = shifted.reshape_as(x)
    return result


def _prefixed(inputs, prefix):
    kwargs = dict(inputs)
    ids = inputs["input_ids"]
    kwargs["input_ids"] = torch.cat([ids, ids.new_tensor([prefix])], dim=1)
    for key, fill in (("attention_mask", 1), ("token_type_ids", 0), ("mm_token_type_ids", 0)):
        if key in kwargs:
            val = kwargs[key]
            kwargs[key] = torch.cat([val, val.new_full((1, len(prefix)), fill)], dim=1)
    return kwargs


def _hook(index, positions, capture, replacement):
    def hook(_layer, _inputs, out):
        hidden = out[0] if isinstance(out, tuple) else out
        if hidden.ndim != 3 or hidden.shape[0] != 1:
            raise ValueError("expected one decoder sequence")
        if replacement is not None:
            pos, vector = replacement
            if hidden[0, pos].shape != vector.shape or hidden.dtype != vector.dtype:
                raise ValueError("incompatible residual vector")
            # Ephemeral layer output in a fresh no-grad forward. Keep the tensor
            # (or tuple) intact and replace only the requested position in-place.
            hidden[0, pos].copy_(vector)
        else:
            for pos in positions:
                capture[index, pos] = hidden[0, pos].detach().clone()
        return out
    return hook


@contextlib.contextmanager
def _hooks(layers, indices, positions, capture, replacement=None):
    with contextlib.ExitStack() as stack:
        for idx in indices:
            h = layers[idx].register_forward_hook(_hook(idx, positions, capture, replacement))
            stack.callback(h.remove)
        yield


def _effects(m):
    v = ((m[1][0]-m[0][0]) + (m[1][1]-m[0][1])) / 2
    s = ((m[0][1]-m[0][0]) + (m[1][1]-m[1][0])) / 2
    return v, s, [m[0][j] < 0 < m[1][j] for j in range(2)]


def _patch_stats(x, y, to_x, to_y):
    d01, d10 = to_x-x, y-to_y
    return dict(m0=x, m1=y, m0_from_1=to_x, m1_from_0=to_y, d01=d01, d10=d10,
                P=(d01+d10)/2, flips=[x*to_x < 0, y*to_y < 0])


def _score(row, gt):
    pred = row.get("interval")
    if not row["eos"] or not pred or pred[0] >= pred[1]:
        return 0.
    return max(0., min(pred[1],gt[1])-max(pred[0],gt[0])) / (max(pred[1],gt[1])-min(pred[0],gt[0]))


@torch.no_grad()
def run_case(model, tokenizer, inputs, case, greedy, smoke=False):
    """One checkpoint and one aligned evaluation case. No KV reuse in patch forwards."""
    start_clock = time.perf_counter()
    model.eval()
    layers = model.model.language_model.layers
    depth = len(layers)
    indices = [round(depth*f)-1 for f in (1/3, 2/3, 5/6)]
    if len(set(indices)) != 3 or min(indices) < 0 or max(indices) >= depth-1:
        raise RuntimeError("model depth insufficient")
    if case["prefixes"] != _alignment(tokenizer, case["gt"])["prefixes"]:
        raise ValueError("tokenizer drift")
    n = case["input_tokens"]
    sep, ctrl = n+case["patch_index"], n+case["pre_start_index"]
    a0, a1 = case["actions"]
    original = case["original_index"]
    videos = [dict(inputs), _permuted(inputs, case)]
    if original:
        videos.reverse()
    from transformers.feature_extraction_utils import BatchFeature
    free = []
    for i, video in enumerate(videos):
        item = dict(greedy(BatchFeature(data=video)))
        item["iou"] = _score(item, case["gt"][i])
        free.append(item)
    prefixes = case["prefixes"]
    baseline, captures = {}, {}
    before_hooks = [len(layers[i]._forward_hooks) for i in indices]

    def forward(video, j):
        kwargs = _prefixed(video, prefixes[j])
        if kwargs["input_ids"].shape[1]-1 != n+case["prediction_index"]:
            raise ValueError("causal shift mismatch")
        return model(**kwargs, use_cache=False, logits_to_keep=1).logits[0, -1].float()

    def margin(logits):
        value = (logits[a1]-logits[a0]).item()
        if not math.isfinite(value):
            raise ValueError("nonfinite margin")
        return value

    def patched(dst, src, layer, pos):
        v = captures[src][layer, pos]
        i, j = dst
        with _hooks(layers, [layer], (), {}, (pos, v)):
            return forward(videos[i], j)

    for i in range(2):
        for j in range(2):
            captures[i,j] = {}
            with _hooks(layers, indices, (sep,ctrl), captures[i,j]):
                baseline[i,j] = forward(videos[i], j)
    m = [[margin(baseline[i,j]) for j in range(2)] for i in range(2)]
    V, S, flip = _effects(m)
    controls = {}
    if smoke:
        for layer in indices:
            same = patched((0,0), (0,0), layer, sep)
            pre = patched((0,0), (0,1), layer, ctrl)
            vecdiff = (captures[0,0][layer,ctrl]-captures[0,1][layer,ctrl]).abs().max().item()
            unhooked = forward(videos[0], 0)
            check = {key: (x-baseline[0,0]).abs().max().item()
                     for key,x in (("self_patch_max_abs",same), ("pre_start_max_abs",pre),
                                   ("restored_max_abs",unhooked))}
            check["pre_start_vector_max_abs"] = vecdiff
            if max(check.values()) > 1e-5:
                raise RuntimeError(f"patch control failed at {layer}: {check}")
            controls[str(layer)] = check

    patch = {}
    for axis in ("video", "start"):
        patch[axis] = {}
        for layer in indices:
            rows = []
            for fixed in (0,1):
                x,y = ((0,fixed),(1,fixed)) if axis == "video" else ((fixed,0),(fixed,1))
                rows.append(_patch_stats(margin(baseline[x]), margin(baseline[y]),
                                         margin(patched(x,y,layer,sep)), margin(patched(y,x,layer,sep))))
            patch[axis][str(layer)] = dict(P=statistics.mean(r["P"] for r in rows), by_fixed=rows)

    if [len(layers[i]._forward_hooks) for i in indices] != before_hooks:
        raise RuntimeError("hook leaked")
    background = None
    if case["background_pair_ids"] is not None:
        bg = _permuted(inputs, case, True)
        bm = [margin(forward(bg,j)) for j in (0,1)]
        background = dict(m=bm, delta=[bm[j]-m[original][j] for j in (0,1)],
                          pair_ids=case["background_pair_ids"])
    return dict(sample_key=case["sample_key"], video_id=case["video_id"], query=case["query"],
                gt=case["gt"], original_index=original, shift_seconds=case["shift_seconds"],
                m=m, V=V, S=S, flip=flip, free=free, both_hit=all(r["iou"]>=.5 for r in free),
                layers=indices, patch=patch, controls=controls, background=background,
                seconds=time.perf_counter()-start_clock)


def synthetic_tests():
    """Run without loading model weights, CUDA, annotations or experiment data."""
    class Characters:
        def encode(self, text, **_):
            return list(map(ord,text))

        def decode(self, ids, **_):
            return "".join(map(chr,ids))

    tok = Characters()
    a = _alignment(tok, [[4,12],[7,15]])
    assert a["actions"] == [ord("2"),ord("5")]
    assert a["prefixes"][0][a["patch_index"]] == ord(" ")
    assert a["prefixes"][0][-1] == ord("1")
    assert a["prediction_index"] == a["patch_index"]+1
    try:
        _alignment(tok, [[9,12],[10,13]])
    except ValueError:
        pass
    else:
        raise AssertionError("unequal start lengths accepted")
    assert _effects([[-4.,-1.],[2.,5.]]) == (6.,3.,[True,True])
    assert _effects([[-2.,1.],[0.,2.]])[2] == [False,False]
    assert _patch_stats(-2, 4, 3, -1)["P"] == 5
    assert _patch_stats(-2, 4, 3, -1)["flips"] == [True,True]
    frames = [i/2 for i in range(48)]
    detail = dict(grid=[24,1,1], fps=2, order="video_query", input_tokens=3, plan=dict(source_pts=frames))
    s = dict(sample_key="fake",video_id="fake",query="a book",span=[[4.,12.]],duration=24.)
    plan = make_plan([s,dict(s,sample_key="fake2"),dict(s,query="before dawn")],tok,lambda _: detail)
    assert plan["original_counts"] == [1,1] and plan["exclusion_counts"] == {"order_or_repeat_cue":1}
    case = plan["cases"][0]
    assert case["shift_pairs"] == 4 and case["gt"] == [[4.,12.],[8.,16.]]
    entries = dict(input_ids=torch.tensor([[1,2,3]]),attention_mask=torch.ones(1,3),
                   pixel_values_videos=torch.arange(48).reshape(24,2),
                   video_grid_thw=torch.tensor([[24,1,1]]))
    shifted = _permuted(entries,case)
    assert shifted["pixel_values_videos"][8].tolist() == [8,9]
    assert torch.equal(shifted["input_ids"],entries["input_ids"])
    assert _prefixed(entries, [8,9])["input_ids"].tolist() == [[1,2,3,8,9]]
    layers = [torch.nn.Identity()]
    x = torch.zeros((1,3,6))
    try:
        with _hooks(layers,[0],(),{}, (1,torch.ones(6))):
            y = layers[0](x.clone())
            assert y[0,1].sum() == 6 and y.sum() == 6
            raise LookupError
    except LookupError:
        pass
    assert not layers[0]._forward_hooks and torch.equal(layers[0](x),x)
    return {"alignment":True,"rotation":True,"causal_shift":True,"effects":True,"hooks":True}
