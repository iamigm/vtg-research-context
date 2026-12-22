"""Frozen-backbone observation policy and paired verifiers, trained on CPU.

No function in this module opens an annotation, response cache or future action.
Rewards/deltas are supplied separately and are read only by training routines.
The hidden-state path is taken exclusively from a public B result.
"""
from __future__ import annotations

import hashlib
import math
import os
import random
import time
import warnings
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from provenance import digest, encode, fixed, read, save, sha, write

ACTIONS = ("U","L1","L2","L3","L4")
SEED = 42
S_COLS = ["log_duration","initial_start_ratio","initial_end_ratio","initial_length_ratio",
          "start_entropy","end_entropy","start_digits","end_digits","initial_failed"]
V_COLS = ["action_"+a for a in ACTIONS]+["log_duration","b_start_ratio","b_end_ratio",
          "a_start_ratio","a_end_ratio","between_iou","b_start_entropy","b_end_entropy",
          "a_start_entropy","a_end_entropy","m0","ma"]
SETTINGS = dict(seed=SEED, actions=list(ACTIONS), implementation="CPU float32 MLP", epochs=5,
                batch_size=4, optimizer="AdamW", lr=1e-3,weight_decay=1e-2,dropout=0.,
                clip_norm=1.,warmup=0,loss_S="negative expected delta",loss_VE="SmoothL1",beta=.1,
                fold_order="ascending SHA256('42|fold|'+video_id), zero-based rank modulo 4",
                scalar_missing="column median on training rows, 0 if entirely missing",
                normalization="population SD, constant columns mapped to 0",hidden_dim=16)


def _require(value, why):
    if not value:
        raise ValueError("Policy: "+why)


def _finite(v):
    return v is not None and math.isfinite(float(v))


def _value(v):
    return float(v) if _finite(v) else np.nan


def _valid(r):
    iv = r.get("interval")
    return (not r.get("failure") and r.get("eos", True) and iv is not None and
            len(iv)==2 and all(_finite(s) for s in iv) and 0 <= iv[0] < iv[1])


def _scorable(r):
    if "integer_logp" in r:
        return _finite(r["integer_logp"])
    return all(_finite(r.get(k)) for k in ("start_logp","end_logp"))


def _fixed_choice(b,a):
    """Resolve parsing and score availability without consulting rewards."""
    _require(a["condition"] in ACTIONS and b["condition"]=="B", "wrong candidate roles")
    if not _valid(a):
        return "B","only_B_valid" if _valid(b) else "both_invalid"
    if not _valid(b):
        return a["condition"],"only_action_valid"
    if list(b["interval"]) == list(a["interval"]):
        return "B","identical_intervals"
    if not _scorable(a) or not _scorable(b):
        side = "a" if _scorable(b) else "b" if _scorable(a) else "both"
        return None,"missing_integer_logp_"+side
    return None,"regression"


def deterministic(b,a):
    return _fixed_choice(b,a)[0]


def needs_teacher(b,a):
    return _fixed_choice(b,a)[1]=="regression"


def _choice(x):
    chosen,reason = _fixed_choice(x["b"],x["a"])
    if reason=="regression":
        missing = [name for name in ("m0","ma","v") if not _finite(x.get(name))]
        if missing:
            return None,"missing_teacher_"+"_".join(missing)
    return chosen,reason


def _initial(r):
    _require(r["condition"]=="B","selector received a future action")
    d = float(r["duration"])
    _require(math.isfinite(d) and d>0,"invalid duration")
    left,right = r["interval"] if _valid(r) else (np.nan,np.nan)
    return [math.log(d),left/d,right/d,(right-left)/d,
            *[_value(r.get(k)) for k in S_COLS[4:8]],float(not _valid(r))]


def _verify_vector(x):
    b,a,c = x["b"],x["a"],x["action"]
    _require(a["condition"] == c and _choice(x)[1]=="regression","verifier example is deterministic or mismatched")
    d = float(b["duration"])
    _require(d>0 and math.isfinite(d) and d==a["duration"],"candidate durations differ")
    (s0,e0),(s1,e1) = b["interval"],a["interval"]
    inter = max(0.,min(e0,e1)-max(s0,s1))
    agreement = inter / ((e0-s0)+(e1-s1)-inter)
    _require(all(_finite(x.get(n)) for n in ("m0","ma","v")), "missing teacher score for an eligible comparison")
    return [*[float(c==act) for act in ACTIONS], math.log(d), s0/d,e0/d,s1/d,e1/d,agreement,
            *[_value(row.get(k)) for row in (b,a) for k in ("start_entropy","end_entropy")],
            float(x["m0"]),float(x["ma"]),float(x["v"])]


