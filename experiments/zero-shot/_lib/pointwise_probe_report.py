"""Pointwise probe · tables, cost statistics, figures and Markdown reports from the stored probe records.

No model inference. Reads GT and greedy answers only for scoring.
"""
import argparse, json, os, statistics, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path
import pointwise_probe_analysis as an
from pointwise_probe_core import ROOT, OUT, RESULTS, SOURCE, CONDITIONS, PROBES, SUBSETS, RULES, CONFIG, read, write, stamp, digest, sha

LABEL = {'C-single': 'C-single', 'C-grid': 'C-grid', 'B': 'B', 'upper': '규칙 상한'}
SHORT = {'Charades-TimeLens': 'Charades', 'ActivityNet-TimeLens': 'ActivityNet', 'QVHighlights-TimeLens': 'QVHighlights'}
MAIN_STRATA = ['전체', 'Charades-TimeLens', 'ActivityNet-TimeLens', 'QVHighlights-TimeLens', 'pilot 300']
METRIC_LABEL = dict(miou='mIoU', r03='R@0.3', r05='R@0.5', r07='R@0.7')


# ---------------------------------------------------------------- formatting

def sign(v, digits=2):
    return f'{v:+.{digits}f}'.replace('-', '−')


def pct(a, b, digits=1):
    return '—' if not b else f'{100 * a / b:.{digits}f}%'


def num(v, digits=4):
    return '—' if v is None else f'{v:.{digits}f}'


def seconds(v):
    return '—' if v is None else f'{v:,.2f}' if v < 100 else f'{v:,.0f}'


def big(v):
    return '—' if v is None else f'{v:,.0f}'


def one(v):
    return '—' if v is None else f'{v:.1f}'


def gib(v):
    return '—' if v is None else f'{v / 2 ** 30:.2f} GiB'


def table(header, rows, align=None):
    align = align or ['---'] + ['---:'] * (len(header) - 1)
    return '\n'.join(['| ' + ' | '.join(header) + ' |', '|' + '|'.join(align) + '|'] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])


def metric_cell(row, metric='miou', delta=True):
    """value (difference to A [95% CI]); mIoU in points out of 100, R@tau in %."""
    if not row or not row.get('queries'):
        return '—'
    scale = 100 if metric == 'miou' else 1
    value = f'{row[metric] * scale:.2f}'
    if not delta:
        return value
    return f'{value} ({sign(row["d_" + metric] * scale)} [{sign(row["d_" + metric + "_lo"] * scale)}, {sign(row["d_" + metric + "_hi"] * scale)}])'


# ---------------------------------------------------------------- cost

def directory_bytes(path):
    path = Path(path)
    if not path.exists():
        return None
    out = subprocess.run(['du', '-sb', str(path)], capture_output=True, text=True).stdout.split()
    return int(out[0]) if out else None


def lines(path):
    path = Path(path)
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()] if path.exists() else []


def spread(values):
    values = [v for v in values if v is not None]
    if not values:
        return dict(n=0, mean=None, median=None, max=None, sum=None)
    return dict(n=len(values), mean=sum(values) / len(values), median=statistics.median(values), max=max(values), sum=sum(values))


def cost_summary(rows, data, root):
    """Per-query cost table and per-condition summary from the records written during the run."""
    root = Path(root)
    by_key = {r['sample_key']: r for r in rows}
    summary = dict(config_hash=digest(CONFIG), timestamp=stamp(), conditions={}, unmeasured=[])
    header = ['sample_key', 'dataset', 'condition', 'decode_seconds', 'compose_seconds', 'input_load_seconds', 'processor_seconds', 'transfer_seconds',
              'vision_encoder_seconds', 'language_model_seconds', 'save_seconds', 'input_wait_seconds', 'query_wall_seconds',
              'visual_tokens', 'text_tokens', 'input_tokens_computed', 'input_tokens_logical', 'forward_passes', 'batch_rows',
              'shared_tokens', 'shared_key_value_bytes']
    body = []
    sessions = lines(root / 'metadata/sessions.jsonl')
    events = lines(root / 'metadata/events.jsonl')
    for c in CONDITIONS:
        costs = {}
        for row in lines(root / 'compute_cost/query' / f'{c}.jsonl'):
            costs[row['sample_key']] = row
        costs = {k: v for k, v in costs.items() if k in data[c]}
        if not data[c]:
            continue
        own = [s for s in sessions if s['condition'] == c]
        entry = dict(queries=len(data[c]), calls=len(data[c]) * PROBES, cost_rows=len(costs), sessions=len(own))
        if not costs:
            summary['conditions'][c] = entry
            summary['unmeasured'].append(f'{c}: no per-query cost rows found')
            continue
        ordered = [costs[r['sample_key']] for r in rows if r['sample_key'] in costs]
        for v in ordered:
            body.append([v['sample_key'], v['dataset'], c] + [f'{v.get(k, 0.):.6f}' for k in ('decode_seconds', 'compose_seconds', 'load_seconds', 'preprocess_seconds',
                         'transfer_seconds', 'vision_seconds', 'language_seconds', 'save_seconds', 'input_wait_seconds', 'query_wall_seconds')]
                        + [v['visual_tokens'], v['text_tokens'], v['computed_tokens'], v['logical_tokens'], v['forward_passes'],
                           ' '.join(map(str, v['batch_rows'])), v.get('prefix_tokens', ''), v.get('prefix_kv_bytes', '')])
        stage = {k: sum(v.get(k, 0.) for v in ordered) for k in ('decode_seconds', 'compose_seconds', 'load_seconds', 'preprocess_seconds', 'transfer_seconds',
                                                                  'vision_seconds', 'language_seconds', 'save_seconds', 'input_wait_seconds', 'query_wall_seconds')}
        wall = sum(s['wall_seconds'] for s in own)
        warm = sum(s.get('warmup_seconds', 0.) for s in own)
        measured = sum(s['queries_done'] for s in own)
        calls = measured * PROBES
        logical = sum(v['logical_tokens'] for v in ordered)
        computed = sum(v['computed_tokens'] for v in ordered)
        batch = Counter(b for v in ordered for b in v['batch_rows'])
        entry.update(
            wall_seconds=wall, warmup_seconds=warm, queries_in_sessions=measured, stage_seconds=stage,
            calls_per_second=calls / (wall - warm) if wall > warm else None,
            logical_input_tokens_per_second=logical / (wall - warm) if wall > warm else None,
            computed_input_tokens_per_second=computed / (wall - warm) if wall > warm else None,
            query_wall=dict(all=spread([v['query_wall_seconds'] for v in ordered]),
                            **{d: spread([v['query_wall_seconds'] for v in ordered if v['dataset'] == d]) for d in an.DATASETS}),
            query_cpu_preparation=spread([v.get('decode_seconds', 0.) + v.get('compose_seconds', 0.) for v in ordered]),
            peak_allocated_bytes=max((s['peak_allocated_bytes'] for s in own), default=None),
            peak_reserved_bytes=max((s['peak_reserved_bytes'] for s in own), default=None),
            process_peak_rss_bytes=max((s['process_peak_rss_kib'] * 1024 for s in own), default=None),
            cgroup_anon_peak_bytes=max((s['cgroup_anon_peak_bytes'] for s in own), default=None),
            forward_passes=sum(v['forward_passes'] for v in ordered),
            visual_tokens_computed=sum(v['visual_tokens'] for v in ordered), text_tokens_computed=sum(v['text_tokens'] for v in ordered),
            input_tokens_computed=computed, input_tokens_logical=logical,
            input_tokens_per_query=spread([v['logical_tokens'] for v in ordered]), computed_tokens_per_query=spread([v['computed_tokens'] for v in ordered]),
            batch_rows=dict(sorted((str(k), n) for k, n in batch.items())) if len(batch) <= 12 else None,
            batch_rows_spread=dict(min=min(batch), max=max(batch), mean=sum(k * n for k, n in batch.items()) / sum(batch.values()), forwards=sum(batch.values())),
            batch_rule=CONFIG['b_rows_rule'] if c == 'B' else CONFIG['c_rows_rule'], input_workers=own[-1].get('input_workers') if own else None,
            parse_failures=sum(rec['answer'].count('parse_failure') for rec in data[c].values()),
            events=dict(Counter(e['kind'] for e in events if e.get('condition') == c)))
        if c == 'B':
            kv = [v['prefix_kv_bytes'] for v in ordered]
            entry.update(shared_key_value_bytes=spread(kv), shared_tokens=spread([v['prefix_tokens'] for v in ordered]),
                         tokens_saved_by_reuse=logical - computed, b_mode=own[-1].get('b_mode') if own else None,
                         logical_visual_tokens=sum(v.get('logical_visual_tokens', 0) for v in ordered))
        summary['conditions'][c] = entry
    an.gz_csv(root / 'compute_cost/statistics/query_costs.csv.gz', header, body)
    # greedy (A) from the records the greedy run left behind
    greedy = []
    for r in rows:
        prior = read(SOURCE / 'inputs' / f'{r["sample_key"]}.json')
        greedy.append(dict(dataset=r['dataset'], input_tokens=prior['input_tokens'], visual_tokens=prior['visual_tokens'],
                           seconds=r['greedy_prefill_seconds'] + r['greedy_seconds'], decoder_tokens=r['greedy_decoder_tokens']))
    summary['greedy'] = dict(source=str(SOURCE.relative_to(ROOT)), queries=len(greedy),
                             input_tokens=spread([g['input_tokens'] for g in greedy]), visual_tokens=spread([g['visual_tokens'] for g in greedy]),
                             seconds=dict(all=spread([g['seconds'] for g in greedy]), **{d: spread([g['seconds'] for g in greedy if g['dataset'] == d]) for d in an.DATASETS}),
                             seconds_definition='prefill_seconds + elapsed_seconds of the first candidate; excludes frame loading and preprocessing, which the greedy run did not record per query',
                             decoder_tokens=spread([g['decoder_tokens'] for g in greedy]))
    prep = lines(root / 'metadata/frame_preparation.jsonl')
    clock = read(root / 'metadata/experiment_clock.json') if (root / 'metadata/experiment_clock.json').exists() else dict(sessions=[])
    smoke = read(root / 'validation/gpu_smoke.json') if (root / 'validation/gpu_smoke.json').exists() else {}
    env = read(root / 'metadata/environment.json') if (root / 'metadata/environment.json').exists() else {}
    loads = [e['seconds'] for e in events if e['kind'] == 'model_loaded']
    summary.update(
        image_preparation=dict(runs=len(prep), wall_seconds=sum(p['wall_seconds'] for p in prep), workers=prep[0]['workers'] if prep else None,
                               worker_peak_rss_bytes=max((p['worker_peak_rss_kib'] * 1024 for p in prep), default=None),
                               cgroup_anon_peak_bytes=max((p.get('cgroup_anon_peak_bytes', 0) for p in prep), default=None)),
        supervisor_sessions=len(clock['sessions']), supervisor_stage_seconds={k: sum(s['stages'].get(k, 0.) for s in clock['sessions'])
                                                                              for k in ('image_preparation_seconds', 'inference_seconds', 'report_seconds')},
        model_load_seconds=loads, inference_sessions=sum(e['kind'] == 'session_start' for e in events),
        events=[e for e in events if e['kind'] not in ('session_start', 'model_loaded')], event_counts=dict(Counter(e['kind'] for e in events)),
        smoke=dict(wall_seconds=smoke.get('smoke_wall_seconds'), queries=len(smoke.get('queries', [])), estimate_seconds=smoke.get('estimate_seconds'),
                   b_full_forward=smoke.get('b_full_forward'), longest_input=smoke.get('longest_input')),
        environment={k: v for k, v in env.items() if k != 'transformers_path'},
        disk_bytes={name: directory_bytes(root / name) for name in ('media/observations', 'observations', 'probes', 'analyses', 'compute_cost', 'logs', 'metadata', 'validation', 'code')})
    write(root / 'compute_cost/statistics/summary.json', summary)
    return summary


# ---------------------------------------------------------------- comparisons computed for the report

def paired(a, b, vid, n_videos, draws=5000, seed=42):
    """Mean a − b for mIoU (points) and R@tau (%p) with the video-level paired bootstrap used for the comparison to A."""
    import numpy as np

    def expand(v):
        return np.stack([v * 100] + [(v >= t).astype(float) * 100 for t in (.3, .5, .7)], 1)
    left, right = expand(a), expand(b)
    diff = left - right
    weights = np.random.default_rng(seed).multinomial(n_videos, np.full(n_videos, 1 / n_videos), size=draws).astype(float)
    count = np.bincount(vid, minlength=n_videos).astype(float)
    per_video = np.zeros((n_videos, 4))
    np.add.at(per_video, vid, diff)
    boot = (weights @ per_video) / (weights @ count)[:, None]
    lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
    return dict(a=left.mean(0).tolist(), b=right.mean(0).tolist(), delta=diff.mean(0).tolist(), lo=lo.tolist(), hi=hi.tolist(), queries=len(a), draws=draws)


