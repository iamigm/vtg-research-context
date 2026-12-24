"""BeliefUpdate. Commit completed updates and greedy predictions atomically."""
from __future__ import annotations
import gc,math,time,json
import torch
from voi.engine import frozen_weights,store,sync
from voi.answers import tiou
from .core import (RUN,ARM,BASE,META,VALID,STEPS,ORDER,MANIFEST,stage,read,sha,digest,save,fixed,
                   append,stamp,order,allowed_labels,group_path,checkpoint,initial_replies,signature)
from . import policy

def require(ok,message):
    if not ok:raise ValueError('BeliefUpdate '+message)

def release(model):
    model.clear_kv();model.bank.clear();model.images.clear()
    gc.collect();torch.cuda.empty_cache()

def validate(g,s,arm,scope,epoch,gt):
    assert (g['arm'],g['epoch'],g['split'],g['sample_key'],g['query'],g['video_id'],g['duration'],g['gt'])==(
        ARM,epoch,scope,s['sample_key'],s['query'],s['video_id'],s['D'],gt)
    training=scope=='train'
    assert len(g['rollouts'])==(4 if training else 1)
    assert len(g['nodes'])==(6 if training else 0)
    assert g['initial']['iou']==tiou(g['initial'],gt)
    inp=g['initial_input']
    assert len(set(inp['frame_ids']))==len(inp['frame_ids'])==inp['frames']
    for r in g['rollouts']:
        assert len(r['rounds'])==len(r['image_spans'])==3
        for j,h in enumerate(r['rounds'],1):
            m=h['observation']
            assert h['turn']==j and m['arm']=='Single' and len(m['cells'])==1
            assert len(m['source_pts'])==len(m['frame_ids'])<=1 and m['seconds']==h['requested']
            assert m['visual_tokens']==math.prod(m['hw'])//1024 and m['hw']==[2*x for x in inp['hw']]
            assert (RUN/m['image']).is_file()
            assert h['prediction']['iou']==tiou(h['prediction'],gt)
            assert len(h['nodes'])==(2 if training and j==g['branch_turn'] else 0)
        assert r['final']==r['rounds'][-1]['prediction']
        acts=[a for a in r['messages'] if 'logp' in a]
        assert len(acts)==len(r['action_ranges'])==(3 if training else 0)
        if training:
            expect=['G','question','timestamp'] if g['branch_type']=='Ga' else ['question','timestamp','B']
            assert [a['field'] for a in acts]==expect and all(a['turn']==g['branch_turn'] for a in acts)
    if training:
        assert len({n['id'] for n in g['nodes']})==6
        v=g['gradient_replay']
        assert v['mask_checked'] and v['nodes']==6 and v['parent_copies_skipped']==2
        assert v['empty_signal']==g['empty_signal'] and v['active_nodes']==g['active_nodes']
        assert math.isfinite(g['loss'])
        for n in g['nodes']:
            rew=n['reward']
            if rew is None:assert n['advantage'] is None
            elif n['field']=='a':assert n['before_image'] and n['eig']==rew
            elif n['field']=='G':assert rew==0 or rew==n['evpi']
            else:
                r,=[r for r in g['rollouts'] if r['rounds'][g['branch_turn']-1]['nodes']['B']==n['id']]
                assert rew==r['final']['iou']-r['pre_branch_iou']
        if g['branch_type']=='aB':
            for j in (0,2):
                a,b=[r['rounds'][g['branch_turn']-1] for r in g['rollouts'][j:j+2]]
                assert all(a[k]==b[k] for k in ('G_raw','task','timestamp_raw','observation','answer'))
    else:assert 'candidates' not in g and not g['nodes']
    return [r['final']['iou'] for r in g['rollouts']]

def batch(model,samples,scope,epoch,labels,plans,probe=False):
    assert (scope=='train')==bool(plans)
    assert not plans or len(plans)==len(samples)
    start=sync()
    torch.cuda.reset_peak_memory_stats()
    src=initial_replies('train' if scope=='greedy' else scope)
    requests=[dict(sample=s,initial=src[s['sample_key']]) for s in samples]
    with torch.no_grad():
        groups,traces=policy.collect(model,requests,plans,probe)
    generated=sync()
    for i,(s,g,ts) in enumerate(zip(samples,groups,traces,strict=True)):
        gt=labels[s['sample_key']]
        g.update(split=scope,epoch=epoch,step=plans[i]['step'] if plans else None)
        policy.label(g,ts,gt)
        if plans:
            replay=model.backward(ts,probe=probe)
            g.update(gradient_replay=replay,loss=replay['loss'])
        validate(g,s,ARM,scope,epoch,gt)
    elapsed=sync()-start
    peak=torch.cuda.max_memory_allocated()/2**30
    for g in groups:
        g.update(batch_queries=len(samples),batch_seconds=elapsed,wall_seconds=elapsed/len(samples),
            seconds=elapsed/len(samples),peak_gib=peak,peak_reserved_gib=torch.cuda.max_memory_reserved()/2**30,
            rollout_seconds=(generated-start)/len(samples),replay_seconds=(elapsed-generated+start)/len(samples),
            batch_encoded_images=model.images.encoded,batch_reused_images=model.images.hits)
    if probe and plans:
        from .view import validate_smoke
        save(VALID/'smoke_view.json',validate_smoke(groups))
    return groups