def _matrix(rows,width):
    arr = np.asarray(rows,dtype=np.float64).reshape(len(rows),width)
    _require(arr.shape==(len(rows),width),"feature shape")
    return arr


def _impute(data,med):
    return np.where(np.isfinite(data),data,med)


def _medians(data):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",RuntimeWarning)
        return np.nan_to_num(np.nanmedian(np.where(np.isfinite(data),data,np.nan),axis=0),nan=0.)


def _fit_scaler(data):
    med = _medians(data)
    filled = _impute(data,med)
    return dict(median=med,mean=filled.mean(0),sd=filled.std(0,ddof=0))


def _scale(data,params):
    x = _impute(data,params["median"])-params["mean"]
    z = np.divide(x,params["sd"],out=np.zeros_like(x),where=params["sd"]>1e-12)
    _require(np.isfinite(z).all(),"non-finite standardized features")
    return torch.from_numpy(z.astype(np.float32))


def _fit_pca(hidden):
    """Full deterministic SVD on training rows, including a train-only imputation."""
    med = _medians(hidden)
    h = _impute(hidden,med)
    mean = h.mean(0)
    _,s,vt = np.linalg.svd(h-mean,full_matrices=False)
    # Rank-deficient and two-row smoke tests are zero-padded to the same 16 columns.
    k = min(16,int(np.sum(s>max(1e-12,s[0]*max(h.shape)*np.finfo(float).eps))))
    components = np.zeros((16,h.shape[1]),dtype=np.float64)
    if k:
        signs = np.sign(vt[np.arange(k),np.abs(vt[:k]).argmax(axis=1)])
        components[:k] = vt[:k]*signs[:,None]
    return dict(hidden_median=med,hidden_mean=mean,components=components,singular_values=s[:k])


def _project(hidden,pca):
    return (_impute(hidden,pca["hidden_median"])-pca["hidden_mean"]) @ pca["components"].T


def _hidden(b):
    _require(b.get("condition")=="B","only B supplies selector states")
    if b.get("hidden_sha256"):
        _require(sha(b["hidden_path"])==b["hidden_sha256"],"changed B hidden vector")
    h = np.load(b["hidden_path"],allow_pickle=False)
    _require(h.ndim in (1,2) and h.size==h.shape[-1] and h.size>0,"expected one final B hidden vector")
    return np.asarray(h,dtype=np.float64).reshape(-1)


def _atomic(path,writer):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp = path.with_name("."+path.name+f".{os.getpid()}.tmp")
    try:
        with tmp.open("wb") as f:
            writer(f)
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def _weights(model, file):
    _atomic(file, lambda f:torch.save(model.state_dict(),f))
    return sha(file)


def _coefficients(file,**arrays):
    _atomic(file,lambda f:np.savez_compressed(f,**arrays))
    return sha(file)


def _mlp(width,hidden,out):
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(SEED)
        return nn.Sequential(nn.Linear(width,hidden,dtype=torch.float32,device="cpu"),nn.GELU(),
                             nn.Linear(hidden,out,dtype=torch.float32,device="cpu"))


def _s_loss(logits,rewards):
    return -(torch.softmax(logits.float(),dim=-1)*rewards.detach()).sum(-1).mean()


def _optimizer(model):
    return torch.optim.AdamW(model.parameters(),lr=SETTINGS["lr"],weight_decay=SETTINGS["weight_decay"])


def _optimize(net,optimizer,x,y,kind):
    optimizer.zero_grad(set_to_none=True)
    z = net(x)
    loss = _s_loss(z,y) if kind=="S" else F.smooth_l1_loss(z[:,0],y,beta=SETTINGS["beta"])
    _require(torch.isfinite(loss).item(),"non-finite loss")
    loss.backward()
    norm = nn.utils.clip_grad_norm_(net.parameters(),SETTINGS["clip_norm"],error_if_nonfinite=True)
    optimizer.step()
    return float(loss.detach()),float(norm)


def _orders(n):
    rng = random.Random(SEED)
    for _ in range(SETTINGS["epochs"]):
        idx = list(range(n))
        rng.shuffle(idx)
        yield idx


def _write_records(path,records):
    write(path,"".join(encode(record)+"\n" for record in records))


