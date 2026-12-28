"""Pointwise probe · revised equality criterion for batched computation (2026-12-29).

judge     apply the criterion to the stored diagnostic values (no GPU)
complete  after the main run: float32 reference for the B calls that were skipped
          and for C-single / C-grid on the same 6 smoke queries (GPU)

Criterion (per condition), against a float32 evaluation of the same weights:
  1. mean |p_yes - float32| of the batched path <= 1.5 x that of the single-call BF16 path
  2. calls whose top token differs between the batched and the single-call path <= 2%
  3. yes->no and no->yes changes between the two paths are not one-sided
"""
import sys, json, time
from pathlib import Path
from pointwise_probe_core import OUT, PUBLIC, CONFIG, CONDITIONS, PROBES, ANSWER_TOKEN_IDS, read, write, stamp, digest

CRITERION = dict(mean_error_ratio_max=1.5, top_token_change_max=0.02,
                 direction='not one-sided: with k changes, the two-sided binomial test of yes->no against no->yes (p=0.5) must not reject at 0.05; k=0 passes',
                 reference='float32 evaluation of the same weights, whole prompt, one call',
                 replaces='same top token and |delta p_yes| <= 0.01 (frozen in SPEC before the run)', decided='2026-12-29 by the user')
YES, NO = set(ANSWER_TOKEN_IDS['yes']), set(ANSWER_TOKEN_IDS['no'])
SOURCE = OUT / 'validation/b_equality_diagnostic.json'
EXTRA = OUT / 'validation/equality_float32_completion.json'


def binomial_two_sided(a, b):
    from math import comb
    n = a + b
    if n == 0:
        return 1.0
    p = [comb(n, k) / 2 ** n for k in range(n + 1)]
    return min(1.0, sum(v for v in p if v <= p[a] + 1e-15))


def compare(batched, single, reference, single_name):
    """Each argument: dict(p=[...], top=[...]); reference entries may be None."""
    idx = [i for i, v in enumerate(reference['p']) if v is not None]
    eb = [abs(batched['p'][i] - reference['p'][i]) for i in idx]
    es = [abs(single['p'][i] - reference['p'][i]) for i in idx]
    n = len(batched['top'])
    changed = [i for i in range(n) if batched['top'][i] != single['top'][i]]
    yn = sum(single['top'][i] in YES and batched['top'][i] in NO for i in changed)
    ny = sum(single['top'][i] in NO and batched['top'][i] in YES for i in changed)
    d = sorted(abs(batched['p'][i] - single['p'][i]) for i in range(n))
    mean_b, mean_s = sum(eb) / len(eb), sum(es) / len(es)
    ratio = mean_b / mean_s if mean_s > 0 else (1.0 if mean_b == 0 else float('inf'))
    pvalue = binomial_two_sided(yn, ny)
    checks = dict(mean_error_ratio=ratio <= CRITERION['mean_error_ratio_max'], top_token_change=len(changed) / n <= CRITERION['top_token_change_max'],
                  direction=pvalue >= 0.05)
    return dict(single_path=single_name, calls=n, float32_calls=len(idx), mean_error_batched=mean_b, mean_error_single=mean_s, mean_error_ratio=ratio,
                max_error_batched=max(eb), max_error_single=max(es),
                batched_vs_single=dict(max=d[-1], mean=sum(d) / n, p95=d[int(.95 * n)], over_0_01=sum(v > .01 for v in d)),
                top_token_changed=len(changed), top_token_changed_rate=len(changed) / n, yes_to_no=yn, no_to_yes=ny, direction_p_value=pvalue,
                checks=checks, passed=all(checks.values()))