def comparisons(rows, segs, present, index):
    """Per-query change against A and paired differences between methods (rule R1, 64 probes)."""
    import numpy as np
    assert all(len(segs[c, 'R1', 64]) == len(rows) for c in present), 'method-to-method comparisons need the same queries in every condition'
    order = {v: i for i, v in enumerate(sorted({r['video'] for r in rows}))}
    vid = np.array([order[r['video']] for r in rows])
    base = np.array([r['greedy_iou'] for r in rows])
    iou = {c: np.array([segs[c, 'R1', 64][r['sample_key']]['iou'] for r in rows]) for c in present}
    none = {c: np.array([segs[c, 'R1', 64][r['sample_key']]['no_segment'] for r in rows], bool) for c in present}
    change = {}
    for c in present:
        assert not iou[c][none[c]].any(), 'a query without a segment scores 0'
        d = iou[c] - base
        d[np.abs(d) <= 1e-10] = 0
        wrong = base < .5
        change[c] = dict(delta=d.tolist(), up=int((d > 0).sum()), down=int((d < 0).sum()), same=int((d == 0).sum()), wrong=int(wrong.sum()), corrected=int((wrong & (iou[c] >= .5)).sum()),
                         correct=int((~wrong).sum()), harmed=int((~wrong & (iou[c] < .5)).sum()), no_segment=int(none[c].sum()),
                         best=int(d.argmax()) if d.max() > 0 else None, worst=int(d.argmin()) if d.min() < 0 else None)
    out = []
    for fill, note in (('zero', ''), ('greedy', ' · 구간 없음은 A로 대체')):
        for c in present:
            p = paired(np.where(none[c], base, iou[c]) if fill == 'greedy' else iou[c], base, vid, len(order))
            ref = index['전체', c, 'R1', 64, fill]
            assert abs(p['delta'][0] - ref['d_miou'] * 100) < 1e-9 and abs(p['lo'][0] - ref['d_miou_lo'] * 100) < 1e-9 and abs(p['hi'][3] - ref['d_r07_hi']) < 1e-9, 'paired bootstrap differs from the stored interval metrics'
            out.append(dict(p, left=c, right='A greedy', fill=fill, label=f'{c} − A greedy{note}'))
    for a, b in (('C-grid', 'C-single'), ('B', 'C-single'), ('B', 'C-grid')):
        if a in present and b in present:
            out.append(dict(paired(iou[a], iou[b], vid, len(order)), left=a, right=b, fill='zero', label=f'{a} − {b}'))
    return dict(change=change, paired=out, iou=iou)


def threshold_edges(rows, segs):
    """Queries whose R@tau decision differs between the float tIoU used for scoring and exact rational arithmetic on the same interval ends."""
    from fractions import Fraction

    def exact(a, b):
        a, b = [Fraction(str(round(v, 6))) for v in a], [Fraction(str(round(v, 6))) for v in b]
        union = max(a[1], b[1]) - min(a[0], b[0])
        return max(Fraction(0), min(a[1], b[1]) - max(a[0], b[0])) / union if union > 0 else Fraction(0)
    out = Counter()
    for key, table in segs.items():
        for r in rows:
            s = table.get(r['sample_key'])
            if s and not s['no_segment']:
                e = exact([s['start'], s['end']], r['gt'])
                for t in ('0.3', '0.5', '0.7'):
                    out[key, t] += (s['iou'] >= float(t)) != (e >= Fraction(t))
    greedy = sum((r['greedy_iou'] >= float(t)) != (exact(r['greedy'], r['gt']) >= Fraction(t)) for r in rows if r['greedy'] for t in ('0.3', '0.5', '0.7'))
    return out, greedy


def input_facts(rows, root, present):
    """What each condition actually received, read from the stored input records."""
    facts = dict(source_fps=[], frames=[], padding=[], fps=[], video_tokens=[], video_hw=Counter())
    per = {c: dict(offset=[], hw=Counter(), tokens=[], cells=0, filled=0, inside=0, images=0) for c in ('C-single', 'C-grid') if c in present}
    for r in rows:
        prior = read(SOURCE / 'inputs' / f'{r["sample_key"]}.json')
        obs = read(Path(root) / 'observations' / f'{r["sample_key"]}.json')
        plan = prior['plan']
        facts['source_fps'].append(obs['source']['fps']); facts['frames'].append(plan['unique_frames']); facts['padding'].append(plan['padding_frames'])
        facts['fps'].append(plan['unique_frames'] / r['duration']); facts['video_tokens'].append(prior['visual_tokens']); facts['video_hw'][tuple(prior['hw'])] += 1
        for c, p in per.items():
            assert len(obs['observations'][c]) == len(r['times'])
            for t, o in zip(r['times'], obs['observations'][c]):
                assert abs(o['seconds'] - t) < 1e-9
                p['images'] += 1; p['hw'][tuple(o['hw'])] += 1; p['tokens'].append(o['visual_tokens']); p['cells'] += len(o['cell_pts'])
                if o['center_pts'] is not None:
                    p['offset'].append(abs(o['center_pts'] - t))
                for pts in o['cell_pts']:
                    if pts is not None:
                        p['filled'] += 1; p['inside'] += r['gt'][0] <= pts <= r['gt'][1]
    facts['images'] = per
    return facts


# ---------------------------------------------------------------- markdown

def points(v):
    return '—' if v is None else f'{v * 100:.2f}'


FINAL = {'C-single': True, 'C-grid': False, 'B': False, 'A greedy': False}


def josa(name, pair):
    """name + the Korean particle that fits its last sound: pair is e.g. '은는', '이가', '을를'."""
    return name + pair[0 if FINAL[name] else 1]


def span(pair):
    return '구간 없음' if not pair else f'{pair[0]:.1f}~{pair[1]:.1f}초'


