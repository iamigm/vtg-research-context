"""Pointwise probe · 6-query GPU smoke test and launch gate.

Checks, on 2 queries per dataset: frozen prompts, no GT or greedy answer in
any input, batched vs single-call equality, B prefix reuse vs full prompt,
throughput and the 900-query time estimate. Work files are deleted afterwards.
"""
import os, sys, time, json, shutil, traceback
from pathlib import Path
from pointwise_probe_core import OUT, PUBLIC, CONFIG, CONDITIONS, PROBES, read, write, stamp, digest, sha

WORK = OUT / 'validation/smoke_work'
OPENED = []
LIMIT = 0.01


def audit(name, args):
    if name == 'open' and args and isinstance(args[0], (str, bytes, os.PathLike)):
        OPENED.append(os.fsdecode(args[0]))


def forbidden(path):
    return any(word in path for word in ('nested_pilot', '/rollouts/', '/predictions/', 'probability_budget/pilot'))


def compare(name, reference, other):
    """Largest p_yes difference and top-token mismatches between two readouts of the same calls."""
    worst, mismatches = 0., []
    for i, (a, b) in enumerate(zip(reference['top_token_id'], other['top_token_id'])):
        delta = abs(reference['p_yes'][i] - other['p_yes'][i])
        worst = max(worst, delta)
        if a != b or delta > LIMIT:
            mismatches.append(dict(check=name, probe=i + 1, top=[a, b], p_yes=[reference['p_yes'][i], other['p_yes'][i]]))
    return worst, mismatches


def stack(parts):
    keys = parts[0].keys()
    return {k: sum((p[k] for p in parts), []) for k in keys}


