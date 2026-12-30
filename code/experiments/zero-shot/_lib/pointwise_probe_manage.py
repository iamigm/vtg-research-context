"""Pointwise probe · freeze, smoke-gate, launch and supervise the pilot 900 run.

prepare   write the GT-free public manifest, config, code snapshot and checks
smoke     run the 6-query GPU smoke test (separate process), gate the launch
launch    start the detached supervisor
supervise image preparation -> inference worker (retry on OOM) -> report
"""
import argparse, ast, fcntl, os, py_compile, shutil, subprocess, sys, time, traceback
from pathlib import Path
from pointwise_probe_core import (ROOT, OUT, RESULTS, SOURCE, COHORT, COHORT_SHA256, MODEL, PUBLIC, CONFIG, CONDITIONS,
                                  read, write, sha, digest, stamp)

PYTHON = str(ROOT / '.venv/bin/python')
FROZEN = ['pointwise_probe_core.py', 'pointwise_probe_frames.py', 'pointwise_probe_runtime.py', 'pointwise_probe_smoke.py', 'pointwise_probe_manage.py']
INFERENCE = ['pointwise_probe_core.py', 'pointwise_probe_frames.py', 'pointwise_probe_runtime.py']
DEPENDENCIES = [ROOT.parent / 'fine-tuning/_lib/free_single_grid/vision.py', ROOT / '_lib/search/probability_budget_inputs.py',
                ROOT / '_lib/fps_spatial_control.py', ROOT / '_lib/shared_selected_frames.py']
PUBLIC_KEYS = ['sample_key', 'dataset', 'video_path', 'query', 'duration', 'annotation_duration', 'hw', 'greedy_input_tokens']
ALLOWED_CORE_NAMES = {'OUT', 'PUBLIC', 'ROOT', 'MODEL', 'CONFIG', 'CONDITIONS', 'PROBES', 'ANSWER_FORMS', 'ANSWER_TOKEN_IDS',
                      'probe_times', 'prompt', 'read', 'write', 'stamp', 'digest', 'sha'}


def environment():
    return dict(os.environ, PYTHONPATH=str(ROOT / '_lib'), PYTHONUNBUFFERED='1', OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1',
                MKL_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1', HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', CUDA_VISIBLE_DEVICES='0')


def static_leak_check(directory):
    """The inference modules may not name GT, the cohort file or greedy answers."""
    findings = []
    for name in INFERENCE[1:]:
        source = (Path(directory) / name).read_text()
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module == 'pointwise_probe_core':
                extra = {a.name for a in node.names} - ALLOWED_CORE_NAMES
                if extra:
                    findings.append(f'{name}: imports {sorted(extra)} from core')
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                if any(word in node.value for word in ('rollouts', 'cohorts', 'nested_pilot', 'span')):
                    findings.append(f'{name}: string literal {node.value!r}')
            if isinstance(node, ast.Name) and node.id in ('COHORT', 'SOURCE', 'truth', 'boundary_adjacent'):
                findings.append(f'{name}: name {node.id}')
            if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant) and node.slice.value in ('span', 'gt', 'greedy'):
                findings.append(f'{name}: subscript {node.slice.value}')
    return findings