def _log_epoch(folder,kind,epoch,items,ids):
    _write_records(folder/f"epoch_{epoch}_steps.jsonl",items)
    return dict(epoch=epoch,updates=len(items),n=len(ids),order_sha256=digest(ids),
                loss=sum(x["loss"]*len(x["keys"]) for x in items)/len(ids),module=kind)


def _key_order(data,keys=None):
    keys = list(data) if keys is None else list(keys)
    result = sorted(keys,key=lambda k:(str(data[k]["video_id"]),k))
    _require(len(result)==len({data[k]["video_id"] for k in result}),"more than one query per video")
    _require(all(data[k]["sample_key"]==k for k in result),"sample key mismatch")
    return result


def _select(net,features,keys):
    net.eval()
    with torch.no_grad():
        logits = net(features)
        _require(bool(torch.isfinite(logits).all()),"non-finite action logits")
        ids = logits.argmax(dim=-1).tolist()
    return {k:ACTIONS[i] for k,i in zip(keys,ids)}


def _selector_fit(folder,fit,apply,dev,rows,hidden,reward,fold_id=None):
    started = time.monotonic()
    _require(fit and not set(fit).intersection(apply) and not set(fit).intersection(dev),"training/prediction overlap")
    pca = _fit_pca(np.stack([hidden[k] for k in fit]))
    def features(keys):
        scalars = _matrix([_initial(rows[k]) for k in keys],len(S_COLS))
        h = _matrix([hidden[k] for k in keys],len(pca["hidden_mean"]))
        return np.hstack((scalars,_project(h,pca)))
    train_array = features(fit)
    scaling = _fit_scaler(train_array)
    x = _scale(train_array,scaling)
    y = torch.tensor([[float(reward[k][c]) for c in ACTIONS] for k in fit],dtype=torch.float32)
    _require(bool(torch.isfinite(y).all()) and float(y.abs().max())<=1,"bad selector rewards")
    x_dev = _scale(features(dev),scaling) if dev else None
    coeff = _coefficients(folder/"preprocessing.npz",**pca,**scaling)
    fixed(folder/"fit.json",dict(train=fit,dev=dev,held_out=apply,fold=fold_id,
            input_columns=S_COLS+[f"pc{i+1:02d}" for i in range(16)],coefficient_sha256=coeff))
    net = _mlp(x.shape[1],32,5)
    initial = _weights(net,folder/"initial.pt")
    opt = _optimizer(net)
    epochs,dev_epochs = [],[]
    step = 0
    for epoch,order in enumerate(_orders(len(fit)),1):
        net.train()
        steps = []
        for j in range(0,len(order),4):
            ids = order[j:j+4]
            loss,norm = _optimize(net,opt,x[ids],y[ids],"S")
            step += 1
            steps.append(dict(epoch=epoch,step=step,keys=[fit[i] for i in ids],loss=loss,grad_norm=norm))
        epochs.append(_log_epoch(folder,"S",epoch,steps,[fit[i] for i in order]))
        if dev:
            predictions = _select(net,x_dev,dev)
            save(folder/f"val_epoch_{epoch}.json",predictions)
            dev_epochs.append(predictions)
    _require(step==5*math.ceil(len(fit)/4),"wrong selector update count")
    net.eval().requires_grad_(False)
    final = _weights(net,folder/"final.pt")
    actions = _select(net,_scale(features(apply),scaling),apply) if apply else {}
    if fold_id is not None:
        save(folder/"oof_actions.json",actions)
    else:
        _require(not apply,"full model training cannot inspect the holdout")
        _freeze(folder,{"S":final},coeff)
    summary = dict(n=len(fit),updates=step,epochs=epochs,fold=fold_id,pca_dimensions=len(pca["singular_values"]),
                   initial_sha256=initial,final_sha256=final,seconds=time.monotonic()-started)
    save(folder/"training.json",summary)
    return actions,dev_epochs,summary


def _identity(row):
    return dict(sample_key=row["sample_key"],video_id=row["video_id"],condition=row["condition"],
                input_hash=row.get("input_hash"),cache_key=row.get("key"))


def _check_splits(*sets):
    seen,vids = set(),set()
    for rows in sets:
        ids = {r["video_id"] for r in rows.values()}
        _require(len(rows)==len(ids) and not (set(rows)&seen) and not (ids&vids),"duplicate sample or video across splits")
        seen.update(rows)
        vids.update(ids)


