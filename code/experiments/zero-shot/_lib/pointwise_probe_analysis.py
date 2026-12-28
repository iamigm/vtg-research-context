"""Pointwise probe · post-hoc scoring. The only module that reads GT and greedy answers."""
import sys
from pathlib import Path
from pointwise_probe_core import ROOT, OUT, SOURCE, COHORT, read, iou

REPORTED_GREEDY = {900: (0.5193, 67.67, 54.56, 39.67), 300: (0.4870, 64.67, 51.33, 35.00)}   # rollout/deterministic REPORT.md


def greedy_rows(count=900):
    """Greedy interval and IoU per query, scored by the deterministic rollout rule (no clipping, no rounding)."""
    out = []
    for sample in read(COHORT)[:count]:
        record = read(SOURCE / 'rollouts' / f'{sample["sample_key"]}.json')
        assert record['sample'] == sample
        c = record['result']['candidates'][0]
        assert c['index'] == 1 and c['branch'] is None
        p = c['parsed']
        pair = [p['start'], p['end']] if c['stopped_on_eos'] and p and p['positive'] else None
        out.append(dict(sample_key=sample['sample_key'], dataset=sample['dataset'], video=sample['video_path'], query=sample['query'],
                        annotation_duration=sample['duration'], gt=sample['span'][0], greedy=pair, greedy_iou=iou(pair, sample['span'][0]),
                        greedy_answer=c['answer'], greedy_seconds=c['elapsed_seconds'], greedy_prefill_seconds=record['result']['prefill_seconds'],
                        greedy_decoder_tokens=c['decoder_tokens']))
    return out


def metrics(values):
    n = len(values)
    return [sum(values) / n] + [100 * sum(v >= t for v in values) / n for t in (.3, .5, .7)]


def verify_greedy():
    rows = greedy_rows()
    result = {}
    for count, reported in REPORTED_GREEDY.items():
        got = metrics([r['greedy_iou'] for r in rows[:count]])
        ok = abs(got[0] - reported[0]) < 5e-5 and all(abs(a - b) < 5e-3 for a, b in zip(got[1:], reported[1:]))
        result[str(count)] = dict(recomputed=got, reported=list(reported), match=ok)
    result['passed'] = all(v['match'] for v in result.values())
    result['source'] = str((SOURCE / 'rollouts').relative_to(ROOT))
    result['reported_in'] = 'results/rollout/deterministic/pilot/{300,900}/REPORT.md'
    return result


if __name__ == '__main__':
    from pointwise_probe_core import write, stamp
    r = verify_greedy()
    r['timestamp'] = stamp()
    write(OUT / 'validation/greedy_reuse.json', r)
    print(r)
    sys.exit(0 if r['passed'] else 1)


# ---------------------------------------------------------------- everything below runs after inference

import csv, gzip, io, json, math, statistics
from collections import Counter, defaultdict
from pointwise_probe_core import (PUBLIC, CONDITIONS, PROBES, SUBSETS, RULES, CONFIG, probe_times, subset, segment, truth,
                                  boundary_adjacent, write, stamp, digest)

DATASETS = ['charades-timelens', 'activitynet-timelens', 'qvhighlights-timelens']
DATASET_LABEL = {'charades-timelens': 'Charades-TimeLens', 'activitynet-timelens': 'ActivityNet-TimeLens', 'qvhighlights-timelens': 'QVHighlights-TimeLens'}
DURATION_BINS = [(0, 30), (30, 60), (60, 120), (120, 180), (180, math.inf)]
RATIO_BINS = [(0, .05), (.05, .1), (.1, .2), (.2, .4), (.4, math.inf)]
FILLS = ['zero', 'greedy']
METRICS = ['miou', 'r03', 'r05', 'r07']


def bin_label(bounds, unit):
    lo, hi = bounds
    if unit == 's':
        return f'{lo}–{hi}초' if hi < math.inf else f'{lo}초 이상'
    return f'{lo * 100:g}–{hi * 100:g}%' if hi < math.inf else f'{lo * 100:g}% 이상'


