"""BeliefUpdate execution. No labels, scores or counterfactuals enter the model here.

Each history has two independently extended KV prefixes, one per adapter mode.
Forks share immutable prefixes, generated messages and frozen image features. A
fresh arena owns all writes for a generation call. Only its prefill is retained,
so a variable-length generation can never introduce padding or post-EOS text.
"""
from __future__ import annotations

import copy
import gc
import math
import os
import weakref
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from dataclasses import dataclass

import numpy as np
from PIL import Image
import torch
from transformers.cache_utils import DynamicCache

import baseline_core
import decoding
from voi import video
from voi.answers import gpu
from voi.engine import Model as Switch
from free_single_grid import policy as p
from free_single_grid.core import RUN as SINGLE
from free_single_grid.features import Images
from free_single_grid.vision import ObservationPool, verify_observation
from image_reasoning.engine import brief
from image_reasoning.frames import _verify_png
from image_reasoning_frozen.engine import greedy
from proposal_guided_image_reasoning.vision import Frames, FeatureBank, cached

from .core import RUN, BASE, stage

ON = frozenset(('G', 'question', 'timestamp', 'B'))
OFF = frozenset(('answer', 'y'))


class _Video(Frames):
    """Read the already verified image set without mutating any prior run."""
    def __init__(self, sample, proc):
        self.processor = proc
        self.sample = video._public(sample)
        self.run = RUN
        plan, base, path = video._load(self.sample)
        self.plan = plan
        self._video = dict(base, plan=plan, rgb=np.load(path, mmap_mode='r'))
        self._initial = None

    def _images(self, ids):
        paths = []
        for i in ids:
            path = SINGLE / 'media' / self.sample['sample_key'] / f'{i:06d}.png'
            st = path.stat()
            _verify_png(path, st.st_size, st.st_mtime_ns, st.st_ino, self._video['rgb_sha'][i])
            paths.append(os.path.relpath(path, RUN))
        return paths


def _prepare(sample, proc):
    vid = _Video(sample, proc)
    cpu, meta = vid.initial()
    layers, key = cached(vid, cpu, meta)
    if layers is None:
        # Never exercise the upstream bank's write-through fallback.
        raise FileNotFoundError('Missing frozen video features for ' + sample['sample_key'])
    return vid, cpu, meta, (layers, key)


class Trace(p.Trace):
    def __init__(self, x, initial, owner, vid, meta, sample):
        super().__init__(x, initial, owner.engine.tok)
        self.vid = vid
        self.meta = meta
        self.sample = sample
        self.initial = initial
        self.kv = {}
        self._live = owner._live
        self._live.add(self)

    def fork(self):
        other = copy.copy(self)
        for name in ('ids', 'chunks', 'actions', 'messages', 'turn_starts', 'image_spans', 'kv'):
            setattr(other, name, getattr(self, name).copy())
        self._live.add(other)
        return other

    def user(self, field, prompt, chunk=None):
        if field == 'G':
            self.turn_starts.append(len(self.ids))
        # Base Trace calls a 'question' the start of a turn. Here G starts it.
        return super().user('inspect' if field == 'question' else field, prompt, chunk)


@dataclass(frozen=True)
class _Prefix:
    arena: object
    row: int
    offset: int
    chunks: int
    pos: int
    mask: torch.Tensor


