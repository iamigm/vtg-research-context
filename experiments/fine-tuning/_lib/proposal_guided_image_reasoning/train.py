"""One process, one GPU. Each arm starts at the same original q/v LoRA.

A committed optimizer state names the last complete batch. An interrupted
batch is recollected from that state with its original seeds. Val/Test records
are immutable per query and bind the checkpoint that produced them.
"""
from __future__ import annotations

import math
import time
import torch
from .core import KM, MANIFEST
from .pipeline import request,finish_group,announce,notify_sample,generate,release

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
            require(turn["policy_tokens"]<=48 and turn["answer_tokens"]<=48 and "prediction" not in turn, "turn budget or task")
        require(len(used) == b["Ntotal"], f"partial group {key}")
        rewards.append(_score(rollout["final"], gt))

    if scope == "train":
        require(g["rewards"] == rewards and g["tied"] == (min(rewards) == max(rewards)), "reward")
        require(len(g["advantages"]) == 4 and math.isfinite(g["loss"]), "policy loss")
        if g['tied']:require(not any(g['advantages']), 'tied trajectory')
        from voi.answers import advantages
        assert g['advantages']==advantages(rewards) and g['qa_turn'] in (1,2,3)
        for j,r in enumerate(g['rollouts']):
            qa=r['qa']
            assert math.isclose(qa['before']-qa['after'],qa['reward'],abs_tol=1e-6)
            assert qa['turn']==g['qa_turn'] and len(r['actions'])==6
            assert len(r['token_advantages'])==r['policy_tokens']
            assert len(qa['frame_ids'])==len(initial)+sum(len(t['observation']['frame_ids']) for t in r['rounds'][:qa['turn']])
            weights=[]
            for act,(lo,hi) in zip(r['actions'],r['action_ranges'],strict=True):
                assert r['context_ids'][lo:hi]==act['ids'] and lo==act['start']
                assert act['field'] in ('question','timestamp')
                boost=act['turn']==qa['turn'] and act['field']=='question'
                value=g['advantages'][j]+(.5*max(-1.,min(1.,qa['reward'])) if boost else 0.)
                assert all(math.isclose(value,z,abs_tol=1e-6) for z in act['advantages'])
                weights+=act['advantages']
            assert weights==r['token_advantages']
    for r in g['rollouts']:
        used=initial+[i for t in r['rounds'] for i in t['observation']['frame_ids']]
        assert sorted(used)==r['merged_input']['frame_ids']
        assert len(r['final']['ids'])<=64
        assert all(len(a['ids'])<=(36 if a['field']=='question' else 12) for a in r['actions'])
    require(math.isfinite(g["seconds"]) and math.isfinite(g["peak_gib"]), "timing or memory")
    return rewards


def caps():
    return read(VALID/'smoke.json')

def size(mode):
    path=META/(mode+'_cap.json')
    return read(path)['size'] if path.exists() else caps()[mode+'_batch_size']