@torch.inference_mode(False)
@torch.enable_grad()
def train_selector(run,train_b,rewards,dev_b):
    """Fit four OOF models and the final S. No held-out inputs are available here."""
    folder = Path(run)/"policy"/"S"
    _check_splits(train_b,dev_b)
    train = _key_order(train_b,[k for k in train_b if k in rewards and
            all(_finite(rewards[k].get(a)) for a in ACTIONS)])
    dev = _key_order(dev_b)
    _require(len(train)>=2,"not enough complete Train videos for cross-fitting")
    rows = {**{k:train_b[k] for k in train},**dev_b}
    hidden = {k:_hidden(b) for k,b in rows.items()}
    _require(len({h.size for h in hidden.values()})==1,"hidden width mismatch")
    fold_keys = {k:hashlib.sha256(("42|fold|"+str(train_b[k]["video_id"])).encode()).hexdigest()
                 for k in train}
    ordered = sorted(train,key=lambda k:(fold_keys[k],str(train_b[k]["video_id"])))
    folds = [ordered[i::4] for i in range(4)]
    cache = {k:dict(**_identity(b),feature_digest=hashlib.sha256(
             np.array(_initial(b),dtype=np.float64).tobytes()+hidden[k].tobytes()).hexdigest()) for k,b in rows.items()}
    numeric = {k:{a:float(rewards[k][a]) for a in ACTIONS} for k in train}
    fixed(folder/"configuration.json",dict(**SETTINGS,policy_sha256=sha(__file__),train=train,dev=dev,
            omitted=sorted(set(train_b)-set(train)),cache=cache,target_sha256=digest(numeric)))
    fixed(folder/"folds.json",dict(folds=folds,video_ids=[[rows[k]["video_id"] for k in fold] for fold in folds],
          keys=fold_keys,zero_based_fold={k:i%4 for i,k in enumerate(ordered)},order=SETTINGS["fold_order"]))
    _write_records(folder/"rewards.jsonl",[dict(sample_key=k,video_id=rows[k]["video_id"],reward=numeric[k]) for k in train])
    oof,fold_info = {},[]
    for i,hold in enumerate(folds):
        if not hold:
            continue
        held = set(hold)
        fit = [k for k in train if k not in held]
        chosen,_,info = _selector_fit(folder/f"fold_{i+1}",fit,hold,[],rows,hidden,numeric,i+1)
        _require(not set(chosen).intersection(oof),"duplicate OOF action")
        oof.update(chosen)
        fold_info.append(info)
    _require(set(oof)==set(train),"missing OOF action")
    save(folder/"train_oof_actions.json",oof)
    _,dev_epochs,info = _selector_fit(folder/"full",train,[],dev,rows,hidden,numeric)
    if dev_epochs:
        _require(infer_selector(run,dev_b)==dev_epochs[-1],"reloaded S differs on Val")
    summary = dict(complete_train=len(train),excluded=sorted(set(train_b)-set(train)),
                   tied_rewards=sum(len(set(numeric[k].values()))==1 for k in train),
                   updates=info["updates"],folds=fold_info,full=info)
    result = dict(train=oof,dev=dev_epochs[-1] if dev_epochs else {},dev_epochs=dev_epochs,summary=summary)
    save(folder/"actions.json",result)
    return result


def _pair_keys(rows):
    order = _key_order({k:x["b"] for k,x in rows.items()})
    for k in order:
        x = rows[k]
        _require(x["action"]==x["a"]["condition"] and x["a"]["sample_key"]==k and
                 x["a"]["video_id"]==x["b"]["video_id"],"candidate identity mismatch")
        _require(x["a"].get("query")==x["b"].get("query"),"candidate query mismatch")
    return order


def _eligible(rows,keys):
    return [k for k in keys if _choice(rows[k])[1]=="regression"]


def _verifier_data(rows,keys,scaler=None):
    raw = _matrix([_verify_vector(rows[k]) for k in keys],len(V_COLS)+1)
    if scaler is None:
        scaler = _fit_scaler(raw)
    evidence = _scale(raw,scaler)
    comparison = evidence.clone()
    comparison[:,-1] = 0.
    _require(torch.equal(comparison[:,:-1],evidence[:,:-1]),"common feature mismatch")
    return dict(V=comparison,E=evidence),scaler