class _Arena(DynamicCache):
    """One allocation per K/V layer and batch, with the same FA2 causal mask
    protocol as the existing first-divergence decoder. Nothing is written to
    previous arenas, including when multiple descendants use the same row.
    """
    def __init__(self, refs, active, width, limit):
        super().__init__()
        self.mode = active
        self.buffers = []
        self.at = max((r.mask.numel() for r in refs), default=0)
        self.capacity = self.at + width + limit
        if refs:
            assert all(r.arena.mode == active for r in refs)
            old = refs[0].arena
            native = all(r.arena is old and r.row == i for i, r in enumerate(refs))
            for layer, (a, b) in enumerate(old.buffers):
                def reserve(value, which):
                    new = value.new_empty(len(refs), value.shape[1], self.capacity, value.shape[-1])
                    if native:
                        new[:, :, :self.at].copy_(value[:len(refs), :, :self.at])
                    else:
                        for j, r in enumerate(refs):
                            src = r.arena.buffers[layer][which]
                            n = r.mask.numel()
                            new[j, :, self.at-n:self.at].copy_(src[r.row, :, :n])
                    return new
                self.buffers.append((reserve(a, 0), reserve(b, 1)))

    def get_seq_length(self, layer_idx=0):
        return self.at

    def get_mask_sizes(self, cache_position, layer_idx=0):
        return self.at + cache_position.numel(), 0

    def update(self, key_states, value_states, layer_idx, cache_kwargs=None):
        stop = self.at + key_states.shape[-2]
        assert stop <= self.capacity
        if layer_idx == len(self.buffers):
            assert self.at == 0
            def create(t):
                return t.new_empty(t.shape[0], t.shape[1], self.capacity, t.shape[-1])
            self.buffers.append((create(key_states), create(value_states)))
        k, v = self.buffers[layer_idx]
        k[:, :, self.at:stop].copy_(key_states)
        v[:, :, self.at:stop].copy_(value_states)
        return k[:, :, :stop], v[:, :, :stop]