def build(result, cost, rows, data, segs, root, results, compare, made):
    root, results = Path(root), Path(results)
    rel = os.path.relpath(root, results)
    index = {(r['stratum'], r['condition'], r['rule'], r['probes'], r.get('fill')): r for r in result['interval'] if r.get('queries')}
    present = [c for c in CONDITIONS if result['queries'][c]]
    absent = [c for c in CONDITIONS if not result['queries'][c]]
    scope = read(root / 'metadata/execution_scope.json') if (root / 'metadata/execution_scope.json').exists() else dict(queries={}, held={}, released={})
    smoke = read(root / 'validation/gpu_smoke.json') if (root / 'validation/gpu_smoke.json').exists() else {}
    videos = len({r['video'] for r in rows})
    g = index['전체', 'upper', 'R1', 64, 'zero']
    n_of = result['queries']
    total = len(rows)
    facts = input_facts(rows, root, present)
    C = cost['conditions']

    def row_of(c, rule='R1', n=64, fill='zero', stratum='전체'):
        return index.get((stratum, c, rule, n, fill))

    def figure(name, alt):
        assert name in made, name
        return [f'![{alt}]({rel}/figures/{name}.png)', '', f'[그림 PDF]({rel}/figures/{name}.pdf)', '']

    def case(c, r, text=None):
        return f'[{text or Path(r["video"]).stem}](detail.html#split=all&method={c}&rule=R1&n=64&sample={r["sample_key"]}&both=yes)'

    def scope_note(c):
        return 'pilot 900 query 전체' if n_of[c] == 900 else '실행하지 않음' if n_of[c] == 0 else f'cohort 앞 {n_of[c]}개 query'

    done = all(n_of[c] == total for c in CONDITIONS)
    state = '세 방식의 평가가 완료됐습니다.' if done else ', '.join(f'{c}는 {scope_note(c)}' for c in CONDITIONS) + '까지 집계했습니다.'
    out = ['# Pointwise probe', '',
           '영상에서 문장이 묘사한 사건의 시작과 끝을 찾을 때, 모델에게 구간을 숫자로 직접 쓰게 하는 기존 방식과 “이 시각에 그 사건이 일어나고 있는가”를 예/아니오로 여러 번 물어 답을 합치는 방식을 비교합니다. '
           '예/아니오 질문은 세 가지입니다. 영상 전체와 시각을 글로 주는 방식(B), 그 시각의 한 장면만 주는 방식(C-single), 그 시각 앞뒤 장면까지 아홉 칸에 담은 이미지 한 장만 주는 방식(C-grid)입니다. '
           '세 방식 모두 영상 길이를 64등분한 시각마다 서로 독립인 대화로 한 번씩 묻고, 모델이 구간을 다시 쓰는 단계 없이 정해 둔 규칙으로 답 64개를 구간 하나로 합칩니다.', '',
           f'Zero-shot pilot 900 query는 Charades-TimeLens, ActivityNet-TimeLens, QVHighlights-TimeLens에서 300개씩 고정한 표본이며 서로 다른 영상은 {videos}개입니다. 앞 300개는 pilot 300과 같습니다. '
           f'모델은 학습하지 않은 Qwen3-VL-8B-Instruct입니다. {state} 마지막으로 집계한 시각은 {result["timestamp"][:19].replace("T", " ")} KST입니다.', '',
           f'설정 hash는 `{digest(CONFIG)}`입니다. 실행 전에 고정한 설정은 [실행 명세](SPEC.md), 모든 규칙·probe 수·데이터셋과 영상 길이별 표는 [부록: 구간 지표 전체](APPENDIX.md), 시간과 자원 기록은 [부록: 시간과 자원 기록](APPENDIX_COMPUTE.md)에 있습니다.', '']

    # ---------------- what was compared
    calls = {c: n_of[c] * PROBES for c in CONDITIONS}
    out += ['## 무엇을 어떻게 비교했나?', '',
            'query는 영상 하나와 사건을 묘사한 문장 하나의 짝입니다. probe는 한 시각에 대해 던지는 예/아니오 질문 한 번입니다. query마다 영상 길이를 64등분한 칸의 가운데 시각 64개에 probe를 하나씩 두었습니다. GT는 사람이 표시한 정답 구간이며 채점과 분석에만 사용했고 어떤 모델 입력에도 넣지 않았습니다.', '',
            table(['방식', '모델이 받는 입력', '시각을 글로 알려 주는가', '평가한 query', '모델 호출 수'], [
                ['A greedy', '2 FPS 영상 전체와 문장. 구간을 숫자로 생성', '해당 없음', f'{total}/{total} (기존 결과 재사용)', f'{total:,}'],
                ['C-single', '그 시각에 가장 가까운 장면 한 장과 문장', '아니오', f'{n_of["C-single"]}/{total}', f'{calls["C-single"]:,}'],
                ['C-grid', '그 시각 앞뒤 0.125초 간격 아홉 장면을 3×3으로 붙인 이미지 한 장과 문장', '아니오', f'{n_of["C-grid"]}/{total}', f'{calls["C-grid"]:,}'],
                ['B', 'A greedy와 같은 2 FPS 영상 전체, 문장, 시각 하나', '예', f'{n_of["B"]}/{total}', f'{calls["B"]:,}'],
            ], ['---', '---', '---', '---:', '---:']), '',
            '가장 먼저 볼 비교는 C-single과 A greedy입니다. B는 입력을 한 장으로 줄인 효과와 묻는 방식을 바꾼 효과를 가르는 대조군이고, C-grid는 한 장면으로 부족한지 확인하는 비교입니다. 이 우선순위는 결과를 보기 전에 [실행 명세](SPEC.md)에 고정했습니다.', '',
            '모델은 답을 생성하지 않습니다. 질문 바로 뒤 첫 답 위치에서 확률이 가장 큰 token이 yes, no, unclear 중 무엇의 시작인지로 답을 정하고 세 답의 확률을 함께 저장했습니다. 이렇게 얻은 답 64개를 아래 규칙으로 합칩니다. 규칙과 설정값은 모두 실행 전에 고정했고 이 표본에서 고르지 않았습니다.', '',
            table(['규칙', '방법'], [['R1 (주 규칙)', 'yes는 +1, no는 −1, unclear는 0으로 두고 합이 가장 큰 연속 묶음을 고릅니다. 동점이면 더 긴 묶음입니다.'],
                                  ['R2', '점수를 log p(yes) − log p(no)로 두고 같은 방식으로 고릅니다. 점수는 ±5에서 자릅니다.'],
                                  ['R3', 'R2 점수에서 query별 중앙값을 뺀 뒤 같은 방식으로 고릅니다.'],
                                  ['R0 (참고용)', '첫 yes부터 마지막 yes까지를 구간으로 둡니다.'],
                                  ['규칙 상한', '모델 답 대신 정답 label(GT 안이면 yes)에 R1을 적용합니다. 시각을 64개로 나눈 것만으로 생기는 손실을 보여 줍니다.']], ['---', '---']), '',
            '고른 묶음의 시작은 첫 probe와 그 앞 probe의 중간 시각, 끝은 마지막 probe와 그 뒤 probe의 중간 시각입니다. 합이 양수인 묶음이 없으면 “구간 없음”입니다.', '']
    example = next((r for r in rows if all(r['sample_key'] in data[c] for c in present)), None)
    if example and present:
        c = 'C-single' if 'C-single' in present else present[0]
        rec = data[c][example['sample_key']]
        seg = segs[c, 'R1', 64][example['sample_key']]
        yes = sum(a == 'yes' for a in rec['answer'])
        text = (f'예를 들어 영상 {case(c, example)}의 query는 길이 {example["duration"]:.1f}초 영상과 문장 “{example["query"]}”의 짝이고 GT는 {span(example["gt"])}입니다. '
                f'probe 시각은 {example["times"][0]:.1f}초, {example["times"][1]:.1f}초, …, {example["times"][-1]:.1f}초의 64개입니다. {c}에서 모델은 이 중 {yes}개에 yes라고 답했습니다. ')
        text += ('R1에서 합이 양수인 묶음이 없어 구간을 만들지 못했습니다.' if seg['no_segment'] else f'R1은 이 답에서 {seg["start"]:.1f}~{seg["end"]:.1f}초를 구간으로 냈고 GT와의 tIoU는 {seg["iou"]:.3f}입니다.')
        text += f' 같은 query에서 A greedy가 쓴 구간은 {span(example["greedy"])}이고 tIoU는 {example["greedy_iou"]:.3f}입니다. 링크에서 시각별 입력과 답을 볼 수 있습니다.'
        out += [text, '']

    # ---------------- headline table
    body = [['A greedy', f'{g["queries"]}/{total}', points(g['greedy_miou']), f'{g["greedy_r03"]:.2f}', f'{g["greedy_r05"]:.2f}', f'{g["greedy_r07"]:.2f}', '—']]
    for c in present:
        r = row_of(c)
        body.append([f'{c} · R1', f'{r["queries"]}/{total}', points(r['miou']), f'{r["r03"]:.2f}', f'{r["r05"]:.2f}', f'{r["r07"]:.2f}', sign(r['d_miou'] * 100)])
    body.append(['규칙 상한 · R1', f'{g["queries"]}/{total}', points(g['miou']), f'{g["r03"]:.2f}', f'{g["r05"]:.2f}', f'{g["r07"]:.2f}', sign(g['d_miou'] * 100)])
    lead = sorted(present, key=lambda c: -row_of(c)['miou'])
    out += ['## pilot 900에서 어떤 결과가 나왔나?', '',
            ('예/아니오로 물어 합친 세 방식 모두 구간을 직접 쓴 A greedy보다 mIoU가 낮았습니다. ' if len(present) == 3 and all(row_of(c)['d_miou_hi'] < 0 for c in present)
             else '예/아니오로 물어 합친 방식과 구간을 직접 쓴 A greedy의 mIoU는 다음과 같습니다. ') + f'A greedy는 {points(g["greedy_miou"])}점이고, 주 규칙 R1로 합친 '
            + ', '.join(f'{c} {points(row_of(c)["miou"])}점' for c in lead) + '입니다. 아래 표는 probe 64개를 모두 쓰고 구간을 만들지 못한 query를 0점으로 둔 결과입니다. ‘A greedy 대비’는 같은 query끼리 mIoU를 비교한 값입니다.', '',
            table(['방식', '평가 수', 'mIoU', 'R@0.3', 'R@0.5', 'R@0.7', 'A greedy 대비(점)'], body), '',
            '예측과 GT가 겹친 시간 길이를 두 구간을 합친 시간 길이로 나누면 tIoU입니다. mIoU는 그 평균에 100을 곱한 점수입니다. R@τ는 반올림 전 tIoU가 τ 이상인 query의 비율(%)입니다. 네 지표 모두 클수록 좋고 구간을 만들지 못한 query는 0점입니다. '
            f'A greedy의 {points(g["greedy_miou"])}점은 기존 deterministic rollout 보고서의 mIoU {num(g["greedy_miou"])}과 같은 값입니다.', ''] + figure('performance', '방식별 mIoU와 R@0.3, R@0.5, R@0.7') + [
            f'규칙 상한은 모델 답 대신 정답 label을 같은 규칙에 넣은 값입니다. 시각을 64개로 나눈 것만으로 잃는 점수는 100점에서 {points(g["miou"])}점까지이고, 그 아래의 차이는 시각별 답이 참 label과 달라서 생깁니다.', '']

    # ---------------- main comparison
    pair = {(p['left'], p['right'], p['fill']): p for p in compare['paired']}

    def verdict(p, a, b):
        return '이 구간은 0을 포함하므로 어느 쪽이 더 낫다고 결론 내리기 어렵습니다.' if p['lo'][0] <= 0 <= p['hi'][0] else f'이 표본에서는 {josa(a if p["lo"][0] > 0 else b, "이가")} 더 높은 성능을 보였습니다.'

    def unsure(p):
        names = [m for i, m in enumerate(['mIoU', 'R@0.3', 'R@0.5', 'R@0.7']) if p['lo'][i] <= 0 <= p['hi'][i]]
        return f' {", ".join(names)} 차이의 신뢰구간은 0을 포함합니다.' if names and len(names) < 4 else ''

    def pair_table(p, a, b):
        names = ['mIoU', 'R@0.3', 'R@0.5', 'R@0.7']
        return table(['지표', b, a, f'{a} − {b}', '95% 신뢰구간'], [[names[i], f'{p["b"][i]:.2f}', f'{p["a"][i]:.2f}', sign(p['delta'][i]), f'{sign(p["lo"][i])} ~ {sign(p["hi"][i])}'] for i in range(4)])
    if 'C-single' in present:
        p, k = pair['C-single', 'A greedy', 'zero'], compare['change']['C-single']
        f = pair['C-single', 'A greedy', 'greedy']
        out += ['## 한 장면만 본 방식은 구간을 직접 쓴 방식보다 정확했나?', '',
                f'pilot 900 query {p["queries"]}개에서 C-single의 mIoU는 {p["a"][0]:.2f}점, A greedy는 {p["b"][0]:.2f}점입니다. 차이는 {sign(p["delta"][0])}점이며 95% 신뢰구간은 {sign(p["lo"][0])}~{sign(p["hi"][0])}점입니다. ' + verdict(p, 'C-single', 'A greedy'), ''] \
            + figure('paired', '방식 간 mIoU 차이와 95% 신뢰구간') + [
                pair_table(p, 'C-single', 'A greedy'), '',
                f'같은 query의 두 결과가 한 쌍입니다. 이 쌍을 유지하며 영상 {videos}개를 복원 추출하는 과정을 {p["draws"]:,}회 반복해 차이의 2.5번째와 97.5번째 백분위수를 구했습니다(seed 42). mIoU 차이는 점, R 차이는 %p입니다.', '',
                f'query별로는 C-single이 {k["up"]}개에서 높고 {k["down"]}개에서 낮았으며 {k["same"]}개에서는 같았습니다. 각 query의 tIoU는 반올림하기 전에 비교합니다. C-single이 구간을 만들지 못한 query는 {k["no_segment"]}개이고 이 query의 tIoU는 0입니다. '
                f'구간을 만들지 못한 query에 A greedy의 구간을 대신 넣으면 C-single은 {f["a"][0]:.2f}점이 되고 차이는 {sign(f["delta"][0])}점(95% 신뢰구간 {sign(f["lo"][0])}~{sign(f["hi"][0])}점)입니다.', ''] \
            + figure('samples', 'query별 tIoU 변화의 분포')
        for phrase, key in (('C-single이 가장 크게 앞선', 'best'), ('A greedy가 가장 크게 앞선', 'worst')):
            if k[key] is not None:
                r = rows[k[key]]
                s = segs['C-single', 'R1', 64][r['sample_key']]
                out += [f'{phrase} 사례는 {case("C-single", r)}입니다. GT는 {span(r["gt"])}입니다. A greedy는 {span(r["greedy"])}를, C-single은 {span(None if s["no_segment"] else [s["start"], s["end"]])}를 냈습니다. tIoU는 각각 {r["greedy_iou"]:.3f}, {s["iou"]:.3f}입니다. 링크에서 세 방식의 시각별 입력과 답을 나란히 볼 수 있습니다.', '']
        others = [p for p in compare['paired'] if not (p['left'] == 'C-single' and p['right'] == 'A greedy')]
        out += ['나머지 비교도 같은 방법으로 구했습니다. mIoU 차이는 점, R 차이는 %p이고 괄호는 95% 신뢰구간입니다.', '',
                table(['비교', 'mIoU 차이', 'R@0.3 차이', 'R@0.5 차이', 'R@0.7 차이'], [[p['label']] + [f'{sign(p["delta"][i])} ({sign(p["lo"][i])} ~ {sign(p["hi"][i])})' for i in range(4)] for p in others]), '']
        if ('C-grid', 'C-single', 'zero') in pair and ('B', 'C-single', 'zero') in pair:
            pg, pb = pair['C-grid', 'C-single', 'zero'], pair['B', 'C-single', 'zero']
            out += [f'아홉 칸을 본 C-grid의 mIoU는 한 장면만 본 C-single보다 {sign(pg["delta"][0])}점, 영상 전체와 시각을 글로 받은 B의 mIoU는 C-single보다 {sign(pb["delta"][0])}점입니다. '
                    + verdict(pg, 'C-grid', 'C-single').replace('이 구간은', 'C-grid와 C-single의 mIoU 차이 구간은').replace('이 표본에서는', 'mIoU로는 C-grid와 C-single 사이에서') + unsure(pg)
                    + ' ' + verdict(pb, 'B', 'C-single').replace('이 구간은', 'B와 C-single의 mIoU 차이 구간은').replace('이 표본에서는', 'mIoU로는 B와 C-single 사이에서') + unsure(pb)
                    + ' 여러 비교를 함께 냈으며 다중 비교 보정은 하지 않았습니다.', '']

    # ---------------- kept or lost
    out += ['## A greedy가 맞힌 구간을 유지했나?', '',
            'A greedy의 tIoU가 0.5 미만이었던 query 중 해당 방식에서 0.5 이상이 된 비율이 교정률입니다. A greedy가 0.5 이상이었던 query 중 해당 방식에서 0.5 미만으로 떨어진 비율이 훼손율입니다. 교정률은 높을수록, 훼손율은 낮을수록 좋습니다. 상승과 하락은 0.5 기준을 넘었는지와 무관하게 각 query의 실제 tIoU가 A greedy보다 높은지 낮은지를 셉니다.', '',
            table(['방식', '상승', '하락', '동률', '교정률', '훼손율', '구간 없음'], [[f'{c} · R1', k['up'], k['down'], k['same'], f'{k["corrected"]}/{k["wrong"]} ({pct(k["corrected"], k["wrong"])})', f'{k["harmed"]}/{k["correct"]} ({pct(k["harmed"], k["correct"])})', k['no_segment']]
                                                                       for c in present for k in [compare['change'][c]]]), '',
            f'probe 64개, 구간 없음 0점 기준이며 분모는 A greedy가 0.5 미만인 query {compare["change"][present[0]]["wrong"]}개와 0.5 이상인 query {compare["change"][present[0]]["correct"]}개입니다.', '']

    # ---------------- table 1
    def interval_table(fill):
        body = [['A greedy'] + [points(index[s, 'upper', 'R1', 64, 'zero']['greedy_miou']) + f' (n={index[s, "upper", "R1", 64, "zero"]["queries"]})' for s in MAIN_STRATA]]
        for c in present:
            for rule in RULES:
                body.append([f'{c} · {rule}'] + [metric_cell(index.get((s, c, rule, 64, fill))) for s in MAIN_STRATA])
        body.append(['규칙 상한 · R1'] + [metric_cell(index.get((s, 'upper', 'R1', 64, fill))) for s in MAIN_STRATA])
        return table(['방식 · 규칙'] + ['전체', 'Charades', 'ActivityNet', 'QVHighlights', 'pilot 300'], body)
    best = {c: max(RULES, key=lambda rule: row_of(c, rule)['miou']) for c in present}
    cells = [(s, c, rule, fill, index[s, c, rule, 64, fill]) for fill in ('zero', 'greedy') for s in MAIN_STRATA for c in present for rule in RULES if (s, c, rule, 64, fill) in index]
    zero = [x for x in cells if x[3] == 'zero']
    below = sum(x[4]['d_miou_hi'] < 0 for x in zero)
    claim = (f'구간 없음을 0점으로 두면 방식 × 규칙 × 범위 {len(zero)}칸 모두에서 mIoU가 A greedy보다 낮았고 차이의 95% 신뢰구간도 0보다 아래였습니다.' if below == len(zero)
             else f'구간 없음을 0점으로 두면 방식 × 규칙 × 범위 {len(zero)}칸 중 {below}칸에서 차이의 95% 신뢰구간이 0보다 아래였습니다.')
    open_cells = [x for x in cells if x[3] == 'greedy' and x[4]['d_miou_lo'] <= 0 <= x[4]['d_miou_hi']]
    above = [x for x in cells if x[3] == 'greedy' and x[4]['d_miou_lo'] > 0]
    filled = [x for x in cells if x[3] == 'greedy']
    claim += (f' 구간 없음을 A greedy의 구간으로 대체하면 {len(filled)}칸 중 {len(filled) - len(open_cells) - len(above)}칸에서 신뢰구간이 0보다 아래이고, '
              + (f'{len(open_cells)}칸(' + ', '.join(f'{c} · {rule} · {SHORT.get(s, s)}' for s, c, rule, _, _ in open_cells) + ')은 신뢰구간이 0을 포함합니다.' if open_cells else '0을 포함하는 칸은 없습니다.')
              + (f' 신뢰구간이 0보다 위인 칸은 {len(above)}칸입니다.' if above else ''))
    out += ['## 답을 합치는 규칙이나 데이터셋에 따라 결론이 달라지나?', '',
            claim + ' 방식별로 가장 높은 규칙은 ' + ', '.join(f'{c}에서 {best[c]}({points(row_of(c, best[c])["miou"])}점)' for c in present)
            + f'이며 A greedy는 {points(g["greedy_miou"])}점입니다. 아래 표의 각 칸은 mIoU(점)이고 괄호는 같은 query에서 A greedy와의 차이(점)와 95% 신뢰구간입니다. 신뢰구간이 0을 포함하면 이 표본으로는 방향을 정하기 어렵습니다.', '',
            '**표 1-가. 방식 × 규칙별 mIoU, 구간 없음은 0점** (probe 64개)', '', interval_table('zero'), '',
            '**표 1-나. 방식 × 규칙별 mIoU, 구간 없음은 A greedy의 구간으로 대체** (probe 64개)', '', interval_table('greedy'), '']
    notes = [f'{c}의 “전체” 열은 평가한 {n_of[c]}개 query의 값이고 차이도 같은 {n_of[c]}개에서 A greedy와 비교한 값입니다.' for c in present if n_of[c] != total]
    notes.append(f'“전체” 열은 query {total}개(데이터셋별 300개), 데이터셋 열은 300개씩, pilot 300 열은 300개(데이터셋별 100개)입니다. pilot 300은 같은 원자료의 앞 300개이며 독립 표본이 아닙니다. 네 규칙과 세 probe 수를 함께 보고하므로 가장 좋은 칸 하나만 골라 읽으면 낙관적으로 보입니다.')
    out += [' '.join(notes), ''] + figure('rules', '규칙별 mIoU와 A greedy, 규칙 상한')
    body = [['A greedy', g['queries'], points(g['greedy_miou'])] + [f'{g["greedy_" + m]:.2f}' for m in ('r03', 'r05', 'r07')]]
    for c in present:
        r = row_of(c)
        body.append([f'{c} · R1', r['queries']] + [metric_cell(r, m) for m in an.METRICS])
    body.append(['규칙 상한 · R1', g['queries']] + [metric_cell(g, m) for m in an.METRICS])
    out += ['**표 1-다. 주 규칙 R1의 네 지표와 A greedy 대비 차이** (probe 64개, 전체, 구간 없음 0점)', '',
            table(['방식', 'query 수', 'mIoU (차이 [95% 신뢰구간])', 'R@0.3 (차이 %p)', 'R@0.5 (차이 %p)', 'R@0.7 (차이 %p)'], body), '',
            '모든 규칙·probe 수·데이터셋의 R@τ와 영상 길이별·GT 비율별 표는 [부록: 구간 지표 전체](APPENDIX.md)에 있습니다.', '']

    # ---------------- table 2
    body = [['A greedy (probe를 쓰지 않음)'] + [points(g['greedy_miou'])] * 3]
    for c in present:
        body.append([f'{c} · R1'] + [metric_cell(row_of(c, 'R1', n)) for n in (64, 32, 16)])
    body.append(['규칙 상한 · R1'] + [metric_cell(row_of('upper', 'R1', n)) for n in (64, 32, 16)])
    out += ['## probe 수를 줄이면 어떻게 되나?', '',
            '64개 중 하나 걸러 고른 32개(1, 3, 5, …번째)와 셋 걸러 고른 16개(1, 5, 9, …번째)에 같은 규칙을 적용했습니다. 추가 추론은 하지 않았습니다. '
            + 'probe 64개, 32개, 16개 순서로 ' + ', '.join(f'{c} {points(row_of(c)["miou"])}점 → {points(row_of(c, "R1", 32)["miou"])}점 → {points(row_of(c, "R1", 16)["miou"])}점' for c in present) + '입니다.', '',
            '**표 2. probe 수에 따른 R1 mIoU와 규칙 상한** (전체, 구간 없음 0점, 괄호는 A greedy와의 차이(점)와 95% 신뢰구간)', '',
            table(['방식', 'probe 64개', 'probe 32개', 'probe 16개'], body), ''] + figure('probe_count', 'probe 수에 따른 mIoU') + [
            '색 선과 회색 점선 사이의 간격이 시각별 답이 틀려서 잃은 몫이고, 회색 점선과 100점 사이가 시각을 성기게 나눠서 잃은 몫입니다.', '']

    # ---------------- table 3
    reading = {(r['condition'], r['stratum'], r['boundary']): r for r in result['reading']}
    body = []
    for c in present:
        for b in ('포함', '제외'):
            r = reading.get((c, '전체', b))
            if r:
                body.append([c, b, f'{r["probes"]:,}', f'{r["truth_yes"]:,}', f'{r["truth_no"]:,}', pct(r['yes_in_truth_yes'], r['truth_yes']), pct(r['no_in_truth_no'], r['truth_no']), num(r['balanced_accuracy']), num(r['auroc'])])
    out += ['## 시각별 답은 얼마나 맞았나?', '',
            '참 label은 probe 시각이 GT 안이면 yes, 밖이면 no입니다. 민감도는 참 label이 yes인 probe 중 모델이 yes라고 답한 비율, 특이도는 참 label이 no인 probe 중 no라고 답한 비율, 균형 정확도는 둘의 평균입니다. GT 밖 probe가 훨씬 많아 단순 정확도 대신 이 값을 사용합니다. '
            'AUROC는 p(yes)가 GT 안 probe를 GT 밖 probe보다 높게 매기는 정도이며 0.5면 구별하지 못하고 1이면 완전히 구별합니다. 경계 인접은 GT 시작 또는 끝에서 0.5초 이내인 probe입니다.', '',
            ' '.join(f'{josa(c, "은는")} GT 안 probe의 {pct(r["yes_in_truth_yes"], r["truth_yes"])}에 yes라고, GT 밖 probe의 {pct(r["no_in_truth_no"], r["truth_no"])}에 no라고 답했습니다.' for c in present for r in [reading[c, '전체', '포함']]), '',
            '**표 3. 방식별 판독 지표** (전체, probe 64개)', '',
            table(['방식', '경계 인접 probe', 'probe 수', '참 yes', '참 no', '민감도', '특이도', '균형 정확도', 'AUROC'], body, ['---', '---'] + ['---:'] * 7), '']
    body = []
    for c in present:
        r = reading[c, '전체', '포함']
        body.append([c, f'{r["probes"]:,}', f'{r["answers_yes"]:,} ({pct(r["answers_yes"], r["probes"])})', f'{r["answers_no"]:,} ({pct(r["answers_no"], r["probes"])})',
                     f'{r["unclear"]:,} ({pct(r["unclear"], r["probes"], 2)})', f'{r["parse_failure"]:,} ({pct(r["parse_failure"], r["probes"], 2)})', num(r['auroc_query_mean']) + f' (n={r["auroc_queries"]})'])
    out += ['**표 3-나. 답의 구성** (전체, probe 64개)', '',
            table(['방식', 'probe 수', 'yes', 'no', 'unclear', '파싱 실패', 'query별 AUROC 평균'], body), '',
            'unclear와 파싱 실패는 민감도와 특이도에서 맞은 것으로 세지 않았습니다. query별 AUROC 평균은 GT 안과 밖 probe가 모두 있는 query만으로 계산했고 괄호가 그 query 수입니다. 데이터셋별 판독 지표와 경계 인접 probe만의 지표는 [부록](APPENDIX.md)에 있습니다.', ''] \
        + figure('yes_by_position', 'GT로부터의 위치별 yes 비율') + [
            '가로축의 왼쪽은 GT 시작 전, 회색 띠는 GT 안을 4등분한 구간, 오른쪽은 GT가 끝난 뒤이며 거리 단위는 probe 간격(영상 길이 ÷ 64)입니다.', '']

    # ---------------- table 4
    body = []
    for c in present:
        for rule in RULES:
            cells = []
            for n in (64, 32, 16):
                r = row_of(c, rule, n)
                cells += [f'{r["no_segment"]} ({pct(r["no_segment"], r["queries"])})', f'{r["whole_video"]} ({pct(r["whole_video"], r["queries"])})']
            body.append([f'{c} · {rule}', row_of(c, rule)['queries']] + cells)
    body.append(['규칙 상한 · R1', g['queries']] + sum(([f'{u["no_segment"]} ({pct(u["no_segment"], g["queries"])})', f'{u["whole_video"]} ({pct(u["whole_video"], g["queries"])})'] for n in (64, 32, 16) for u in [row_of('upper', 'R1', n)]), []))
    out += ['## 구간을 만들지 못했거나 영상 전체를 고른 query는 얼마나 되나?', '',
            '“구간 없음”은 합이 양수인 묶음이 없는 경우(R0에서는 yes가 하나도 없는 경우)이고, “영상 전체”는 고른 묶음이 첫 probe부터 마지막 probe까지인 경우입니다. 주 규칙 R1과 probe 64개에서 구간 없음은 '
            + ', '.join(f'{c} {row_of(c)["no_segment"]}개' for c in present) + ', 영상 전체는 ' + ', '.join(f'{c} {row_of(c)["whole_video"]}개' for c in present) + f'입니다(각 {total}개 중).', '',
            '**표 4. 구간 없음과 영상 전체인 query 수와 비율** (전체)', '',
            table(['방식 · 규칙', 'query 수', '구간 없음 (64개)', '영상 전체 (64개)', '구간 없음 (32개)', '영상 전체 (32개)', '구간 없음 (16개)', '영상 전체 (16개)'], body), '',
            '열 이름의 괄호는 사용한 probe 수입니다. 규칙 상한의 “구간 없음”은 GT가 짧아 그 안에 들어간 probe가 하나도 없는 query입니다.', '']
    from pointwise_probe_core import rule_scores
    floor = {c: sum(statistics.median(rule_scores('R2', rec['answer'], rec['p_yes'], rec['p_no'])) == -5. for rec in data[c].values()) for c in present}
    out += ['R3에서 “영상 전체”가 많은 것은 규칙의 계산에서 나옵니다. R2 점수는 −5에서 잘리는데, 64개 점수의 중앙값이 그 하한 −5인 query에서는 중앙값을 뺀 점수가 모두 0 이상이 되어 가장 긴 묶음인 영상 전체가 뽑힙니다. 중앙값이 −5인 query는 '
            + ', '.join(f'{c} {floor[c]}개' for c in present) + f'입니다(방식별 {", ".join(str(n_of[c]) for c in present)}개 중).', '']
    seq = result['sequence']
    bins = [b['bin'] for b in seq[present[0]]['flips_bins']] if present else []
    out += ['**표 4-나. query당 답이 바뀐 횟수의 분포** (시간순 답 64개에서 unclear를 뺀 뒤 yes와 no가 뒤집힌 횟수)', '',
            table(['방식', 'query 수', '평균', '중앙값', '90% 지점', '최대'] + [f'{b}회' for b in bins],
                  [[c, s['queries'], f'{s["flips_mean"]:.2f}', f'{s["flips_median"]:g}', s['flips_p90'], s['flips_max']] + [f'{b["queries"]} ({pct(b["queries"], s["queries"])})' for b in s['flips_bins']] for c in present for s in [seq[c]]]), ''] \
        + figure('answer_changes', 'query당 답이 바뀐 횟수의 분포')
    out += ['**표 4-다. 이웃 probe의 오류가 함께 나오는가**', '',
            table(['방식', '전체 오류율 (틀린 probe / 전체)', '앞 probe가 틀렸을 때 다음 probe도 틀린 비율'],
                  [[c, f'{s["errors"]:,} / {s["calls"]:,} ({pct(s["errors"], s["calls"])})', f'{s["both_wrong"]:,} / {s["first_wrong"]:,} ({pct(s["both_wrong"], s["first_wrong"])})'] for c in present for s in [seq[c]]]), '',
            '오류는 답이 참 label과 다른 경우이고 unclear도 오류로 셌습니다. 오른쪽 열이 왼쪽 열보다 크면 오류가 시간상 뭉쳐서 나온다는 뜻입니다.', '']
    dist = [b['bin'] for b in seq[present[0]]['false_yes_bins']] if present else []
    out += ['**표 4-라. 틀린 yes가 GT 경계에서 떨어진 거리** (단위는 probe 간격. 각 칸은 틀린 yes 수 / 그 거리에 있는 GT 밖 probe 수)', '',
            table(['방식', '틀린 yes 수', '거리 중앙값'] + [b.replace(' 이상', '칸 이상') if '이상' in b else f'{b}칸' for b in dist],
                  [[c, f'{s["false_yes"]:,}', num(s['false_yes_median_cells'], 2)] + [f'{b["false_yes"]:,} / {b["truth_no"]:,} ({pct(b["false_yes"], b["truth_no"])})' for b in s['false_yes_bins']] for c in present for s in [seq[c]]]), '']

    # ---------------- table 6
    if result['disagreement']:
        d0 = result['disagreement'][0]
        out += ['## 한 장면과 아홉 칸은 어디서 엇갈렸나?', '',
                f'같은 query의 같은 probe에서 C-single과 C-grid의 답이 다른 경우를 셌습니다. 전체 {d0["probes"]:,}개 probe 중 {d0["differ"]:,}개({pct(d0["differ"], d0["probes"])})에서 답이 엇갈렸고, 그중 C-single이 참 label과 같았던 것이 {pct(d0["single_correct"], d0["differ"])}, C-grid가 같았던 것이 {pct(d0["grid_correct"], d0["differ"])}입니다. 한쪽이 unclear라서 둘 다 참 label과 다른 경우가 “둘 다 틀림”입니다.', '',
                '**표 6. C-single과 C-grid의 답이 엇갈린 probe**', '',
                table(['범위', 'probe 수', '엇갈린 probe', 'C-single이 맞음', 'C-grid가 맞음', '둘 다 틀림', '엇갈린 것 중 경계 인접'],
                      [[SHORT.get(d['stratum'], d['stratum']), f'{d["probes"]:,}', f'{d["differ"]:,} ({pct(d["differ"], d["probes"])})', f'{d["single_correct"]:,} ({pct(d["single_correct"], d["differ"])})',
                        f'{d["grid_correct"]:,} ({pct(d["grid_correct"], d["differ"])})', f'{d["neither"]:,} ({pct(d["neither"], d["differ"])})', f'{d["differ_adjacent"]:,} ({pct(d["differ_adjacent"], d["differ"])})'] for d in result['disagreement']]), '']

    # ---------------- inputs actually seen
    body = []
    for c, p in facts['images'].items():
        sizes = ', '.join(f'{w} × {h} px {n:,}장' for (h, w), n in p['hw'].most_common(3)) + (f' 외 {len(p["hw"]) - 3}가지' if len(p['hw']) > 3 else '')
        body.append([c, f'{p["images"]:,}', f'{p["filled"]:,} / {p["cells"]:,}', f'{p["cells"] - p["filled"]:,}', f'{statistics.mean(p["offset"]):.3f}초 / {max(p["offset"]):.3f}초', f'{statistics.mean(p["tokens"]):.0f}', pct(p['inside'], p['filled']), sizes])
    out += ['## 모델이 실제로 본 입력은 무엇인가?', '',
            'C-single과 C-grid는 probe마다 이미지 한 장을 받습니다. C-single은 한 칸, C-grid는 3×3 배열입니다. C-grid에서 중앙은 probe 시각에 가장 가까운 장면이고 나머지는 0.125초 간격으로 앞뒤 0.5초를 봅니다. 원본의 실제 프레임 시각(PTS)이 영상 범위를 벗어나거나 한 이미지 안에서 중복되는 칸은 회색으로 비웠습니다. 이미지 만들기와 해상도 규칙은 Fine-tuning의 Single·Grid 관측 구현을 그대로 사용했습니다.', '',
            table(['방식', '입력 이미지', '유효 장면 / 전체 칸', '빈칸', '중앙 장면과 probe 시각의 차이 (평균 / 최대)', '이미지당 시각 token 평균', 'GT 안의 장면', '이미지 크기'], body, ['---'] + ['---:'] * 6 + ['---']), '',
            '유효 장면은 회색 빈칸을 뺀 원본 프레임 수입니다. GT 안의 장면 비율은 유효 장면의 PTS가 GT 안에 들어가는 비율입니다. 빈칸이 있는 이미지도 제외하지 않고 그대로 채점했습니다.', '',
            f'원본 영상은 {min(facts["source_fps"]):.2f}~{max(facts["source_fps"]):.2f} FPS입니다. B와 A greedy가 받은 영상은 목표 2 FPS로 균일하게 추출한 것이며 실제 입력은 평균 {statistics.mean(facts["fps"]):.3f} FPS입니다(영상별 서로 다른 프레임 수를 영상 길이로 나눈 뒤 평균, 최소 {min(facts["fps"]):.3f}, 최대 {max(facts["fps"]):.3f}). '
            f'영상 하나에 들어간 프레임은 평균 {statistics.mean(facts["frames"]):.1f}장(최소 {min(facts["frames"])}, 최대 {max(facts["frames"])})이고, 인접한 두 프레임을 시간축으로 합치므로 프레임 수가 홀수인 {sum(p > 0 for p in facts["padding"])}개 query에는 마지막 프레임을 한 번 더 넣었습니다. '
            f'영상 입력의 시각 token은 query당 평균 {statistics.mean(facts["video_tokens"]):,.0f}개입니다. C-single과 C-grid는 64개 시각이 영상 길이에 비례하므로 일정한 FPS를 적용하지 않습니다. query마다 64를 영상 길이로 나눈 값의 평균은 {statistics.mean(64 / r["duration"] for r in rows):.2f} FPS입니다.', '']

    # ---------------- cost
    gr = cost['greedy']
    body = [['A greedy', f'{gr["queries"]}/{total}', f'{total:,}', big(gr['input_tokens']['mean']), '—', seconds(gr['seconds']['all']['mean']), seconds(gr['seconds']['all']['median']), seconds(gr['seconds']['all']['max']), '—', '—']]
    for c in present:
        e = C.get(c, {})
        if not e.get('stage_seconds'):
            body.append([c, f'{n_of[c]}/{total}', f'{n_of[c] * PROBES:,}'] + ['—'] * 7)
            continue
        q = e['query_wall']['all']
        body.append([c, f'{e["queries"]}/{total}', f'{e["forward_passes"]:,}', big(e['input_tokens_per_query']['mean']), big(e['computed_tokens_per_query']['mean']),
                     seconds(q['mean']), seconds(q['median']), seconds(q['max']), one(e['calls_per_second']), gib(e['peak_allocated_bytes'])])
    have = [c for c in present if C.get(c, {}).get('stage_seconds')]
    prep = cost['image_preparation']
    out += ['## 추론에 시간이 얼마나 들었나?', '',
            '답을 생성하지 않고 호출마다 순전파 한 번으로 첫 답 위치의 확률만 계산했습니다. 추론에 ' + ', '.join(f'{c} {seconds(C[c]["wall_seconds"])}초' for c in have)
            + f'가 걸렸고, C-single과 C-grid의 이미지는 추론 전에 CPU 작업자 {prep["workers"]}개로 {seconds(prep["wall_seconds"])}초 동안 따로 만들었습니다. GPU 메모리는 해당 방식에서 최대로 할당한 양입니다.', '',
            '**표 5. 방식별 비용 요약** (query당 값은 평가한 query의 평균)', '',
            table(['방식', '평가 수', '순전파 횟수', 'query당 입력 token (64개 호출 합)', 'query당 실제 계산한 token', 'query당 시간 평균 (초)', '중앙값 (초)', '최대 (초)', '초당 호출 수', 'GPU 최대 할당'], body), '',
            'A greedy의 시간은 기존 실행이 남긴 영상 입력 계산 시간과 첫 답 생성 시간의 합이고 프레임 읽기와 전처리는 들어 있지 않습니다. A greedy의 입력 token은 query당 한 번의 값입니다. B와 C의 “query당 시간”은 GPU 프로세스에서 입력을 기다린 시간, 순전파, 저장을 합한 값입니다. '
            'B는 64개 질문에 공통인 앞부분(영상)을 한 번만 계산해 다시 쓰므로 “실제 계산한 token”이 “입력 token”보다 작습니다.', ''] + (figure('stages', '방식별 query당 단계별 시간') if 'stages' in made else []) + [
            '입력 읽기와 전처리는 GPU가 기다리지 않도록 별도 thread에서 앞서 했으므로 막대 길이가 실제 경과 시간과 같지는 않습니다. 단계별 합계, 메모리, 디스크, 사건 기록, 환경은 [부록: 시간과 자원 기록](APPENDIX_COMPUTE.md)에 있습니다.', '']

    # ---------------- batching and equality
    lines_ = []
    for c in have:
        e = C[c]
        spread = e['batch_rows_spread']
        lines_.append(f'{josa(c, "은는")} 순전파 {e["forward_passes"]:,}회에 한 번당 ' + (f'{spread["min"]}개씩' if spread['min'] == spread['max'] else f'{spread["min"]}~{spread["max"]}개(평균 {spread["mean"]:.1f}개)') + ' 호출을 넣었습니다.')
    out += ['## 몇 개의 호출을 함께 처리했나?', '',
            'C-single과 C-grid는 한 query의 64개 호출을 한 번에 넣었습니다. B는 영상 앞부분을 한 번 계산해 보관한 뒤, 질문 뒷부분의 token 길이가 같은 호출끼리 묶고 보관하는 계산 결과가 64 GiB를 넘지 않게 한 번에 넣는 수를 제한했습니다. ' + ' '.join(lines_), '']
    if 'B' in have and C['B'].get('tokens_saved_by_reuse') is not None:
        e = C['B']
        out += [f'B에서 앞부분을 다시 써서 줄어든 token은 {e["tokens_saved_by_reuse"]:,}개입니다. 다시 쓰지 않았다면 읽었을 {e["input_tokens_logical"]:,}개의 {pct(e["tokens_saved_by_reuse"], e["input_tokens_logical"])}입니다.', '']
    sm = cost['smoke']
    if sm.get('wall_seconds'):
        est = sm.get('estimate_seconds') or {}
        out += [f'본 실행 전 6개 query(데이터셋별 2개)로 처리 속도를 측정했습니다. 이 smoke test는 {seconds(sm["wall_seconds"])}초가 걸렸고 위 합계에 넣지 않았습니다. 여기서 낸 {total}개 query 예상 시간은 '
                + ', '.join(f'{dict(image_preparation="이미지 준비").get(k, k)} {v / 60:.0f}분' for k, v in est.items()) + '이었습니다.', '']
    judgment = read(root / 'validation/equality_judgment.json') if (root / 'validation/equality_judgment.json').exists() else None
    if judgment:
        name = dict(batched_reuse='묶음 + 앞부분 재사용', single_reuse='한 행씩 + 앞부분 재사용', full_bf16='질문 전체를 한 번에 (BF16)', full_float32='질문 전체를 한 번에 (float32)',
                    batched='64개 묶음 (BF16)', single='한 행씩 (BF16)', float32='float32')
        out += ['## 묶어서 계산한 값은 하나씩 계산한 값과 같은가?', '',
                '호출을 묶거나 앞부분을 다시 써서 계산한 값이 호출을 하나씩 계산한 값과 같은지를 본 실행 전에 6개 query(데이터셋별 2개, 방식별 호출 384개)에서 확인했고, 세 방식 모두 아래 기준을 통과했습니다. '
                '처음 고정한 기준은 “확률이 가장 큰 token이 같고 p(yes) 차이 0.01 이내”였습니다. BF16 계산은 같은 호출을 다른 묶음 크기로 돌리기만 해도 이보다 크게 달라져서, 사용자가 2026-12-29에 기준을 다음으로 바꿨습니다. '
                '같은 가중치를 float32로 계산한 값을 기준값으로 두고, (1) 묶은 경로의 평균 오차가 하나씩 계산한 BF16 경로의 평균 오차의 1.5배 이내이고, (2) 두 경로에서 확률이 가장 큰 token이 달라진 호출이 2% 이내이며, (3) 달라진 방향이 yes→no나 no→yes 한쪽으로 쏠리지 않으면 통과입니다. '
                '쏠림은 달라진 호출이 있을 때 두 방향의 수를 양쪽 이항검정(p = 0.5, 유의수준 0.05)으로 판정하기로 했고, 달라진 호출이 없으면 통과입니다.', '']
        body = []
        for c in CONDITIONS:
            j = judgment['conditions'].get(c)
            if not j:
                continue
            for k in j.get('comparisons', []):
                body.append([c, name.get(k['single_path'], k['single_path']), f'{k["float32_calls"]} / {k["calls"]}', f'{k["mean_error_batched"]:.5f}', f'{k["mean_error_single"]:.5f}', f'{k["mean_error_ratio"]:.3f}',
                             f'{k["top_token_changed"]} ({k["top_token_changed_rate"] * 100:.2f}%)', f'{k["yes_to_no"]} / {k["no_to_yes"]}', '통과' if k['passed'] else '통과 못함'])
            if not j.get('comparisons'):
                body.append([c, '한 행씩 (BF16)', f'0 / {j["calls"]}', '—', '—', '1.000 (두 경로의 값이 모든 호출에서 같음)', f'{j["top_token_changed"]} (0.00%)', '0 / 0', '통과' if j['passed'] else '통과 못함'])
        out += ['**표 7. 바뀐 기준에 따른 판정** (오차는 float32 기준값과의 p(yes) 차이 절댓값의 평균)', '',
                table(['방식', '하나씩 계산한 경로', 'float32 기준값이 있는 호출 / 전체', '묶은 경로의 평균 오차', '하나씩 경로의 평균 오차', '비율 (1.5 이내)', 'token이 달라진 호출 (2% 이내)', 'yes→no / no→yes', '판정'], body,
                      ['---', '---'] + ['---:'] * 6 + ['---']), '']
        for c, tag in (('B', '나'), ('C-single', '다'), ('C-grid', '라')):
            pc = judgment['conditions'].get(c, {}).get('pairs')
            if pc:
                out += [f'**표 7-{tag}. {c}에서 계산 경로 쌍별 p(yes) 차이**', '',
                        table(['경로 1', '경로 2', '비교한 호출', '최대', '평균', '95% 지점', '0.01 초과 호출', 'token이 달라진 호출'],
                              [[name.get(k.split(' vs ')[0], k.split(' vs ')[0]), name.get(k.split(' vs ')[1], k.split(' vs ')[1]), v['calls'], f'{v["max"]:.4f}', f'{v["mean"]:.5f}', f'{v["p95"]:.4f}', v['over_0_01'], v['top_token_differs']] for k, v in pc.items()],
                              ['---', '---'] + ['---:'] * 6), '']
        notes = ['B는 “하나씩 계산한 경로”를 두 가지로 읽을 수 있어 둘 다 판정했습니다. 질문 전체를 호출마다 한 번에 넣는 경로와, 앞부분은 다시 쓰되 뒷부분을 한 행씩 넣는 경로입니다.']
        bj = judgment['conditions'].get('B', {}).get('comparisons', [{}])[0]
        if bj and bj.get('float32_calls') != bj.get('calls'):
            notes.append(f'B의 float32 기준값은 384개 호출 중 {bj["float32_calls"]}개에만 있습니다.')
        vs32, same = [], True
        for c in CONDITIONS:
            pc = judgment['conditions'].get(c, {}).get('pairs') or {}
            key = 'batched_reuse vs full_float32' if c == 'B' else 'batched vs float32'
            if key in pc:
                vs32.append(f'{c} {pc[key]["top_token_differs"]}개(최대 p(yes) 차이 {pc[key]["max"]:.3f})')
                singles = ['single_reuse vs full_float32', 'full_bf16 vs full_float32'] if c == 'B' else ['single vs float32']
                same = same and all(pc[k]['top_token_differs'] == pc[key]['top_token_differs'] for k in singles)
        if vs32:
            notes.append('BF16으로 묶어 계산한 값과 float32 기준값 사이에서는 확률이 가장 큰 token이 달라진 호출이 384개 중 ' + ', '.join(vs32) + '였습니다. '
                         + ('하나씩 계산한 BF16 경로도 float32와 같은 수의 호출에서 token이 달랐으므로 이 차이는 묶음이 아니라 BF16 계산에서 나온 것입니다. ' if same else '')
                         + '이 값은 바뀐 기준의 판정 항목이 아닙니다. float32 기준값은 attention 구현이 sdpa여서(본 실행은 FlashAttention 2) 그 차이도 함께 들어 있습니다.')
        if (root / 'validation/equality_float32_completion.json').exists():
            notes.append('C-single·C-grid의 float32 기준값과 B의 긴 영상 2개 query의 나머지 112개 호출은 시간 기록을 흐리지 않도록 본 실행이 끝난 뒤에 측정했습니다. 본 실행 전에 판정에 쓴 것은 B의 272개 호출과, C의 묶은 값과 하나씩 계산한 값이 모든 호출에서 같다는 사실이었고, 측정을 채운 뒤에도 판정은 같습니다.')
        notes.append(f'이 확인은 6개 query에 대한 것이고 {total}개 전체에서 다시 확인한 것은 아닙니다. 원자료는 [판정 기록]({rel}/validation/equality_judgment.json)과 [B 진단 기록]({rel}/validation/b_equality_diagnostic.json)입니다.')
        out += [' '.join(notes), '']

    # ---------------- conditions, exclusions, deviations, limits
    env = cost.get('environment') or {}
    out += ['## 실험 조건과 해석 범위', '',
            f'Qwen3-VL-8B-Instruct를 LoRA 없이 H200 한 장에서 BF16, FlashAttention 2, seed 42로 실행했습니다. B의 영상 입력은 A greedy와 같은 2 FPS 입력을 hash로 대조해 그대로 사용했고, 인접 프레임 두 장은 시간축으로 합칩니다. '
            'probe 시각은 i번째가 (i − 0.5) × 영상 길이 ÷ 64이며 0.1초로 반올림했습니다. 영상 길이는 A greedy의 입력에 기록된 디코딩 길이(프레임 수 ÷ 원본 FPS)이고 QVHighlights 일부에서 annotation의 길이와 최대 1.5초 다릅니다. 방식별 질문 원문은 [실행 명세](SPEC.md)와 결과 화면의 “조건별 질문 원문”에 있습니다.', '',
            '집계와 제외는 다음과 같습니다.', '']
    items = []
    for c in CONDITIONS:
        held = scope.get('held', {}).get(c)
        if held:
            items.append(f'- **{c}는 실행하지 않았습니다.** 기록된 사유: {held["reason"]}.')
        elif n_of[c] not in (0, total):
            items.append(f'- **{c}는 {scope_note(c)}만 실행했습니다.** 사유: {scope.get("reason") or scope.get("released", {}).get(c, {}).get("note", "실행 범위 기록 참조")}.')
        rel_entry = scope.get('released', {}).get(c)
        if rel_entry:
            how = '64개 질문에 공통인 앞부분을 한 번 계산해 다시 쓰고 뒷부분을 묶어 계산하는 방식 그대로' if rel_entry.get('mode') == 'reuse' else '앞부분 재사용 없이 호출마다 질문 전체를 계산하는 방식으로'
            over = [m for m in smoke.get('mismatches', []) if m['check'].startswith(c + ' ')]
            kinds = Counter(m['check'][len(c) + 1:] for m in over)
            label = dict(batch_vs_single='묶음 대 한 행씩', prefix_reuse_vs_full='앞부분 재사용 대 질문 전체', repeat='같은 계산의 반복')
            found = (f'6개 query 384개 호출에서 p(yes) 차이가 0.01을 넘은 비교가 {len(over)}개(' + ', '.join(f'{label.get(k, k)} {n}개' for k, n in kinds.items())
                     + f')였으며 확률이 가장 큰 token이 달라진 호출은 {sum(m["top"][0] != m["top"][1] for m in over)}개였습니다')
            items.append(f'- **{c}는 smoke test에서 처음 고정한 동일성 기준을 넘어 한 번 멈췄습니다.** {found}. 멈추고 보고한 뒤 사용자 결정에 따라 {how} query {rel_entry.get("queries")}개를 실행했고, 기준은 [묶어서 계산한 값은 하나씩 계산한 값과 같은가?](#묶어서-계산한-값은-하나씩-계산한-값과-같은가)에 적은 것으로 바뀌었습니다.')
    if smoke.get('checks'):
        for c in CONDITIONS:
            chk = smoke['checks'].get(c)
            if chk:
                w = chk['worst_p_yes_difference']
                items.append(f'- smoke test의 {c}: 묶음 대 단일 호출의 p(yes) 최대 차이 {w["batch_vs_single"]:.4f}' + (f', 앞부분 재사용 대 질문 전체의 최대 차이 {w["prefix_reuse_vs_full"]:.4f}' if c == 'B' else '') + f', 파싱 실패 {chk["parse_failure_rate"] * 100:.2f}% ({chk["calls"]}개 호출).')
    for c in present:
        missing = total - n_of[c] if scope.get('queries', {}).get(c, total) == total else scope['queries'][c] - n_of[c]
        if missing > 0 and not scope.get('held', {}).get(c):
            items.append(f'- {c}: 실행 범위의 query 중 {missing}개는 결과 파일이 없어 집계에서 빠졌습니다.')
    items.append('- 집계에서 뺀 query는 없습니다. 실행한 방식의 모든 query와 모든 probe를 표에 넣었습니다.' if all(n_of[c] in (0, total) or scope.get('queries', {}).get(c) == n_of[c] for c in CONDITIONS)
                 else '- 위에 적은 것 외에 집계에서 뺀 query는 없습니다.')
    for c in present:
        r = reading[c, '전체', '포함']
        items.append(f'- {c}의 파싱 실패는 {r["parse_failure"]:,}개, unclear는 {r["unclear"]:,}개입니다({r["probes"]:,}개 호출 중). 파싱 실패 2% 기준을 넘지 않았습니다.' if r['parse_failure'] / r['probes'] <= .02 else f'- {c}의 파싱 실패는 {r["parse_failure"]:,}개로 2% 기준을 넘었습니다.')
    for c in ('C-single', 'C-grid'):
        b = result['blank_images'].get(c)
        if b:
            items.append(f'- C-single 이미지 {b["images"]:,}장 중 probe 시각에서 0.5초 이내에 프레임이 없어 회색 빈 이미지가 된 것은 {b["images_all_blank"]:,}장입니다.' if c == 'C-single'
                         else f'- C-grid 이미지 {b["images"]:,}장의 칸 {b["cells"]:,}개 중 프레임이 들어간 칸은 {b["cells_filled"]:,}개입니다. 빈칸이 하나라도 있는 이미지는 {b["images_with_blank_cell"]:,}장이며 그대로 채점했습니다.')
    items.append(f'- GT 안에 probe가 하나도 없는 query는 probe 64개 기준 {row_of("upper", "R1", 64)["no_segment"]}개입니다. 이 query는 참 label이 모두 no여서 규칙 상한에서도 0점입니다.')
    items.append(f'- GT 끝이 영상 길이보다 큰 query는 {sum(r["gt"][1] > r["duration"] for r in rows)}개입니다. GT는 자르지 않고 그대로 채점했습니다.')
    out += items + ['', '지시와 다르게 정했거나 지시에 없어 정한 것은 다음과 같습니다.', '',
                    f'- A greedy의 수치는 기존 deterministic rollout pilot 900 실행(`{os.path.relpath(SOURCE, ROOT)}`)의 첫 답을 그대로 읽었고, 채점도 그 보고서의 규칙(자르지 않고 반올림하지 않은 tIoU)을 사용했습니다. 다시 계산한 mIoU는 pilot 900에서 {result["greedy"]["900"]["recomputed"][0]:.4f}, pilot 300에서 {result["greedy"]["300"]["recomputed"][0]:.4f}이며 기존 보고값과 일치합니다.',
                    '- probe 32개·16개 판은 1번째 probe부터 시작합니다. 동점일 때는 더 긴 묶음, 그래도 같으면 더 앞선 묶음을 골랐습니다.',
                    '- unclear의 token 변형 중 한 token으로 끝나지 않는 것은 첫 조각으로 셌습니다. 합산한 token은 [실행 명세](SPEC.md)에 있습니다.',
                    '- 비용 표는 기존 probability_budget과 같은 위치에 두되, 지시대로 query × 방식당 한 행으로 만들었습니다.',
                    '- 결과 폴더는 `pilot/900` 하나이고 pilot 300 수치는 같은 원자료의 앞 300개로 이 보고서 안에 냈습니다.',
                    '- 본문 표의 mIoU는 Fine-tuning 보고서와 같은 100점 만점의 점수로 적었습니다. 내려받는 표의 tIoU는 0~1 값 그대로입니다.',
                    '- 방식 사이의 차이(C-grid − C-single 등)와 교정률·훼손율은 지시에 없던 집계로, 저장된 구간에서 사후에 계산했습니다.']
    if scope.get('held') or scope.get('released'):
        out += ['- 실행 명세에는 검증에서 하나라도 기준을 넘으면 본 실행을 시작하지 않는다고 적었습니다. 실제로는 기준을 넘은 방식만 멈추고, 묶음과 단일 호출의 결과가 완전히 같았던 C-single과 C-grid는 고정한 순서대로 먼저 시작했습니다. 이 판단과 그 뒤의 결정은 실행 명세의 “smoke test 뒤 실행 범위”에 기록했습니다.',
                '- 쏠림을 판정하는 방법(양쪽 이항검정, 유의수준 0.05)은 지시에 없어 정했습니다.']
    edges, edge_greedy = threshold_edges(rows, segs)
    main_edges = [f'{c}의 R@{t} {edges[(c, "R1", 64), t]}개' for c in present for t in ('0.3', '0.5', '0.7') if edges[(c, 'R1', 64), t]]
    edge_note = ('- tIoU는 기존 채점과 같은 부동소수점 계산을 그대로 사용했습니다. tIoU가 기준값 τ와 수학적으로 정확히 같은 query는 계산 오차 때문에 τ 미만으로 판정될 수 있습니다. 구간 끝을 유리수로 다시 계산하면 판정이 달라지는 query는 주 규칙 R1·probe 64개에서 '
                 + (', '.join(main_edges) if main_edges else '없습니다') + ('입니다' if main_edges else '') + f'(query 1개는 R@τ 0.11%p). 모든 방식 × 규칙 × probe 수 가운데 가장 많은 칸은 {max(edges.values())}개이고 A greedy에서는 {edge_greedy}개입니다. mIoU에는 영향이 없습니다.')
    out += ['', '결론을 읽을 때의 한계는 다음과 같습니다.', '',
            f'- 이 표본은 데이터셋별로 같은 수를 뽑고 영상 길이와 GT 비율의 부족한 구간을 보완한 진단용 pilot이며 전체 benchmark의 무작위 표본이 아닙니다. 수치는 이 {total}개 query에 대한 값입니다.',
            '- 모델은 한 종류이고 seed 하나로 한 번 계산했습니다. 답을 생성하지 않고 첫 위치의 확률만 읽었으며, 확률이 가장 큰 token을 답으로 삼았으므로 greedy로 첫 token을 생성했을 때와 같은 답입니다.',
            '- C-single과 C-grid는 영상을 받지 않고 B는 이미지를 따로 받지 않습니다. 입력의 양, 해상도, 시각을 알려 주는 방법이 함께 달라지므로 방식 간 차이를 어느 한 요소의 효과로 단정할 수 없습니다.',
            edge_note,
            '- 이번 1차에는 모델이 구간을 다시 쓰는 단계가 없습니다. 2차는 시작하지 않았습니다.',
            f'- 환경: {env.get("nvidia_smi", "GPU 기록 없음")}, torch {env.get("torch", "—")}, transformers {env.get("transformers", "—")}. cohort SHA-256은 `{CONFIG["cohort_sha256"]}`입니다.', '']

    # ---------------- downloads and rerun
    links = [('호출 단위 표 CSV', 'analyses/probe_table.csv.gz'), ('query 단위 표 CSV', 'analyses/query_table.csv.gz'), ('query 단위 비용 표 CSV', 'compute_cost/statistics/query_costs.csv.gz'),
             ('방식 단위 비용 요약 JSON', 'compute_cost/statistics/summary.json'), ('집계 원본 JSON', 'analyses/summary.json')]
    out += ['## 자료 내려받기', '', ' / '.join(f'[{text}]({rel}/{path})' for text, path in links if (root / path).exists()), '',
            '호출 단위 표는 방식 × query × probe마다 한 행(시각, 실제 프레임 PTS, 참 label, 경계 인접, 답, 세 확률, 입력 token, 시간)이고, query 단위 표는 query마다 한 행(GT, A greedy 구간, 방식 × 규칙 × probe 수별 구간과 tIoU, 구간 없음 여부)입니다. query 단위 표의 tIoU는 반올림하지 않은 값이어서 본문의 R@τ를 그대로 다시 계산할 수 있습니다.', '',
            '## 실행과 재개', '',
            '추론이 중단되면 다음 명령으로 끝난 query를 건너뛰고 이어서 실행합니다.', '',
            '```bash\ncd /home/irteam/experiments/zero-shot\nPYTHONPATH=_lib .venv/bin/python -B _lib/pointwise_probe_manage.py launch\n```', '',
            '저장된 결과만으로 표, 그림, 보고서, 결과 화면을 다시 만들 때는 다음 명령을 사용합니다. 모델 추론은 하지 않습니다.', '',
            '```bash\ncd /home/irteam/experiments/zero-shot\nPYTHONPATH=_lib .venv/bin/python -B _lib/pointwise_probe_report.py\n```', '',
            f'원자료는 `{os.path.relpath(root, ROOT)}/` 아래 `probes/<방식>/<sample_key>.json`(호출 결과), `observations/<sample_key>.json`(이미지 출처), `compute_cost/`(비용), `validation/`(검증), `metadata/`(설정과 상태), `code/`(추론에 쓴 코드 사본)에 있습니다.', '']
    (results / 'REPORT.md').write_text('\n'.join(out))
    appendix(result, index, present, n_of, results, rel)
    appendix_compute(cost, present, n_of, results, rel, scope)