def pair_summary(paths):
    """Per path pair: max, mean, p95, count over 0.01, top-token changes."""
    names = list(paths)
    out = {}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            idx = [k for k in range(len(paths[a]['p'])) if paths[a]['p'][k] is not None and paths[b]['p'][k] is not None]
            d = sorted(abs(paths[a]['p'][k] - paths[b]['p'][k]) for k in idx)
            out[f'{a} vs {b}'] = dict(calls=len(d), max=d[-1], mean=sum(d) / len(d), p95=d[int(.95 * len(d))], over_0_01=sum(v > .01 for v in d),
                                      top_token_differs=sum(paths[a]['top'][k] != paths[b]['top'][k] for k in idx))
    return out


def load_b():
    v = read(SOURCE)['values']
    paths = {p: dict(p=list(v[p + '.p']), top=list(v[p + '.top'])) for p in ('batched_reuse', 'single_reuse', 'full_bf16', 'full_float32')}
    if EXTRA.exists():
        extra = read(EXTRA).get('B', {})
        for i, p, t in zip(extra.get('index', []), extra.get('p', []), extra.get('top', [])):
            paths['full_float32']['p'][i], paths['full_float32']['top'][i] = p, t
    return v['keys'], paths


def judge():
    keys, b = load_b()
    result = dict(criterion=CRITERION, timestamp=stamp(), config_hash=digest(CONFIG), queries=sorted({k[0] for k in keys}), conditions={})
    b_checks = [compare(b['batched_reuse'], b[s], b['full_float32'], s) for s in ('full_bf16', 'single_reuse')]
    result['conditions']['B'] = dict(batched_path='batched suffixes on a reused prefix', comparisons=b_checks, pairs=pair_summary(b),
                                     passed=all(c['passed'] for c in b_checks),
                                     note='both readings of "single call" are checked: whole prompt in one call (full_bf16) and one row at a time on the reused prefix (single_reuse)')
    smoke = read(OUT / 'validation/gpu_smoke.json')
    extra = read(EXTRA) if EXTRA.exists() else {}
    for c in ('C-single', 'C-grid'):
        if c in extra:
            e = extra[c]
            paths = dict(batched=dict(p=e['batched_p'], top=e['batched_top']), single=dict(p=e['single_p'], top=e['single_top']), float32=dict(p=e['float32_p'], top=e['float32_top']))
            check = compare(paths['batched'], paths['single'], paths['float32'], 'single')
            result['conditions'][c] = dict(batched_path='64 calls of one query in one forward', comparisons=[check], pairs=pair_summary(paths), passed=check['passed'])
        else:
            worst = smoke['checks'][c]['worst_p_yes_difference']['batch_vs_single']
            flips = sum(m['top'][0] != m['top'][1] for m in smoke.get('mismatches', []) if m['check'].startswith(c + ' '))
            identical = worst == 0.0 and flips == 0
            result['conditions'][c] = dict(batched_path='64 calls of one query in one forward', calls=smoke['checks'][c]['calls'],
                                           batched_vs_single_max=worst, top_token_changed=flips, identical=identical, mean_error_ratio=1.0 if identical else None,
                                           passed=identical, float32_reference='not measured yet; scheduled after the main run so that timing records are not disturbed',
                                           basis='batched and single-call p_yes are identical in every call, so their errors against any reference are equal (ratio 1), no top token changes')
    result['passed'] = all(v['passed'] for v in result['conditions'].values())
    write(OUT / 'validation/equality_judgment.json', result)
    return result