def load(root=OUT):
    """Queries with GT and greedy, plus the stored probe records of each condition (None where not run)."""
    public = {r['sample_key']: r for r in read(PUBLIC)}
    rows = greedy_rows(900)
    data = {c: {} for c in CONDITIONS}
    for i, r in enumerate(rows):
        r.update(index=i, pilot300=i < 300, duration=public[r['sample_key']]['duration'])
        r['times'] = probe_times(r['duration'])
        r['gt_ratio'] = (r['gt'][1] - r['gt'][0]) / r['duration']
        r['truth'] = [truth(t, r['gt']) for t in r['times']]
        r['adjacent'] = [boundary_adjacent(t, r['gt']) for t in r['times']]
        for c in CONDITIONS:
            path = Path(root) / 'probes' / c / f'{r["sample_key"]}.json'
            if path.exists():
                record = read(path)
                assert record['times'] == r['times'] and record['uses_gt'] is False and record['sample_key'] == r['sample_key']
                data[c][r['sample_key']] = record
    return rows, data


def strata(rows, detail=False):
    """Named query subsets. `detail` adds the duration and GT-ratio cells used in the appendix."""
    out = [('전체', lambda r: True)] + [(DATASET_LABEL[d], lambda r, d=d: r['dataset'] == d) for d in DATASETS]
    out += [('pilot 300', lambda r: r['pilot300'])] + [('pilot 300 · ' + DATASET_LABEL[d], lambda r, d=d: r['pilot300'] and r['dataset'] == d) for d in DATASETS]
    if detail:
        out += [('길이 ' + bin_label(b, 's'), lambda r, b=b: b[0] <= r['duration'] < b[1]) for b in DURATION_BINS]
        out += [('GT 비율 ' + bin_label(b, '%'), lambda r, b=b: b[0] <= r['gt_ratio'] < b[1]) for b in RATIO_BINS]
        out += [('길이 ' + bin_label(a, 's') + ' × GT 비율 ' + bin_label(b, '%'),
                 lambda r, a=a, b=b: a[0] <= r['duration'] < a[1] and b[0] <= r['gt_ratio'] < b[1]) for a in DURATION_BINS for b in RATIO_BINS]
    return out


def segments(rows, data):
    """(condition, rule, N) -> sample_key -> dict(start, end, iou, no_segment, whole). 'upper' applies R1 to the truth labels."""
    out = defaultdict(dict)
    for r in rows:
        for n in SUBSETS:
            idx = subset(n)
            times = [r['times'][i] for i in idx]
            labels = [r['truth'][i] for i in idx]
            sources = [('upper', ['R1'], labels, None, None)]
            for c in CONDITIONS:
                rec = data[c].get(r['sample_key'])
                if rec:
                    sources.append((c, RULES, [rec['answer'][i] for i in idx], [rec['p_yes'][i] for i in idx], [rec['p_no'][i] for i in idx]))
            for c, rules, answers, py, pn in sources:
                for rule in rules:
                    pair, whole = segment(rule, times, answers, py, pn, r['duration'])
                    out[c, rule, n][r['sample_key']] = dict(start=pair[0] if pair else None, end=pair[1] if pair else None,
                                                            iou=iou(pair, r['gt']), no_segment=int(pair is None), whole=int(whole))
    return out


def interval_metrics(rows, segs, detail=False, draws=5000, seed=42):
    """mIoU and R@tau per condition x rule x N x fill x stratum, with video-level paired bootstrap of the difference to greedy."""
    import numpy as np
    combos = sorted({k for k in segs}, key=lambda k: ((['upper'] + CONDITIONS).index(k[0]), RULES.index(k[1]), -k[2]))
    out = []
    for name, keep in strata(rows, detail):
        base = [r for r in rows if keep(r)]
        groups = defaultdict(list)
        for k in combos:
            groups[tuple(r['sample_key'] for r in base if r['sample_key'] in segs[k])].append(k)
        for keys, members in groups.items():
            if not keys:
                for k in members:
                    out.append(dict(stratum=name, condition=k[0], rule=k[1], probes=k[2], queries=0))
                continue
            sub = [r for r in base if r['sample_key'] in set(keys)]
            videos = sorted({r['video'] for r in sub})
            vid = np.array([videos.index(r['video']) for r in sub])
            greedy = np.array([r['greedy_iou'] for r in sub])
            weights = np.random.default_rng(seed).multinomial(len(videos), np.full(len(videos), 1 / len(videos)), size=draws).astype(float)
            count = np.bincount(vid, minlength=len(videos)).astype(float)
            denominator = weights @ count
            valid = denominator > 0

            def expand(v):
                return np.stack([v] + [(v >= t).astype(float) * 100 for t in (.3, .5, .7)], 1)
            g = expand(greedy)
            for k in members:
                seg = [segs[k][r['sample_key']] for r in sub]
                raw = np.array([s['iou'] for s in seg])
                none = np.array([s['no_segment'] for s in seg], bool)
                for fill in FILLS:
                    v = expand(np.where(none, greedy, raw) if fill == 'greedy' else raw)
                    diff = v - g
                    per_video = np.zeros((len(videos), 4))
                    np.add.at(per_video, vid, diff)
                    boot = (weights @ per_video)[valid] / denominator[valid, None]
                    lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
                    row = dict(stratum=name, condition=k[0], rule=k[1], probes=k[2], fill=fill, queries=len(sub), videos=len(videos),
                               no_segment=int(none.sum()), whole_video=int(sum(s['whole'] for s in seg)))
                    for j, m in enumerate(METRICS):
                        row.update({m: float(v[:, j].mean()), 'greedy_' + m: float(g[:, j].mean()), 'd_' + m: float(diff[:, j].mean()),
                                    'd_' + m + '_lo': float(lo[j]), 'd_' + m + '_hi': float(hi[j])})
                    out.append(row)
    return out