def appendix(result, index, present, n_of, results, rel):
    out = ['# Pointwise probe · 부록: 구간 지표 전체', '',
           'Zero-shot pilot 900 query에서 [본문](REPORT.md)의 표를 모든 규칙, probe 수, 데이터셋으로 펼친 것입니다. mIoU는 100점 만점의 점수, R@τ는 %입니다. 각 칸의 괄호는 같은 query에서 A greedy와의 차이(mIoU는 점, R@τ는 %p)와 영상 단위 paired bootstrap 5,000회의 95% 신뢰구간입니다. “0점”은 구간 없음을 tIoU 0으로, “A 대체”는 구간 없음을 A greedy의 구간으로 바꿔 채점한 것입니다.', '']
    for stratum in MAIN_STRATA + ['pilot 300 · Charades-TimeLens', 'pilot 300 · ActivityNet-TimeLens', 'pilot 300 · QVHighlights-TimeLens']:
        g = index.get((stratum, 'upper', 'R1', 64, 'zero'))
        if not g:
            continue
        out += [f'## {stratum}의 구간 지표', '',
                f'A greedy는 query {g["queries"]}개, 영상 {g["videos"]}개에서 mIoU {points(g["greedy_miou"])}점, R@0.3 {g["greedy_r03"]:.2f}%, R@0.5 {g["greedy_r05"]:.2f}%, R@0.7 {g["greedy_r07"]:.2f}%입니다.', '']
        for fill, label in (('zero', '0점'), ('greedy', 'A 대체')):
            body = []
            for c in present + ['upper']:
                for rule in (RULES if c != 'upper' else ['R1']):
                    for n in (64, 32, 16):
                        r = index.get((stratum, c, rule, n, fill))
                        if r:
                            body.append([f'{LABEL[c]} · {rule}', n, r['queries'], metric_cell(r, 'miou'), metric_cell(r, 'r03'), metric_cell(r, 'r05'), metric_cell(r, 'r07'), r['no_segment'], r['whole_video']])
            out += [f'**구간 없음 = {label}**', '', table(['방식 · 규칙', 'probe 수', 'query 수', 'mIoU (차이 [95%])', 'R@0.3', 'R@0.5', 'R@0.7', '구간 없음', '영상 전체'], body), '']
    # strata tables
    for title, prefix, note in (('영상 길이별', '길이 ', '영상 길이로 나눴습니다.'), ('GT 비율별', 'GT 비율 ', 'GT 길이 ÷ 영상 길이로 나눴습니다.')):
        names = [s for s in dict.fromkeys(k[0] for k in index) if s.startswith(prefix) and ' × ' not in s]
        body = []
        for s in names:
            g = index[s, 'upper', 'R1', 64, 'zero']
            body.append([s, g['queries'], points(g['greedy_miou'])] + [metric_cell(index.get((s, c, 'R1', 64, 'zero'))) for c in present] + [points(g['miou'])])
        out += [f'## {title} R1 mIoU', '', note + ' probe 64개, 구간 없음 0점 기준의 mIoU(점)입니다. 괄호는 같은 칸의 query에서 A greedy와의 차이(점)와 95% 신뢰구간입니다. query 수가 적은 칸은 신뢰구간이 넓습니다.', '',
                table(['구간', 'query 수', 'A greedy'] + [f'{c} · R1' for c in present] + ['규칙 상한 · R1'], body), '']
    for c in present:
        names = [s for s in dict.fromkeys(k[0] for k in index) if ' × GT 비율 ' in s]
        durations = list(dict.fromkeys(s.split(' × ')[0] for s in names))
        ratios = list(dict.fromkeys(s.split(' × ')[1] for s in names))
        body = []
        for d in durations:
            line = [d]
            for r in ratios:
                x = index.get((f'{d} × {r}', c, 'R1', 64, 'zero'))
                line.append(f'{sign(x["d_miou"] * 100)} (n={x["queries"]})' if x else '—')
            body.append(line)
        out += [f'## 영상 길이 × GT 비율: {c} · R1과 A의 mIoU 차이', '', f'각 칸은 {c} · R1(probe 64개, 구간 없음 0점)의 mIoU에서 A greedy의 mIoU를 뺀 값(점)과 그 칸의 query 수입니다. query가 없는 칸은 —로 두었습니다. 칸마다 query 수가 적어 신뢰구간은 싣지 않았습니다.', '',
                table(['영상 길이 \\ GT 비율'] + ratios, body), '']
    reading = result['reading']
    body = []
    for r in reading:
        if r['stratum'] != '전체':
            body.append([r['condition'], SHORT.get(r['stratum'], r['stratum']), r['boundary'], f'{r["probes"]:,}', f'{r["truth_yes"]:,}', f'{r["truth_no"]:,}',
                         pct(r['yes_in_truth_yes'], r['truth_yes']), pct(r['no_in_truth_no'], r['truth_no']), num(r['balanced_accuracy']), num(r['auroc']),
                         pct(r['unclear'], r['probes'], 2), pct(r['parse_failure'], r['probes'], 2)])
    out += ['## 데이터셋별 판독 지표', '', '본문 표 3과 같은 정의입니다. “경계 인접만”은 GT 시작 또는 끝에서 0.5초 이내인 probe만 모은 것입니다.', '',
            table(['방식', '범위', '경계 인접 probe', 'probe 수', '참 yes', '참 no', '민감도', '특이도', '균형 정확도', 'AUROC', 'unclear', '파싱 실패'], body, ['---', '---', '---'] + ['---:'] * 9), '']
    body = []
    for r in reading:
        if r['stratum'] == '전체' and r['boundary'] == '경계 인접만':
            body.append([r['condition'], f'{r["probes"]:,}', f'{r["truth_yes"]:,}', f'{r["truth_no"]:,}', pct(r['yes_in_truth_yes'], r['truth_yes']), pct(r['no_in_truth_no'], r['truth_no']), num(r['balanced_accuracy']), num(r['auroc'])])
    out += ['## 경계 인접 probe만의 판독 지표', '', '전체 표본에서 GT 시작 또는 끝에서 0.5초 이내인 probe만 따로 집계했습니다.', '',
            table(['방식', 'probe 수', '참 yes', '참 no', '민감도', '특이도', '균형 정확도', 'AUROC'], body), '']
    (results / 'APPENDIX.md').write_text('\n'.join(out))


