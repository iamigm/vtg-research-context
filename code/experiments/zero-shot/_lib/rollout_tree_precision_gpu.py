"""Fixed-prefix, one-prefill FP32 probability recovery for the rollout tree.

The original BF16 decoder, including its scalar-compatible reductions, is
shared with rollout_tree_gpu. Only a batch of vocabulary logits is live.
The session can be used for ordinary frontier expansion immediately after
replay; ancestors cached here stay available to Session.predict.
"""
from __future__ import annotations

import math
from collections import defaultdict

from rollout_tree_gpu import Engine, Session, PAGE, _elapsed, _event, torch
from rollout_tree import MIN_P

__all__ = ["Engine", "replay", "replay_historical"]


def _plan(paths):
    """Schedule each distinct KV ancestor once, even across target batches."""
    requested = set(map(tuple, paths))
    needed = set()
    by_depth = defaultdict(list)
    for path in requested:
        while path and path not in needed:
            needed.add(path)
            by_depth[len(path)].append(path)
            path = path[:-1]
    return requested, by_depth, len(needed)


def _probabilities(logits, paths, edges):
    """One full-vocabulary FP32 denominator per row; gather old edges by ID."""
    old = [tuple(edges.get(path, ())) for path in paths]
    width = max(map(len, old))
    selected = None
    if width:
        selected = torch.tensor([row + (0,) * (width - len(row)) for row in old],
                                dtype=torch.long, device=logits.device)
    probs = logits.float().softmax(-1)
    values, ids = probs.topk(30, dim=-1, sorted=True)
    if width:
        values = torch.cat((values, probs.gather(1, selected)), dim=1)
    # Transfer only requested probabilities and a small top list. The
    # unrounded, native denominator is unchanged for ties and low-probability
    # expanded edges alike.
    return old, ids.tolist(), values.tolist()


def _unpack(paths, old, ids, values):
    for path, previous, top, row in zip(paths, old, ids, values):
        if not math.isfinite(row[0]):
            raise FloatingPointError(f"Nonfinite probability at prefix {path}")
        results = {i: p for i, p in zip(top, row) if p >= MIN_P}
        results.update(zip(previous, row[30:]))
        yield path, results


@torch.inference_mode()
def _run_batch(session, paths, chains, depth, requested, edges):
    started = _event()
    if depth:
        logits = session._forward(paths, chains, range(len(paths)), depth, requested)
    else:
        logits = session.root[None]
    result = _probabilities(logits, paths, edges) if requested else None
    session.decode_seconds += _elapsed(started)
    return result


def replay(session: Session, paths, edges):
    """Yield (token_id_prefix, {token_id: fp32_probability}) in depth order.

    'paths' contains the exact prefixes needing distributions (optional root
    included). 'edges' maps these paths to token IDs that must be retained,
    even if outside the current top 30 or below 1e-5. New top-30 tokens with
    p >= 1e-5 are also returned. No GT or scoring inputs are accepted.
    """
    requested, by_depth, count = _plan(paths)
    if max(by_depth, default=0) > session.max_depth:
        raise ValueError("Replay exceeds the remaining Qwen context")
    if len(session.prefixes) + count > session.capacity:
        # One pilot tree has at most 32,768 expanded nodes. Fail explicitly
        # on a smaller-than-required KV bank instead of silently recomputing.
        if count > session.capacity:
            raise torch.cuda.OutOfMemoryError(f"Need {count} KV slots, have {session.capacity}")
        session.prefixes.clear()
        session.resets += 1

    if () in requested:
        result = _run_batch(session, [()], None, 0, True, edges)
        yield from _unpack([()], *result)
    chains = {(): ()}
    for depth in sorted(by_depth):
        with torch.inference_mode():
            session._layout(math.ceil((session.offset + depth) / PAGE))
        kv_only, targets = [], []
        for path in sorted(by_depth[depth]):
            parent = chains[path[:-1]]
            edge = (parent[-1] if parent else -1, path[-1])
            slot = session.prefixes.get(edge)
            if slot is None:
                slot = session.prefixes[edge] = len(session.prefixes)
                if path not in requested:
                    kv_only.append(path)
            chains[path] = parent + (slot,)
            if path in requested:
                targets.append(path)
        size = session.tables.shape[0]
        for group, need in ((kv_only, False), (targets, True)):
            for i in range(0, len(group), size):
                batch = group[i:i + size]
                result = _run_batch(session, batch, [chains[p] for p in batch], depth, need, edges)
                if need:
                    yield from _unpack(batch, *result)


def _historical_batches(tree, edges, codec, capacity):
    """Rebuild the original expansion order from the untouched compact tree.

    The historical four-digit probabilities drive the heap and stop tests.
    Neither the supplied tree nor its distributions are modified.
    """
    from rollout_tree import LIMIT, Scan, count_nodes, probability
    from rollout_tree_expand import choose

    if capacity < 1:
        raise ValueError("Original batch capacity must be positive")
    merged, targets = {}, {}
    stack = [((), tree, merged)]
    while stack:
        path, original, dest = stack.pop()
        for label, edge in original.items():
            p = probability(edge)
            dest[label] = p
            if isinstance(edge, list):
                prefix = path + (codec.ids[label],)
                branch = {}
                if prefix in edges:
                    targets[prefix] = branch
                else:
                    dest[label] = [p, branch]
                stack.append((prefix, edge[1], branch))

    if targets.keys() != edges.keys():
        raise ValueError("Historical replay prefix inventory changed")
    remaining = LIMIT - count_nodes(merged)
    scan = Scan(merged, search=True)
    while not scan.done() and remaining and scan.heap:
        chosen = choose(scan, min(capacity, remaining))
        by_depth = defaultdict(list)
        ordered = []
        for item in chosen:
            path = tuple(map(codec.ids.__getitem__, item[1]))
            if path not in targets:
                raise ValueError(f"Original search would not expand this path: {path}")
            ordered.append((item, path))
            by_depth[len(path)].append(path)
        yield from by_depth.values()
        for item, path in ordered:
            scan.expand(item, targets.pop(path))
        remaining -= len(chosen)
    if targets:
        raise ValueError(f"Unrecovered historical prefixes: {len(targets)}")


@torch.inference_mode()
def _historical_batch(session, batch, edges):
    started = _event()
    result = _probabilities(session._logits(batch), batch, edges)
    session.decode_seconds += _elapsed(started)
    return result


def replay_historical(session: Session, tree, edges, codec, capacity):
    """Recover original BF16 batch shapes, reusing the existing prefill.

    'tree' is the unchanged four-significant-digit tree. Use the batch
    capacity recorded by the original expansion, even when this process is
    configured for a different normal expansion size.
    """
    if session.prefixes:
        session.prefixes.clear()
        session.resets += 1
    for batch in _historical_batches(tree, edges, codec, int(capacity)):
        if len(batch) > session.batch_size:
            raise torch.cuda.OutOfMemoryError(
                f"Original {len(batch)}-row batch exceeds current capacity {session.batch_size}")
        result = _historical_batch(session, batch, edges)
        yield from _unpack(batch, *result)