def events():
    p=META/'updates.jsonl'
    return [json.loads(x) for x in p.read_bytes().splitlines(True) if x.endswith(b'\n')] if p.exists() else []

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

def _evaluate(model,samples,labels,arm,scope,epoch,cfg_hash,expected_weight):
    ckpt=checkpoint(epoch)
    require(sha(ckpt)==expected_weight,'checkpoint drift')
    paths={s['sample_key']:group_path(scope,epoch,s['sample_key']) for s in samples}
    summary=next(iter(paths.values())).parent.parent/'complete.json'
    sealed=summary.exists()
    pending=sorted([s for s in samples if not paths[s['sample_key']].exists()],key=lambda s:s['D'])
    if scope=='test':
        selected=read(META/'selection.json')[ARM]
        assert (epoch,expected_weight)==(selected['epoch'],selected['weights_sha256'])
    published={k for r in events() if r['split']==scope and r['epoch']==epoch for k in r['keys']}
    orphan=[k for k,p in paths.items() if p.exists() and k not in published]
    if orphan:
        for k in orphan:
            g=read(paths[k])
            assert g['config_sha256']==cfg_hash and g['weights_sha256']==expected_weight
        append(META/'updates.jsonl',dict(at=stamp(),arm=arm,split=scope,epoch=epoch,keys=orphan))
    if pending:
        assert not sealed
        model.reset(ckpt)
        stage('greedy evaluation start',arm=arm,epoch=epoch,split=scope,total=len(samples),remaining=len(pending))
    i=0
    while i<len(pending):
        n=size('eval')
        chunk=pending[i:i+n]
        model.prefetch(pending[i:i+2*n])
        try:
            gs=batch(model,chunk,scope,epoch,labels,[])
        except torch.cuda.OutOfMemoryError:
            gs=None
        if gs is None:
            backoff(model,'eval',len(chunk))
            continue
        for g in gs:
            g.update(weights_sha256=expected_weight,config_sha256=cfg_hash)
            dest=paths[g['sample_key']]
            save(dest,g)
        append(META/'updates.jsonl',dict(at=stamp(),arm=arm,split=scope,epoch=epoch,keys=[g['sample_key'] for g in gs]))
        i+=len(chunk)
        stage('greedy evaluation',arm=arm,epoch=epoch,split=scope,done=len(samples)-len(pending)+i,
              total=len(samples),batch=len(chunk),seconds=sum(r['wall_seconds'] for r in gs),peak_gib=max(r['peak_gib'] for r in gs))
    rows,hashes=[],{}
    seconds=peak=0.
    for s in samples:
        key=s['sample_key']
        path=paths[key]
        g=read(path)
        assert g['weights_sha256']==expected_weight and g['config_sha256']==cfg_hash
        hashes[key]=sha(path)
        rows.extend(validate(g,s,arm,scope,epoch,labels[key]))
        seconds+=g['wall_seconds']
        peak=max(peak,g['peak_gib'])
    require(len(hashes)==len(rows)==len(samples),'incomplete evaluation')
    result=dict(arm=arm,epoch=epoch,split=scope,queries=len(rows),weights_sha256=expected_weight,
                miou=math.fsum(rows)/len(rows),config_sha256=cfg_hash,seconds=seconds,peak_gib=peak,
                recall={str(t):sum(v>=t for v in rows)/len(rows) for t in (.3,.5,.7)},
                tokens=sum(read(paths[k])["tokens"] for k in paths))
    fixed(summary,dict(**result,groups=hashes))
    if not sealed:
        stage('greedy evaluation verified',**result)
    return result

