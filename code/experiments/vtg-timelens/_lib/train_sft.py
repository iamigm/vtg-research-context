"""Fresh GT-SFT on Charades-TimeLens Train, using only verified B inputs."""
from __future__ import annotations

import collections
import fcntl
import math
import multiprocessing
import os
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

import cohort
from provenance import ROOT, MODEL, REV, append, digest, fixed, read, save, sha, stamp, verify_model

PRIOR_LIB = ROOT.parent/"vtg-baselines/_lib"
if str(PRIOR_LIB) not in sys.path:
    sys.path.append(str(PRIOR_LIB))

import numpy as np
import torch
from safetensors.torch import load_file
from transformers.feature_extraction_utils import BatchFeature
import inputs
from baseline_core import Adapter, gt_ids, install, lines, peak, response_loss, serialize, uninstall
from train_gt import signature, restore, store_weights

R = ROOT/"artifacts/runs/grounding/gt_sft/pilot/256"
META = R/"metadata"
LOG = R/"training/GT-SFT.jsonl"
STATE = R/"training/resume.pt"
INITIAL = R/"adapters/initial_lora.safetensors"
CACHE = cohort.COMMON/"frames_b"
EPOCHS, ACC, LR = 5, 4, 2e-5
PER_EPOCH = 256//ACC
STEPS = EPOCHS*PER_EPOCH


def epoch_folder(epoch):
    return R/"adapters"/f"epoch_{epoch}"


def _video(sample,processor):
    """Atomically share only the selected uint8 B frames, never GT or outputs."""
    plan = cohort.load_plan(sample)
    key = sample["sample_key"]
    folder = CACHE/key
    folder.mkdir(parents=True,exist_ok=True)
    meta,arr = folder/"metadata.json",folder/"selected_rgb.npy"
    if not meta.exists():
        with (folder/"prepare.lock").open("a") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            if not meta.exists():
                video = inputs.prepare_video(sample,plan,processor,conditions=["B"])
                tmp = arr.with_suffix(".partial.npy")
                np.save(tmp,video["rgb"],allow_pickle=False)
                os.replace(tmp,arr)
                header = {k:video[k] for k in ("public","prompt","decoder_pts_max_error","decoder_pts_tolerance")}
                header.update(plan_sha256=sample["plan_sha256"],array_sha256=sha(arr),
                              rgb_sha=[video["rgb_sha"][i] for i in plan["conditions"]["B"]["rgb_ids"]])
                save(meta,header)
                return video
    head = read(meta)
    assert head["plan_sha256"] == sample["plan_sha256"]
    assert head["public"] == {k:sample[k] for k in ("sample_key","video_id","video_path","query")}
    assert head["array_sha256"] == sha(arr)
    ids = plan["conditions"]["B"]["rgb_ids"]
    frames = np.load(arr,mmap_mode="r",allow_pickle=False)
    assert frames.shape == (plan["N0"],3,*plan["hw"]) and frames.dtype == np.uint8
    return dict(plan=plan,rgb=frames,loc={i:j for j,i in enumerate(ids)},rgb_sha=dict(zip(ids,head["rgb_sha"])),
                **{k:head[k] for k in ("public","prompt","decoder_pts_max_error","decoder_pts_tolerance")})


def cpu_input(sample,processor):
    video = _video(sample,processor)
    cpu,d = inputs.build_input(video,"B",processor)
    inputs.cross_check(video["plan"],{"B":d})
    assert d["uses_gt"] is False and d["new_frames"] == d["padding_frames"] == 0
    fixed(cohort.COMMON/"inputs"/sample["sample_key"]/"B.json",d)
    return BatchFeature(data=cpu),d


@lru_cache(maxsize=1)
def _cpu_processor():
    torch.set_num_threads(1)
    return inputs.load_processor(MODEL)


def _warm(sample):
    video = _video(sample,_cpu_processor())
    return sample["sample_key"],video["rgb"].nbytes


def prepare_cache(workers=3):
    samples = cohort.get_split()["train"]
    start = time.monotonic()
    total = 0
    with multiprocessing.get_context("spawn").Pool(workers) as pool:
        for i,(k,size) in enumerate(pool.imap_unordered(_warm,samples),1):
            total += size
            if i==1 or i%16==0:
                print(stamp(),"B Train",i,len(samples),k,total,round(time.monotonic()-start,2),flush=True)
    return total


