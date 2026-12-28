"""Pointwise probe · why B's batched/reused calls differ from single/full calls.

Diagnostic only: nothing here is used by the main run. On the 6 smoke
queries it computes the same 384 B calls four ways (batched reuse, single-row
reuse, full prompt without reuse in BF16, full prompt in float32) and reads
each with two heads (BF16 logits as frozen in SPEC, and a float32 projection
of the same last hidden state).
"""
import sys, time, json
from pathlib import Path
from pointwise_probe_core import OUT, PUBLIC, CONFIG, PROBES, ANSWER_TOKEN_IDS, read, write, stamp, digest
sys.path.insert(0, str(OUT / 'code'))
import pointwise_probe_runtime as rt


def main():
    rows_all = read(PUBLIC)
    rows = []
    for dataset in ('charades-timelens', 'activitynet-timelens', 'qvhighlights-timelens'):
        rows += [r for r in rows_all if r['dataset'] == dataset][:2]
    engine = rt.load_model()
    torch = engine.torch
    model = engine.model
    captured = []
    model.lm_head.register_forward_pre_hook(lambda m, args: captured.append(args[0][:, -1].detach().float()))
    head = model.lm_head.weight.detach().float()
    yes, no = (torch.tensor(ANSWER_TOKEN_IDS[w], device='cuda') for w in ('yes', 'no'))

    def fine(hidden):
        """float32 projection of the BF16 last hidden state -> (p_yes list, top list)."""
        lp = torch.log_softmax((hidden @ head.T).double(), -1)
        return lp[:, yes].exp().sum(-1).tolist(), lp.argmax(-1).tolist()

    def take():
        h = torch.cat(captured); captured.clear()
        return h

    paths = {k: dict(p=[], top=[], p_fine=[], top_fine=[]) for k in ('batched_reuse', 'single_reuse', 'full_bf16')}
    keys, items = [], []
    for row in rows:
        item = rt.b_inputs(engine, row)
        items.append((row, item))
        n = PROBES
        state = rt.b_prefill(engine, item); captured.clear()
        # batched reuse, grouped exactly as the runtime does
        got = {}
        cap = min(n, rt.b_rows_limit(item))
        for length in sorted({len(s) for s in item['suffixes']}):
            group = [r for r in range(n) if len(item['suffixes'][r]) == length]
            for i in range(0, len(group), cap):
                chunk = group[i:i + cap]
                result, _ = rt.b_suffix(engine, item, state, chunk)
                pf, tf = fine(take())
                for j, r in enumerate(chunk):
                    got[r] = (result['p_yes'][j], result['top_token_id'][j], pf[j], tf[j])
        for r in range(n):
            for k, v in zip(('p', 'top', 'p_fine', 'top_fine'), got[r]):
                paths['batched_reuse'][k].append(v)
        for r in range(n):
            result, _ = rt.b_suffix(engine, item, state, [r])
            pf, tf = fine(take())
            for k, v in zip(('p', 'top', 'p_fine', 'top_fine'), (result['p_yes'][0], result['top_token_id'][0], pf[0], tf[0])):
                paths['single_reuse'][k].append(v)
        del state
        torch.cuda.empty_cache()
        for r in range(n):
            result, _ = rt.b_full(engine, item, r)
            pf, tf = fine(take())
            for k, v in zip(('p', 'top', 'p_fine', 'top_fine'), (result['p_yes'][0], result['top_token_id'][0], pf[0], tf[0])):
                paths['full_bf16'][k].append(v)
            keys.append((row['sample_key'], r + 1))
        print(stamp(), 'bf16 paths done', row['sample_key'], flush=True)
    write(OUT / 'validation/b_equality_diagnostic.json', summarize(paths, keys, rows, list(range(len(keys)))))
    # float32 reference: same weights (BF16 values) evaluated in float32 with the sdpa attention kernel
    del engine.model, model, head
    engine.model = None
    torch.cuda.empty_cache()
    from transformers import AutoModelForImageTextToText
    t0 = time.time()
    ref = AutoModelForImageTextToText.from_pretrained(rt.MODEL, local_files_only=True, dtype=torch.float32, attn_implementation='sdpa',
                                                      device_map={'': 'cuda:0'}).eval().requires_grad_(False)
    print(stamp(), 'float32 model loaded', round(time.time() - t0, 1), flush=True)
    paths['full_float32'] = dict(p=[None] * len(keys), top=[None] * len(keys))
    paths['full_float32']['p_fine'], paths['full_float32']['top_fine'] = paths['full_float32']['p'], paths['full_float32']['top']
    for q, (row, item) in enumerate(items):
        t = item['tensors']
        pixels, grid = t['pixel_values_videos'].cuda().float(), t['video_grid_thw'].cuda()
        step = 1 if item['prefix'] < 8000 else 8          # long inputs: every 8th probe, float32 is slow
        for r in range(0, PROBES, step):
            ids = torch.tensor([item['ids0'][:item['video_end']] + item['tails'][r]], device='cuda')
            with torch.inference_mode():
                out = ref(input_ids=ids, attention_mask=torch.ones_like(ids), pixel_values_videos=pixels, video_grid_thw=grid, use_cache=False, logits_to_keep=1)
                lp = torch.log_softmax(out.logits[:, -1].double(), -1)
            paths['full_float32']['p'][q * PROBES + r] = float(lp[0, yes].exp().sum())
            paths['full_float32']['top'][q * PROBES + r] = int(lp[0].argmax())
            del out
        print(stamp(), 'float32 done', row['sample_key'], 'step', step, flush=True)
        have = [i for i, v in enumerate(paths['full_float32']['p']) if v is not None]
        write(OUT / 'validation/b_equality_diagnostic.json', summarize(paths, keys, rows, have))
    report = read(OUT / 'validation/b_equality_diagnostic.json')
    for k, v in report['comparisons'].items():
        print(k, json.dumps(v), flush=True)
    print('readout_change', json.dumps(report['readout_change']), flush=True)