def auroc(scores, labels):
    import numpy as np
    s, y = np.asarray(scores, float), np.asarray(labels, bool)
    pos, neg = int(y.sum()), int((~y).sum())
    if not pos or not neg:
        return None
    _, inverse, counts = np.unique(s, return_inverse=True, return_counts=True)
    ends = np.cumsum(counts)
    ranks = (ends - (counts - 1) / 2)[inverse]
    return float((ranks[y].sum() - pos * (pos + 1) / 2) / (pos * neg))


def probe_frame(rows, data, condition):
    """Flat per-probe lists of one condition."""
    out = defaultdict(list)
    for r in rows:
        rec = data[condition].get(r['sample_key'])
        if not rec:
            continue
        for i in range(PROBES):
            out['key'].append(r['sample_key']); out['dataset'].append(r['dataset']); out['pilot300'].append(r['pilot300'])
            out['truth'].append(r['truth'][i] == 'yes'); out['adjacent'].append(r['adjacent'][i]); out['answer'].append(rec['answer'][i])
            out['p_yes'].append(rec['p_yes'][i])
    return out


def reading_metrics(rows, data):
    """Sensitivity, specificity, balanced accuracy, AUROC per condition, stratum, with and without boundary-adjacent probes."""
    out = []
    for c in CONDITIONS:
        f = probe_frame(rows, data, c)
        n = len(f['key'])
        if not n:
            continue
        per_query = {}
        for r in rows:
            rec = data[c].get(r['sample_key'])
            if rec:
                per_query[r['sample_key']] = auroc(rec['p_yes'], [t == 'yes' for t in r['truth']])
        for name, keep in [('전체', lambda i: True)] + [(DATASET_LABEL[d], lambda i, d=d: f['dataset'][i] == d) for d in DATASETS] + [('pilot 300', lambda i: f['pilot300'][i])]:
            for label, use in (('포함', lambda i: True), ('제외', lambda i: not f['adjacent'][i]), ('경계 인접만', lambda i: bool(f['adjacent'][i]))):
                idx = [i for i in range(n) if keep(i) and use(i)]
                if not idx:
                    continue
                pos = [i for i in idx if f['truth'][i]]
                neg = [i for i in idx if not f['truth'][i]]
                tp = sum(f['answer'][i] == 'yes' for i in pos)
                tn = sum(f['answer'][i] == 'no' for i in neg)
                sens = tp / len(pos) if pos else None
                spec = tn / len(neg) if neg else None
                keys = sorted({f['key'][i] for i in idx})
                macro = [per_query[k] for k in keys if per_query[k] is not None] if label == '포함' else []
                out.append(dict(condition=c, stratum=name, boundary=label, probes=len(idx), queries=len(keys), truth_yes=len(pos), truth_no=len(neg),
                                yes_in_truth_yes=tp, no_in_truth_no=tn, sensitivity=sens, specificity=spec,
                                balanced_accuracy=(sens + spec) / 2 if pos and neg else None,
                                accuracy=(tp + tn) / len(idx), auroc=auroc([f['p_yes'][i] for i in idx], [f['truth'][i] for i in idx]),
                                auroc_query_mean=sum(macro) / len(macro) if macro else None, auroc_queries=len(macro),
                                answers_yes=sum(f['answer'][i] == 'yes' for i in idx), answers_no=sum(f['answer'][i] == 'no' for i in idx),
                                unclear=sum(f['answer'][i] == 'unclear' for i in idx), parse_failure=sum(f['answer'][i] == 'parse_failure' for i in idx)))
    return out


