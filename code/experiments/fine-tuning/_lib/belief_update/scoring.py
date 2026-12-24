"""Frozen training-only probes, all branched off an immutable pre-G history.

No probe writes tokens, video features or cache entries back to the policy.
Only the independent visual entailment check consumes a fresh 8 FPS video.
"""
from __future__ import annotations

from bisect import bisect_left
from contextlib import contextmanager
from decimal import Decimal
from functools import lru_cache
import math
import re

import torch
from transformers.cache_utils import DynamicCache

import inputs
from free_single_grid.policy import ANSWER, USER, END, axis, encode, pad, positions
from proposal_guided_image_reasoning import branch, proposals
from provenance import digest
from voi.answers import gpu
from voi.video import Video
from . import rewards

Q_PROMPT = """Assume the actual event described by the original query occurs in {start} - {end} seconds.
Under that assumption, which interpretation of the same visual issue fits better?
Common premise: {C}
Unresolved issue: {U}
A. {H1}
B. {H2}
Output only A or B."""
L_PROMPT = """Assume this common premise and interpretation hold.
Premise: {C}
Unresolved issue: {U}
Interpretation: {hypothesis}
Predict how a viewer of one frame at {time} seconds would answer this question: {question}
A. Yes
B. No
C. Cannot determine from that image
Output only A, B or C."""
PREMISE = """Judge this single factual claim from the video alone: {C}
A. Visually supported
B. Visually refuted
C. Insufficient evidence
Output only A, B or C."""
INTERPRETATION = """Which single statement is supported by this video?
A. {H1}
B. {H2}
C. Neither statement fits the video
D. Insufficient evidence, ambiguity, or both statements fit
Output only A, B, C or D."""
PROMPTS = dict(q=Q_PROMPT, likelihood=L_PROMPT, premise=PREMISE, interpretation=INTERPRETATION)