def backoff(model,mode,n):
    if n<=1:raise RuntimeError('Single-query GPU memory limit reached')
    limit=max(1,n//2)
    save(META/(mode+'_cap.json'),dict(size=limit,at=stamp()))
    stage('lower microbatch after OOM',scope=mode,size=limit)
    model.model.zero_grad(set_to_none=True)
    release(model)

def _evaluate(model,samples,labels,arm,scope,epoch,cfg_hash,expected_weight,km=None):
    ckpt=checkpoint(arm,epoch)
    require(sha(ckpt)==expected_weight,'checkpoint drift')
    if arm=='B':km=tuple(km or (8,2))
    paths={s['sample_key']:group_path(scope,arm,epoch,s['sample_key'],km if scope=='val' else None) for s in samples}
    summary=next(iter(paths.values())).parent.parent/'complete.json'
    sealed=summary.exists()
    pending=sorted([s for s in samples if not paths[s['sample_key']].exists()],key=lambda s:s['D'])
    if pending:
        assert not sealed
        model.reset(ckpt)
        stage('greedy evaluation start',arm=arm,epoch=epoch,split=scope,km=km,total=len(samples),remaining=len(pending))
    i=0
    while i<len(pending):
        n=size('eval')
        batch=pending[i:i+n]
        reqs=[request(s,arm,scope,epoch,42,labels[s['sample_key']],km) for s in batch]
        model.prefetch(pending[i+n:i+2*n])
        try:
            with torch.no_grad():gs=model.eval_batch(reqs)
        except torch.cuda.OutOfMemoryError:
            gs=None
        if gs is None:
            backoff(model,'eval',len(batch))
            continue
        for g,req in zip(gs,reqs,strict=True):
            finish_group(g,req,km)
            validate(g,req['sample'],arm,scope,epoch,req['gt'])
            g.update(weights_sha256=expected_weight,config_sha256=cfg_hash)
            dest=paths[g['sample_key']]
            save(dest,g)
            notify_sample(dest)
        i+=len(batch)
        stage('greedy evaluation',arm=arm,epoch=epoch,split=scope,km=km,done=len(samples)-len(pending)+i,
              total=len(samples),batch=len(batch),seconds=sum(r['wall_seconds'] for r in gs),peak_gib=max(r['peak_gib'] for r in gs))
    rows,hashes=[],{}
    seconds=peak=0.
    for s in samples:
        key=s['sample_key']
        path=paths[key]
        g=read(path)
        assert g['weights_sha256']==expected_weight and g['config_sha256']==cfg_hash
        assert [g['k'],g['m']]==list(km or (0,0))
        hashes[key]=sha(path)
        rows.extend(validate(g,s,arm,scope,epoch,labels[key]))
        seconds+=g['wall_seconds']
        peak=max(peak,g['peak_gib'])
    require(len(hashes)==len(rows)==len(samples),'incomplete evaluation')
    result=dict(arm=arm,epoch=epoch,split=scope,queries=len(rows),weights_sha256=expected_weight,
                miou=math.fsum(rows)/len(rows),config_sha256=cfg_hash,seconds=seconds,peak_gib=peak,
                recall={str(t):sum(v>=t for v in rows)/len(rows) for t in (.3,.5,.7)},
                k=km[0] if km else 0,m=km[1] if km else 0)
    fixed(summary,dict(**result,groups=hashes))
    if not sealed:
        stage('greedy evaluation verified',**result)
        announce('greedy',arm=arm,scope=scope,epoch=epoch,km=km)
    return result

def _update(model,opt,samples,labels,arm,epoch,step,batch,cfg,cfg_hash,folder):
    params=list(model.params.values())
    start=sync()
    reqs=[request(samples[key],arm,'train',epoch,cfg['seed']+(step-1)*4+i,labels[key]) for i,key in enumerate(batch)]
    while True:
        n=size('train')
        opt.zero_grad(set_to_none=True)
        rows,hashes=[],{}
        try:
            for i in range(0,len(batch),n):
                part=reqs[i:i+n]
                model.prefetch([r['sample'] for r in reqs[i+n:i+2*n]])
                gs=model.train_batch(part)
                for req,g in zip(part,gs,strict=True):
                    finish_group(g,req)
                    validate(g,req['sample'],arm,'train',epoch,req['gt'])
                    key=g['sample_key']
                    g.update(step=step,microbatch=len(rows),policy_step=step-1,config_sha256=cfg_hash)
                    path=group_path('train',arm,epoch,key)
                    save(path,g)
                    notify_sample(path)
                    hashes[key]=sha(path)
                    rows.append(g)
                    stage('on-policy group',arm=arm,epoch=epoch,step=step,updates=STEPS,
                          done=(step-1)*4+len(rows),total=STEPS*4,sample_key=key,tied=g['tied'],batch=n,
                          rewards=g['rewards'],qa=g['qa_rewards'],seconds=g['wall_seconds'],peak_gib=g['peak_gib'])
            break
        except torch.cuda.OutOfMemoryError:
            if n==1:raise
        backoff(model,'train',n)
    assert list(hashes)==batch
    # A zero-loss batch still has an Adam state transition, including momentum.
    if not any(any(r["token_advantages"]) for g in rows for r in g["rollouts"]):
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
            if done+1<end:model.prefetch([samples[k] for k in batches[done+1]])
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
    fresh=not complete.exists()
    fixed(complete, stats)
    if fresh:announce('training complete',arm=arm)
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
    guided=selected['B']
    profile=read(META/'profile.json')
    choices=[]
    for km in KM:
        r=_evaluate(model,split['val'],val_labels,'B','val',guided['epoch'],cfg_hash,guided['weights_sha256'],km)
        # Common cost estimate from independent, length-stratified Train measurements.
        # Never use the cheaper multi-K union or any Test sample to break a tie.
        prop=profile['independent'][str(km[0])]['total']
        choices.append(dict(**r,proposal_s=prop,estimated_e2e_s=prop+r['seconds']/r['queries']))
    top=max(c['miou'] for c in choices)
    best=min((c for c in choices if top-c['miou']<=.005+1e-12),
             key=lambda c:(c['estimated_e2e_s'],-c['miou'],c['k'],c['m']))
    fixed(META/'ablation.json',choices)
    selected['B']=best
    lock=META/'selection.json'
    fixed(lock,selected)
    stage('all Val selections frozen',epochs={a:s['epoch'] for a,s in selected.items()},
          k=best['k'],m=best['m'],selection_sha256=sha(lock))
    announce('selection')
    generate(model,split,'test',profile['identity'],profile['branch_batch'],ks=(best['k'],))
    test_labels=allowed_labels('test')
    test={arm:_evaluate(model,split['test'],test_labels,arm,'test',policy['epoch'],
            cfg_hash,policy['weights_sha256'],None if arm=='A' else (best['k'],best['m']))
          for arm,policy in selected.items()}
    require(all(x['queries']==256 for x in test.values()),'incomplete Test')
    fixed(META/'scored.json',dict(complete=True,selection_sha256=sha(lock),config_sha256=cfg_hash,
          tests=test,train={a:sha(RUN/'training'/a/'complete.json') for a in ARMS}))
    stage('Test verified',test_queries=256,session_seconds=time.monotonic()-started,at_finish=stamp())
    announce('final')
