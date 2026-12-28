"""Frame inputs for Image Reasoning. The policy supplies one real-valued time per turn.

The frozen TimeLens plan fixes all original temporal pairs, frame budgets and
source PTS. There is no annotation or response lookup in this module. Reuse
the frozen RGB cache, but choose *new* adjacent pairs online for every action.
"""
from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
import math
import os
from pathlib import Path
import threading

import numpy as np
from PIL import Image

import inputs
from provenance import ART, read
import sampling
from voi import video

_PREVIOUS = ART / "runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/cache/pixels"
_VIDEO = "<|vision_start|><|video_pad|><|vision_end|>"


def _need(ok, reason):
    if not ok:
        raise ValueError("Image Reasoning frame check: " + reason)


def allocation(k):
    """Use the existing half-up pair budget. Earlier turns receive the remainder."""
    q, r = divmod(k, 3)
    _need(q > 0, "three non-empty turns required")
    return tuple(q + (i < r) for i in range(3))


def closest(plan, seconds, k, used):
    """Greedy nearest unused pair selection, before chronological presentation.

    Compare the decimal requested by the policy with the exact center of each
    candidate in clock ticks. Break equal distances toward the earlier pair.
    A repeated or out-of-range request still gets the nearest unseen images.
    """
    _need(math.isfinite(seconds), "non-finite requested time")
    num, den = Fraction(str(seconds)).as_integer_ratio()
    target = num * 2 * plan["units_per_second"]
    ticks = plan["pts_units"]
    eligible = video._candidates(plan)
    ranked = sorted(eligible, key=lambda ij: (
        abs((ticks[ij[0]] + ticks[ij[1]]) * den - target), ij))
    seen, out = set(used), []
    for i, j in ranked:
        if i not in seen and j not in seen:
            out.append((i, j))
            seen.update((i, j))
            if len(out) == k:
                return out
    raise ValueError("Image Reasoning: insufficient unobserved pairs")


@lru_cache(maxsize=300_000)
def _verify_png(path, size, mtime_ns, inode, expected):
    with Image.open(path) as im:
        _need(im.mode == "RGB" and inputs._hash(np.asarray(im).transpose(2, 0, 1)) == expected,
              f"stored frame disagrees with source RGB: {path}")