def _decisions(rows,keys,nets,scaler,shuffle=False):
    """Both networks see exactly the same selected action and fixed candidate objects."""
    eligible = _eligible(rows,keys)
    scores = {}
    if eligible and nets:
        features,_ = _verifier_data(rows,eligible,scaler)
        with torch.no_grad():
            for name,net in nets.items():
                net.eval()
                pred = net(features[name])[:,0]
                _require(bool(torch.isfinite(pred).all()),"nonfinite verifier score")
                scores[name] = dict(zip(eligible,pred.tolist()))
            if shuffle:
                permutation = list(range(len(eligible)))
                random.Random(SEED).shuffle(permutation)
                place = features["E"].clone()
                place[:,-1] = features["E"][permutation,-1]
                scores["E_shuffle"] = dict(zip(eligible,nets["E"](place)[:,0].tolist()))
    decisions = {}
    for k in keys:
        x = rows[k]
        fixed_action,why = _choice(x)
        rec = dict(action=x["action"],reason="untrainable" if why=="regression" and not nets else why)
        for name in (("V","E","E_shuffle") if shuffle else ("V","E")):
            y = scores.get(name,{}).get(k)
            rec["score_"+name] = y
            rec[name] = fixed_action if y is None else (x["action"] if y>0 else "B")
        decisions[k] = rec
    if shuffle and eligible and nets:
        for i,k in enumerate(eligible):
            decisions[k]["v_source_video_id"] = rows[eligible[permutation[i]]]["b"]["video_id"]
    return decisions


def _verifier_identity(x):
    b,a = x["b"],x["a"]
    _,reason = _choice(x)
    v = None if reason!="regression" else hashlib.sha256(np.asarray(_verify_vector(x),dtype=np.float64).tobytes()).hexdigest()
    return dict(b=_identity(b),a=_identity(a),action=x["action"],reason=reason,feature_digest=v)


@torch.inference_mode(False)
@torch.enable_grad()
def train_verifiers(run,train,targets,dev):
    """Fit paired but independent comparison and evidence models on OOF Train actions."""
    t0 = time.monotonic()
    folder = Path(run)/"policy"/"VE"
    _check_splits(*({k:x["b"] for k,x in split.items()} for split in (train,dev)))
    all_train,dev_keys = map(_pair_keys,(train,dev))
    candidates = _eligible(train,all_train)
    fit = [k for k in candidates if _finite(targets.get(k))]
    numeric = {k:float(targets[k]) for k in fit}
    _require(all(-1<=v<=1 for v in numeric.values()),"verifier target outside [-1,1]")
    records = {k:_verifier_identity(x) for batch in (train,dev) for k,x in batch.items()}
    fixed(folder/"configuration.json",dict(**SETTINGS,policy_sha256=sha(__file__),
          train=all_train,eligible_train=fit,dev=dev_keys,
          columns=V_COLS+["v"],cache=records,target_sha256=digest(numeric)))
    _write_records(folder/"targets.jsonl",[dict(sample_key=k,video_id=train[k]["b"]["video_id"],
                  action=train[k]["action"],delta=numeric.get(k),reason=records[k]["reason"]) for k in all_train])
    missing = {k:records[k]["reason"] for k in all_train if records[k]["reason"].startswith("missing_")}
    summary = dict(eligible=len(fit),deterministic=len(all_train)-len(candidates)-len(missing),
                   missing_features=missing,common_missing=len(missing),
                   missing_targets=sorted(set(candidates)-set(fit)),trainable=bool(fit),
                   improved=sum(v>0 for v in numeric.values()),harmed=sum(v<0 for v in numeric.values()),
                   tied=sum(v==0 for v in numeric.values()),all_train=len(all_train),updates=0)
    summary["one_sided"] = bool(fit and (summary["improved"]==0 or summary["harmed"]==0))
    summary["constant_train_delta"] = dict(keep_B=0.,accept_available=math.fsum(numeric.values())/len(fit) if fit else None)
    dev_epochs = []
    nets,scaler = {},None
    if fit:
        x,scaler = _verifier_data(train,fit)
        summary["coefficient_sha256"] = _coefficients(folder/"preprocessing.npz",**scaler)
        y = torch.tensor([numeric[k] for k in fit],dtype=torch.float32)
        nets = {name:_mlp(x[name].shape[1],16,1) for name in ("V","E")}
        _require(all(torch.equal(a,b) for a,b in zip(nets["V"].parameters(),nets["E"].parameters())),"initial model mismatch")
        initial = {name:_weights(net,folder/name/"initial.pt") for name,net in nets.items()}
        _require(initial["V"]==initial["E"],"initial model file mismatch")
        summary["initial_sha256"] = initial
        zeroed = x["E"].clone()
        zeroed[:,-1] = 0.
        with torch.no_grad():
            _require(torch.equal(nets["V"](x["V"]),nets["E"](zeroed)),"zeroed common head check")
        opts = {name:_optimizer(net) for name,net in nets.items()}
        epochs = {name:[] for name in nets}
        step = 0
        for epoch,order in enumerate(_orders(len(fit)),1):
            steps = {name:[] for name in nets}
            for net in nets.values():
                net.train()
            for j in range(0,len(order),4):
                ids = order[j:j+4]
                step += 1
                for name in nets:
                    loss,norm = _optimize(nets[name],opts[name],x[name][ids],y[ids],name)
                    steps[name].append(dict(epoch=epoch,step=step,keys=[fit[i] for i in ids],loss=loss,grad_norm=norm))
            for name in nets:
                epochs[name].append(_log_epoch(folder/name,name,epoch,steps[name],[fit[i] for i in order]))
            predictions = _decisions(dev,dev_keys,nets,scaler)
            save(folder/f"val_epoch_{epoch}.json",predictions)
            dev_epochs.append(predictions)
        _require(step==5*math.ceil(len(fit)/4),"wrong verifier update count")
        for net in nets.values():
            net.eval().requires_grad_(False)
        summary.update(updates=step,epochs=epochs,
                       final_sha256={name:_weights(net,folder/name/"final.pt") for name,net in nets.items()})
    _freeze(folder,summary.get("final_sha256",{}),summary.get("coefficient_sha256"))
    dev_final = _decisions(dev,dev_keys,nets,scaler)
    if dev_epochs:
        _require(all(all(dev_final[k][field]==value for field,value in x.items())
                     for k,x in dev_epochs[-1].items()),"final Val decisions changed")
    loaded = _load_verifiers(folder)
    _require(_decisions(dev,dev_keys,*loaded)==dev_final,"reloaded V/E differ on Val")
    save(folder/"val_decisions.json",dev_final)
    summary["seconds"] = time.monotonic()-t0
    summary["status"] = "fitted" if fit else "no eligible Train comparisons"
    save(folder/"training.json",summary)
    return dict(dev=dev_final,dev_epochs=dev_epochs,summary=summary)