def prepare():
    for name in ('metadata', 'logs', 'validation', 'code'):
        (OUT / name).mkdir(parents=True, exist_ok=True)
    assert sha(COHORT) == COHORT_SHA256
    rows = read(COHORT)
    for n in (300, 600, 900):
        assert read(ROOT / f'artifacts/common/cohorts/nested_pilot_v1/pilot_{n}/samples.json') == rows[:n]
    assert len(rows) == 900 and len({r['sample_key'] for r in rows}) == 900
    sys.path.insert(0, str(ROOT / '_lib'))
    from result_layout import relocate_path
    import fps_spatial_control
    public = []
    for r in rows:
        prior = read(SOURCE / 'inputs' / f'{r["sample_key"]}.json')
        assert (SOURCE / 'rollouts' / f'{r["sample_key"]}.json').exists()
        cache = read(relocate_path(Path(prior['cache_metadata'])))
        assert prior['fps'] == 2 and prior['order'] == 'video_query' and prior['uses_gt'] is False
        assert cache['hw'] == prior['hw'] == fps_spatial_control.grid(*cache['source_hw']) and cache['plans']['2']['duration'] == prior['plan']['duration']
        public.append(dict(sample_key=r['sample_key'], dataset=r['dataset'], video_path=r['video_path'], query=r['query'],
                           duration=prior['plan']['duration'], annotation_duration=r['duration'], hw=prior['hw'],
                           greedy_input_tokens=prior['input_tokens']))
    assert all(list(p) == PUBLIC_KEYS for p in public)
    if PUBLIC.exists():
        assert read(PUBLIC) == public, 'public manifest changed'
    else:
        write(PUBLIC, public)
    if list((OUT / 'probes').glob('*/*.json')):
        raise RuntimeError('Run already has probe records; resume the frozen runtime without refreezing')
    files = []
    for name in FROZEN:
        source = ROOT / '_lib' / name
        py_compile.compile(str(source), doraise=True)
        target = OUT / 'code' / name
        shutil.copyfile(source, target)
        files.append(dict(source=str(source), snapshot=str(target), sha256=sha(target)))
    for source in DEPENDENCIES:
        files.append(dict(source=str(source), snapshot=str(source), sha256=sha(source)))
    findings = static_leak_check(OUT / 'code')
    write(OUT / 'validation/leak_static.json', dict(passed=not findings, findings=findings, public_keys=PUBLIC_KEYS,
                                                    checked=INFERENCE[1:], timestamp=stamp()))
    assert not findings, findings
    write(OUT / 'metadata/config.json', CONFIG)
    write(OUT / 'metadata/manifest.json', dict(config=CONFIG, config_hash=digest(CONFIG), cohort=str(COHORT), cohort_sha256=sha(COHORT),
                                               public_manifest_sha256=sha(PUBLIC), files=files, timestamp=stamp()))
    index = read(MODEL / 'model.safetensors.index.json')
    weights = sorted(set(index['weight_map'].values()))
    write(OUT / 'metadata/model.json', dict(model=str(MODEL), config_sha256=sha(MODEL / 'config.json'), tokenizer_sha256=sha(MODEL / 'tokenizer.json'),
                                            index_sha256=sha(MODEL / 'model.safetensors.index.json'),
                                            weight_files=[dict(name=f, bytes=(MODEL / f).stat().st_size) for f in weights]))
    videos = len({r['video_path'] for r in rows})
    write(OUT / 'validation/cohort.json', dict(passed=True, queries=900, unique_videos=videos, nested_prefixes=[300, 600, 900],
                                               per_dataset={d: sum(r['dataset'] == d for r in rows) for d in sorted({r['dataset'] for r in rows})},
                                               greedy_inputs_present=True, timestamp=stamp()))
    write(OUT / 'metadata/status.json', dict(state='prepared', stage='prepared', completed=0, total=2700, finished=False, blocked=None, timestamp=stamp()))
    print('PREPARED', OUT, 'config', digest(CONFIG), flush=True)


def smoke():
    with (OUT / 'logs/smoke.log').open('ab', buffering=0) as stream:
        code = subprocess.run([PYTHON, '-u', str(OUT / 'code/pointwise_probe_smoke.py')], cwd=ROOT, env=environment(),
                              stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT).returncode
    print('SMOKE exit', code, OUT / 'logs/smoke.log', flush=True)
    return code