FLIP_BINS = [(0, 0), (1, 1), (2, 2), (3, 4), (5, 8), (9, 16), (17, 63)]
DISTANCE_BINS = [(0, 1), (1, 2), (2, 4), (4, 8), (8, 16), (16, math.inf)]


def sequence_metrics(rows, data):
    """Answer flips per query, neighbouring errors, distance of false yes from the GT boundary."""
    out = {}
    for c in CONDITIONS:
        flips, pairs, both, first, errors, calls = [], 0, 0, 0, 0, 0
        distances, eligible = [], []
        for r in rows:
            rec = data[c].get(r['sample_key'])
            if not rec:
                continue
            seq = [a for a in rec['answer'] if a in ('yes', 'no')]
            flips.append(sum(a != b for a, b in zip(seq, seq[1:])))
            wrong = [a != t for a, t in zip(rec['answer'], r['truth'])]
            errors += sum(wrong); calls += len(wrong)
            for a, b in zip(wrong, wrong[1:]):
                pairs += 1; first += a; both += a and b
            cell = r['duration'] / PROBES
            for t, a, label in zip(r['times'], rec['answer'], r['truth']):
                if label == 'no':
                    d = min(abs(t - r['gt'][0]), abs(t - r['gt'][1])) / cell
                    eligible.append(d)
                    if a == 'yes':
                        distances.append(d)
        if not flips:
            continue
        ordered = sorted(flips)
        out[c] = dict(queries=len(flips), flips_mean=sum(flips) / len(flips), flips_median=statistics.median(flips),
                      flips_p90=ordered[int(.9 * (len(ordered) - 1))], flips_max=ordered[-1],
                      flips_bins=[dict(bin=f'{a}' if a == b else f'{a}–{b}', queries=sum(a <= v <= b for v in flips)) for a, b in FLIP_BINS],
                      error_rate=errors / calls, errors=errors, calls=calls, neighbour_pairs=pairs, first_wrong=first, both_wrong=both,
                      next_wrong_given_wrong=both / first if first else None,
                      false_yes=len(distances), false_yes_median_cells=statistics.median(distances) if distances else None,
                      false_yes_bins=[dict(bin=f'{a}–{b}' if b < math.inf else f'{a} 이상', false_yes=sum(a <= d < b for d in distances),
                                           truth_no=sum(a <= d < b for d in eligible)) for a, b in DISTANCE_BINS])
    return out


def disagreement(rows, data):
    """Same probe, C-single vs C-grid."""
    out = []
    for name, keep in [('전체', lambda r: True)] + [(DATASET_LABEL[d], lambda r, d=d: r['dataset'] == d) for d in DATASETS] + [('pilot 300', lambda r: r['pilot300'])]:
        c = Counter()
        for r in rows:
            a, b = data['C-single'].get(r['sample_key']), data['C-grid'].get(r['sample_key'])
            if not (a and b and keep(r)):
                continue
            c['queries'] += 1
            for x, y, t, adj in zip(a['answer'], b['answer'], r['truth'], r['adjacent']):
                c['probes'] += 1
                if x == y:
                    c['same'] += 1; c['same_correct'] += x == t
                    continue
                c['differ'] += 1; c['differ_adjacent'] += adj
                c['single_correct'] += x == t; c['grid_correct'] += y == t; c['neither'] += x != t and y != t
                c[f'single_{x}_grid_{y}'] += 1
        if c['probes']:
            out.append(dict(stratum=name, **c))
    return out


def position_profile(rows, data):
    """Yes rate by signed distance to the GT interval, in cells of D/64 (negative: before start, 0 row: inside, positive: after end)."""
    edges = [-math.inf, -16, -8, -4, -2, -1, 0]
    out = {}
    for c in CONDITIONS:
        bins = defaultdict(lambda: [0, 0])
        for r in rows:
            rec = data[c].get(r['sample_key'])
            if not rec:
                continue
            cell = r['duration'] / PROBES
            width = max(1e-9, r['gt'][1] - r['gt'][0])
            for t, a, label in zip(r['times'], rec['answer'], r['truth']):
                if label == 'yes':
                    q = min(3, int(4 * (t - r['gt'][0]) / width))
                    key = ('inside', q)
                else:
                    before = t < r['gt'][0]
                    d = (r['gt'][0] - t if before else t - r['gt'][1]) / cell
                    j = next(i for i, (a2, b2) in enumerate(DISTANCE_BINS) if a2 <= d < b2)
                    key = ('before' if before else 'after', j)
                bins[key][0] += a == 'yes'; bins[key][1] += 1
        if bins:
            out[c] = {f'{k[0]}:{k[1]}': v for k, v in sorted(bins.items())}
    return out


