"""One process, one GPU. Each arm starts at the same original q/v LoRA.

A committed optimizer state names the last complete batch. An interrupted
batch is recollected from that state with its original seeds. Val/Test records
are immutable per query and bind the checkpoint that produced them.
"""
from __future__ import annotations

import math
import time
import torch

from voi.engine import frozen_weights, store, sync
from sampling import budget
from .core import (
    ARMS, BASE, META, ORDER, RUN, STEPS, VALID, allowed_labels, checkpoint,
    digest, fixed, group_path, order, read, save, sha, signature, stage, stamp,
)


def require(ok, message):
    if not ok:
        raise ValueError(f"Image Reasoning: {message}")


def _score(pred, gt):
    expected = 0.
    if not pred["failure"]:
        s, e = pred["interval"]
        intersection = max(0., min(e, gt[1])-max(s, gt[0]))
        expected = intersection / (e-s+gt[1]-gt[0]-intersection)
    value = pred["iou"]
    require(0 <= value <= 1 and math.isclose(value, expected, abs_tol=1e-7), "tIoU verification")
    return value


def validate(g, sample, arm, scope, epoch, gt):
    key = sample["sample_key"]
    require((g["arm"], g["split"], g["epoch"], g["sample_key"], g["video_id"], g["query"]) ==
            (arm, scope, epoch, key, sample["video_id"], sample["query"]), f"group identity {key}")
    require(g["gt"] == gt and g["duration"] == sample["D"], f"sample or GT mismatch {key}")
    require(len(g["rollouts"]) == (4 if scope == "train" else 1), f"rollout count {key}")
    b = budget(sample["D"])
    initial = g["initial_input"]["frame_ids"]
    require(len(set(initial)) == len(initial) == b["N0"], f"initial frames {key}")
    _score(g["initial"], gt)
    if scope == "test" or g.get("uniform") is not None:
        _score(g["uniform"], gt)
        uid = g["uniform_input"]["frame_ids"]
        require(len(uid) == len(set(uid)) == b["Ntotal"] and set(initial).issubset(uid),
                f"uniform budget {key}")
    rewards = []
    for rollout in g["rollouts"]:
        rounds = rollout["rounds"]
        require(len(rounds) == 3, f"turn count {key}")
        used = set(initial)
        for j, turn in enumerate(rounds):
            obs = turn["observation"]
            ids = obs["frame_ids"]
            count = 2*(b["K"]//3 + (j < b["K"]%3))
            require(len(set(ids)) == len(ids) == len(obs["source_pts"]) == count and
                    not used.intersection(ids), f"repeated frames or incorrect budget {key}")
            used.update(ids)
            if turn.get("prediction") is not None:
                _score(turn["prediction"], gt)
        require(len(used) == b["Ntotal"], f"partial group {key}")
        rewards.append(_score(rollout["final"], gt))
        if scope == "test" and arm in ("D", "E"):
            _score(rollout["images_only"], gt)
    if scope == "train":
        require(g["rewards"] == rewards and g["tied"] == (min(rewards) == max(rewards)), "reward")
        require(len(g["advantages"]) == 4 and math.isfinite(g["loss"]), "policy loss")
        if g["tied"]:
            require(not any(g["advantages"]) and g["loss"] == 0., "tied group's policy gradient")
    require(math.isfinite(g["seconds"]) and math.isfinite(g["peak_gib"]), "timing or memory")
    return rewards


def _group(model, sample, arm, scope, epoch, seed, gt, cfg_hash):
    # The engine owns collection, frozen scoring, mask checks and (Train only)
    # the 1/4-scaled group backward pass. Do not reuse a saved rollout for loss.
    torch.cuda.reset_peak_memory_stats()
    t = sync()
    g = model.group(sample, arm, scope, epoch, seed, gt)
    g.update(config_sha256=cfg_hash, wall_seconds=sync()-t,
             peak_gib=torch.cuda.max_memory_allocated()/2**30,
             peak_reserved_gib=torch.cuda.max_memory_reserved()/2**30)
    validate(g, sample, arm, scope, epoch, gt)
    return g


def _evaluate(model, samples, labels, arm, scope, epoch, cfg_hash, expected_weight):
    """Resume only missing queries from the designated checkpoint."""
    ckpt = checkpoint(arm, epoch)
    require(sha(ckpt) == expected_weight, f"changed {arm} epoch {epoch} adapter")
    paths = [group_path(scope, arm, epoch, s["sample_key"]) for s in samples]
    summary = paths[0].parent.parent/"complete.json"
    sealed = read(summary) if summary.exists() else None
    rows, hashes = [], {}
    if sealed is None:
        model.reset(ckpt)
        stage("greedy evaluation start", arm=arm, split=scope, epoch=epoch,
              total=len(paths), cached=sum(f.exists() for f in paths))
    seconds, peak, newly_done = 0., 0., 0
    for i, (s, path) in enumerate(zip(samples, paths), 1):
        key = s["sample_key"]
        if not path.exists():
            require(sealed is None, f"missing sealed evaluation group {path}")
            with torch.no_grad():
                g = _group(model, s, arm, scope, epoch, 42, labels[key], cfg_hash)
            g.update(weights_sha256=expected_weight)
            save(path, g)
            newly_done += 1
        else:
            g = read(path)
        require(g["weights_sha256"] == expected_weight and g["config_sha256"] == cfg_hash,
                f"incorrect evaluation provenance {path}")
        hashes[key] = sha(path)
        rows.extend(validate(g, s, arm, scope, epoch, labels[key]))
        seconds += g["wall_seconds"]
        peak = max(peak, g["peak_gib"])
        if sealed is None and (i == 1 or i % 4 == 0 or i == len(paths)):
            stage("greedy evaluation", arm=arm, split=scope, epoch=epoch,
                  done=i, total=len(paths), seconds=seconds, peak_gib=peak,
                  miou=math.fsum(rows)/i, new_queries=newly_done)
    require(len(hashes) == len(rows) == len(samples), "incomplete evaluation")
    result = dict(arm=arm, epoch=epoch, split=scope, queries=len(rows), weights_sha256=expected_weight,
                  miou=math.fsum(rows)/len(rows), config_sha256=cfg_hash, seconds=seconds, peak_gib=peak,
                  recall={str(t): sum(v >= t for v in rows)/len(rows) for t in (.3, .5, .7)})
    fixed(summary, dict(**result, groups=hashes))
    stage("greedy evaluation verified", **result)
    return result


def _update(model, opt, samples, labels, arm, epoch, step, batch, cfg, cfg_hash, folder):
    params = list(model.params.values())
    opt.zero_grad(set_to_none=True)
    start = sync()
    rows, hashes = [], {}
    for i, key in enumerate(batch):
        seed = cfg["seed"] + (step-1)*4 + i
        g = _group(model, samples[key], arm, "train", epoch, seed, labels[key], cfg_hash)
        g.update(step=step, microbatch=i, policy_step=step-1)
        # The optimizer state commits the entire batch; any files written after
        # the preceding state but before a crash are replaced on recollection.
        path = group_path("train", arm, epoch, key)
        save(path, g)
        hashes[key] = sha(path)
        rows.append(g)
        stage("on-policy group", arm=arm, epoch=epoch, step=step, updates=STEPS,
              done=(step-1)*4+i+1, total=STEPS*4, sample_key=key, tied=g["tied"],
              rewards=g["rewards"], seconds=g["wall_seconds"], peak_gib=g["peak_gib"])
    # A zero-loss batch still has an Adam state transition, including momentum.
    if all(g["tied"] for g in rows):
        for p in params:
            p.grad = torch.zeros_like(p)
    require(all(p.grad is not None for p in params), "missing adapter gradient")
    norm = float(torch.nn.utils.clip_grad_norm_(params, cfg["clip_grad_norm"], error_if_nonfinite=True))
    opt.step()
    require(int(opt.state[params[0]]["step"]) == step, "optimizer update order")
    require(torch.stack([p.detach().isfinite().all() for p in params]).all().item(), "nonfinite LoRA")
    info = dict(arm=arm, epoch=epoch, step=step, updates=STEPS, groups=hashes, order=batch,
                seconds=sync()-start, peak_gib=max(torch.cuda.max_memory_allocated()/2**30,
                                                 *(g["peak_gib"] for g in rows)),
                grad_norm=norm, loss=sum(g["loss"] for g in rows)/4, tied=sum(g["tied"] for g in rows),
                reward=math.fsum(sum(g["rewards"]) for g in rows)/16, lr=opt.param_groups[0]["lr"])
    stepfile = folder/"steps"/f"{step:04d}.json"
    save(stepfile, info)
    state = dict(step=step, arm=arm, params=model.params, opt=opt.state_dict(),
                 step_sha256=sha(stepfile), config_sha256=cfg_hash)
    tmp = folder/"resume.pending"
    torch.save(state, tmp)
    tmp.replace(folder/"resume.pt")
    stage("optimizer update committed", **{k: v for k, v in info.items() if k not in ("groups", "order")})
    return info


def _ledger(folder, arm, batches, until):
    """Verify every committed batch/group, including a resumed prefix."""
    checks = []
    for step, batch in enumerate(batches[:until], 1):
        record = read(folder/"steps"/f"{step:04d}.json")
        epoch = 1+(step-1)//64
        require((record["arm"], record["step"], record["epoch"], record["order"]) ==
                (arm, step, epoch, batch), "training order or step mismatch")
        require(set(record["groups"]) == set(batch), "incomplete optimizer batch")
        for key in batch:
            path = group_path("train", arm, epoch, key)
            require(sha(path) == record["groups"][key], f"changed on-policy group {path}")
        checks.append(record)
    return checks


def _train(model, split, arm, cfg, cfg_hash, batches, train_labels, val_labels):
    folder = RUN/"training"/arm
    resume = folder/"resume.pt"
    complete = folder/"complete.json"
    samples = {s["sample_key"]: s for s in split["train"]}
    # Never share optimizer state or final parameters between methods.
    model.reset(BASE)
    params = list(model.params.values())
    opt = torch.optim.AdamW(params, lr=cfg["lr"], weight_decay=cfg["weight_decay"],
                            eps=1e-8, betas=(.9, .999))
    done = 0
    if resume.exists():
        state = torch.load(resume, map_location="cpu", weights_only=True)
        done = state["step"]
        require(state["arm"] == arm and state["config_sha256"] == cfg_hash and 0 < done <= STEPS
                and sha(folder/"steps"/f"{done:04d}.json") == state["step_sha256"], "resume state")
        frozen_weights(model.params, state["params"])
        opt.load_state_dict(state["opt"])
        del state
    require(not complete.exists() or done == STEPS, "completed arm lost its final optimizer state")
    _ledger(folder, arm, batches, done)
    stage("training arm ready", arm=arm, resumed_step=done, updates=STEPS, initial_sha256=sha(BASE))
    val, weights = [], {"0": sha(BASE)}
    for epoch in range(cfg["epochs"]+1):
        end = epoch*64
        while done < end:
            _update(model, opt, samples, train_labels, arm, epoch, done+1, batches[done],
                    cfg, cfg_hash, folder)
            done += 1
        path = checkpoint(arm, epoch)
        if epoch:
            header = path.parent/"checkpoint.json"
            if not header.exists():
                require(done == end and not complete.exists(), "missing earlier adapter")
                store(path, model.params)
            weights[str(epoch)] = sha(path)
            fixed(header, dict(arm=arm, epoch=epoch, step=end, config_sha256=cfg_hash,
                               weights_sha256=weights[str(epoch)]))
        if done > end:
            # A later optimizer state must never be overwritten by a previous Val reset.
            first = group_path("val", arm, epoch, split["val"][0]["sample_key"])
            require((first.parent.parent/"complete.json").is_file(), "missing earlier Val summary")
        result = _evaluate(model, split["val"], val_labels, arm, "val", epoch,
                           cfg_hash, weights[str(epoch)])
        val.append(result)
    ledger = _ledger(folder, arm, batches, STEPS)
    require(len(ledger) == done == STEPS, "partial training")
    stats = dict(arm=arm, steps=done, epochs=cfg["epochs"], config_sha256=cfg_hash,
                 initial_sha256=sha(BASE), order_sha256=sha(ORDER), checksums=digest(ledger),
                 seconds=math.fsum(s["seconds"] for s in ledger),
                 peak_gib=max(s["peak_gib"] for s in ledger), tied=sum(s["tied"] for s in ledger),
                 checkpoints=weights, val=val)
    fixed(complete, stats)
    best = max(val, key=lambda row: (row["miou"], -row["epoch"]))
    stage("training complete", arm=arm, steps=done, seconds=stats["seconds"],
          peak_gib=stats["peak_gib"], tied=stats["tied"], best_val=best["miou"], epoch=best["epoch"])
    return best


def main(model, split, cfg):
    started = time.monotonic()
    smoke = read(VALID/"smoke.json")
    require(smoke["passed"] and cfg["code"] == signature() and
            smoke.get("code", cfg["code"]) == cfg["code"], "smoke or implementation mismatch")
    require(cfg["initial_sha256"] == sha(BASE) and cfg["order_sha256"] == sha(ORDER), "base or order")
    require((cfg["seed"], cfg["epochs"], cfg["queries_per_update"], cfg["rollouts"],
             cfg["updates"]) == (42, 3, 4, 4, STEPS), "training configuration")
    batches = [e[i:i+4] for e in order(split)[:3] for i in range(0, len(e), 4)]
    require(len(batches) == STEPS and all(len(set(b)) == 4 for b in batches), "full Train epochs")
    cfg_hash = digest(cfg)
    train_labels, val_labels = allowed_labels("train"), allowed_labels("val")
    selected = {arm: _train(model, split, arm, cfg, cfg_hash, batches, train_labels, val_labels)
                for arm in ARMS}
    # This is the sole selection boundary. No Test label or prediction is used
    # until all three validation curves are complete and selections immutable.
    lock = META/"selection.json"
    fixed(lock, selected)
    stage("all Val selections frozen", epochs={a: s["epoch"] for a, s in selected.items()},
          selection_sha256=sha(lock))
    test_labels = allowed_labels("test")
    test = {arm: _evaluate(model, split["test"], test_labels, arm, "test", policy["epoch"],
                           cfg_hash, policy["weights_sha256"]) for arm, policy in selected.items()}
    require(all(x["queries"] == 256 for x in test.values()), "incomplete Test")
    fixed(META/"scored.json", dict(complete=True, selection_sha256=sha(lock),
                                  config_sha256=cfg_hash, tests=test,
                                  train={a: sha(RUN/"training"/a/"complete.json") for a in ARMS}))
    stage("Test verified", test_queries=256, session_seconds=time.monotonic()-started, at_finish=stamp())