def launch():
    prior = OUT / 'metadata/launcher.json'
    if prior.exists():
        try:
            if b'pointwise_probe_manage.py' in Path(f'/proc/{read(prior)["pid"]}/cmdline').read_bytes():
                raise RuntimeError(f'Already running PID {read(prior)["pid"]}')
        except FileNotFoundError:
            pass
    gate = read(OUT / 'validation/gpu_smoke.json')
    scope = read(OUT / 'metadata/execution_scope.json')
    assert gate['config_hash'] == digest(CONFIG) and not gate['blocked']
    for name, value in gate['tested_source_hashes'].items():
        assert sha(OUT / 'code' / name) == value, name
    active = [c for c in CONDITIONS if scope['queries'][c] > 0]
    assert active and all(c in gate['passed_conditions'] or c in scope.get('released', {}) for c in active)
    for marker in ('DONE', 'FAILED', 'BLOCKED'):
        (OUT / 'metadata' / marker).unlink(missing_ok=True)
    if scope.get('held'):
        write(OUT / 'metadata/BLOCKED', held_info(scope))
    with (OUT / 'logs/run.log').open('ab', buffering=0) as stream:
        child = subprocess.Popen([PYTHON, '-u', str(OUT / 'code/pointwise_probe_manage.py'), 'supervise'], cwd=ROOT, env=environment(),
                                 stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
    write(prior, dict(pid=child.pid, python=PYTHON, entry=str(OUT / 'code/pointwise_probe_manage.py'), log=str(OUT / 'logs/run.log'),
                      status=str(OUT / 'metadata/status.json'), done=str(OUT / 'metadata/DONE'), failed=str(OUT / 'metadata/FAILED'),
                      blocked=str(OUT / 'metadata/BLOCKED'), detached=True, timestamp=stamp()))
    print('STARTED', child.pid, OUT / 'logs/run.log', flush=True)


def held_info(scope):
    held = scope['held']
    return dict(stage='held conditions', timestamp=stamp(), reason='not run: ' + '; '.join(f'{c}: {v["reason"]}' for c, v in held.items()),
                decision='; '.join(f'{c}: {v["decision"]}' for c, v in held.items()), held_conditions=held,
                running_conditions=[c for c in CONDITIONS if scope['queries'][c] > 0],
                release='after the decision: pointwise_probe_manage.py release --condition B --queries 900 --mode reuse|full --note "<decision>", then launch')


def release(condition, queries, mode, note):
    """Record a human decision that lets a held condition run."""
    assert note, 'a decision note is required'
    path = OUT / 'metadata/execution_scope.json'
    scope = read(path)
    entry = scope['held'].pop(condition, {})
    scope.setdefault('released', {})[condition] = dict(entry, released=stamp(), note=note, queries=queries, mode=mode)
    scope['queries'][condition] = queries
    if condition == 'B':
        scope['b_mode'] = mode
    write(path, scope)
    if not scope['held']:
        (OUT / 'metadata/BLOCKED').unlink(missing_ok=True)
    print('RELEASED', condition, queries, mode, flush=True)


def fail(stage, error):
    info = dict(stage=stage, error=error[-6000:], timestamp=stamp())
    write(OUT / 'metadata/FAILED', info)
    state = read(OUT / 'metadata/status.json') if (OUT / 'metadata/status.json').exists() else {}
    state.update(state='failed', stage=stage, error=info['error'], finished=True, timestamp=stamp())
    write(OUT / 'metadata/status.json', state)


def supervise():
    with (OUT / 'metadata/supervisor.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        clock_path = OUT / 'metadata/experiment_clock.json'
        clock = read(clock_path) if clock_path.exists() else dict(sessions=[])
        session = dict(started=stamp(), stages={})
        clock['sessions'].append(session)
        began = time.monotonic()
        try:
            # 1. CPU image preparation for C-single and C-grid
            import pointwise_probe_frames as frames
            from pointwise_probe_runtime import Progress, anon_bytes
            rows = read(PUBLIC)
            scope = read(OUT / 'metadata/execution_scope.json')
            t0 = time.monotonic()
            progress = Progress(OUT, total=len(rows))
            progress.state['eta_scope'] = 'image preparation only, from observed throughput'
            progress.update(stage='image preparation', condition='C-single+C-grid images')

            def tick(done, total, seconds, last=[0.]):
                if time.monotonic() - last[0] > 15 or done == total:
                    last[0] = time.monotonic()
                    progress.update(completed=done, eta_seconds=(total - done) * seconds / max(1, done))
            summary = frames.prepare(rows, workers=scope['frame_workers'], progress=tick)
            progress.stop.set()
            summary.update(cgroup_anon_peak_bytes=max(progress.anon_peak, anon_bytes()), timestamp=stamp())
            with (OUT / 'metadata/frame_preparation.jsonl').open('a') as f:
                import json
                f.write(json.dumps(summary) + '\n')
            session['stages']['image_preparation_seconds'] = time.monotonic() - t0
            write(clock_path, clock)
            if summary['failures']:
                raise RuntimeError('image preparation failed: ' + summary['failures'][0]['error'])
            # 2. GPU inference, retried only for memory kills
            t0 = time.monotonic()
            attempts = []
            for attempt in range(1, 4):
                a0 = time.monotonic()
                code = subprocess.run([sys.executable, '-u', str(OUT / 'code/pointwise_probe_runtime.py')], cwd=ROOT, env=environment(),
                                      stdin=subprocess.DEVNULL).returncode
                state = read(OUT / 'metadata/status.json')
                attempts.append(dict(attempt=attempt, exit_code=code, wall_seconds=time.monotonic() - a0, state=state.get('state'), timestamp=stamp()))
                write(OUT / 'metadata/supervision.json', dict(attempts=attempts))
                if code == 0:
                    break
                if code == 3:
                    print('BLOCKED', state.get('blocked'), flush=True)
                    session['stages']['inference_seconds'] = time.monotonic() - t0
                    write(clock_path, clock)
                    return
                error = state.get('error') or ''
                retry = code in (-9, 137) or 'out of memory' in error.lower() or 'OutOfMemory' in error
                if not retry or attempt == 3:
                    raise RuntimeError(f'inference worker stopped, exit={code}\n{error}')
                print('RETRY_OWN_WORKER', attempt, code, flush=True)
                time.sleep(10)
            session['stages']['inference_seconds'] = time.monotonic() - t0
            write(clock_path, clock)
            # 3. tables, report, registration (current _lib version; inference code stays frozen)
            t0 = time.monotonic()
            state = read(OUT / 'metadata/status.json')
            state.update(state='reporting', stage='tables and report', timestamp=stamp())
            write(OUT / 'metadata/status.json', state)
            with (OUT / 'logs/report.log').open('ab', buffering=0) as stream:
                result = subprocess.run([PYTHON, '-u', str(ROOT / '_lib/pointwise_probe_report.py')], cwd=ROOT, env=environment(),
                                        stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT)
            session['stages']['report_seconds'] = time.monotonic() - t0
            session.update(ended=stamp(), wall_seconds=time.monotonic() - began)
            write(clock_path, clock)
            if result.returncode:
                tail = (OUT / 'logs/report.log').read_text(errors='replace')[-4000:]
                raise RuntimeError('report stage failed; inference results are complete and kept\n' + tail)
            state = read(OUT / 'metadata/status.json')
            scope = read(OUT / 'metadata/execution_scope.json')
            if scope.get('held'):
                info = held_info(scope)
                info['completed_conditions'] = info.pop('running_conditions')
                write(OUT / 'metadata/BLOCKED', info)
                state.update(state='blocked', stage='held conditions wait for a decision; the other conditions and their report are complete',
                             finished=True, eta_seconds=0, blocked=info, timestamp=stamp(), report=str(RESULTS / 'REPORT.md'))
                write(OUT / 'metadata/status.json', state)
                print('BLOCKED_PARTIAL', flush=True)
                return
            state.update(state='complete', stage='complete', finished=True, eta_seconds=0, blocked=None, timestamp=stamp(),
                         report=str(RESULTS / 'REPORT.md'))
            write(OUT / 'metadata/status.json', state)
            write(OUT / 'metadata/DONE', dict(timestamp=stamp(), report=str(RESULTS / 'REPORT.md'), wall_seconds=time.monotonic() - began))
            print('DONE', flush=True)
        except Exception:
            session.update(ended=stamp(), wall_seconds=time.monotonic() - began)
            write(clock_path, clock)
            fail(read(OUT / 'metadata/status.json').get('stage', 'supervisor'), traceback.format_exc())
            raise


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('action', choices=['prepare', 'smoke', 'launch', 'supervise', 'release'])
    p.add_argument('--condition', choices=CONDITIONS)
    p.add_argument('--queries', type=int, choices=[300, 900], default=900)
    p.add_argument('--mode', choices=['reuse', 'full'], default='reuse')
    p.add_argument('--note', default='')
    a = p.parse_args()
    result = release(a.condition, a.queries, a.mode, a.note) if a.action == 'release' else globals()[a.action]()
    sys.exit(result or 0)
