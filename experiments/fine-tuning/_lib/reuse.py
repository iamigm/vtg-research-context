"""Adopt only byte-verified original-model Train and Val responses.

The scanner never enumerates a previous response directory. It constructs
individual paths exclusively from the new manifest's Train and Val allowlist.
All model inputs are reconstructed on CPU before accepting a cache entry.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import copy
import fcntl
import hashlib
import io
import json
import os
import tempfile

import numpy as np

import cohort
import decoding
import inputs
import runtime as rt
from provenance import COM, SHARED, ROOT, MODEL, REV, digest, encode, read, save, sha, stamp

SOURCE = Path("vtg-timelens")  # frozen protocol identifier
OLD = cohort.PREVIOUS
CONDITIONS = ("B","U","L1","L2","L3","L4")


def need(ok,why):
    if not ok:
        raise ValueError(why)


def checksum(data):
    return hashlib.sha256(data).hexdigest()


def _exclusive(path,body):
    """Install a complete new file without replacing even a concurrent writer."""
    path.parent.mkdir(exist_ok=True,parents=True)
    if not path.exists():
        with tempfile.NamedTemporaryFile(dir=path.parent,prefix=".adopt-",delete=False) as f:
            tmp=Path(f.name)
            f.write(body)
        try:
            try:
                os.link(tmp,path)
            except FileExistsError:
                pass
        finally:
            tmp.unlink(missing_ok=True)
    need(not path.is_symlink() and path.read_bytes()==body,"non-identical destination "+str(path))


def _protocol():
    old,new = [read(root/"protocol.json") for root in (OLD,COM)]
    strip = lambda p:{k:v for k,v in p.items() if k not in ("code","split")}
    need(strip(old)==strip(new),"generation settings differ")
    need(sha(OLD/"split_manifest.json")==old["split"] and sha(cohort.MANIFEST)==new["split"],"manifest digest")
    for proto in (old,new):
        from provenance import verify_code
        verify_code(proto["code"])
    def common(proto,root):
        return {k.removeprefix(root.name+"/"):v for k,v in proto["code"].items()
                if k not in (root.name+"/_lib/runtime.py",root.name+"/_lib/cohort.py")}
    code=common(old,SOURCE)
    need(code==common(new,Path("timelens-vtg")) and all("_lib/"+x+".py" in code for x in ("sampling","inputs","decoding")),
         "sampling, processor, decoding or shared scorer mismatch")
    need(new==rt.protocol() and digest(new)==rt.SIGNATURE,"active runtime mismatch")
    model=read(COM/"frozen_model.json")
    need(model==read(OLD/"frozen_model.json") and model["sha256"]==new["model"] and
         model["revision"]==REV and model["model"]==str(MODEL),"backbone manifest mismatch")
    for filename,meta in model["files"].items():
        if not filename.endswith(".safetensors"):
            need(sha(MODEL/filename)==meta["sha256"],"changed processor/tokenizer "+filename)
    return dict(source_protocol=digest(old),target_protocol=digest(new),model_sha256=new["model"],
                revision=REV,code=code,settings_sha256=digest(strip(old)),prompt_sha256=checksum(new["prompt"].encode()))


def _source(sample,condition,protocol,processor,meta):
    k=sample["sample_key"]
    rp=OLD/"responses/Base"/k/(condition+".json")
    mp=OLD/"inputs"/k/(condition+".json")
    raw=rp.read_bytes()
    obj=json.loads(raw)
    row=obj["response"]
    need(digest(row)==obj["sha256"],"old response checksum")
    need(not {"span","gt","iou","reward"}.intersection(row),"labeled source")
    need(row["key"]==digest([protocol["source_protocol"],rt.public(sample),condition,"Base",None]),
         "old public input identity, query or key differs")
    need(row["tag"]=="Base" and row["model_sha256"]==protocol["model_sha256"],"not original model")
    need(row["query"]==sample["query"] and row["query_id"]==sample["query_id"] and
         row["duration"]==sample["D"],"query or duration differs")
    old_metadata=mp.read_bytes()
    need(checksum(old_metadata)==row["input_metadata_sha256"],"old input metadata checksum")
    previous=json.loads(old_metadata)
    need(previous["input_hash"]==meta["input_hash"] and previous["hashes"]==meta["hashes"] and
         set(meta["hashes"])==set(inputs.MODEL_KEYS),"reconstructed model tensors differ")
    need(previous==meta and not meta["uses_gt"] and meta["source_sha256"]==sample["source_sha256"],
         "reconstructed PTS, pixels or prompt differ")
    for f in ("sample_key","video_id","condition","input_tokens","visual_tokens","input_hash",
              "frame_ids","hw","new_frames","frames"):
        need(row[f]==meta[f],"response and actual input disagree: "+f)
    tok=processor.tokenizer
    ids=row["ids"]
    need(0<len(ids)<=64 and len(ids)==len(row["steps"]) and
         [step["token_id"] for step in row["steps"]]==ids,"token record")
    answer=tok.decode(ids,skip_special_tokens=True,clean_up_tokenization_spaces=False)
    eos=read(MODEL/"generation_config.json")["eos_token_id"]
    eos={eos} if isinstance(eos,int) else set(eos)
    need(answer==row["answer"] and not eos.intersection(ids[:-1]),"answer or EOS")
    check=decoding.parsed(answer,ids[-1] in eos)
    check.update(decoding.features(copy.deepcopy(row),tok))
    need(all(row[key]==v for key,v in check.items()),"reparsed output or token features differ")
    hidden=None
    if condition=="B":
        hp=OLD/"hidden"/(k+".npy")
        need(hp.resolve()==Path(row["hidden_path"]).resolve() and not hp.is_symlink(),"old hidden path")
        hidden=hp.read_bytes()
        need(checksum(hidden)==row["hidden_sha256"],"old hidden checksum")
        h=np.load(io.BytesIO(hidden),allow_pickle=False)
        width=read(MODEL/"config.json")["text_config"]["hidden_size"]
        need(h.dtype==np.float32 and h.shape==(width,) and np.isfinite(h).all(),"hidden dtype or shape")
    else:
        need(not row.get("hidden_path"),"unexpected hidden vector outside B")
    return row,hidden,old_metadata,dict(source=str(rp),source_file_sha256=checksum(raw),source_key=row["key"],
             source_response_sha256=obj["sha256"],source_input_hash=previous["input_hash"],
             target_input_hash=meta["input_hash"],tensor_sha256=meta["hashes"],prompt_sha256=meta["prompt_sha256"],
             source_video_sha256=sample["source_sha256"],plan_sha256=sample["plan_sha256"],
             hidden_sha256=row.get("hidden_sha256"),input_metadata_sha256=row["input_metadata_sha256"])


def _copy(sample,c,protocol,processor,video):
    key=sample["sample_key"]
    target,mp=rt.paths(sample,c)
    need(not target.exists(),"response already exists")
    cpu,meta=inputs.build_input(video,c,processor)
    del cpu
    row,hidden,metadata,proof=_source(sample,c,protocol,processor,meta)
    dst=rt.COM/"hidden"/(key+".npy")
    if mp.exists():
        need(read(mp)==meta and sha(mp)==row["input_metadata_sha256"],"existing metadata mismatch")
    if hidden and dst.exists():
        need(sha(dst)==row["hidden_sha256"],"existing hidden mismatch")
    _exclusive(mp,metadata)
    candidate=dict(row,key=rt.signature(sample,c,"Base",None))
    if hidden:
        _exclusive(dst,hidden)
        candidate["hidden_path"]=str(dst)
    obj=dict(response=candidate,sha256=digest(candidate))
    _exclusive(target,(encode(obj)+"\n").encode())
    need(rt.cached(sample,c)==candidate,"target cache validation")
    return dict(**proof,target_key=candidate["key"],target_response_sha256=obj["sha256"],
                target_file_sha256=sha(target),target=str(target))


def adopt(run,split):
    """Resume safely. All existing files, including shared adapter input metadata, are preserved."""
    run=Path(run)
    report=run/"validation/reuse.json"
    report.parent.mkdir(exist_ok=True,parents=True)
    with (report.parent/"reuse.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if not hasattr(rt,"SIGNATURE"):
            rt.configure()
        frozen=read(cohort.MANIFEST)
        allowed=[(scope,s) for scope in ("train","val") for s in frozen[scope]]
        for scope in ("train","val"):
            need([rt.public(s) for s in split[scope]]==[rt.public(s) for s in frozen[scope]],"non-manifest "+scope)
        for field in ("sample_key","video_id","source_sha256"):
            protected={s[field] for s in frozen["test"]}
            need(all(s[field] not in protected for _,s in allowed),"Test overlap "+field)
        need(not (run/"metadata/evaluation_lock.json").exists(),"holdout already locked")
        prior=read(report) if report.exists() else {}
        retained={(r["sample_key"],r["condition"]):r for r in prior.get("records",[]) if r["status"]=="reused"}
        records=[]
        protocol={}
        def persist(done):
            success=[x for x in records if x["status"]=="reused"]
            result=dict(complete=done,reused=len(success),skipped=len(records)-len(success),candidates=len(records),
                        counts=dict(Counter(x["scope"]+"/"+x["condition"] for x in success)),
                        source_project=SOURCE.name,protocol=protocol,test_accessed=False,records=records)
            save(report,result)
            return result
        if prior.get("complete"):
            for (k,c),rec in retained.items():
                s=next(s for _,s in allowed if s["sample_key"]==k)
                need(sha(rt.paths(s,c)[0])==rec["target_file_sha256"] and
                     digest(rt.cached(s,c))==rec["target_response_sha256"],"previous adoption changed")
            return prior
        issue=None
        try:
            protocol=_protocol()
            processor=inputs.load_processor(MODEL)
        except Exception as exc:
            issue=type(exc).__name__+": "+str(exc)
        for scope,s in allowed:
            key=s["sample_key"]
            selected=[c for c in CONDITIONS if (OLD/"responses/Base"/key/(c+".json")).is_file()]
            if not selected:
                continue
            video=None
            for c in selected:
                ident=dict(scope=scope,sample_key=key,video_id=s["video_id"],condition=c)
                try:
                    need(issue is None,issue)
                    rt.guard(s)
                    if (key,c) in retained:
                        rec=retained[key,c]
                        need(sha(rt.paths(s,c)[0])==rec["target_file_sha256"] and
                             digest(rt.cached(s,c))==rec["target_response_sha256"],"previous adoption changed")
                        records.append(rec)
                        continue
                    need(not rt.paths(s,c)[0].exists(),"existing response retained")
                    if video is None:
                        plan=cohort.load_plan(s)
                        need(sha(OLD/"plans"/(key+".json"))==s["plan_sha256"],"source plan mismatch")
                        video=inputs.prepare_video(rt.public(s),plan,processor,conditions=selected)
                    proof=_copy(s,c,protocol,processor,video)
                    records.append(dict(**ident,status="reused",**proof))
                except Exception as exc:
                    records.append(dict(**ident,status="skipped",reason=type(exc).__name__+": "+str(exc)))
            persist(False)
        return persist(True)