class Frames(video.Video):
    def __init__(self, sample, processor, run_path):
        self.run = Path(run_path)
        self.sample = video._public(sample)
        self.processor = processor
        self.plan, base, primary = video._load(self.sample)
        p = self.plan
        self.budgets = allocation(p["K"])
        _need(p["Nadd"] == 2 * sum(self.budgets) and p["K"] == (p["N0"]+2)//4,
              "budget differs from frozen TimeLens plan")
        key = self.sample["sample_key"]
        self.folder = self.run / "media" / key
        self.folder.mkdir(parents=True, exist_ok=True)
        # The previous cache may be mounted read-only. Do not touch its lock
        # or populate missing data there. New decodes belong to this run only.
        old = _PREVIOUS / key
        if (old/"extra.json").is_file() and (old/"extra.npy").is_file():
            extra = read(old/"extra.json")
            missing = sorted({i for pair in video._candidates(p) for i in pair} - set(base["loc"]))
            _need(extra["ids"] == missing and extra["source"] == p["source_sha256"]
                  and extra["plan_sha256"] == self.sample["plan_sha256"]
                  and extra["hw"] == p["hw"], "supplemental RGB metadata")
            secondary = old/"extra.npy"
            video._checked(secondary, extra["sha256"])
            loc = {i: j for j, i in enumerate(missing)}
            hashes = {int(i): value for i, value in extra["rgb_sha"].items()}
        else:
            loc, hashes, secondary = video._extras(self.sample, p, base, processor,
                                                   self.run/"cache/pixels")
        offset = len(base["loc"])
        base["loc"].update({i: j + offset for i, j in loc.items()})
        base["rgb_sha"].update(hashes)
        self._video = dict(base, plan=p, rgb=video._Union(primary, secondary))
        self._initial = None
        self._saved = {}

    def _images(self, ids):
        """One lossless, model-resolution RGB per source ID and query, shared by all arms."""
        v = self._video
        for i in ids:
            if i in self._saved:
                continue
            path = self.folder/f"{i:06d}.png"
            want = v["rgb_sha"][i]
            if not path.is_file():
                rgb = v["rgb"][[v["loc"][i]]][0]
                _need(inputs._hash(rgb) == want, "source image digest mismatch")
                tmp = path.with_suffix(f".{os.getpid()}.{threading.get_ident()}.tmp")
                Image.fromarray(rgb.transpose(1, 2, 0)).save(tmp, format="PNG", compress_level=1)
                tmp.replace(path)
            st = path.stat()
            _verify_png(path, st.st_size, st.st_mtime_ns, st.st_ino, want)
            self._saved[i] = path.relative_to(self.run).as_posix()
        return [self._saved[i] for i in ids]

    def _fixed(self, key):
        cpu, meta = super()._fixed(key)
        return cpu, dict(meta, images=self._images(meta["frame_ids"]))

    def _history(self, previous):
        p = self.plan
        initial = p["conditions"]["B"]
        base = inputs._pairs(initial["frame_ids"])
        rows = [(pair, goals, False) for pair, goals in zip(base, initial["targets"])]
        used = set(initial["frame_ids"])
        _need(len(previous) <= 3, "too many observations")
        for turn, record in enumerate(previous):
            ids = record["frame_ids"]
            _need(len(ids) == 2*self.budgets[turn] and ids == sorted(set(ids))
                  and used.isdisjoint(ids), "incorrect budget or duplicate source IDs")
            _need(record["source_pts"] == [p["pts"][i] for i in ids], "incorrect source PTS")
            requests = closest(p, record["seconds"], self.budgets[turn], used)
            _need(inputs._pairs(ids) == sorted(requests), "pair mapping or request changed")
            rows.extend((pair, [record["seconds"]], True) for pair in requests)
            used.update(ids)
        return base, rows, used

    def _pack_turns(self, rows, base, merged):
        p = self.plan
        row = sampling._pack(rows, p["pts_units"], p["units_per_second"], base)
        ids = row["frame_ids"]
        _need(ids == sorted(set(ids)) and ids == row["rgb_ids"], "padding or repeated frame")
        _need(row["source_pts"] == [p["pts"][i] for i in ids], "PTS mapping")
        added = 2*sum(row["added"])
        _need(len(ids) == added + (p["N0"] if merged else 0), "temporal pair mismatch")
        # New turns are bare vision spans. The caller owns role tokens and text.
        # Merge mode is exactly the frozen Video -> Query grounding template.
        text = self._video["prompt"] if merged else _VIDEO
        cpu, meta = self._build(row, text, dict(
            sample_key=self.sample["sample_key"], video_id=self.sample["video_id"],
            condition="merged" if merged else "additional", source_sha256=p["source_sha256"],
            plan_sha256=self.sample["plan_sha256"], hw=p["hw"], source_fps=p["source_fps"],
            D=p["D"], temporal_patch_size=2, padding_frames=0, frames=len(ids),
            rgb_pts=row["source_pts"], new_frames=added, nadd=added,
            n0=p["N0"], real_frames=len(ids), visual_tokens_per_pair=p["hw"][0]*p["hw"][1]//1024,
            rgb_sha256=[self._video["rgb_sha"][i] for i in ids], images=self._images(ids),
            **row))
        # Validate all patch groups against their source RGB, including the two
        # distinct temporal positions in each visual patch. Hashes bind the
        # persisted PNGs, chronological frame IDs and model input for audit.
        rgb = self._video["rgb"][[self._video["loc"][i] for i in ids]]
        meta["packed_pair_sha256"] = inputs._check_pixels(cpu, rgb, self.processor.video_processor)
        return cpu, meta

    def take(self, seconds, previous):
        """Return only this turn's video tokens + metadata. Does not mutate trajectory."""
        _need(len(previous) < 3, "all three turns already consumed")
        base, _, used = self._history(previous)
        pairs = closest(self.plan, seconds, self.budgets[len(previous)], used)
        cpu, meta = self._pack_turns([(pair, [seconds], True) for pair in pairs], base, False)
        meta.update(seconds=seconds, requested_pairs=[list(pair) for pair in pairs],
                    turn=len(previous)+1, in_range=0 <= seconds <= self.plan["D"])
        return cpu, meta

    def merge(self, previous):
        """Reassemble all observed pairs chronologically, including the original query."""
        if not previous:
            return self.initial()
        base, rows, used = self._history(previous)
        cpu, meta = self._pack_turns(rows, base, True)
        _need(meta["frame_ids"] == sorted(used), "missing or reused source ID")
        by_pair = {pair: sha for obs in [self.initial()[1], *previous]
                   for pair, sha in zip(inputs._pairs(obs["frame_ids"]), obs["packed_pair_sha256"])}
        _need([by_pair[pair] for pair in inputs._pairs(meta["frame_ids"])] == meta["packed_pair_sha256"],
              "reordered temporal pairs or mismatched pixels")
        return cpu, meta