def appendix_compute(cost, present, n_of, results, rel, scope):
    env = cost.get('environment') or {}
    out = ['# Pointwise probe · 부록: 시간과 자원 기록', '',
           'Zero-shot pilot 900 query에서 [본문](REPORT.md)의 비용 표를 채운 기록입니다. 모든 값은 실행 중에 측정했고, 측정하지 못한 항목은 비우고 이유를 적었습니다. GPU 구간은 순전파 한 번(묶음 하나)마다 앞뒤로 CUDA 동기화를 한 뒤 측정했습니다. '
           f'원자료는 [query 단위 비용 표]({rel}/compute_cost/statistics/query_costs.csv.gz)와 [방식 단위 요약]({rel}/compute_cost/statistics/summary.json)입니다.', '']
    have = [c for c in present if cost['conditions'].get(c, {}).get('stage_seconds')]
    C = cost['conditions']
    body = []
    for c in have:
        e = C[c]
        body.append([c, e['queries'], f'{e["calls"]:,}', seconds(e['wall_seconds']), seconds(e['warmup_seconds']), one(e['calls_per_second']), big(e['logical_input_tokens_per_second']), big(e['computed_input_tokens_per_second']), e['sessions']])
    total_wall = sum(C[c]['wall_seconds'] for c in have)
    stage = cost['supervisor_stage_seconds']
    out += ['## 전체 시간과 처리량은 얼마였나?', '',
            table(['방식', 'query 수', '호출 수', '경과 시간 (초)', '그중 warm-up (초)', '초당 호출 수', '초당 입력 token', '초당 실제 계산 token', '세션 수'], body), '',
            f'방식별 경과 시간의 합은 {seconds(total_wall)}초입니다. 방식의 경과 시간은 그 방식의 첫 입력 준비부터 마지막 저장까지이며 세션을 합산했습니다. warm-up은 세션마다 첫 query를 한 번 더 돌리고 버린 시간이고 처리량 계산에서 뺐습니다. '
            f'모델 로딩은 방식에 넣지 않았고 세션별로 ' + (', '.join(f'{v:.1f}초' for v in cost['model_load_seconds']) or '기록 없음') + f'였습니다. '
            f'추론 전 C-single·C-grid 이미지 준비는 CPU 작업자 {cost["image_preparation"]["workers"]}개로 {seconds(cost["image_preparation"]["wall_seconds"])}초가 걸렸습니다. '
            f'감독 프로세스가 측정한 단계별 경과 시간은 이미지 준비 {seconds(stage["image_preparation_seconds"])}초, 추론(모델 로딩 포함) {seconds(stage["inference_seconds"])}초입니다. 사후 계산과 보고서 작성 시간은 이 문서를 만드는 단계 안에 있어 여기에 적지 못하며 `metadata/experiment_clock.json`의 `report_seconds`에 남습니다.', '']
    names = [('decode_seconds', '프레임 디코딩·추출'), ('compose_seconds', '이미지 만들기·PNG 저장'), ('load_seconds', '입력 읽기'), ('preprocess_seconds', '전처리(processor)'),
             ('transfer_seconds', 'GPU로 옮기기'), ('vision_seconds', 'vision encoder'), ('language_seconds', '언어 모델 순전파'), ('save_seconds', '저장'), ('input_wait_seconds', '입력 대기')]
    body = [[label] + [f'{seconds(C[c]["stage_seconds"][key])} ({C[c]["stage_seconds"][key] / C[c]["cost_rows"]:.3f})' for c in have] for key, label in names]
    out += ['## 단계별로 어디에 시간이 들었나?', '',
            '각 칸은 방식 전체의 합(초)이고 괄호는 query당 평균(초)입니다. 본문의 단계별 시간 그림은 이 표의 query당 평균을 다섯 묶음으로 합쳐 그린 것입니다.', '',
            table(['단계'] + have, body), '',
            '- 프레임 디코딩과 이미지 만들기는 CPU 작업자 안에서 측정한 시간의 합입니다. 한 영상의 프레임을 C-grid가 먼저 디코딩하고 C-single은 같은 프레임을 다시 쓰므로 디코딩 시간은 대부분 C-grid 쪽에 잡힙니다.',
            '- 입력 읽기는 C에서 PNG를 여는 시간, B에서 A greedy와 같은 2 FPS 프레임을 영상에서 읽는 시간입니다. 전처리는 processor가 이미지나 영상을 patch로 바꾸고 글을 token으로 바꾸는 시간이며 B는 A greedy의 입력과 같은지 hash로 확인하는 시간을 포함합니다.',
            '- 입력 읽기와 전처리는 GPU가 기다리지 않도록 별도 thread에서 앞서 했습니다. 그래서 이 둘의 합은 경과 시간에 그대로 더해지지 않습니다. 입력 대기는 GPU 쪽이 실제로 입력을 기다린 시간입니다.',
            '- vision encoder 시간은 encoder 호출 앞뒤에서 동기화해 측정했고, 언어 모델 시간은 순전파 전체에서 그것을 뺀 값입니다. B에서는 영상 앞부분을 한 번 계산하는 시간과 뒷부분 묶음들의 시간이 모두 들어 있습니다.', '']
    body = []
    for c in have:
        q = C[c]['query_wall']
        body.append([c, '전체', q['all']['n'], seconds(q['all']['mean']), seconds(q['all']['median']), seconds(q['all']['max'])])
        for d in an.DATASETS:
            body.append([c, SHORT[an.DATASET_LABEL[d]], q[d]['n'], seconds(q[d]['mean']), seconds(q[d]['median']), seconds(q[d]['max'])])
    gr = cost['greedy']
    body.append(['A greedy', '전체', gr['seconds']['all']['n'], seconds(gr['seconds']['all']['mean']), seconds(gr['seconds']['all']['median']), seconds(gr['seconds']['all']['max'])])
    for d in an.DATASETS:
        body.append(['A greedy', SHORT[an.DATASET_LABEL[d]], gr['seconds'][d]['n'], seconds(gr['seconds'][d]['mean']), seconds(gr['seconds'][d]['median']), seconds(gr['seconds'][d]['max'])])
    out += ['## query 하나에 걸린 시간은 얼마였나?', '',
            table(['방식', '범위', 'query 수', '평균 (초)', '중앙값 (초)', '최대 (초)'], body, ['---', '---'] + ['---:'] * 4), '',
            'B와 C의 값은 GPU 프로세스에서 query 하나의 입력 대기, 순전파, 저장을 합한 시간입니다. A greedy의 값은 기존 실행이 남긴 `prefill_seconds`와 첫 후보의 `elapsed_seconds`의 합이며, 프레임 읽기와 전처리 시간은 기존 실행이 query별로 남기지 않아 없습니다. 두 실행은 다른 날에 돌았습니다.', '']
    body = [[c, gib(e['peak_allocated_bytes']), gib(e['peak_reserved_bytes']), gib(e['process_peak_rss_bytes']), gib(e['cgroup_anon_peak_bytes'])] for c in have for e in [C[c]]]
    disk = cost['disk_bytes']
    out += ['## 메모리와 디스크는 얼마나 썼나?', '',
            table(['방식', 'GPU 최대 allocated', 'GPU 최대 reserved', '추론 프로세스 최대 RSS', 'cgroup anon 최대'], body), '',
            'GPU 최대값은 방식을 시작할 때 초기화한 뒤의 값이고 모델 가중치를 포함합니다. 추론 프로세스 최대 RSS는 프로세스 수명 전체의 최대값이어서 뒤에 실행한 방식의 값에는 앞 방식이 포함됩니다. cgroup anon은 20초 간격으로 읽은 값의 최대여서 그 사이의 짧은 정점은 놓칠 수 있습니다. '
            f'이미지 준비 작업자 하나의 최대 RSS는 {gib(cost["image_preparation"]["worker_peak_rss_bytes"])}였습니다.', '']
    if 'B' in have and C['B'].get('shared_key_value_bytes'):
        kv, st = C['B']['shared_key_value_bytes'], C['B']['shared_tokens']
        out += [f'B가 query마다 보관한 영상 앞부분 key/value의 크기는 평균 {gib(kv["mean"])}, 최대 {gib(kv["max"])}였습니다(앞부분 token 수 평균 {big(st["mean"])}, 최대 {big(st["max"])}).', '']
    out += [table(['항목', '디스크 사용량'], [['C-single·C-grid 이미지 PNG (`media/observations`)', gib(disk.get('media/observations'))], ['이미지 출처 기록 (`observations`)', gib(disk.get('observations'))],
                                       ['호출 결과 (`probes`)', gib(disk.get('probes'))], ['표와 집계 (`analyses`)', gib(disk.get('analyses'))], ['비용 기록 (`compute_cost`)', gib(disk.get('compute_cost'))],
                                       ['로그 (`logs`)', gib(disk.get('logs'))]]), '']
    body = [[c, f'{e["forward_passes"]:,}', f'{e["input_tokens_logical"]:,}', f'{e["input_tokens_computed"]:,}', f'{e["visual_tokens_computed"]:,}', f'{e["text_tokens_computed"]:,}',
             f'{e["batch_rows_spread"]["min"]}–{e["batch_rows_spread"]["max"]} (평균 {e["batch_rows_spread"]["mean"]:.1f})'] for c in have for e in [C[c]]]
    out += ['## 연산량은 얼마였나?', '',
            table(['방식', '순전파 횟수', '입력 token (호출별 질문 전체의 합)', '실제 계산한 token', '그중 영상·이미지 token', '그중 글 token', '순전파당 호출 수'], body), '',
            '“입력 token”은 호출 하나하나를 따로 계산했다면 모델이 읽었을 token 수의 합입니다. “실제 계산한 token”은 순전파에 실제로 넣은 token 수입니다. 글 token에는 대화 형식 token이 포함됩니다.', '']
    for c in have:
        e = C[c]
        if e.get('batch_rows'):
            out += [f'- {c}의 순전파당 호출 수 분포: ' + ', '.join(f'{k}개 {n:,}회' for k, n in e['batch_rows'].items()) + f'. 기준: {("한 query의 64개 호출을 한 번에 넣습니다" if c != "B" else "뒷부분 token 길이가 같은 호출끼리 묶고, 보관하는 key/value가 64 GiB를 넘지 않게 수를 제한합니다")}. CUDA 메모리가 부족하면 절반으로 줄입니다.']
        else:
            out += [f'- {c}의 순전파당 호출 수는 {e["batch_rows_spread"]["min"]}–{e["batch_rows_spread"]["max"]}개(평균 {e["batch_rows_spread"]["mean"]:.1f}개, 순전파 {e["batch_rows_spread"]["forwards"]:,}회)입니다. 뒷부분 token 길이가 같은 호출끼리 묶고, 보관하는 key/value가 64 GiB를 넘지 않게 수를 제한했습니다.']
    if 'B' in have and C['B'].get('tokens_saved_by_reuse') is not None:
        e = C['B']
        out += [f'- B에서 앞부분을 다시 써서 줄어든 token 수는 {e["tokens_saved_by_reuse"]:,}개입니다(다시 쓰지 않았을 때 {e["input_tokens_logical"]:,}개 대비 {pct(e["tokens_saved_by_reuse"], e["input_tokens_logical"])}). 다시 쓰지 않았을 때의 값은 호출별 질문 token 수를 그대로 더한 것입니다.']
    out += ['']
    body = [['A greedy', gr['queries'], big(gr['input_tokens']['mean']), big(gr['visual_tokens']['mean']), big(gr['input_tokens']['max']), seconds(gr['seconds']['all']['mean']), f'{gr["decoder_tokens"]["mean"]:.1f}']]
    for c in have:
        e = C[c]
        body.append([c, e['queries'], big(e['input_tokens_per_query']['mean']), big(e['visual_tokens_computed'] / e['cost_rows']) if c != 'B' else big(e.get('logical_visual_tokens', 0) / e['cost_rows']),
                     big(e['input_tokens_per_query']['max']), seconds(e['query_wall']['all']['mean']), '0 (생성 없음)'])
    out += ['## A greedy와 나란히 놓으면 어떤가?', '',
            table(['방식', 'query 수', 'query당 입력 token 평균', '그중 영상·이미지 token', 'query당 입력 token 최대', 'query당 시간 평균 (초)', '생성한 token 평균'], body), '',
            f'A greedy의 값은 `{gr["source"]}`의 `inputs/<sample_key>.json`과 `rollouts/<sample_key>.json`에서 읽었습니다. B와 C의 입력 token은 64개 호출의 질문을 모두 더한 값입니다.', '']
    ev = cost['event_counts']
    out += ['## 실행 중 어떤 사건이 있었나?', '',
            table(['사건', '횟수'], [['CUDA 메모리 부족으로 묶음 축소', ev.get('oom_batch_reduction', 0)], ['메모리 부족 뒤 재시도', ev.get('oom_retry', 0)],
                                 ['추론 세션 시작(1이면 중단 없이 한 번에 실행)', cost['inference_sessions']], ['감독 프로세스 세션', cost['supervisor_sessions']], ['검증 기준 초과로 멈춤', ev.get('blocked', 0)]]), '']
    if cost['events']:
        out += ['사건별 시각: ' + '; '.join(f'{e["timestamp"][:19]} {e["kind"]}' + (f' ({e.get("condition")}, {e.get("sample_key")})' if e.get('sample_key') else '') for e in cost['events'][:40]) + '.', '']
    else:
        out += ['메모리 부족, 묶음 축소, 재시도는 없었습니다.', '']
    sm = cost['smoke']
    if sm.get('wall_seconds'):
        est = sm.get('estimate_seconds') or {}
        out += ['## smoke test는 얼마나 걸렸나?', '',
                f'본 실행 전 6개 query(데이터셋별 2개)의 smoke test는 {seconds(sm["wall_seconds"])}초가 걸렸고 위의 합계에 넣지 않았습니다. 이 시간에는 이미지 준비, 모델 로딩, 세 방식의 실행, 하나씩 따로 돌린 검증 호출이 들어 있습니다. '
                'smoke test가 낸 900개 query 예상 시간은 ' + ', '.join(f'{dict(image_preparation="이미지 준비").get(k, k)} {v / 60:.0f}분' for k, v in est.items()) + '이었습니다.', '']
        if sm.get('b_full_forward'):
            out += [f'B를 앞부분 재사용 없이 호출마다 질문 전체로 계산할 때의 예상 시간은 900개 query에 {sm["b_full_forward"]["estimate_seconds_900"] / 3600:.1f}시간이었습니다(smoke test의 6개 query 실측에서 환산).', '']
    out += ['## 어떤 환경에서 실행했나?', '',
            table(['항목', '값'], [['GPU', env.get('nvidia_smi', '—')], ['CUDA (torch build)', env.get('cuda', '—')], ['torch', env.get('torch', '—')], ['transformers', env.get('transformers', '—')],
                                 ['flash_attn', env.get('flash_attn', '—')], ['attention 구현', env.get('attention', '—')], ['dtype', env.get('dtype', '—')],
                                 ['CPU 할당량 (cgroup cpu.max)', env.get('cpu_max', '—')], ['이미지 준비 작업자 수', cost['image_preparation'].get('workers') or '—'],
                                 ['추론 프로세스의 입력 준비 thread 수', ', '.join(f'{c} {C[c]["input_workers"]}' for c in have) or '—'], ['RAM 한도 (cgroup memory.max, byte)', env.get('memory_max', '—')]], ['---', '---']), '',
            'GPU 줄은 이름, VRAM, 드라이버 버전 순서입니다.', '']
    if cost['unmeasured']:
        out += ['## 측정하지 못한 항목', ''] + [f'- {u}' for u in cost['unmeasured']] + ['']
    (results / 'APPENDIX_COMPUTE.md').write_text('\n'.join(out))