class Model(Switch):
    def __init__(self):
        self.engine = decoding.load()
        torch.set_num_threads(1)
        self.model = self.engine.model
        self.params = baseline_core.install(self.model)
        self.model.eval()
        self.modules = [(layer.self_attn, k, getattr(layer.self_attn, k))
                        for layer in self.model.model.language_model.layers for k in ('q_proj', 'v_proj')]
        self.off = False
        self._live = weakref.WeakSet()
        self.reset(BASE)
        assert len(self.params) == 144 and self.model.dtype == torch.bfloat16
        assert self.model.model.language_model.config._attn_implementation == 'flash_attention_2'
        assert {id(v) for v in self.params.values()} == {id(v) for v in self.model.parameters() if v.requires_grad}
        self.bank = FeatureBank(self.model)
        self.images = Images(self.model)
        self.pool = ObservationPool(self.engine.proc, run=RUN, workers=8)
        self.cpu = ThreadPoolExecutor(max_workers=6, thread_name_prefix='belief-video')
        self.pending = {}
        self.checks = []
        self.probe = False
        self.replay_cap = 4
        stage('model ready', gpu=torch.cuda.get_device_name(0), parameters=sum(v.numel() for v in self.params.values()))

    def clear_kv(self):
        for t in self._live:
            t.kv.clear()

    def reset(self, path=BASE):
        self.clear_kv()
        super().reset(path)

    def prefetch(self, samples):
        for s in samples:
            assert not set(s).intersection({'gt', 'annotation', 'label', 'span', 'target'})
            key = s['sample_key']
            if key not in self.pending:
                self.pending[key] = self.cpu.submit(_prepare, video._public(s), self.engine.proc)

    def close(self):
        self.clear_kv()
        self.pool.close()
        self.cpu.shutdown(wait=True, cancel_futures=True)
        self.pending.clear()
        self.images.clear()
        self.bank.clear()

    @torch.no_grad()
    def prepare(self, requests, probe=False, train=False):
        assert requests and all(set(r) == {'sample', 'initial'} for r in requests)
        self.clear_kv()
        self.images.clear()
        self.probe = probe
        self.checks = []
        ts = []
        self.prefetch([r['sample'] for r in requests])
        for i, r in enumerate(requests):
            s, a = r['sample'], r['initial']
            vid, cpu, m, cached_features = self.pending.pop(s['sample_key']).result()
            if train:
                from .scoring import prepare8
                vid.pending_8fps = self.cpu.submit(prepare8, vid)
            assert a['video_id'] == s['video_id'] and a['query'] == s['query']
            assert a['input_hash'] == m['input_hash'] and a['frame_ids'] == m['frame_ids']
            x = self.bank.start(vid, cpu, m, slot=i, prepared=cached_features)
            initial = {k:a[k] for k in ('ids','answer','interval','eos','clock','failure')}
            if probe and i == 0:
                with self.grounder():
                    actual = greedy(self.engine, [x], 64)[0]
                    assert actual['ids'] == a['ids'] and actual['interval'] == a['interval']
                self.checks.append(dict(field='y0', greedy_match=True, feature_error=self.bank.verify(x,m)))
            ts.append(Trace(x, initial, self, vid, brief(m), s))
        # Precompute each adapter-specific initial video exactly once per query.
        self._prefill(ts, True, 0)
        with self.grounder():
            self._prefill(ts, False, 0)
        assert all(t.kv[True].arena is not t.kv[False].arena for t in ts)
        return ts

    @torch.no_grad()
    def observe(self, ts, seconds):
        assert len(ts) == len(seconds)
        jobs = [self.pool.submit(t.vid.sample, t.vid.plan, sec, 'Single') for t, sec in zip(ts,seconds)]
        items = [j.result() for j in jobs]
        chunks = self.images.encode(items)
        if self.probe:
            rel = self.images.verify(chunks[0], items[0][1])
            for t, (meta, cpu) in zip(ts, items):
                with Image.open(RUN / meta['image']) as im:
                    assert verify_observation(meta, t.vid.plan, im.convert('RGB'))
                assert meta['hw'] == [2*d for d in t.vid.plan['hw']]
            self.checks.append(dict(field='image', feature_error=rel, nearest_pts=True, count=len(ts)))
        return [meta for meta, _ in items], chunks

    @torch.no_grad()
    def _prefill(self, ts, active, limit):
        assert self.off != active
        assert all(getattr(module, name) is (adapter if active else adapter.base)
                   for module, name, adapter in self.modules)
        if not active:
            assert not any(v.requires_grad for v in self.model.parameters())
        refs = [t.kv[active] for t in ts] if limit else []
        starts = [r.offset for r in refs] if refs else [0] * len(ts)
        chunks = [r.chunks for r in refs] if refs else [0] * len(ts)
        offsets = torch.tensor([r.pos for r in refs]) if refs else torch.zeros(len(ts),dtype=torch.long)
        ids, mask, pads = p.pad([t.ids[start:] for t, start in zip(ts, starts)], self.engine.tok.pad_token_id)
        vis = p.visual([ch for t, i in zip(ts, chunks) for ch in t.chunks[i:]])
        rope = p.positions(self.model, ids, mask, vis) + offsets[None,:,None]
        next_pos = rope.masked_fill(mask[None] == 0, -1).amax((0,2)) + 1
        arena = _Arena(refs, active, ids.shape[1], limit)
        if refs:
            prev = torch.stack([torch.nn.functional.pad(r.mask, (arena.at-r.mask.numel(), 0)) for r in refs])
            mask = torch.cat((prev, mask), 1)
        if self.probe:
            for i, t in enumerate(ts):
                _, _, _, full = t.full(self.model)
                assert torch.equal(rope[:,i,pads[i]:], full[:,0,starts[i]:])
                assert mask[i].sum().item() == len(t.ids)
        x = dict(input_ids=ids, attention_mask=mask, position_ids=p.axis(rope, mask), **vis)
        out = self.model(**gpu(x), past_key_values=arena, use_cache=True, logits_to_keep=1)
        assert out.past_key_values is arena and len(arena.buffers) == 36
        arena.at = mask.shape[1]
        z = out.logits[:,-1].float()
        for i, t in enumerate(ts):
            t.kv[active] = _Prefix(arena, i, len(t.ids), len(t.chunks), int(next_pos[i]), mask[i])
        if self.probe:
            ii, mm, vv, rp = ts[0].full(self.model)
            ref = self.model(**gpu(dict(input_ids=ii, attention_mask=mm, position_ids=p.axis(rp,mm), **vv)),
                             use_cache=False, logits_to_keep=1).logits[0,-1].float()
            rel = float((z[0]-ref).norm() / ref.norm().clamp_min(1e-8))
            assert rel < .065, (rel, active, len(ts[0].ids))
            self.checks.append(dict(field='prefix', active=active, rel=rel, positions=True, mask=True,
                                    tokens=len(ts[0].ids), images=len(ts[0].chunks)-1,
                                    top1_same=bool(z[0].argmax()==ref.argmax())))
        return z, arena, mask, next_pos

    @torch.no_grad()
    def generate(self, ts, field, turn, prompts, limit, seeds=None, images=None):
        assert ts and len(ts) == len(prompts) and len({id(t) for t in ts}) == len(ts)
        assert field in ON | OFF and limit > 0
        active = field in ON
        if seeds is None:
            seeds = [None] * len(ts)
        assert len(seeds) == len(ts) and (active or all(s is None for s in seeds))
        assert (images is not None) == (field == 'answer')
        if images is not None:
            assert len(images) == len(ts)
        for i,t in enumerate(ts):
            t.user(field, prompts[i], images[i] if images is not None else None)
        with nullcontext() if active else self.grounder():
            z, arena, mask, pos = self._prefill(ts, active, limit)
            sequences, probs = self._decode(z, arena, mask, pos, limit, seeds)
        actions = []
        for i, (t, seq) in enumerate(zip(ts, sequences)):
            seq = seq[:next((j+1 for j,v in enumerate(seq) if v in self.engine.eos), len(seq))]
            assert not set(seq).intersection({self.model.config.video_token_id, self.model.config.image_token_id,
                                               self.model.config.vision_start_token_id})
            text = self.engine.tok.decode(seq, skip_special_tokens=True, clean_up_tokenization_spaces=False)
            a = dict(field=field, turn=turn, prompt=prompts[i], ids=seq, start=len(t.ids), text=text,
                     eos=seq[-1] in self.engine.eos, truncated=seq[-1] not in self.engine.eos)
            if seeds[i] is not None:
                a.update(logp=probs[i][:len(seq)], seed=seeds[i])
                t.actions.append(a)
            t.messages.append(a)
            t.ids.extend(seq)
            t.close()
            actions.append(a)
        return actions

    @torch.no_grad()
    def _decode(self, z, arena, mask, pos, limit, seeds):
        n = len(seeds)
        sample = [(i, torch.Generator(device='cuda').manual_seed(s)) for i,s in enumerate(seeds) if s is not None]
        stop = torch.tensor(self.engine.eos, device='cuda')
        done = torch.zeros(n, device='cuda', dtype=torch.bool)
        pos = pos.cuda()[:,None]
        fullmask = torch.nn.functional.pad(mask, (0,limit), value=1).cuda()
        width = arena.at
        emitted, old = [], []
        for j in range(limit):
            token = z.argmax(-1)
            if sample:
                # Full-vocabulary stochastic rollout at temperature 1, independent
                # of row ordering and the presence of greedy companions.
                for i, rng in sample:
                    noise = torch.empty_like(z[i]).exponential_(generator=rng)
                    token[i] = (z[i] - noise.log_()).argmax()
                old.append(z.log_softmax(-1).gather(1, token[:,None])[:,0])
            emitted.append(token)
            done |= (token[:, None] == stop).any(-1)
            if j == limit-1 or bool(done.all()):
                break
            arena.at = width+j
            out = self.model.model.language_model(input_ids=token[:,None], position_ids=pos+j,
                         attention_mask=fullmask[:,:width+j+1], past_key_values=arena, use_cache=True)
            z = self.model.lm_head(out.last_hidden_state[:,-1]).float()
        arena.at = width
        return torch.stack(emitted,1).tolist(), torch.stack(old,1).tolist() if old else None

    def backward(self, ts, probe=False):
        """Backpropagate each unique sampled node once, across four final paths.

        A parent retained in multiple traces contributes once. The question
        and its timestamp are two assistant spans of the same action. Each
        node uses a token mean and the fixed update scale is 6 nodes × 4
        queries. Missing comparisons never contribute a target or gradient.
        """
        assert not self.off and len(ts) == 4 and torch.is_grad_enabled()
        plan, stats = _replay_plan(ts, probe)
        if not plan:
            return stats
        # On an inner OOM, preserve gradients accumulated for earlier queries.
        # Retry the same sampled trajectories, decreasing only replay width.
        snapshot = {k: p.grad.detach().clone() if p.grad is not None else None
                    for k,p in self.params.items()}
        while True:
            try:
                details = self._differentiate(plan, probe)
                return dict(stats, **details)
            except torch.cuda.OutOfMemoryError:
                if self.replay_cap == 1:
                    raise
                self.replay_cap = max(1, min(len(plan), self.replay_cap)//2)
            for k, param in self.params.items():
                param.grad = snapshot[k].clone() if snapshot[k] is not None else None
            gc.collect()
            torch.cuda.empty_cache()
            stage('lower gradient replay microbatch after OOM', size=self.replay_cap)

    def _differentiate(self, plan, probe):
        # Recompute the common prefix with gradients. The final prompt token
        # stays in the suffix so the first target uses its causal predecessor.
        first = plan[0][0]
        cut = first.actions[0]['start'] - 1
        count = _chunks_before(first, cut)
        x, mask, vis, rope = first.full(self.model, cut, count)
        enc = self.model.model(**gpu(dict(input_ids=x, attention_mask=mask, position_ids=p.axis(rope, mask),
                                         **vis)), use_cache=True)
        shared = [z for pair in enc.past_key_values.to_legacy_cache() for z in pair]
        assert len(shared) == 72
        leaves = [v.detach().requires_grad_(v.requires_grad) for v in shared]
        for t,_ in plan:
            assert t.ids[:cut] == first.ids[:cut] and _chunks_before(t,cut) == count
        losses, errors = [], []
        for base in range(0, len(plan), self.replay_cap):
            block = plan[base:base+self.replay_cap]
            old, labels, weights, lengths, rows, indices, visual = [], [], [], [], [], [], []
            for t, nodes in block:
                ix = []
                for actions in nodes:
                    start = len(ix)
                    for a in actions:
                        ix.extend(range(a['start'], a['start']+len(a['ids'])))
                        old.extend(a['logp'])
                        labels.extend(a['ids'])
                        weights.extend([a['advantage'] or 0.] * len(a['ids']))
                    lengths.append(len(ix)-start)
                assert ix == sorted(set(ix)) and min(ix) > cut
                stop = ix[-1]
                rows.append(t.ids[cut:stop])
                indices.append([i-1-cut for i in ix])
                visual.extend(t.chunks[count:_chunks_before(t,stop)])
            ids, live, pads = p.pad(rows, first.tok.pad_token_id)
            vs = p.visual(visual)
            extended = torch.cat([mask.expand(len(block),-1),live],1)
            rp = p.positions(self.model,ids,live,vs) + rope.max() + 1
            for i, (t,_) in enumerate(block):
                stop = cut + len(rows[i])
                _,_,_,dense = t.full(self.model, stop, _chunks_before(t,stop))
                assert torch.equal(rope, dense[:,:,:cut])
                assert torch.equal(rp[:,i,pads[i]:], dense[:,0,cut:])
            state = DynamicCache(list(zip(leaves[::2], leaves[1::2])))
            if len(block)>1:
                state.batch_repeat_interleave(len(block))
            out = self.model.model(**gpu(dict(input_ids=ids, attention_mask=extended,
                            position_ids=p.axis(rp, extended), **vs)), past_key_values=state, use_cache=True)
            selected = torch.cat([out.last_hidden_state[i].index_select(
                0, torch.tensor(ix,device='cuda')+pads[i]) for i,ix in enumerate(indices)])
            logits = self.model.lm_head(selected).float()
            raw = logits.log_softmax(-1).gather(1, torch.tensor(labels,device='cuda')[:,None]).flatten()
            old = raw.new_tensor(old)
            weights = raw.new_tensor(weights)
            assert raw.shape == old.shape == weights.shape
            err = (raw.detach() - old).abs()
            errors.append(err)
            ratio = (raw-old).exp()
            per_token = -torch.minimum(ratio*weights, ratio.clamp(.8,1.2)*weights)
            per_node = torch.stack([v.mean() for v in per_token.split(lengths)])
            assert torch.isfinite(per_node).all()
            losses.append(per_node.detach())
            (per_node.sum() / 24).backward()
            del logits, out, state, selected, raw, per_node, per_token, ratio
        # Propagate the sum of the child dK/dV tensors through the shared
        # multimodal prefix once, including previous rounds and y0.
        pairs = [(v, l.grad) for v,l in zip(shared,leaves) if v.requires_grad]
        assert pairs and all(g is not None for v,g in pairs)
        torch.autograd.backward([v for v,g in pairs], [g for v,g in pairs])
        err = torch.cat(errors)
        if probe:
            assert float(err.mean()) < .20, ('GRPO replay', float(err.mean()))
        return dict(loss=float(torch.cat(losses).sum()/6), replay_mean_abs=float(err.mean()),
                    replay_max_abs=float(err.max()), prefix_tokens=cut, positions_checked=True,
                    suffix_microbatch=min(len(plan),self.replay_cap), prefix_images=count-1)


def _chunks_before(t, stop):
    assert not any(start < stop < end for start,end in t.image_spans)
    return 1 + sum(end <= stop for start,end in t.image_spans)


def _replay_plan(ts, probe=False):
    seen, plan = {}, []
    dup = 0
    active = valid = tokens = replayed = 0
    for t in ts:
        by_node = {}
        assert [id(a) for a in t.messages if 'logp' in a] == [id(a) for a in t.actions]
        for a in t.actions:
            start, ids = a['start'], a['ids']
            assert a['field'] in ON and start > t.start and len(ids) == len(a['logp']) > 0
            assert t.ids[start:start+len(ids)] == ids and a['seed'] is not None
            by_node.setdefault(a['node_id'], []).append(a)
        assert len(by_node) == 2
        local = []
        for node, actions in by_node.items():
            fields = [a['field'] for a in actions]
            assert fields in (['G'], ['question','timestamp'], ['B'])
            key = tuple(map(id,actions))
            if node in seen:
                assert seen[node] == key, 'node ID collision across different sampled actions'
                dup += 1
                continue
            seen[node] = key
            adv = actions[0]['advantage']
            assert all(a['advantage'] == adv for a in actions)
            assert adv is None or math.isfinite(adv)
            n = sum(len(a['ids']) for a in actions)
            if adv is not None:
                valid += 1
            if adv:
                tokens += n
                active += 1
            if adv or probe:
                local.append(actions)
                replayed += n
        if local:
            plan.append((t,local))
    assert len(seen) == 6 and dup == 2
    return plan, dict(loss=0., nodes=len(seen), parent_copies_skipped=dup,
                      valid_nodes=valid, masked_nodes=len(seen)-valid, tied_nodes=valid-active,
                      active_nodes=active, signal_tokens=tokens, replay_tokens=replayed,
                      empty_signal=not active, mask_checked=True, positions_checked=False,
                      replay_mean_abs=None, replay_max_abs=None)