def _batches(order):
    return [epoch[i:i+ACC] for epoch in order for i in range(0,len(epoch),ACC)]


def _plan(split):
    cohort.verify(split)
    run = read(META/"run.json")
    protocol = read(cohort.COMMON/"protocol.json")
    assert (run["family"],run["model"],run["revision"])==("gt_sft",str(MODEL),REV)
    assert run["protocol_sha256"]==digest(protocol)
    assert run["split_sha256"]==sha(cohort.MANIFEST)
    assert protocol["model"]==verify_model()["sha256"]
    assert split["train"]==cohort.get_split()["train"]
    keys = [s["sample_key"] for s in split["train"]]
    assert len(set(keys))==len(keys)==256
    assert all(len(s["span"])==1 and all(t==round(t,1) for t in s["span"][0]) for s in split["train"])
    epochs = []
    for i in range(EPOCHS):
        order = list(keys)
        random.Random(42+i).shuffle(order)
        assert sorted(order)==sorted(keys)
        epochs.append(order)
    fixed(META/"order.json",dict(seed=42,epoch_seeds=list(range(42,47)),epochs=epochs,batch_size=ACC))
    files = [Path(__file__),Path(inputs.__file__),Path(cohort.__file__),
             PRIOR_LIB/"baseline_core.py",PRIOR_LIB/"train_gt.py"]
    cfg = dict(**run,train_condition="B",seed=42,steps_per_epoch=PER_EPOCH,total_steps=STEPS,
               model_sha256=protocol["model"],order_sha256=sha(META/"order.json"),
               code={str(f.resolve().relative_to(ROOT.parent)):sha(f) for f in files},
               dtype="bfloat16",attention="flash_attention_2",initialization="fresh",trainable=3833856,
               input_order="video_query",fps=2,area=100352,prompt=protocol["prompt"],max_tokens=64,
               loss="Full-vocabulary teacher forcing on target and EOS only",
               gt_format=serialize([1.2,3.4]),train_filter=None,checkpoint_selection="last epoch",
               checkpointing="non-reentrant for every microbatch in a group with any input_tokens > 6000",
               lora=dict(rank=8,alpha=16,dropout=0,targets=["q_proj","v_proj"],master="float32"),
               optimizer=dict(name="AdamW",lr=LR,betas=[0.9,0.999],eps=1e-8,weight_decay=0,clip=1,
                              microbatch=1,accumulation=ACC,epochs=EPOCHS,schedule="constant",warmup_steps=0))
    fixed(META/"config.json",cfg)
    return cfg,epochs


def _stream(samples,proc):
    samples = iter(samples)
    with ThreadPoolExecutor(max_workers=1) as pool:
        def prefetch():
            s = next(samples,None)
            if s is not None:
                return s,pool.submit(cpu_input,s,proc)
        pending = prefetch()
        while pending:
            sample,job = pending
            cpu,detail = job.result()
            pending = prefetch()
            yield sample,cpu,detail


def _event(**details):
    row = dict(timestamp=stamp(),stage="train GT-SFT",**details)
    save(META/"status.json",row)
    append(R/"logs/training.jsonl",row)
    print(row,flush=True)


def _save_epoch(params,step,cfg,init):
    assert step%PER_EPOCH==0
    ep = step//PER_EPOCH
    folder = epoch_folder(ep)
    adapter = folder/"adapter_model.safetensors"
    if not adapter.exists():
        store_weights(adapter,params)
    final = signature(params)
    assert signature(load_file(str(adapter)))==final!=init
    # Each update replaces STATE atomically, so earlier epoch links stay immutable.
    resume = folder/"resume.pt"
    if not resume.exists():
        os.link(STATE,resume)
    else:
        assert sha(resume)==sha(STATE)
    fixed(folder/"adapter_config.json",dict(
        **cfg["lora"],run_id=cfg["run_id"],model=str(MODEL),revision=REV,steps=step,epoch=ep,
        config_sha256=sha(META/"config.json"),protocol_sha256=cfg["protocol_sha256"],
        trainable=cfg["trainable"],init_sha256=init,final_sha256=final,adapter_sha256=sha(adapter),
        modules={k:list(v.shape) for k,v in params.items()}))