def _freeze(folder,weights,coeff):
    """The inference manifest contains hashes only, no Train labels or Val rows."""
    fixed(folder/"frozen.json",dict(source_sha256=sha(__file__),settings_sha256=digest(SETTINGS),
                                   weights=weights,preprocessing_sha256=coeff,epoch=SETTINGS["epochs"]))


def _load_frozen(folder,expected):
    manifest = read(folder/"frozen.json")
    _require(manifest["source_sha256"]==sha(__file__) and manifest["settings_sha256"]==digest(SETTINGS)
             and manifest["epoch"]==5,"frozen policy or configuration changed")
    weights = manifest["weights"]
    if expected==("V","E") and not weights:
        _require(manifest["preprocessing_sha256"] is None,"orphan verifier preprocessing")
        return {},None
    _require(set(weights)==set(expected),"wrong frozen modules")
    coeff = folder/"preprocessing.npz"
    _require(sha(coeff)==manifest["preprocessing_sha256"],"preprocessing checksum mismatch")
    with np.load(coeff,allow_pickle=False) as raw:
        scaler = {k:raw[k] for k in raw.files}
    _require(all(np.isfinite(a).all() for a in scaler.values()),"non-finite frozen coefficients")
    nets = {}
    for name in expected:
        path = (folder if name=="S" else folder/name)/"final.pt"
        _require(sha(path)==weights[name],"weight checksum mismatch: "+name)
        net = _mlp(len(S_COLS)+16,32,len(ACTIONS)) if name=="S" else _mlp(len(V_COLS)+1,16,1)
        state = torch.load(path,map_location="cpu",weights_only=True)
        net.load_state_dict(state,strict=True)
        net.eval().requires_grad_(False)
        _require(all(not p.requires_grad and p.dtype==torch.float32 and torch.isfinite(p).all()
                     for p in net.parameters()),"invalid frozen parameters")
        nets[name] = net
    return nets,scaler


def _load_verifiers(folder):
    return _load_frozen(folder,("V","E"))


@torch.inference_mode()
def infer_selector(run,test_b):
    """Apply the locked full Train selector to only the supplied B rows. No writes."""
    models,coeff = _load_frozen(Path(run)/"policy/S/full",("S",))
    keys = _key_order(test_b)
    scalars = _matrix([_initial(test_b[k]) for k in keys],len(S_COLS))
    hidden = _matrix([_hidden(test_b[k]) for k in keys],len(coeff["hidden_mean"]))
    design = np.hstack((scalars,_project(hidden,coeff)))
    return _select(models["S"],_scale(design,coeff),keys)