def complete():
    """GPU: float32 reference for the skipped B calls and for both C conditions; BF16 batched and single for C."""
    sys.path.insert(0, str(OUT / 'code'))
    import pointwise_probe_runtime as rt
    keys, b = load_b()
    rows_all = {r['sample_key']: r for r in read(PUBLIC)}
    order = list(dict.fromkeys(k[0] for k in keys))
    rows = [rows_all[k] for k in order]
    engine = rt.load_model()
    torch = engine.torch
    out = read(EXTRA) if EXTRA.exists() else {}
    c_items = {}
    for c in ('C-single', 'C-grid'):
        acc = dict(batched_p=[], batched_top=[], single_p=[], single_top=[], float32_p=[], float32_top=[], queries=order)
        for row in rows:
            item = rt.c_inputs(engine, row, c, OUT)
            c_items[c, row['sample_key']] = item
            result = rt.c_forward(engine, item, list(range(PROBES)))[0]
            acc['batched_p'] += result['p_yes']; acc['batched_top'] += result['top_token_id']
            for r in range(PROBES):
                one = rt.c_forward(engine, item, [r])[0]
                acc['single_p'] += one['p_yes']; acc['single_top'] += one['top_token_id']
        out[c] = acc
        print(stamp(), 'bf16 done', c, flush=True)
    from transformers import AutoModelForImageTextToText
    ref = AutoModelForImageTextToText.from_pretrained(rt.MODEL, local_files_only=True, dtype=torch.float32, attn_implementation='sdpa',
                                                      device_map={'': 'cuda:0'}).eval().requires_grad_(False)
    yes = torch.tensor(ANSWER_TOKEN_IDS['yes'], device='cuda')

    def read32(logits):
        lp = torch.log_softmax(logits.double(), -1)
        return lp[:, yes].exp().sum(-1).tolist(), lp.argmax(-1).tolist()
    for c in ('C-single', 'C-grid'):
        for row in rows:
            t = c_items[c, row['sample_key']]['tensors']
            for start in range(0, PROBES, 16):
                rows16 = slice(start, start + 16)
                per = c_items[c, row['sample_key']]['visual'] * 4
                with torch.inference_mode():
                    o = ref(input_ids=t['input_ids'][rows16].cuda(), attention_mask=t['attention_mask'][rows16].cuda(),
                            pixel_values=t['pixel_values'][start * per:(start + 16) * per].cuda().float(), image_grid_thw=t['image_grid_thw'][rows16].cuda(),
                            use_cache=False, logits_to_keep=1)
                p, top = read32(o.logits[:, -1])
                out[c]['float32_p'] += p; out[c]['float32_top'] += top
                del o
        write(EXTRA, out)
        print(stamp(), 'float32 done', c, flush=True)
    missing = [i for i, v in enumerate(b['full_float32']['p']) if v is None]
    done = out.setdefault('B', dict(index=[], p=[], top=[]))
    todo = [i for i in missing if i not in set(done['index'])]
    items = {}
    for n, i in enumerate(todo):
        key, probe = keys[i]
        if key not in items:
            items.clear()
            items[key] = rt.b_inputs(engine, rows_all[key])
            pixels, grid = items[key]['tensors']['pixel_values_videos'].cuda().float(), items[key]['tensors']['video_grid_thw'].cuda()
        item = items[key]
        ids = torch.tensor([item['ids0'][:item['video_end']] + item['tails'][probe - 1]], device='cuda')
        with torch.inference_mode():
            o = ref(input_ids=ids, attention_mask=torch.ones_like(ids), pixel_values_videos=pixels, video_grid_thw=grid, use_cache=False, logits_to_keep=1)
        p, top = read32(o.logits[:, -1])
        done['index'].append(i); done['p'] += p; done['top'] += top
        del o
        if n % 8 == 7 or n == len(todo) - 1:
            write(EXTRA, out)
            print(stamp(), 'float32 B', n + 1, '/', len(todo), flush=True)
    write(EXTRA, out)


if __name__ == '__main__':
    if sys.argv[1] == 'complete':
        complete()
    result = judge()
    for c, v in result['conditions'].items():
        print(c, 'PASS' if v['passed'] else 'FAIL', json.dumps({k: v[k] for k in v if k not in ('pairs',)}, ensure_ascii=False)[:1500])
        for name, s in v.get('pairs', {}).items():
            print('   ', name, {k: (round(x, 5) if isinstance(x, float) else x) for k, x in s.items()})
    print('ALL', 'PASS' if result['passed'] else 'FAIL')