def main():
    sys.addaudithook(audit)
    import pointwise_probe_frames as frames
    import pointwise_probe_runtime as rt
    began = time.monotonic()
    rows_all = read(PUBLIC)
    rows = []
    for dataset in ('charades-timelens', 'activitynet-timelens', 'qvhighlights-timelens'):
        rows += [r for r in rows_all if r['dataset'] == dataset][:2]
    assert len(rows) == 6
    shutil.rmtree(WORK, ignore_errors=True)
    WORK.mkdir(parents=True)
    report = dict(passed=False, queries=[r['sample_key'] for r in rows], config_hash=digest(CONFIG), started=stamp(), checks={})
    progress = rt.Progress(WORK, total=len(rows) * len(CONDITIONS), scope='smoke 6 query')
    try:
        print(stamp(), 'SMOKE image preparation', flush=True)
        workers = max(1, min(10, frames.capacity() - 2))
        prep = frames.prepare(rows, workers=workers, root=WORK)
        assert not prep['failures'], prep['failures']
        observations = {r['sample_key']: read(WORK / 'observations' / f'{r["sample_key"]}.json') for r in rows}
        prep_cpu = {r['dataset']: 0. for r in rows}
        for r in rows:
            prep_cpu[r['dataset']] += observations[r['sample_key']]['timing']['total_seconds'] / 2
        report['image_preparation'] = dict(wall_seconds=prep['wall_seconds'], workers=prep['workers'], cpu_seconds_per_query=prep_cpu,
                                           blank_single=sum(m['filled'] == 0 for o in observations.values() for m in o['observations']['C-single']),
                                           grid_cells_filled=sum(m['filled'] for o in observations.values() for m in o['observations']['C-grid']),
                                           grid_cells=9 * PROBES * len(rows))
        print(stamp(), 'SMOKE prepared', json.dumps(report['image_preparation']), flush=True)
        engine = rt.load_model()
        torch = engine.torch
        print(stamp(), 'SMOKE model loaded', round(engine.load_seconds, 2), 's', flush=True)
        report['environment'] = rt.environment(engine)
        mismatches, per_query, sessions = [], {}, {}
        for condition in CONDITIONS:
            sessions[condition] = rt.run_condition(engine, progress, rows, condition, WORK)
            costs = [json.loads(x) for x in (WORK / 'compute_cost/query' / f'{condition}.jsonl').read_text().splitlines()]
            per_query[condition] = {c['sample_key']: c for c in costs}
            worst = dict(batch_vs_single=0., prefix_reuse_vs_full=0.)
            logged = False
            for row in rows:
                stored = read(WORK / 'probes' / condition / f'{row["sample_key"]}.json')
                if condition == 'B':
                    item = rt.b_inputs(engine, row)
                    record, cost, state = rt.b_query(engine, row, item, WORK, keep_state=True)
                    again, m = compare('B repeat', stored, record)
                    mismatches += m
                    single = stack([rt.b_suffix(engine, item, state, [r])[0] for r in range(PROBES)])
                    w, m = compare('B batch_vs_single', single, stored)
                    worst['batch_vs_single'] = max(worst['batch_vs_single'], w); mismatches += [dict(x, sample_key=row['sample_key']) for x in m]
                    del state
                    torch.cuda.empty_cache()
                    full = stack([rt.b_full(engine, item, r)[0] for r in range(PROBES)])
                    w, m = compare('B prefix_reuse_vs_full', full, stored)
                    worst['prefix_reuse_vs_full'] = max(worst['prefix_reuse_vs_full'], w); mismatches += [dict(x, sample_key=row['sample_key']) for x in m]
                    w, m = compare('B single_reuse_vs_full', full, single)
                    worst['single_reuse_vs_full'] = max(worst.get('single_reuse_vs_full', 0.), w)
                    # the composed token rows equal what the processor builds for other probe times
                    from probability_budget_inputs import source_frames, processor_input
                    prior, cache, video = source_frames(dict(sample_key=row['sample_key']))
                    plan = cache['plans']['2']
                    for r in (0, 31, 63):
                        cpu = processor_input(engine.processor, video, plan['frame_ids'], plan['source_pts'], cache['source_fps'], cache['N'], direct_text=item['texts'][r])
                        assert cpu['input_ids'][0].tolist() == item['ids0'][:item['video_end']] + item['tails'][r]
                        assert rt.tensorhash(cpu['pixel_values_videos']) == prior['hashes']['pixel_values_videos']
                else:
                    item = rt.c_inputs(engine, row, condition, WORK)
                    single = stack([rt.c_forward(engine, item, [r])[0] for r in range(PROBES)])
                    w, m = compare(condition + ' batch_vs_single', single, stored)
                    worst['batch_vs_single'] = max(worst['batch_vs_single'], w); mismatches += [dict(x, sample_key=row['sample_key']) for x in m]
                if not logged:
                    logged = True
                    print(stamp(), f'SMOKE PROMPT {condition} {row["sample_key"]} probe 1 (visual placeholder runs shortened as token x count)', flush=True)
                    print(rt.collapse(item['decoded']), flush=True)
                    print(stamp(), f'SMOKE PROMPT END {condition}', flush=True)
                    if condition == 'B':
                        print(stamp(), 'SMOKE B shared prefix tokens', item['prefix'], 'video end', item['video_end'], 'suffix lengths', sorted({len(s) for s in item['suffixes']}),
                              'probe 64 suffix:', repr(engine.tok.decode(item['suffixes'][-1])), flush=True)
                answers = stored['answer']
                print(stamp(), 'SMOKE', condition, row['sample_key'], 'answers', {a: answers.count(a) for a in sorted(set(answers))},
                      'top tokens', sorted(set(stored['top_token'])), flush=True)
                del item
            parse = sessions[condition]['parse_failures'] / sessions[condition]['calls']
            report['checks'][condition] = dict(worst_p_yes_difference=worst, parse_failure_rate=parse, calls=sessions[condition]['calls'],
                                               peak_allocated_bytes=sessions[condition]['peak_allocated_bytes'],
                                               warmup_seconds=sessions[condition].get('warmup_seconds'))
            print(stamp(), 'SMOKE CHECK', condition, json.dumps(report['checks'][condition]), flush=True)
        # memory and time on the longest video input (not part of the 6-query comparison; nothing is stored)
        longest = max(rows_all, key=lambda r: r['greedy_input_tokens'])
        torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats()
        t0 = time.perf_counter()
        item = rt.b_inputs(engine, longest)
        t1 = time.perf_counter()
        record, cost = rt.b_query(engine, longest, item, WORK)
        report['longest_input'] = dict(sample_key=longest['sample_key'], prefix_tokens=item['prefix'], input_seconds=t1 - t0, gpu_seconds=time.perf_counter() - t1,
                                       batch_rows=cost['batch_rows'], peak_allocated_bytes=torch.cuda.max_memory_allocated(),
                                       peak_reserved_bytes=torch.cuda.max_memory_reserved(), prefix_kv_bytes=cost['prefix_kv_bytes'])
        print(stamp(), 'SMOKE longest input', json.dumps(report['longest_input']), flush=True)
        del item
        # leak checks: every input row came from the public manifest, and no forbidden file was opened by this process
        opened = sorted({p for p in OPENED if forbidden(p)})
        keys_ok = all('span' not in r and not any('greedy_s' in k or k == 'gt' for k in r) for r in rows_all)
        report['checks']['leak'] = dict(forbidden_files_opened=opened, public_manifest_without_gt=keys_ok,
                                        files_opened=len(set(OPENED)), prompt_equals_template='asserted for every call input',
                                        static=read(OUT / 'validation/leak_static.json')['passed'])
        # throughput and the 900-query estimate (300 per dataset x mean of the two smoke queries)
        estimate, rate = {}, {}
        for condition in CONDITIONS:
            by = {}
            for row in rows:
                by.setdefault(row['dataset'], []).append(per_query[condition][row['sample_key']]['query_wall_seconds'])
            estimate[condition] = sum(300 * sum(v) / len(v) for v in by.values())
            seconds = sum(sum(v) for v in by.values())
            rate[condition] = dict(calls_per_second=len(rows) * PROBES / seconds, seconds_per_query={d: sum(v) / len(v) for d, v in by.items()})
        estimate['image_preparation'] = sum(300 * v for v in prep_cpu.values()) / workers
        total = sum(estimate.values()) + 300
        report.update(estimate_seconds=estimate, estimate_total_hours=total / 3600, throughput=rate)
        scope = dict(queries={c: 900 for c in CONDITIONS}, frame_workers=workers, decided=stamp(), reason='all conditions within the time gate')
        blocked = None
        if total > CONFIG['time_gate']['total_hours'] * 3600:
            blocked = dict(reason=f'estimated total {total / 3600:.1f} h exceeds 12 h', decision='Reduce scope or approve the longer run')
        elif estimate['B'] > CONFIG['time_gate']['b_hours'] * 3600:
            scope['queries']['B'] = 300
            scope['reason'] = f'B estimate {estimate["B"] / 3600:.1f} h exceeds 6 h: B runs on the pilot 300 subset only'
        failed = [c for c in CONDITIONS if report['checks'][c]['parse_failure_rate'] > CONFIG['parse_failure_stop']]
        if mismatches:
            blocked = dict(reason=f'{len(mismatches)} calls exceed the batch/prefix equality tolerance', decision='See validation/gpu_smoke.json mismatches; decide whether to accept, change batching, or run single calls')
        if failed:
            blocked = dict(reason=f'parse failure rate above 2% in {failed}', decision='Inspect top tokens in logs/smoke.log; decide on prompt or token sets')
        if opened or not keys_ok:
            blocked = dict(reason='leak check failed', decision='Inspect validation/gpu_smoke.json checks.leak')
        report.update(mismatches=mismatches[:200], mismatch_count=len(mismatches), blocked=blocked, passed=blocked is None,
                      smoke_wall_seconds=time.monotonic() - began, finished=stamp(),
                      tested_source_hashes={p.name: sha(p) for p in sorted((OUT / 'code').glob('pointwise_probe_*.py'))})
        progress.stop.set()
        write(OUT / 'validation/gpu_smoke.json', report)
        if blocked is None:
            write(OUT / 'metadata/execution_scope.json', scope)
        else:
            write(OUT / 'metadata/BLOCKED', dict(blocked, stage='smoke', timestamp=stamp()))
            write(OUT / 'metadata/status.json', dict(state='blocked', stage='smoke', blocked=blocked, finished=True, timestamp=stamp()))
        print(stamp(), 'SMOKE RESULT', json.dumps({k: report[k] for k in ('passed', 'blocked', 'estimate_seconds', 'estimate_total_hours', 'throughput', 'mismatch_count', 'smoke_wall_seconds')}), flush=True)
    except Exception:
        progress.stop.set()
        report.update(error=traceback.format_exc(), finished=stamp())
        write(OUT / 'validation/gpu_smoke.json', report)
        print(report['error'], flush=True)
        raise
    finally:
        shutil.rmtree(WORK, ignore_errors=True)
    return 0 if report['passed'] else 3


if __name__ == '__main__':
    sys.exit(main())