@torch.inference_mode()
def infer_verifiers(run,test):
    """Decide from one already selected pair and its scores, without opening any candidate cache."""
    nets,scaler = _load_verifiers(Path(run)/"policy/VE")
    keys = _pair_keys(test)
    return _decisions(test,keys,nets,scaler,shuffle=True)


@torch.inference_mode(False)
@torch.enable_grad()
def unit_tests():
    """Check feature isolation, optimizer objectives and deterministic fallback rules."""
    z = torch.tensor([[.8,1.,-.2,.5,.1],[-2.,.4,.8,.1,-.3]],requires_grad=True)
    y = torch.tensor([[.3,.6,.5,.6,.2],[.9,.2,.1,.7,.3]])
    def grad(rewards):
        return torch.autograd.grad(_s_loss(z,rewards),z)[0]
    const = grad(torch.full_like(z,.5))
    centered = grad(y-torch.tensor([[.38],[.75]]))
    _require(float(const.abs().max())<1e-7,"equal reward has nonzero selector gradient")
    _require(torch.allclose(grad(y),centered,rtol=0,atol=1e-7),"selector reward translation")
    _require(int(torch.zeros(5).argmax())==0,"tie must choose U")
    b = dict(condition="B",sample_key="s",video_id="v",interval=[2.,7.],duration=12.,
             failure=None,start_digits=1,end_digits=1,start_entropy=.18,end_entropy=.33,integer_logp=-.45)
    a = dict(b,condition="L1",interval=[2.,6.],integer_logp=-.49)
    _require(deterministic(b,a) is None and deterministic(b,dict(a,interval=b["interval"]))=="B","interval tie")
    _require(deterministic(dict(b,failure="parse"),a)=="L1" and
             deterministic(b,dict(a,failure="truncated"))=="B" and
             not needs_teacher(b,dict(a,integer_logp=None)),"invalid resolution")
    m = dict(b=b,a=a,action="L1",m0=.03,ma=.13,v=.09)
    _require(_initial(b)==_initial(dict(b,gt=[99,100],iou=1,confidence=-2)),"annotations entered selector")
    x = torch.tensor([_initial(b)+[0.]*16],dtype=torch.float32)
    net = _mlp(25,32,5)
    changed = torch.tensor([_initial(dict(b,gt=[10,11],iou=.4))+[0.]*16],dtype=torch.float32)
    _require(_select(net,x,["s"])==_select(net,changed,["s"]),"label changed an action")
    raw = _matrix([_verify_vector(m),_verify_vector(dict(m,v=-.4))],len(V_COLS)+1)
    scaled = _scale(raw,_fit_scaler(raw))
    _require(torch.equal(scaled[:,:-1],torch.zeros_like(scaled[:,:-1])),"constant columns")
    _require(_verify_vector(m)==_verify_vector(dict(m,gt=[0,1],iou=.7,b=dict(b,gt=[1,2]))),"verifier target leakage")
    vnet,enet = (_mlp(scaled.shape[1],16,1) for _ in range(2))
    scaled[:,-1] = 0.
    _require(torch.equal(vnet(scaled),enet(scaled)),"identical zeroed V/E mismatch")
    imp = _fit_scaler(np.array([[np.nan,1.,1.],[2.,1.,1.],[4.,1.,2.]]))
    _require(imp["median"].tolist()==[3.,1.,1.],"imputation")
    return dict(passed=True,equal_reward_gradient_max=float(const.abs().max()),
                translated_gradient_max=float((grad(y)-centered).abs().max()),
                equal_zeroed_verifiers=True,gt_blind=True,deterministic_cases=True)