def summarize(paths, keys, rows, have):

    def pair(a, b, head_name):
        pk, tk = ('p', 'top') if head_name == 'bf16_logits' else ('p_fine', 'top_fine')
        use = have if 'full_float32' in (a, b) else range(len(keys))
        d = sorted(abs(paths[a][pk][i] - paths[b][pk][i]) for i in use)
        flips = sum(paths[a][tk][i] != paths[b][tk][i] for i in use)
        return dict(calls=len(d), max=d[-1], mean=sum(d) / len(d), median=d[len(d) // 2], p95=d[int(.95 * len(d))],
                    over_0_01=sum(v > .01 for v in d), top_token_differs=flips)
    names = list(paths)
    report = dict(purpose='diagnostic for the B equality gate; not used by the main run', config_hash=digest(CONFIG), timestamp=stamp(),
                  queries=[r['sample_key'] for r in rows], calls=len(keys), float32_calls=len(have) if 'full_float32' in paths else 0, comparisons={})
    for head_name in ('bf16_logits', 'float32_head'):
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                report['comparisons'][f'{head_name}: {a} vs {b}'] = pair(a, b, head_name)
    report['readout_change'] = {p: pair_same(paths[p]) for p in names if p != 'full_float32'}
    report['values'] = dict(keys=keys, **{f'{p}.{k}': v for p in names for k, v in paths[p].items() if not (p == 'full_float32' and k.endswith('fine'))})
    return report




def pair_same(path):
    """Same forward, BF16 logits vs float32 projection of its last hidden state."""
    d = sorted(abs(x - y) for x, y in zip(path['p'], path['p_fine']))
    return dict(max=d[-1], mean=sum(d) / len(d), over_0_01=sum(v > .01 for v in d), top_token_differs=sum(x != y for x, y in zip(path['top'], path['top_fine'])))


if __name__ == '__main__':
    main()
