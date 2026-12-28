"""Train-only integrity check and memory profile. No optimizer or evaluation ledger."""
from __future__ import annotations

import gc
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from threading import Event, Thread
import time

import torch
from free_single_grid.vision import ObservationPool
from .core import RUN, VALID, SPLIT, allowed_labels, digest, read, save, signature, stage, stamp


class _SmokePool(ObservationPool):
    """Store transient probe images in a private directory under this run."""
    def process(self, *args, **kwargs):
        meta, cpu = super().process(*args, **kwargs)
        path = (self.run / meta['image']).relative_to(RUN).as_posix()
        return dict(meta, image=path, images=[path]), cpu


def _release(model):
    model.clear_kv()
    model.model.zero_grad(set_to_none=True)
    model.images.clear()
    model.bank.clear()
    gc.collect()
    torch.cuda.empty_cache()


def _telemetry(stop, rows):
    while not stop.is_set():
        try:
            out = subprocess.check_output(['nvidia-smi', '--id=0', '--query-gpu=utilization.gpu,memory.used',
                        '--format=csv,noheader,nounits'], text=True, timeout=4)
            rows.append(tuple(map(float, out.strip().split(','))))
        except (OSError, ValueError, subprocess.SubprocessError):
            return
        stop.wait(1.)


def _audit(g, plan):
    c = g['candidates']
    assert c['prior_sha256'] == digest([c['intervals'], c['p0']])
    support = c['intervals']
    assert len(support) == len(set(map(tuple,support))) <= 9
    if not c['reason']:
        assert 2 <= len(support) == len(c['p0'])
        assert math.isclose(sum(c['p0']), 1., abs_tol=1e-6)
        assert c['teacher_check']['eos'] and c['teacher_check']['mean_abs_sum_error'] < .2
        assert len(set(sum(c['choice_tokens'].values(), []))) == 8
    verification = c.get('verification_input')
    if verification:
        assert verification['target_fps'] == 8
        assert all(not verification[f] for f in ('query_included','uses_gt','history_included','candidates_included'))
    nodes = g['nodes']
    assert len(nodes) == len({r['id'] for r in nodes}) == 6
    active = 0
    for node in nodes:
        if node['advantage'] is not None:
            assert node['reward'] is not None and math.isfinite(node['advantage'])
            if node['advantage']:
                active += 1
        if node['field'] == 'G':
            assert node['prior_sha256'] == c['prior_sha256']
        if node['field'] == 'a' and node['reward'] is not None:
            assert node['before_image'] and 0. <= node['reward'] <= 1.
    assert len(g['rollouts']) == 4
    shared = {}
    for r in g['rollouts']:
        assert len(r['rounds']) == 3 and r['final'] == r['rounds'][-1]['prediction']
        branch = r['rounds'][plan['turn']-1]
        if plan['kind'] == 'aB':
            identity = (branch['observation']['image_sha256'], branch['answer'])
            assert shared.setdefault(branch['nodes']['a'], identity) == identity
            reward = next(n['reward'] for n in nodes if n['id'] == branch['nodes']['B'])
            assert reward == r['final']['iou'] - r['pre_branch_iou']
        else:
            identity = branch['G_raw']
            assert shared.setdefault(branch['nodes']['G'], identity) == identity
        for h in r['rounds']:
            obs = h['observation']
            assert obs['arm'] == 'Single' and len(obs['cells']) == 1
            assert all(k in h for k in ('G_raw','G','task','answer','assessment','prediction'))
            assert (RUN/obs['image']).is_file()
    assert len(shared) == 2
    rep = g['gradient_replay']
    assert rep['mask_checked'] and rep['positions_checked'] and rep['nodes'] == 6
    assert rep['active_nodes'] == active and rep['parent_copies_skipped'] == 2
    assert rep['replay_tokens'] == sum(n['tokens'] for n in nodes)
    assert bool(g['empty_signal']) == (active == 0)
    return dict(key=g['sample_key'], kind=plan['kind'], turn=plan['turn'], paths=4, rounds=3,
                support=len(support), prior_sha256=c['prior_sha256'], teacher=c.get('teacher_check'),
                scoring_mask=c['reason'], gate_verified=bool(verification), gradient_replay=rep,
                pre_image_scores=sum(n['field']=='a' and n['reward'] is not None for n in nodes),
                empty_signal=g['empty_signal'], policy_context_checked=True)


