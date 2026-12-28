"""Autoregressive tenth-second requests with shared Qwen3-VL prompt KV.

The distribution has support on all width-padded integers 0..floor(10 D)
at each of K request positions. Commas are forced, so their logprob is zero.
No GT, previous observations' quality, sorting or deduplication enter the mask.
"""
import math
from functools import lru_cache

import torch
from torch.nn import functional as F


def grammar(duration):
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("duration must be finite and positive")
    last = math.floor(10 * duration)
    return len(str(last)), last


@lru_cache(maxsize=4)
def _tokens(tok):
    chars = '0123456789,'
    ids = [tok.encode(c, add_special_tokens=False) for c in chars]
    if any(len(v) != 1 for v in ids) or len({v[0] for v in ids}) != len(chars):
        raise ValueError('Expected Qwen tokenizer with single-token digits and commas')
    if tok.encode('005,123', add_special_tokens=False) != [ids[int(c) if c!=',' else 10][0] for c in '005,123']:
        raise ValueError('Unexpected digit tokenization')
    return tuple(v[0] for v in ids)


def _prefill(model, x, batch, digit_ids):
    if model.training or x['input_ids'].shape[0] != 1 or not x['attention_mask'].all():
        raise ValueError("Expected one unpadded policy input, dropout disabled, model.eval()")
    if 'position_ids' in x or 'past_key_values' in x:
        raise ValueError("The model must compute fresh multimodal RoPE positions")
    # Only digit columns participate in the constrained distribution. Using the
    # corresponding rows of the original LM head saves the full vocabulary GEMM.
    if model.lm_head.bias is not None:
        raise ValueError('Expected Qwen3-VL bias-free language head')
    head = model.lm_head.weight.index_select(0, digit_ids)
    pre = model.model(**x, use_cache=True, return_dict=True)
    cache = pre.past_key_values
    if cache is None or pre.rope_deltas is None:
        raise ValueError('Missing multimodal prefix or rotary offset')
    if batch != 1:
        # DynamicCache uses differentiable repeat_interleave. No detach: all
        # four suffixes propagate gradients into the *same* visual/text prefix.
        cache.batch_repeat_interleave(batch)
    first = F.linear(pre.last_hidden_state[:, -1], head).float().expand(batch,-1)
    return first, cache, pre.rope_deltas, head


def _continuation(model, ids, cache, positions, delta):
    # The suffix is text only. These are exactly the positions used in the
    # Qwen3-VL autoregressive forward after the multimodal prompt.
    pos = (positions[None,:] + delta).expand(ids.shape[0],-1)
    out = model.model.language_model(input_ids=ids, past_key_values=cache, use_cache=True,
                                     cache_position=positions, position_ids=pos,
                                     return_dict=True)
    return out.last_hidden_state


def _log_distribution(logits, prefix, limit, digits):
    # The least possible completion of prefix+d is 10**remaining * (10*prefix+d).
    # 'limit' is floor(max_tick / 10**remaining), not a rounded bound.
    allowed = prefix[...,None] * 10 + digits <= limit
    return logits.float().masked_fill(~allowed, -torch.inf).log_softmax(-1)


