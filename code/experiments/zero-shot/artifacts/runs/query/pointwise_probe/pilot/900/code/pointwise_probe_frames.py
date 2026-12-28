"""Pointwise probe · CPU image preparation for C-single and C-grid.

Calls the fine-tuning Single/Grid implementation (free_single_grid.vision)
unchanged. Reads only the public manifest: no GT, no greedy answers.
One task = one video; its queries share decoded frames and PNG files.
"""
import os, sys, time, resource, traceback
from pathlib import Path
from types import SimpleNamespace
from pointwise_probe_core import OUT, PUBLIC, ROOT, PROBES, probe_times, read, write, stamp, sha

FINE_TUNING_LIB = ROOT.parent / 'fine-tuning/_lib'
ARMS = {'C-grid': 'Grid', 'C-single': 'Single'}      # Grid first: its center frame is the Single frame


def capacity():
    quota, period = Path('/sys/fs/cgroup/cpu.max').read_text().split()
    cpus = len(os.sched_getaffinity(0))
    return min(cpus, int(quota) // int(period)) if quota != 'max' else cpus


def build_plan(row):
    """Same clock as fine-tuning cohort._probe; identical PTS are kept once."""
    import av
    path = row['video_path']
    with av.open(path) as container:
        stream = container.streams.video[0]
        tb = stream.time_base
        packets = sorted((p.pts, p.duration) for p in container.demux(stream) if p.pts is not None)
        hw = [stream.height, stream.width]
        fps = float(stream.average_rate)
    start = packets[0][0]
    last = max(d for p, d in packets if p == packets[-1][0])
    units = sorted({(p - start) * tb.numerator for p, _ in packets})
    return dict(sample_key=row['sample_key'], video_id=Path(path).stem, video_path=path, source_sha256=sha(path),
                pts_units=units, units_per_second=tb.denominator, end_units=(packets[-1][0] - start + last) * tb.numerator,
                time_base=[tb.numerator, tb.denominator], first_pts_ticks=start, source_hw=hw, hw=list(row['hw']),
                source_fps=fps, packets=len(packets))


def compact(meta):
    cells = meta['cells']
    return dict(seconds=meta['seconds'], in_range=meta['in_range'], image=meta['image'], image_sha256=meta['image_sha256'],
                center_pts=meta['center_pts'], center_image_id=meta['center_frame_id'], hw=meta['hw'],
                visual_tokens=meta['visual_tokens'], image_grid_thw=meta['image_grid_thw'],
                filled=sum(not c['blank'] for c in cells), reasons=[c['reason'] for c in cells],
                cell_pts=[c['pts'] for c in cells], cell_targets=[c['target'] for c in cells])


def work(task):
    """Prepare every observation of one video. Returns a small summary for the parent."""
    root, rows = task
    root = Path(root)
    key = rows[0]['sample_key']
    try:
        sys.path.insert(0, str(FINE_TUNING_LIB))
        from free_single_grid import vision
        clock = dict(decode=0., calls=0, images=0)
        arms = {c: dict(total=0., decode=0.) for c in ARMS}
        original = vision._frame_batch

        def timed(plan, ids):
            start = time.perf_counter()
            try:
                return original(plan, ids)
            finally:
                clock['decode'] += time.perf_counter() - start
                clock['calls'] += 1
                clock['images'] += len(ids)
        vision._frame_batch = timed
        pool = vision.ObservationPool(SimpleNamespace(image_processor=SimpleNamespace(patch_size=16, merge_size=2)),
                                      run=root, workers=1, frame_cache_mib=1024)
        done = []
        base = None
        for row in rows:
            target = root / 'observations' / f'{row["sample_key"]}.json'
            if target.exists():
                done.append(dict(sample_key=row['sample_key'], reused=True))
                continue
            began = time.perf_counter()
            clock.update(decode=0., calls=0, images=0)
            for a in arms.values():
                a.update(total=0., decode=0.)
            if base is None:
                base = build_plan(row)
            plan = dict(base, sample_key=row['sample_key'])
            sample = {k: plan[k] for k in ('sample_key', 'video_id', 'video_path', 'source_sha256')}
            times = probe_times(row['duration'])
            assert len(times) == PROBES
            metas = {c: [] for c in ARMS}
            for t in times:
                for condition, arm in ARMS.items():
                    t0, d0 = time.perf_counter(), clock['decode']
                    meta, canvas = pool.prepare(sample, plan, t, arm)
                    arms[condition]['total'] += time.perf_counter() - t0
                    arms[condition]['decode'] += clock['decode'] - d0
                    assert meta['seconds'] == t and tuple(canvas.size) == (meta['hw'][1], meta['hw'][0])
                    metas[condition].append(compact(meta))
            for single, grid in zip(metas['C-single'], metas['C-grid']):
                assert single['center_image_id'] == grid['center_image_id'] and single['center_pts'] == grid['center_pts']
            total = time.perf_counter() - began
            record = dict(sample_key=row['sample_key'], dataset=row['dataset'], duration=row['duration'], times=times,
                          source=dict(sha256=plan['source_sha256'], hw=plan['source_hw'], fps=plan['source_fps'],
                                      packets=plan['packets'], distinct_pts=len(plan['pts_units']),
                                      end_seconds=plan['end_units'] / plan['units_per_second']),
                          canvas_hw=metas['C-single'][0]['hw'], observations=metas, uses_gt=False,
                          timing=dict(decode_seconds=clock['decode'], compose_seconds=total - clock['decode'],
                                      total_seconds=total, decode_calls=clock['calls'], decoded_images=clock['images'],
                                      by_condition={c: dict(decode_seconds=a['decode'], compose_seconds=a['total'] - a['decode'])
                                                    for c, a in arms.items()}),
                          timestamp=stamp())
            write(target, record)
            done.append(dict(sample_key=row['sample_key'], reused=False, seconds=total))
        pool.close()
        return dict(ok=True, done=done, rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    except Exception:
        return dict(ok=False, sample_key=key, error=traceback.format_exc())


def groups(rows):
    by = {}
    for row in rows:
        by.setdefault(row['video_path'], []).append(row)
    return sorted(by.values(), key=lambda g: -os.path.getsize(g[0]['video_path']))


def prepare(rows, workers=None, progress=None, root=OUT):
    """Prepare all rows; returns a summary. `progress(done, total, seconds)` is called from the parent."""
    import multiprocessing
    obs = Path(root) / 'observations'
    obs.mkdir(parents=True, exist_ok=True)
    pending = [(str(root), g) for g in groups(rows) if not all((obs / f'{r["sample_key"]}.json').exists() for r in g)]
    total = len(rows)
    finished = total - sum(len(g) for _, g in pending)
    workers = workers or max(1, min(10, capacity() - 2))
    began = time.monotonic()
    failures, peak, fresh = [], 0, 0
    if pending:
        with multiprocessing.get_context('spawn').Pool(processes=min(workers, len(pending)), maxtasksperchild=8) as pool:
            for result in pool.imap_unordered(work, pending):
                if not result['ok']:
                    failures.append(result)
                    continue
                peak = max(peak, result['rss_kib'])
                finished += len(result['done'])
                fresh += sum(not d['reused'] for d in result['done'])
                if progress:
                    progress(finished, total, time.monotonic() - began)
    return dict(queries=total, prepared_now=fresh, workers=workers, wall_seconds=time.monotonic() - began,
                failures=failures, worker_peak_rss_kib=peak)


if __name__ == '__main__':
    rows = read(PUBLIC)
    print(prepare(rows, progress=lambda d, t, s: print(stamp(), 'prepared', d, t, round(s, 1), flush=True)))