def _profile(model, samples, labels, plans, trials):
    from .train import batch
    training = bool(plans)
    scope = 'train' if training else 'greedy'
    size = len(samples)
    while True:
        model.reset()
        _release(model)
        torch.cuda.reset_peak_memory_stats()
        stage('Train-only smoke profile', mode=scope, batch=size, queries=len(samples),
              sample_keys=[s['sample_key'] for s in samples])
        stop = Event()
        gpu = []
        monitor = Thread(target=_telemetry,args=(stop,gpu),daemon=True)
        monitor.start()
        started = time.monotonic()
        peak, total_tokens = 0., 0
        audits, checks = [], []
        oom = False
        try:
            for i in range(0, len(samples), size):
                part = samples[i:i+size]
                model.prefetch(samples[i+size:i+size*2])
                with torch.set_grad_enabled(training):
                    groups = batch(model, part, scope, 1 if training else 0, labels, plans[i:i+size], probe=training)
                assert len(groups) == len(part)
                assert [g['sample_key'] for g in groups] == [s['sample_key'] for s in part]
                if training:
                    audits.extend(_audit(g,pl) for g,pl in zip(groups,plans[i:i+size],strict=True))
                    checks.extend(model.checks)
                else:
                    assert all(len(g['rollouts']) == 1 and not g.get('nodes') for g in groups)
                    assert all(len(g['rollouts'][0]['rounds']) == 3 for g in groups)
                total_tokens += sum(g['tokens'] for g in groups)
                peak = max(peak, torch.cuda.max_memory_allocated()/2**30, *(g['peak_gib'] for g in groups))
                del groups
            torch.cuda.synchronize()
        except torch.cuda.OutOfMemoryError:
            if size == 1:
                raise
            oom = True
        finally:
            stop.set()
            monitor.join(timeout=5)
        elapsed = time.monotonic()-started
        if oom:
            trials.append(dict(mode=scope, batch=size, oom=True, seconds=elapsed))
            size = max(1, size//2)
            stage('smoke OOM recovered', mode=scope, microbatch=size)
            continue
        params = list(model.params.values())
        if training:
            assert not model.off
            assert {id(t) for t in params} == {id(t) for t in model.model.parameters() if t.requires_grad}
            assert all(p.grad is not None for p in params)
            norm = float(torch.stack([p.grad.float().square().sum() for p in params]).sum().sqrt())
            assert math.isfinite(norm)
            prefixes = [r for r in checks if r['field']=='prefix']
            assert {r['active'] for r in prefixes} == {False,True}
            assert all(r['positions'] and r['mask'] and r['rel'] < .065 for r in prefixes)
            assert any(r['field']=='y0' and r['greedy_match'] for r in checks)
            assert any(r['field']=='image' and r['nearest_pts'] for r in checks)
        else:
            assert all(p.grad is None for p in params)
            norm = 0.
        cap = .90 * torch.cuda.get_device_properties(0).total_memory / 2**30
        measured = dict(mode=scope, batch=size, queries=len(samples), tokens=total_tokens,
                    seconds=elapsed, peak_gib=peak, headroom_target_gib=cap, qps=len(samples)/elapsed,
                    tokens_per_second=total_tokens/elapsed, grad_norm=norm, oom=False,
                    gpu_utilization_mean=sum(x[0] for x in gpu)/len(gpu) if gpu else None,
                    gpu_utilization_max=max((x[0] for x in gpu), default=None),
                    device_peak_mib=max((x[1] for x in gpu), default=None), samples_gpu=len(gpu))
        trials.append(measured)
        stage('smoke profile measured', **measured)
        # Preserve all four queries, paths, and comparisons even when a
        # smaller forward microbatch is preferred for longer videos.
        selected = size if peak <= cap else max(1, size//2)
        return selected, audits, checks, norm


def run(model, d, cfg):
    proof = VALID/'smoke.json'
    if proof.exists():
        prior = read(proof)
        assert prior['passed'] and prior['code'] == cfg['code'] == signature()
        assert prior['config_sha256'] == digest(cfg) and prior['split_sha256'] == SPLIT
        return prior
    from .scoring import choice_tokens
    layouts = choice_tokens(model.engine.tok)
    labels = allowed_labels('train')
    bylen = sorted(d['train'], key=lambda s:s['D'])
    assert len(bylen) == 256 and set(labels) == {s['sample_key'] for s in bylen}
    plans = [dict(kind=kind, turn=turn, seed=42+i, step=1)
             for i,(kind,turn) in enumerate([('Ga',1),('aB',2),('Ga',2),('aB',3)])]
    trials, audits, checks = [], [], []
    VALID.mkdir(exist_ok=True,parents=True)
    original = model.pool
    # Smoke never enters Val, Test, the training ledger, or the media cache.
    with TemporaryDirectory(prefix='probe-',dir=VALID) as tmp:
        model.pool = _SmokePool(model.engine.proc, run=Path(tmp), workers=8)
        try:
            for offset in (0,1):
                examples = [bylen[i+offset] for i in (5,108,157,232)]
                train_cap, seen, tests, norm = _profile(model, examples, labels, plans, trials)
                audits.extend(seen)
                checks.extend(tests)
                if norm > 0 and any(r['gate_verified'] for r in audits) and any(r['pre_image_scores'] for r in audits):
                    break
                stage('smoke incomplete training signal', grad_norm=norm,
                      empty_queries=sum(r['empty_signal'] for r in audits))
            assert norm > 0 and any(r['gate_verified'] for r in audits) and any(r['pre_image_scores'] for r in audits)
            subset = [bylen[i] for i in range(6,246,10)]
            eval_cap, _, _, _ = _profile(model, subset, labels, [], trials)
        finally:
            model.pool.close()
            model.pool = original
            _release(model)
            model.reset()
    assert cfg['code'] == signature()
    result = dict(passed=True, at=stamp(), code=cfg['code'], config_sha256=digest(cfg), split_sha256=SPLIT,
                  split='train', train_batch_size=train_cap, eval_batch_size=eval_cap, train_checks=audits,
                  performance=trials, grad_norm=norm, optimizer_steps=0, choice_tokens=layouts, distinct_kv=True,
                  max_cache_logit_rel=max(r['rel'] for r in checks if r['field']=='prefix'),
                  max_replay_mae=max(r['gradient_replay']['replay_mean_abs'] for r in audits),
                  empty_queries=sum(r['empty_signal'] for r in audits), policy_context_checked=True)
    save(proof,result)
    stage('Train smoke passed', queries=len(audits), grad_norm=norm, train_batch_size=train_cap,
          eval_batch_size=eval_cap, empty_queries=result['empty_queries'])
    return result