def gz_csv(path, header, rows):
    """Deterministic gzip CSV (no timestamp in the header)."""
    text = io.StringIO()
    w = csv.writer(text, lineterminator='\n')
    w.writerow(header)
    w.writerows(rows)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('wb') as raw, gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as f:
        f.write(text.getvalue().encode())
    return len(rows)


def fmt(v, digits=6):
    return '' if v is None else f'{v:.{digits}f}'.rstrip('0').rstrip('.') if isinstance(v, float) else v


def write_tables(rows, data, segs, root=OUT):
    header = ['sample_key', 'dataset', 'condition', 'probe_index', 't', 'frame_pts', 'truth', 'boundary_adjacent', 'answer_parsed', 'top_token',
              'p_yes', 'p_no', 'p_unclear', 'input_tokens', 'seconds']
    body = []
    for c in CONDITIONS:
        for r in rows:
            rec = data[c].get(r['sample_key'])
            if not rec:
                continue
            for i in range(PROBES):
                body.append([r['sample_key'], r['dataset'], c, i + 1, fmt(r['times'][i]), fmt(rec['center_pts'][i]), r['truth'][i], r['adjacent'][i],
                             rec['answer'][i], rec['top_token'][i], f'{rec["p_yes"][i]:.6g}', f'{rec["p_no"][i]:.6g}', f'{rec["p_unclear"][i]:.6g}',
                             rec['input_tokens'][i], f'{rec["seconds"][i]:.6f}'])
    probes = gz_csv(Path(root) / 'analyses/probe_table.csv.gz', header, body)
    combos = [k for k in sorted(segs, key=lambda k: ((CONDITIONS + ['upper']).index(k[0]), RULES.index(k[1]), -k[2]))]
    header = ['sample_key', 'dataset', 'pilot300', 'query', 'duration', 'gt_start', 'gt_end', 'greedy_start', 'greedy_end', 'greedy_iou']
    for c, rule, n in combos:
        name = ('rule_upper_bound' if c == 'upper' else c) + f'_{rule}_N{n}'
        header += [f'{name}_start', f'{name}_end', f'{name}_iou', f'{name}_no_segment']
    body = []
    for r in rows:
        line = [r['sample_key'], r['dataset'], int(r['pilot300']), r['query'], fmt(r['duration']), fmt(r['gt'][0]), fmt(r['gt'][1]),
                fmt(r['greedy'][0]) if r['greedy'] else '', fmt(r['greedy'][1]) if r['greedy'] else '', repr(float(r['greedy_iou']))]
        for k in combos:
            s = segs[k].get(r['sample_key'])
            line += [fmt(s['start']), fmt(s['end']), repr(float(s['iou'])), s['no_segment']] if s else ['', '', '', '']
        body.append(line)
    queries = gz_csv(Path(root) / 'analyses/query_table.csv.gz', header, body)
    return dict(probe_rows=probes, query_rows=queries, query_columns=len(header))


def analyse(root=OUT, detail=True):
    rows, data = load(root)
    segs = segments(rows, data)
    result = dict(config_hash=digest(CONFIG), timestamp=stamp(),
                  queries={c: len(data[c]) for c in CONDITIONS},
                  queries_by_dataset={c: dict(Counter(r['dataset'] for r in rows if r['sample_key'] in data[c])) for c in CONDITIONS},
                  greedy=verify_greedy(), tables=write_tables(rows, data, segs, root),
                  interval=interval_metrics(rows, segs, detail), reading=reading_metrics(rows, data), sequence=sequence_metrics(rows, data),
                  disagreement=disagreement(rows, data), position=position_profile(rows, data))
    blanks = {}
    for c in ('C-single', 'C-grid'):
        filled = [v for rec in data[c].values() for v in rec.get('filled', [])]
        if filled:
            cells = 9 if c == 'C-grid' else 1
            blanks[c] = dict(images=len(filled), cells=len(filled) * cells, cells_filled=sum(filled), images_all_blank=sum(v == 0 for v in filled),
                             images_with_blank_cell=sum(v < cells for v in filled))
    result['blank_images'] = blanks
    write(Path(root) / 'analyses/summary.json', result)
    return rows, data, segs, result