def synthetic_tests(n=256):
    """Run an isolated fit, lock and read-only evaluation without any real annotations."""
    import tempfile
    _require(n>=2,"synthetic Train count")
    with tempfile.TemporaryDirectory(prefix="holdout_policy_") as tmp:
        run = Path(tmp)
        rng = np.random.default_rng(SEED)
        def group(prefix,count):
            result = {}
            for i in range(count):
                key = f"{prefix}_{i:04d}"
                path = run/(key+".npy")
                np.save(path,rng.normal(size=40).astype(np.float32))
                result[key] = dict(condition="B",sample_key=key,video_id="id_"+key,query="synthetic",
                                   duration=15.+i%6,interval=[1.,4.+i%5],failure=None,integer_logp=-.4,
                                   start_entropy=float(rng.random()),end_entropy=float(rng.random()),
                                   start_digits=1,end_digits=1,hidden_path=str(path),hidden_sha256=sha(path))
            return result
        def paired(rows,choices):
            return {k:dict(b=r,a=dict(r,condition=choices[k],interval=[2.,5.+i%4]),
                           action=choices[k],m0=i*.001,ma=.2+i*.003,v=.03-i*.004)
                    for i,(k,r) in enumerate(rows.items())}
        train = group("train",n)
        val = group("val",9)
        rewards = {k:{a:float(rng.uniform(-1,1)) for a in ACTIONS} for k in train}
        rewards[next(iter(train))] = {a:0. for a in ACTIONS}
        s = train_selector(run,train,rewards,val)
        folds = read(run/"policy/S/folds.json")
        order = sorted(train,key=lambda k:hashlib.sha256(("42|fold|"+train[k]["video_id"]).encode()).digest())
        _require(folds["folds"]==[order[i::4] for i in range(4)],"SHA256 fold order")
        for i,held in enumerate(folds["folds"],1):
            if not held:
                continue
            folder = run/"policy/S"/f"fold_{i}"
            fit = read(folder/"fit.json")
            _require(set(fit["train"])==set(train)-set(held) and fit["held_out"]==held,"fold leak")
            _require(set(read(folder/"oof_actions.json"))==set(held),"missing OOF predictions")
            with np.load(folder/"preprocessing.npz",allow_pickle=False) as cp:
                expected = np.mean(np.stack([_hidden(train[k]) for k in fit["train"]]),axis=0)
                _require(np.allclose(cp["hidden_mean"],expected,rtol=0,atol=1e-12),"PCA fit leak")
        pairs = paired(train,s["train"])
        va = paired(val,s["dev"])
        targets = {k:rewards[k][x["action"]] for k,x in pairs.items()}
        first = next(iter(pairs))
        pairs[first]["a"]["interval"] = list(pairs[first]["b"]["interval"])
        ver = train_verifiers(run,pairs,targets,va)
        _require(s["summary"]["updates"]==5*math.ceil(n/4) and ver["summary"]["updates"]==5*math.ceil((n-1)/4),
                 "synthetic update counts")
        _require(len(s["dev_epochs"])==len(ver["dev_epochs"])==5 and "pilot" not in s and "pilot" not in ver,
                 "unexpected training output")
        def snapshot():
            return {str(f.relative_to(run)):sha(f) for f in (run/"policy").rglob("*") if f.is_file()}
        frozen = snapshot()
        # Create held-out rows only after Train and Val have finished.
        test = group("test",13)
        actions = infer_selector(run,test)
        changed = {k:dict(r,gt=[120.,122.],iou=.99,rewards=[1.,2.]) for k,r in reversed(list(test.items()))}
        _require(infer_selector(run,changed)==actions,"selector changed with GT")
        x = paired(test,actions)
        keys = list(x)
        x[keys[0]]["b"] = dict(x[keys[0]]["b"],failure="parse")
        x[keys[1]]["a"]["failure"] = "parse"
        x[keys[2]]["a"]["interval"] = list(x[keys[2]]["b"]["interval"])
        x[keys[3]]["v"] = None
        x[keys[4]]["a"]["integer_logp"] = None
        answers = infer_verifiers(run,x)
        perturb = {k:dict(r,b=dict(r["b"],gt=[0.,1.],iou=0.),a=dict(r["a"],gt=[3.,9.],iou=1.),
                          target=-.98) for k,r in reversed(list(x.items()))}
        _require(infer_verifiers(run,perturb)==answers,"verifier changed with GT")
        for name in ("V","E","E_shuffle"):
            _require([answers[k][name] for k in keys[:5]]==[actions[keys[0]],"B","B",None,None],
                     "invalid, equal or missing candidate rule")
        eligible = [k for k in keys if answers[k]["reason"]=="regression"]
        _require(sorted(answers[k]["v_source_video_id"] for k in eligible)==
                 sorted(test[k]["video_id"] for k in eligible),"shuffle not a permutation")
        _require(snapshot()==frozen,"inference mutated training files")
        return dict(passed=True,train=n,selector_updates=s["summary"]["updates"],
                    fold_updates=[f["updates"] for f in s["summary"]["folds"]],
                    verifier_updates=ver["summary"]["updates"],eligible=ver["summary"]["eligible"],
                    val_epochs=5,test=len(test),paired_missing=2,gt_blind=True,read_only=True,
                    tracked_files=len(frozen))