def _update(model,opt,samples,labels,arm,epoch,step,keys,cfg,cfg_hash,folder):
    params=list(model.params.values())
    start=sync()
    schedule=read(META/'schedule.json')
    plans=[schedule[k][epoch-1] for k in keys]
    assert [p['step'] for p in plans]==[step]*4
    assert sorted(p['kind'] for p in plans)==['Ga','Ga','aB','aB']
    # Preserve optimizer grouping and bucket by duration within a group.
    order_ix=sorted(range(4),key=lambda i:samples[keys[i]]['D'])
    while True:
        n=size('train')
        opt.zero_grad(set_to_none=True)
        bykey={}
        try:
            for i in range(0,4,n):
                ix=order_ix[i:i+n]
                part=[samples[keys[k]] for k in ix]
                groups=batch(model,part,'train',epoch,labels,[plans[k] for k in ix])
                for g in groups:
                    g.update(microbatch=i//n,policy_step=step-1,config_sha256=cfg_hash)
                    bykey[g['sample_key']]=g
            break
        except torch.cuda.OutOfMemoryError:
            if n==1:raise
        backoff(model,'train',n)
    rows=[bykey[k] for k in keys]
    active=sum(g['active_nodes'] for g in rows)
    if not active:
        for p in params:p.grad=torch.zeros_like(p)
    require(all(p.grad is not None for p in params),'missing gradient')
    norm=float(torch.nn.utils.clip_grad_norm_(params,cfg['clip_grad_norm'],error_if_nonfinite=True))
    opt.step()
    require(all(int(opt.state[p]['step'])==step for p in params),'optimizer update order')
    require(torch.stack([p.detach().isfinite().all() for p in params]).all().item(),'nonfinite LoRA')
    hashes={}
    for g in rows:
        key=g['sample_key']
        path=group_path('train',epoch,key)
        save(path,g)
        hashes[key]=sha(path)
    info=dict(arm=arm,epoch=epoch,step=step,updates=STEPS,groups=hashes,order=keys,
        seconds=sync()-start,peak_gib=max(g['peak_gib'] for g in rows),tokens=sum(g['tokens'] for g in rows),
        grad_norm=norm,loss=math.fsum(g['loss'] for g in rows)/4,lr=opt.param_groups[0]['lr'],
        batch=4,microbatch=n,trajectories=16,active_nodes=active,tied=sum(g['tied_nodes'] for g in rows),
        masked=sum(g['masked_nodes'] for g in rows),empty_queries=sum(g['empty_signal'] for g in rows),
        empty_update=not active,types=[p['kind'] for p in plans],turns=[p['turn'] for p in plans])
    assert info['active_nodes']+info['tied']+info['masked']==24
    stepfile=folder/'steps'/f'{step:04d}.json'
    save(stepfile,info)
    state=dict(step=step,arm=arm,params=model.params,opt=opt.state_dict(),step_sha256=sha(stepfile),config_sha256=cfg_hash)
    tmp=folder/'resume.pending'
    torch.save(state,tmp)
    tmp.replace(folder/'resume.pt')
    append(META/'updates.jsonl',dict(at=stamp(),arm=arm,split='train',epoch=epoch,step=step,keys=keys))
    stage('optimizer update committed',**{k:v for k,v in info.items() if k not in ('groups','order')})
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
            path = group_path("train", epoch, key)
            require(sha(path) == record["groups"][key], f"changed on-policy group {path}")
        checks.append(record)
    return checks


def _train(model, split, arm, cfg, cfg_hash, batches, train_labels, val_labels):
    folder = RUN/"training"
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
    ledger=_ledger(folder, arm, batches, done)
    logged={e['step'] for e in events() if e['split']=='train'}
    assert all(v<=done for v in logged)
    for record in ledger:
        if record['step'] not in logged:
            append(META/'updates.jsonl',dict(at=stamp(),arm=arm,split='train',epoch=record['epoch'],step=record['step'],keys=record['order']))
    stage("training arm ready", arm=arm, resumed_step=done, updates=STEPS, initial_sha256=sha(BASE))
    val, weights = [], {"0": sha(BASE)}
    for epoch in range(cfg["epochs"]+1):
        end = epoch*64
        while done < end:
            if done+1<end:model.prefetch([samples[k] for k in batches[done+1]])
            _update(model, opt, samples, train_labels, arm, epoch, done+1, batches[done],
                    cfg, cfg_hash, folder)
            done += 1
        path = checkpoint(epoch)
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
            first = group_path("val", epoch, split["val"][0]["sample_key"])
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
                for arm in (ARM,)}
    lock=META/'selection.json'
    fixed(lock,selected)
    stage('all Val selections frozen',epochs={a:s['epoch'] for a,s in selected.items()},selection_sha256=sha(lock))
    test_labels=allowed_labels('test')
    test={arm:_evaluate(model,split['test'],test_labels,arm,'test',policy['epoch'],
            cfg_hash,policy['weights_sha256']) for arm,policy in selected.items()}
    require(all(x['queries']==256 for x in test.values()),'incomplete Test')
    fixed(META/'scored.json',dict(complete=True,selection_sha256=sha(lock),config_sha256=cfg_hash,
          tests=test,train={a:sha(RUN/'training'/'complete.json') for a in (ARM,)}))
    stage('Test verified',test_queries=256,session_seconds=time.monotonic()-started,at_finish=stamp())