def dense_frames(plan):
    """Nearest source PTS to a centered 8 Hz clock, complete 2-frame blocks only."""
    end, rate, ticks = (plan[k] for k in ('end_units', 'units_per_second', 'pts_units'))
    n = 2 * (4 * end // rate)
    scaled = [16 * x for x in ticks]
    ids, targets = [], []
    for k in range(n):
        goal = 8 * end + (2 * k + 1 - n) * rate
        ptr = bisect_left(scaled, goal)
        idx = min((i for i in (ptr-1, ptr) if 0 <= i < len(ticks)),
                  key=lambda i: (abs(scaled[i] - goal), i))
        ids.append(idx)
        targets.append(goal / (16 * rate))
    if n < 2 or ids != sorted(set(ids)):
        raise ValueError('8 FPS source clock cannot furnish distinct frames')
    return dict(frame_ids=ids, rgb_ids=ids, targets=targets,
                source_pts=[ticks[i] / rate for i in ids],
                centers=[(ticks[i] + ticks[j]) / (2 * rate) for i, j in inputs._pairs(ids)])


def prepare8(vid):
    """CPU prefetch. Only video identity and the measured source clock enter here."""
    p, proc = vid.plan, vid.processor
    row = dense_frames(p)
    sample = {k: p[k] for k in ('sample_key', 'video_id', 'video_path', 'source_sha256')}
    # prepare_video checks the original source hash, PTS and bicubic resizing.
    # Its regular grounding prompt is discarded and never reaches the model.
    raw = inputs.prepare_video(dict(sample, query=''), dict(p, conditions={'U': row}), proc, 'U')
    dense = Video.__new__(Video)
    dense.processor = proc
    dense.plan = p
    dense._video = raw
    text = proc.apply_chat_template(
        [dict(role='user', content=[dict(type='video', video=sample['video_path'])])],
        tokenize=False, add_generation_prompt=True)
    assert text.endswith(ANSWER)
    # Independent context ends at the last visual token boundary, without a query.
    text = text[:-len(ANSWER)]
    assert text.endswith('<|vision_end|>') and text.count('<|video_pad|>') == 1
    x, meta = dense._build(row, text, {})
    meta.update(row, target_fps=8, actual_fps=len(row['frame_ids'])/p['D'],
                source_fps=p['source_fps'], duration=p['D'], hw=p['hw'],
                source_sha256=p['source_sha256'], frames=len(row['frame_ids']),
                temporal_patch_size=2, padding_frames=0, query_included=False,
                uses_gt=False, history_included=False, candidates_included=False)
    return x, meta


@lru_cache(maxsize=4)
def choice_tokens(tok):
    """Verify the exact token boundary for both spellings at Qwen's assistant header."""
    layouts = {}
    for gap in ('', ' '):
        ids = []
        for code in 'ABCD':
            text = gap + code
            seq = encode(tok, text)
            assert len(seq) == 1 and tok.decode(seq) == text
            assert encode(tok, ANSWER + text) == encode(tok, ANSWER) + seq
            ids.append(seq[0])
        layouts['space' if gap else 'direct'] = ids
    assert len(set(layouts['direct'] + layouts['space'])) == 8
    return layouts


class Prior(dict):
    """Only JSON data are visible to serialization. The KV handle is short-lived."""
    prefix = None


class Prefix:
    def __init__(self, cache, pos, length):
        self.cache, self.pos, self.length = cache, pos, length
        assert cache.get_seq_length() == length

    def fork(self, n=1):
        # DynamicLayer appends by concatenation to a new tensor, never in-place.
        return DynamicCache([(k.expand(n, -1, -1, -1), v.expand(n, -1, -1, -1))
                             for k, v in self.cache.to_legacy_cache()])


@contextmanager
def frozen(owner, t):
    before = (len(t.chunks), digest(t.ids))
    model = owner.engine.model
    saved = model.model.rope_deltas
    try:
        with torch.no_grad(), owner.grounder():
            assert owner.off and not model.training and not any(p.requires_grad for p in model.parameters())
            yield owner.engine
    finally:
        model.model.rope_deltas = saved
        assert not owner.off and before == (len(t.chunks), digest(t.ids)), 'scorer changed policy history'


def _prefix(model, ids, live, vis, rope):
    assert len(ids) == 1 and bool(live.all())
    o = model.model(**gpu(dict(input_ids=ids, attention_mask=live,
                              position_ids=axis(rope, live), **vis)), use_cache=True)
    return Prefix(o.past_key_values, int(rope.max()) + 1, ids.size(1))


def _suffix(engine, prefix, seqs):
    """Length-bucketed text batch after the frozen, unpadded common KV."""
    text, live, _ = pad(seqs, engine.tok.pad_token_id)
    n = len(seqs)
    mask = torch.cat([live.new_ones((n, prefix.length)), live], 1)
    pos = (live.cumsum(1) + prefix.pos - 1).masked_fill(live == 0, 1)
    out = engine.model.model.language_model(input_ids=text.cuda(), attention_mask=mask.cuda(),
                                            position_ids=pos.cuda(), past_key_values=prefix.fork(n),
                                            use_cache=True)
    assert prefix.cache.get_seq_length() == prefix.length
    return out


def _batched(items, func, stats, limit=18):
    """Recover OOM by reducing the scoring batch alone, never altering support."""
    order = sorted(range(len(items)), key=lambda i: len(items[i]))
    results = [None] * len(order)
    k = 0
    while k < len(order):
        indices = order[k:k+limit]
        try:
            batch = func([items[i] for i in indices])
        except torch.cuda.OutOfMemoryError:
            if len(indices) <= 1:
                raise
            stats['oom_retries'] += 1
            limit = max(1, len(indices)//2)
            continue
        stats['microbatches'].append(len(indices))
        for i, result in zip(indices, batch, strict=True):
            results[i] = result
        k += len(indices)
    return results


def _choices(engine, prefix, prompts, widths, stats, independent=False):
    # Generation starts immediately after the assistant newline, so score A/B/...
    # with no inserted leading blank. Neither the alternate spelling nor an
    # independently normalized visual distribution is added to these logits.
    ids = choice_tokens(engine.tok)['direct']
    seqs = [encode(engine.tok, ('' if independent else USER) + text + ANSWER) for text in prompts]
    def score(batch):
        h = _suffix(engine, prefix, batch).last_hidden_state[:, -1]
        return engine.model.lm_head(h)[:, ids].float().cpu().tolist()
    rows = _batched(seqs, score, stats)
    out = []
    for logits, width in zip(rows, widths, strict=True):
        z = torch.tensor(logits[:width], dtype=torch.float32)
        if not torch.isfinite(z).all():
            out.append(None)
            continue
        out.append(dict(logits=z.tolist(), probs=z.softmax(-1).tolist(),
                        choice='ABCD'[int(z.argmax())], tied=int((z == z.max()).sum()) > 1))
    return out


def _greedy(engine, history, prompt):
    seq = encode(engine.tok, USER) + encode(engine.tok, prompt + ANSWER)
    out = _suffix(engine, history, [seq])
    start = Prefix(out.past_key_values, history.pos + len(seq), history.length + len(seq))
    cache = start.fork()
    z = engine.model.lm_head(out.last_hidden_state[:, -1]).float()
    ids, logits = [], []
    for j in range(branch.LIMIT):
        token = int(z.argmax())
        ids.append(token)
        logits.append(z[0])
        if token in engine.eos or len(ids) == branch.LIMIT:
            break
        out = engine.model.model.language_model(input_ids=z.new_tensor([[token]], dtype=torch.long),
                position_ids=z.new_tensor([[start.pos + j]], dtype=torch.long),
                past_key_values=cache, use_cache=True)
        z = engine.model.lm_head(out.last_hidden_state[:, -1]).float()
    z = torch.stack(logits)
    if not torch.isfinite(z).all():
        raise rewards.Unsupported('nonfinite_candidate_logits')
    initial = branch.greedy_trace(engine, ids, z)
    alts, greedy_mass, error = branch.candidates_for(engine, initial, z)
    return start, cache, z[0], initial, alts, greedy_mass, error


def _number(x):
    return format(Decimal(str(float(x))), 'f')


def canonical(interval):
    a, b = map(_number, interval)
    return f'The event happens in {a} - {b} seconds.'


def _teacher(engine, start, first, intervals, stats):
    eos = engine.tok.convert_tokens_to_ids(END)
    assert eos in engine.eos
    labels = [encode(engine.tok, canonical(iv)) + [eos] for iv in intervals]
    def score(batch):
        out = _suffix(engine, start, [seq[:-1] for seq in batch])
        # Every target, including the first token and EOS, is scored under the raw vocabulary.
        rest = torch.cat([row[-(len(seq)-1):] for row, seq in zip(out.last_hidden_state, batch)])
        z = engine.model.lm_head(rest).float()
        target = torch.tensor([v for seq in batch for v in seq[1:]], device=z.device)
        lp = z.log_softmax(-1).gather(1, target[:, None]).flatten()
        parts = lp.split([len(seq)-1 for seq in batch])
        first_lp = first.float().log_softmax(-1)
        sums = torch.stack([first_lp[seq[0]] + part.sum() for seq, part in zip(batch, parts)])
        return sums.tolist()
    sums = _batched(labels, score, stats)
    logp = torch.tensor(sums, dtype=torch.float64)
    if not torch.isfinite(logp).all():
        raise rewards.Unsupported('nonfinite_teacher')
    return dict(teacher_ids=labels, logp=sums, p0=logp.softmax(0).tolist(),
                mass=float(logp.exp().sum()), log_mass=float(logp.logsumexp(0)),
                eos_id=eos, teacher_forcing=True, includes_eos=True)


def _unique(rows, duration):
    intervals, rejected = [], []
    for r in rows:
        iv, why = r['interval'], r['failure']
        if not why and (iv is None or not (0 <= iv[0] < iv[1] <= duration)):
            why = 'outside_video'
        if not why and iv in intervals:
            why = 'duplicate'
        if why:
            rejected.append(dict(id=r.get('id', 'greedy'), reason=why))
        else:
            intervals.append(iv)
    return intervals, rejected


def candidates(model, t, prompt, seed=42, probe=False):
    """Exactly one support and prior per actual branch point, fixed before G."""
    c = Prior(intervals=[], p0=[], mass=None, reason=None, prompt=prompt,
              history_sha256=digest(t.ids), history_tokens=len(t.ids), seed=seed,
              microbatches=[], oom_retries=0, choice_tokens=choice_tokens(t.tok))
    with frozen(model, t) as e:
        try:
            c.prefix = _prefix(e.model, *t.full(e.model))
            start, cache, first, initial, alts, greedy_mass, error = _greedy(e, c.prefix, prompt)
            key = f"{t.vid.plan['sample_key']}:{seed}:{c['history_sha256']}"
            chosen = proposals.choose(key, alts, 8)
            selected = {item['id'] for item in chosen['selected']}
            choices = [item for item in alts if item['id'] in selected]
            # The existing first-divergence decoder expects an unpadded source cache
            # and reads one scalar M-RoPE delta. Restore the outer value in frozen().
            e.model.model.rope_deltas = first.new_tensor([[start.pos - start.length]], dtype=torch.long)
            alternatives, counters = branch.continuations(
                e, cache, start.length, key, initial, choices, 8)
            rows = [initial, *(alternatives[b['id']] for b in choices)]
            support, rejected = _unique(rows, t.vid.plan['D'])
            c.update(intervals=support, unsupported=error, greedy_mass=greedy_mass,
                     selected=chosen, generation=counters, rejected=rejected,
                     outputs=[{k: r[k] for k in ('id', 'ids', 'answer', 'interval', 'failure', 'seed')
                               if k in r} for r in rows])
            assert len(rows) <= 9 and len(support) == len(set(map(tuple, support)))
            if support:
                c.update(_teacher(e, start, first, support, c))
            if len(support) < 2 or sum(p > 0 for p in c['p0']) < 2:
                c['reason'] = 'insufficient_candidates'
            if probe and support:
                # Unshared replay verifies the alignment including the EOS label.
                ids, _, vis, _ = t.full(e.model)
                seq = encode(e.tok, USER) + encode(e.tok, prompt + ANSWER)
                y = c['teacher_ids'][0]
                x = torch.tensor([ids[0].tolist() + seq + y[:-1]])
                m = torch.ones_like(x)
                rp = positions(e.model, x, m, vis)
                ref = e.model(**gpu(dict(input_ids=x, attention_mask=m,
                              position_ids=axis(rp, m), **vis)), use_cache=False, logits_to_keep=len(y))
                lp = ref.logits[0].float().log_softmax(-1)
                target = torch.tensor(y, device=lp.device)
                total = float(lp.gather(1, target[:, None]).sum())
                err = abs(total-c['logp'][0])/len(y)
                assert err < .2, ('teacher alignment', err)
                c['teacher_check'] = dict(full_sum=total, mean_abs_sum_error=err, eos=True)
        except rewards.Unsupported as ex:
            c.update(reason=str(ex), p0=[], mass=None)
        c['prior_sha256'] = digest([c['intervals'], c['p0']])
    return c


def _key(text):
    return re.sub(r'\s+', ' ', str(text or '')).strip(' .?!').casefold()


def _check(c, t):
    assert c['prior_sha256'] == digest([c['intervals'], c['p0']])
    assert c['history_sha256'] == digest(t.ids)
    if c['reason'] is None:
        assert c.prefix is not None and c.prefix.length == len(t.ids)


def _visual_gate(e, vid, gs, c):
    pending = getattr(vid, 'pending_8fps', None)
    x, meta = pending.result() if pending is not None else prepare8(vid)
    if pending is not None:
        del vid.pending_8fps
    c['verification_input'] = meta
    vis = {k: x[k] for k in ('pixel_values_videos', 'video_grid_thw')}
    assert vis['pixel_values_videos'].is_floating_point()  # never address the 2 FPS policy bank
    ids, mask = x['input_ids'], x['attention_mask']
    prefix = _prefix(e.model, ids, mask, vis, positions(e.model, ids, mask, vis))
    # Distinct suffixes. The premise judge has no access to the hypotheses.
    prompts = [item for g in gs for item in (
        PREMISE.format(C=g['C']), INTERPRETATION.format(H1=g['H1'], H2=g['H2']))]
    rows = _choices(e, prefix, prompts, [3, 4] * len(gs), c, independent=True)
    out = []
    for a, b in zip(rows[::2], rows[1::2], strict=True):
        if a is None or b is None:
            out.append(None)
            continue
        premise = 'unclear' if a['tied'] else dict(A='supported', B='refuted', C='unclear')[a['choice']]
        interpretation = 'unclear' if b['tied'] else dict(A='H1', B='H2', C='neither', D='unclear')[b['choice']]
        out.append(dict(premise=premise, interpretation=interpretation,
                        premise_scores=a, interpretation_scores=b))
    return out


def hypotheses(model, t, candidates, gs, probe=False):
    """One conditional q per (G,y), pinned to one common candidate prior."""
    c = candidates
    _check(c, t)
    hs = [dict(reward=None, evpi=None, jsd=None, reason=c['reason'],
               prior_sha256=c['prior_sha256']) for g in gs]
    if c['reason']:
        return hs
    valid = []
    duplicate = {}
    for i, g in enumerate(gs):
        if not all(_key(g.get(k)) for k in ('C', 'U', 'H1', 'H2')):
            hs[i]['reason'] = 'missing_hypothesis'
        elif _key(g['H1']) == _key(g['H2']):
            hs[i]['reason'] = 'identical_hypotheses'
        else:
            key = (_key(g['C']), _key(g['U']), *sorted((_key(g['H1']), _key(g['H2']))))
            ref = duplicate.setdefault(key, i)
            if ref != i:
                hs[i]['duplicate_of'] = ref
            else:
                valid.append(i)
    if not valid:
        return hs
    with frozen(model, t) as e:
        n = len(c['intervals'])
        prompts = [Q_PROMPT.format(start=_number(a), end=_number(b),
                                   **{k: gs[i][k] for k in ('C', 'U', 'H1', 'H2')})
                   for i in valid for a, b in c['intervals']]
        qrows = _choices(e, c.prefix, prompts, [2] * len(prompts), c)
        gates = _visual_gate(e, t.vid, [gs[i] for i in valid], c)
        for j, (i, gate) in enumerate(zip(valid, gates, strict=True)):
            rows = qrows[j*n:(j+1)*n]
            h = hs[i]
            h['gate'] = gate
            if any(v is None for v in rows):
                h['reason'] = 'nonfinite_q'
                continue
            q = [v['probs'] for v in rows]
            h.update(q=q, q_logits=[v['logits'] for v in rows])
            try:
                h.update(rewards.belief(c['intervals'], c['p0'], q))
                if gate is None:
                    h['reason'] = 'nonfinite_gate'
                else:
                    h['reward'], h['reason'] = rewards.gate(gate['premise'], gate['interpretation'], h['evpi'])
            except rewards.Unsupported as ex:
                h['reason'] = str(ex)
        for i, h in enumerate(hs):
            if 'duplicate_of' not in h:
                continue
            ref = h['duplicate_of']
            h.update(hs[ref])
            if _key(gs[i]['H1']) != _key(gs[ref]['H1']):
                for key in ('q', 'q_logits', 'joint'):
                    if key in h:
                        h[key] = [row[::-1] for row in h[key]]
                if 'p_h' in h:
                    h['p_h'] = h['p_h'][::-1]
                if h.get('gate'):
                    which = h['gate']['interpretation']
                    h['gate'] = dict(h['gate'], interpretation={'H1':'H2', 'H2':'H1'}.get(which, which))
            # Identical siblings retain an identical score and center to zero.
            # No extra reward is computed, even if H1 and H2 are swapped.
    return hs


def actions(model, t, candidates, gs, hs, aa, probe=False):
    """Score hypothetical answers before any image acquisition. No gate or label is read."""
    c = candidates
    _check(c, t)
    assert len(hs) == len(gs)
    out = [dict(reward=None, eig=None, reason=c['reason']) for _ in aa]
    requests, prompts, seen = [], [], {}
    try:
        if c['reason']:
            return out
        for i, a in enumerate(aa):
            k, seconds = a['g_index'], a['seconds']
            g, h = gs[k], hs[k]
            if 'joint' not in h:
                out[i]['reason'] = 'missing_joint'
                continue
            if not _key(a['question']) or seconds is None or not math.isfinite(seconds) or not 0 <= seconds <= t.vid.plan['D']:
                out[i]['reason'] = 'invalid_action'
                continue
            key = (h.get('duplicate_of', k), _key(a['question']), seconds)
            ref = seen.setdefault(key, i)
            if ref != i:
                out[i].update(duplicate_of=ref)
                continue
            requests.append(i)
            prompts.extend(L_PROMPT.format(C=g['C'], U=g['U'], hypothesis=g[hyp],
                                          time=_number(seconds), question=a['question'])
                           for hyp in ('H1', 'H2'))
        if not requests:
            return out
        with frozen(model, t) as e:
            rows = _choices(e, c.prefix, prompts, [3] * len(prompts), c)
            for j, i in enumerate(requests):
                a = aa[i]
                scores = rows[j*2:j*2+2]
                if any(s is None for s in scores):
                    out[i]['reason'] = 'nonfinite_likelihood'
                    continue
                l = [s['probs'] for s in scores]
                try:
                    info = rewards.observation(hs[a['g_index']]['joint'], l)
                    out[i].update(**info, likelihood=l, logits=[s['logits'] for s in scores],
                                  reward=info['eig'], before_image=True)
                except rewards.Unsupported as ex:
                    out[i]['reason'] = str(ex)
        for r in out:
            if 'duplicate_of' in r:
                ref = out[r['duplicate_of']]
                r.update(reward=ref['reward'], eig=ref['eig'], reason=ref['reason'], before_image=True)
        return out
    finally:
        c.prefix = None