@torch.inference_mode()
def sample(model, tok, x, duration, k, *, seed, greedy=False):
    """One greedy or four independent on-policy lists. Tick order is retained."""
    if k < 1:
        raise ValueError('Empty request list')
    width, last = grammar(duration)
    n = x['input_ids'].shape[1]
    batch = 1 if greedy else 4
    device = x['input_ids'].device
    tokens = _tokens(tok)
    token_ids = torch.tensor(tokens, device=device)
    digits = torch.arange(10, device=device)
    generator = torch.Generator(device=device).manual_seed(int(seed))
    # Independent Gumbel-max draws avoid per-token host synchronizations.
    noise = None if greedy else -torch.empty(
        k*width,batch,10,device=device,dtype=torch.float32
    ).exponential_(generator=generator).log()
    offsets = torch.arange(n, n+k*(width+1), device=device)
    comma = token_ids[10:].expand(batch,1)
    logits,cache,delta,head = _prefill(model,x,batch,token_ids[:10])
    choices, raw, picked = [], [], []
    offset = 0
    for i in range(k):
        prefix = torch.zeros(batch,device=device,dtype=torch.long)
        for j in range(width):
            limit = last // (10**(width-j-1))
            lp = _log_distribution(logits, prefix, limit, digits)
            d = (lp if greedy else lp+noise[i*width+j]).argmax(-1)
            prefix = prefix*10+d
            raw.append(logits)
            choices.append(d)
            picked.append(lp.gather(1,d[:,None])[:,0])
            if i==k-1 and j==width-1:
                break
            ids = token_ids.index_select(0,d)[:,None]
            if j==width-1:
                # A deterministic comma does not need its own decode step.
                ids = torch.cat((ids,comma),dim=1)
            pos = offsets[offset:offset+ids.shape[1]]
            suffix = _continuation(model,ids,cache,pos,delta)
            logits = F.linear(suffix[:,-1],head).float()
            offset += ids.shape[1]
    if offset != k*(width+1)-2:
        raise AssertionError('shifted request suffix')
    del cache
    choices = torch.stack(choices,1).tolist()
    raw = torch.stack(raw,1).tolist()
    picked = torch.stack(picked,1).tolist()
    rows = []
    for ds, scores, probs in zip(choices,raw,picked):
        ticks = [int(''.join(map(str,ds[i:i+width]))) for i in range(0,k*width,width)]
        text = ','.join(f'{t:0{width}d}' for t in ticks)
        ids = [tokens[10 if c==',' else int(c)] for c in text]
        token_logp = [0. if c==',' else probs[j-j//(width+1)] for j,c in enumerate(text)]
        if not all(0 <= t <= last for t in ticks) or not math.isfinite(sum(probs)):
            raise FloatingPointError('Invalid sampled digits or logits')
        rows.append(dict(ticks=ticks,timestamps=[t/10 for t in ticks],ids=ids,text=text,
                         token_logp=token_logp,logp=math.fsum(probs),digit_logits=scores))
    return rows


def log_probs(model,tok,x,duration,k,rows):
    """Differentiable log π for sampled lists. Call before an optimizer update.

    BF16 incremental decode and batched replay can use different GEMM shapes.
    The straight-through logits have the *actual* sampling values, and their
    Jacobian flows through the differentiable replay of the same prompt and
    causal token prefixes. This produces no auxiliary loss or importance ratio.
    """
    width,last = grammar(duration)
    tokens = _tokens(tok)
    n = x['input_ids'].shape[1]
    device = x['input_ids'].device
    batch = len(rows)
    if not batch or k < 1:
        raise ValueError('Empty rollout')
    targets, limits, prefixes, offsets = [], [], [], []
    for r in rows:
        if len(r['ticks'])!=k or not all(0<=t<=last for t in r['ticks']):
            raise ValueError('Invalid timestamp count or range')
        text = ','.join(f'{t:0{width}d}' for t in r['ticks'])
        if r['text']!=text or r['ids']!=[tokens[10 if c==',' else int(c)] for c in text]:
            raise ValueError('Replayed timestamps and token IDs disagree')
        targets.append([int(c) for c in text if c!=','])
        prefixes.append([t//(10**j) for t in r['ticks'] for j in range(width,0,-1)])
    for i in range(k):
        for j in range(width):
            offsets.append(i*(width+1)+j)
            limits.append(last//(10**(width-j-1)))
    ids = torch.tensor([r['ids'][:-1] for r in rows],device=device,dtype=torch.long)
    targets = torch.tensor(targets,device=device)
    prefixes = torch.tensor(prefixes,device=device)
    limits = torch.tensor(limits,device=device)[None,:,None]
    digits = torch.arange(10,device=device)
    first,cache,delta,head = _prefill(model,x,batch,torch.tensor(tokens[:10],device=device))
    if ids.shape[1]:
        pos = torch.arange(n,n+ids.shape[1],device=device)
        hidden = _continuation(model,ids,cache,pos,delta)
        ix = torch.tensor([off-1 for off in offsets[1:]],device=device)
        replay = torch.cat((first[:,None,:],F.linear(hidden.index_select(1,ix),head).float()),dim=1)
    else:
        replay = first[:,None,:]
    actual = torch.tensor([r['digit_logits'] for r in rows],device=device,dtype=torch.float32)
    if replay.shape != actual.shape:
        raise ValueError('Policy trace and replay length mismatch')
    def chosen(z):
        return _log_distribution(z,prefixes,limits,digits).gather(-1,targets[...,None]).squeeze(-1)
    scored = chosen(actual+(replay-replay.detach()))
    sums = scored.sum(-1)
    with torch.no_grad():
        raw = chosen(replay)
        diagnostics = torch.stack((sums,raw.sum(-1),(raw-scored).abs().amax(-1)),dim=1).tolist()
        for r,(score,repeat,error) in zip(rows,diagnostics):
            if not math.isclose(score,r['logp'],rel_tol=2e-6,abs_tol=2e-5) or not math.isfinite(repeat):
                raise FloatingPointError('Sample and replay probabilities disagree')
            r['replay_logp']=repeat
            r['replay_max_abs']=error
    return sums