def publish(root):
    """Catalogue registration, shared index and result server."""
    sys.path.insert(0, str(ROOT / '_lib'))
    import artifact_store
    cohort = 'nested_pilot_v1/pilot_900'
    for rid, kind, path, text in (
            ('pointwise_probe.pilot900.probes', 'predictions', root / 'probes', 'Pointwise probe pilot 900: first-position yes/no/unclear readout per call'),
            ('pointwise_probe.pilot900.observations', 'inputs', root / 'observations', 'Pointwise probe pilot 900: C-single and C-grid image provenance per query'),
            ('pointwise_probe.pilot900.media', 'media', root / 'media', 'Pointwise probe pilot 900: observation PNGs'),
            ('pointwise_probe.pilot900.figures', 'media', root / 'figures', 'Pointwise probe pilot 900: report figures (PNG and PDF)'),
            ('pointwise_probe.pilot900.analyses', 'analyses', root / 'analyses', 'Pointwise probe pilot 900: probe table, query table and metric summary'),
            ('pointwise_probe.pilot900.compute_cost', 'analyses', root / 'compute_cost', 'Pointwise probe pilot 900: per-query cost table and summary'),
            ('pointwise_probe.pilot900.manifest', 'manifests', root / 'metadata', 'Pointwise probe pilot 900: frozen config, public manifest, status')):
        if Path(path).exists():
            artifact_store.register(rid, kind, path, text, producer='_lib/pointwise_probe_manage.py', cohort=cohort,
                                    depends_on=['rollout.deterministic.pilot900'] if False else [])
    # Family options shared with the Fine-tuning families: open from the index in a new tab, appendix menu on the report tab only.
    family = Path(root).relative_to(ROOT / 'artifacts/runs').parts[:2]
    write(ROOT / 'artifacts/runs' / family[0] / family[1] / 'overview/web/view_groups.json', dict(open_in_new_tab=True, report_only_appendix=True))
    export = ("import sys; sys.path.insert(0, sys.argv[1]); import build_index, report_downloads; "
              "entry, = [e for e in build_index.build(project='zero-shot') if e['family'] == sys.argv[2]]; report_downloads.export(entry, sys.argv[3])")
    for name, command in (('build_index', [sys.executable, str(ROOT.parent / '_lib/build_index.py')]),
                          ('refresh_result_servers', ['/usr/bin/python3', str(ROOT.parent / '_lib/refresh_result_servers.py')]),
                          ('report_downloads', ['/usr/bin/python3', '-B', '-c', export, str(ROOT.parent / '_lib'), family[1], str(RESULTS)])):
        done = subprocess.run(command, cwd=ROOT.parent.parent, capture_output=True, text=True)
        print(name, done.returncode, done.stdout[-400:], done.stderr[-1200:], flush=True)
        if done.returncode:
            raise RuntimeError('publish step failed: ' + name)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--root', default=str(OUT))
    p.add_argument('--results', default=str(RESULTS))
    p.add_argument('--no-publish', action='store_true')
    a = p.parse_args()
    root, results = Path(a.root), Path(a.results)
    results.mkdir(parents=True, exist_ok=True)
    rows, data, segs, result = an.analyse(root)
    assert result['greedy']['passed'], 'greedy reuse does not match the reported values'
    cost = cost_summary(rows, data, root)
    index = {(r['stratum'], r['condition'], r['rule'], r['probes'], r.get('fill')): r for r in result['interval'] if r.get('queries')}
    present = [c for c in CONDITIONS if result['queries'][c]]
    compare = comparisons(rows, segs, present, index)
    import pointwise_probe_figures
    made = pointwise_probe_figures.draw(root / 'figures', result, cost, compare, present)
    for old in (root / 'media').glob('*.svg'):
        old.unlink()
    build(result, cost, rows, data, segs, root, results, compare, made)
    write(root / 'analyses/comparisons.json', dict(timestamp=stamp(), rule='R1', probes=64, change={c: {k: v for k, v in e.items() if k != 'delta'} for c, e in compare['change'].items()}, paired=compare['paired']))
    write(root / 'validation/report.json', dict(timestamp=stamp(), queries=result['queries'], tables=result['tables'], figures=made,
                                                 files={name: sha(results / name) for name in ('REPORT.md', 'APPENDIX.md', 'APPENDIX_COMPUTE.md')}))
    print('REPORT', results / 'REPORT.md', result['queries'], flush=True)
    import pointwise_probe_view
    pointwise_probe_view.generate(root, results)
    if not a.no_publish:
        publish(root)


if __name__ == '__main__':
    main()