def _resume(params,opt,batches,cfg,init):
    if not STATE.exists():
        assert not lines(LOG)
        return 0
    state = torch.load(STATE,map_location="cpu",weights_only=True)
    assert state["run_id"]==cfg["run_id"] and state["config_sha256"]==sha(META/"config.json")
    assert state["protocol"]==cfg["protocol_sha256"] and state["init_sha256"]==init
    step = state["step"]
    assert 1 <= step <= STEPS and state["row"]["step"]==step
    assert signature(state["params"])==state["row"]["params_sha256"]
    restore(params,state["params"])
    opt.load_state_dict(state["optimizer"])
    random.setstate(state["python_rng"])
    torch.set_rng_state(state["rng"])
    torch.cuda.set_rng_state(state["cuda_rng"])
    raw = LOG.read_bytes() if LOG.exists() else b""
    if raw and not raw.endswith(b"\n"):
        with LOG.open("r+b") as f:
            f.truncate(raw.rfind(b"\n")+1)
    if len(lines(LOG))==step-1:
        append(LOG,state["row"])
    history = lines(LOG)
    assert history[-1]==state["row"] and [r["keys"] for r in history]==batches[:step]
    if step%PER_EPOCH==0:
        _save_epoch(params,step,cfg,init)
    return step


def verify_training(split):
    """CPU-only validation after the last update, also used on completed-run resume."""
    cfg = read(META/"config.json")
    run = read(META/"run.json")
    order = read(META/"order.json")
    manifest = cohort.get_split()
    assert split["train"]==manifest["train"] and cfg["split_sha256"]==sha(cohort.MANIFEST)
    assert cfg["order_sha256"]==sha(META/"order.json") and cfg["run_id"]==run["run_id"]
    assert cfg["protocol_sha256"]==digest(read(cohort.COMMON/"protocol.json"))
    assert all(sha(ROOT.parent/k)==v for k,v in cfg["code"].items())
    batches = _batches(order["epochs"])
    keys = {s["sample_key"] for s in split["train"]}
    assert len(keys)==256 and len(order["epochs"])==5
    assert all(len(e)==256 and set(e)==keys for e in order["epochs"])
    rows = lines(LOG)
    assert len(rows)==len(batches)==320 and [r["keys"] for r in rows]==batches
    seen = collections.Counter(k for r in rows for k in r["keys"])
    assert seen==collections.Counter({k:5 for k in keys})
    fixed(R/"validation/exposures.json",dict(queries=len(keys),total=sum(seen.values()),counts=dict(seen)))
    init = signature(load_file(str(INITIAL)))
    smoke = read(R/"validation/smoke.json")
    assert smoke["passed"] and smoke["initial_sha256"]==init and smoke["grad_norm"]>0
    token_counts = {}
    for s in split["train"]:
        key = s["sample_key"]
        d = read(cohort.COMMON/"inputs"/key/"B.json")
        assert d["condition"]=="B" and not d["uses_gt"] and d["source_sha256"]==s["source_sha256"]
        token_counts[key] = d["input_tokens"]
    for j,r in enumerate(rows,1):
        assert (r["step"],r["epoch"],r["epoch_step"],r["n"],r["lr"])==(j,(j-1)//64+1,(j-1)%64+1,ACC,LR)
        assert r["checkpointing"]==any(token_counts[k]>6000 for k in r["keys"])
        assert math.isfinite(r["grad_norm"]) and math.isfinite(r["loss"])
        assert len(r["individual_loss"])==4 and r["loss"]==sum(r["individual_loss"])/4
    records=[]
    for ep in range(1,6):
        folder=epoch_folder(ep)
        adapter,resume=folder/"adapter_model.safetensors",folder/"resume.pt"
        info=read(folder/"adapter_config.json")
        state=torch.load(resume,map_location="cpu",weights_only=True)
        assert info["run_id"]==state["run_id"]==cfg["run_id"]
        assert info["config_sha256"]==state["config_sha256"]==sha(META/"config.json")
        assert info["epoch"]==state["epoch"]==ep and info["steps"]==state["step"]==64*ep
        assert state["row"]==rows[64*ep-1] and info["init_sha256"]==state["init_sha256"]==init
        assert state["protocol"]==info["protocol_sha256"]==cfg["protocol_sha256"]
        assert all(k in state for k in ("python_rng","rng","cuda_rng"))
        assert len(info["modules"])==144 and info["trainable"]==3833856
        assert sha(adapter)==info["adapter_sha256"]
        assert signature(state["params"])==signature(load_file(str(adapter)))==info["final_sha256"]!=init
        assert info["final_sha256"]==state["row"]["params_sha256"]
        opt = state["optimizer"]
        assert len(opt["state"])==144 and opt["param_groups"][0]["lr"]==LR
        assert all(x["step"].item()==ep*64 and x["exp_avg"].dtype==x["exp_avg_sq"].dtype==torch.float32
                   for x in opt["state"].values())
        records.append(dict(epoch=ep,steps=ep*64,adapter=str(adapter.relative_to(ROOT)),
                            resume=str(resume.relative_to(ROOT)),adapter_sha256=sha(adapter),resume_sha256=sha(resume)))
        del state,opt
    result = dict(passed=True,run_id=cfg["run_id"],checkpoints=records,steps=320,queries=256,
                  training_exposures=1280,order_sha256=cfg["order_sha256"],initial_sha256=init,
                  train_log_sha256=sha(LOG))
    fixed(R/"validation/checkpoints.json",result)
    return result


def _update(engine,params,opt,samples,step,keys,init):
    torch.cuda.reset_peak_memory_stats()
    opt.zero_grad(set_to_none=True)
    checked = any(d["input_tokens"]>6000 for _,_,d in samples)
    lm=engine.model.model.language_model
    if checked:
        lm.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant":False})
    else:
        lm.gradient_checkpointing_disable()
    observations,losses = [],[]
    for key,(s,cpu,d) in zip(keys,samples):
        assert key==s["sample_key"]
        x = cpu.to("cuda")
        gt = s["span"][0]
        loss = response_loss(engine,x,dict(gt=gt))
        if step==1:
            target = gt_ids(engine.tok,gt,engine.eos[0])
            assert engine.tok.decode(target[:-1])==serialize(gt) and target[-1] in engine.eos
            observations.append(dict(key=key,target_tokens=len(target),prompt_tokens=d["input_tokens"],eos=target[-1]))
        losses.append(loss.detach().item())
        (loss/ACC).backward()
        del x,loss
    assert len(losses)==ACC and all(math.isfinite(loss) for loss in losses)
    if step==1:
        assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in params.values())
        assert all(p.grad is None for p in engine.model.parameters() if not p.requires_grad)
    grad = torch.nn.utils.clip_grad_norm_(params.values(),1.,error_if_nonfinite=True).item()
    opt.step()
    current = signature(params)
    if step==1:
        assert grad>0 and current!=init
        assert all(opt.state[p]["exp_avg"].dtype==opt.state[p]["exp_avg_sq"].dtype==torch.float32
                   for p in params.values())
        save(R/"validation/smoke.json",dict(passed=True,first_batch=observations,initial_sha256=init,
             causal_shift=True,masked_prompt=True,eos=True,full_vocabulary=True,modules=72,trainable=3833856,
             frozen_gradients=True,individual_loss=losses,loss=sum(losses)/ACC,gradient_accumulation=ACC,
             grad_norm=grad,optimizer_updates=1,lr=LR,checkpointing=checked,updated_sha256=current))
    return dict(loss=sum(losses)/ACC,individual_loss=losses,grad_norm=grad,lr=LR,peak_gib=peak(),
                checkpointing=checked,params_sha256=current)


def train(engine,split):
    """Start or resume this run. On return the frozen base model is restored."""
    assert torch.cuda.device_count()==1 and "H200" in torch.cuda.get_device_name(0)
    assert not torch.is_inference_mode_enabled() and torch.is_grad_enabled()
    assert not any(isinstance(m,Adapter) for m in engine.model.modules())
    cfg,order = _plan(split)
    if (R/"validation/checkpoints.json").exists():
        info = verify_training(split)
        STATE.unlink(missing_ok=True)
        return info
    params=install(engine.model)
    feed=None
    try:
        assert {k for k,p in engine.model.named_parameters() if p.requires_grad}==set(params)
        assert len(params)==144 and sum(p.numel() for p in params.values())==3833856
        assert all(p.dtype==torch.float32 for p in params.values())
        init=signature(params)
        if not INITIAL.exists():
            store_weights(INITIAL,params)
        assert signature(load_file(str(INITIAL)))==init
        config_sha=sha(META/"config.json")
        fixed(META/"training_protocol.json",dict(run_id=cfg["run_id"],config_sha256=config_sha,
              initial_sha256=init,initial_file_sha256=sha(INITIAL),order_sha256=cfg["order_sha256"]))
        opt=torch.optim.AdamW(params.values(),lr=LR,weight_decay=0,foreach=True)
        batches=_batches(order)
        by_key={s["sample_key"]:s for s in split["train"]}
        done=_resume(params,opt,batches,cfg,init)
        engine.model.train()
        feed=_stream((by_key[k] for batch in batches[done:] for k in batch),engine.proc)
        start=time.monotonic()
        _event(run_id=cfg["run_id"],completed=done,total=STEPS,resumed_from=done)
        for j,keys in enumerate(batches[done:],done+1):
            tick=time.monotonic()
            result=_update(engine,params,opt,[next(feed) for _ in keys],j,keys,init)
            ep=(j-1)//PER_EPOCH+1
            row=dict(step=j,epoch=ep,epoch_step=(j-1)%PER_EPOCH+1,n=ACC,keys=keys,**result,
                     seconds=time.monotonic()-tick,timestamp=stamp())
            tmp=STATE.with_suffix(".partial")
            tmp.parent.mkdir(parents=True,exist_ok=True)
            torch.save(dict(params={k:p.detach() for k,p in params.items()},optimizer=opt.state_dict(),
                            step=j,epoch=ep,epoch_step=row["epoch_step"],run_id=cfg["run_id"],row=row,
                            config_sha256=config_sha,protocol=cfg["protocol_sha256"],init_sha256=init,
                            rng=torch.get_rng_state(),cuda_rng=torch.cuda.get_rng_state(),python_rng=random.getstate()),tmp)
            os.replace(tmp,STATE)
            append(LOG,row)
            if j%PER_EPOCH==0:
                _save_epoch(params,j,cfg,init)
            if j==done+1 or j%5==0 or j%PER_EPOCH==0:
                elapsed=time.monotonic()-start
                _event(run_id=cfg["run_id"],completed=j,total=STEPS,epoch=ep,epoch_step=row["epoch_step"],
                       queries=j*ACC,total_queries=1280,loss=row["loss"],grad_norm=row["grad_norm"],
                       lr=LR,peak_gib=row["peak_gib"],elapsed=elapsed,resumed_from=done,
                       eta_seconds=(STEPS-j)*elapsed/(j-done))
        audit=verify_training(split)
        STATE.unlink(missing_ok=True)
        return audit
    finally:
        if feed is not None:
            feed.close()
        engine.model.model.language_model.gradient_checkpointing_disable()
        uninstall(engine.model)


def load_epoch(engine,epoch):
    """Select the frozen base (0) or verified epoch 1–5. Return the file digest."""
    if type(epoch) is not int or not 0<=epoch<=5:
        raise ValueError("Expected epoch 0 through 5")
    uninstall(engine.model)
    if epoch==0:
        return None
    folder=epoch_folder(epoch)
    path=folder/"adapter_model.safetensors"
    info=read(folder/"adapter_config.json")
    assert info["run_id"]==read(META/"run.json")["run_id"] and info["epoch"]==epoch
    assert info["config_sha256"]==sha(META/"config.json") and sha(path)==info["adapter_sha256"]
    params=install(engine.model)
    try:
        restore(params,load_file(str(path)))
        assert signature(params)==info["final_sha256"]
        engine.model.eval().requires_grad_(False)
    except BaseException:
        uninstall(engine.model)
        raise
    return info["adapter_sha256"]


if __name__=="__main__":
    print("B RGB bytes",prepare_cache(),flush=True)
