"""Read-only Pilot comparison. An opt-in file declares training conditions.

Training provenance is checked against the frozen protocol, not inferred from
scores. Pilot rows, input identities, token decoding and scoring are checked
independently. This module never registers, writes or generates predictions.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from functools import lru_cache
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
T = PROJECT.parent / "_shared/timelens"
for folder in (PROJECT/"_lib", PROJECT.parent/"zero-shot/_lib", PROJECT.parent/"_lib",
               T/"runtime/timelens_deps", T/"vendor/TimeLens"):
    if str(folder) not in sys.path:
        sys.path.append(str(folder))

from tokenizers import Tokenizer
from baseline_core import det, parse_candidate, score

SCOPE = Path("pilot/96")
COMMON = Path("artifacts/common/charades_pilot")
RUNS = Path("artifacts/runs/grounding")


def require(ok, what):
    if not ok:
        raise ValueError(f"Pilot comparison: {what}")


def _object(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON field")
    return obj


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=_object)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _file(root, name):
    require(isinstance(name,str) and name, f"invalid file name under {root}")
    rel = Path(name)
    p = (root/rel).resolve()
    require(not rel.is_absolute() and ".." not in rel.parts and p.is_relative_to(root)
            and p.is_file(), f"expected an existing relative file under {root}: {name}")
    return p


def _same(a,b):
    # In Python, True == 1 and False == 0. Reject such type changes inside JSON too.
    if isinstance(b,dict):
        return isinstance(a,dict) and a.keys()==b.keys() and all(_same(a[k],v) for k,v in b.items())
    if isinstance(b,list):
        return isinstance(a,list) and len(a)==len(b) and all(_same(x,y) for x,y in zip(a,b))
    return a == b and isinstance(a,bool) == isinstance(b,bool)


def _match(obj, expected, where):
    """Compare required fields, including explicit nulls and nested configuration."""
    for key,value in expected.items():
        require(key in obj and _same(obj[key],value),
                f"{where}: {key} missing or inconsistent")


def load_protocol(project=PROJECT):
    project = Path(project).resolve()
    common = project/COMMON
    baseline = project/RUNS/"gt_sft"/SCOPE
    p = read(common/"protocol.json")
    shared = p["shared"]
    digest = sha(common/"protocol.json")
    index = common/"input_hashes.json"
    audit = read(baseline/"validation/comparison.json")
    _match(audit, dict(passed=True,protocol_sha256=digest,inputs_sha256=sha(index),
                       epochs=5,steps=320,identical_eval_inputs=96), "frozen validation")
    _match(shared, dict(train=256,eval=96,max_tokens=64,steps_per_epoch=64,total_steps=320,
                        checkpoint_selection="last epoch",train_filter=None), "protocol")
    files = {}
    for key in ("order","split_manifest","initial_weights"):
        f = p["files"][key]
        files[key] = _file(project,f["path"])
        require(sha(files[key]) == f["sha256"], f"changed {key}")
    _match(shared,dict(split_sha256=p["files"]["split_manifest"]["sha256"],
                       order_sha256=p["files"]["order"]["sha256"]), "protocol files")
    split,order = read(files["split_manifest"]),read(files["order"])
    train = {s["sample_key"] for s in split["train"]}
    samples = {s["sample_key"]:s for s in split["eval"]}
    require(len(split["train"]) == len(train) == 256 and len(samples) == len(split["eval"]) == 96
            and not train.intersection(samples), "split keys")
    require(len(order["epochs"]) == 5 and all(len(e) == 256 and set(e) == train for e in order["epochs"])
            and order["batch_size"] == 4 and order["eval"] == list(samples), "epoch or Pilot order")
    _match(read(baseline/"metadata/config.json"),shared, "GT-SFT config")
    identity = dict(protocol_sha256=digest,init_sha256=p["initial_weights_sha256"],epoch=5,steps=320)
    _match(read(baseline/"adapters/GT-SFT/adapter_config.json"),identity,"GT-SFT checkpoint")
    _match(read(baseline/"metadata/evaluation_plan.json"),
           dict(primary_epoch=5,pilot_queries=96,greedy=True,cap=64,base_checkpoint=shared["model"]),
           "GT-SFT decoding")
    hashes = read(index)
    refs = {}
    for key,s in samples.items():
        path = _file(project, str(Path(p["ordered_input_metadata"])/(key+".json")))
        require(sha(path) == hashes[key], f"changed input metadata {key}")
        x = read(path)
        _match(x,dict(sample_key=key,video_id=s["video_id"]), "input metadata")
        refs[key] = dict(sample_key=key,video_id=s["video_id"],duration=s["duration"],
                         query=s["query"],gt=s["span"][0],input_hashes=x["hashes"],
                         input_tokens=x["input_tokens"],visual_tokens=x["visual_tokens"],scope="Pilot")
    return dict(shared=shared,identity=identity,refs=refs)


@lru_cache(maxsize=1)
def _decoder(model):
    path = Path(model)
    eos = read(path/"generation_config.json")["eos_token_id"]
    tok = Tokenizer.from_file(str(path/"tokenizer.json"))
    return tok, set(eos if isinstance(eos,list) else [eos]), tok.get_vocab_size()


def validate_free(free, ref, shared):
    key = ref["sample_key"]
    tok,eos,vocab_size = _decoder(shared["model"])
    ids = free["ids"]
    cap = shared["max_tokens"]
    require(isinstance(ids,list) and 1 <= len(ids) <= cap
            and all(type(t) is int and 0 <= t < vocab_size for t in ids),
            f"{key}: invalid generated tokens")
    stopped = ids[-1] in eos
    require(not eos.intersection(ids[:-1]) and (stopped or len(ids)==cap), f"{key}: invalid EOS")
    text = tok.decode(ids,skip_special_tokens=True)
    candidate = parse_candidate(dict(ids=ids,answer=text,parsed=det.parse(text),stopped_on_eos=stopped))
    expected = score(candidate,ref["gt"],ref["duration"])
    iou = expected.pop("iou")
    _match(free,expected, f"{key}/free")
    value = free["iou"]
    require(type(value) in (int,float) and 0 <= value <= 1 and
            math.isclose(value,iou,rel_tol=0,abs_tol=1e-12), f"{key}: inconsistent tIoU")


def validate_rows(rows, method, protocol, base_order=None):
    refs = protocol["refs"]
    indexed = {}
    for row in rows:
        key = row["sample_key"]
        require(key in refs and key not in indexed, f"{method}: duplicate or foreign key {key}")
        _match(row,dict(**refs[key],condition=method), f"{method}/{key}")
        validate_free(row["free"],refs[key],protocol["shared"])
        indexed[key] = row
    require(indexed.keys() == refs.keys(), f"{method}: incomplete Pilot cohort")
    if base_order is None:
        return list(indexed.values())
    require(len(base_order) == len(refs) and set(base_order)==refs.keys(), "invalid Base order")
    return [indexed[k] for k in base_order]


def validate_registration(run, protocol):
    """Only an explicit metadata/comparison.json opts in a trained method."""
    meta = run/"metadata"
    entry = read(_file(run,"metadata/comparison.json"))
    _match(entry,dict(**protocol["identity"],greedy=True), str(meta/"comparison.json"))
    ident,label = entry["id"],entry["label"]
    require(isinstance(ident,str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*",ident), "method id")
    require(isinstance(label,str) and label and label.isprintable() and label.strip()==label, "method label")
    _match(read(_file(run,"metadata/config.json")),protocol["shared"],f"{ident} config")
    # Reusing the common files needs no per-method copies. Reject conflicting copies.
    for filename,field in (("split_manifest.json","split_sha256"),("order.json","order_sha256")):
        if (meta/filename).exists():
            require(sha(meta/filename)==protocol["shared"][field],f"{ident}: {filename} changed")
    path = _file(run,entry["predictions"])
    require(path.suffix == ".jsonl",f"{ident}: expected Pilot JSONL")
    return ident,label,path


def validated_methods(project=PROJECT):
    """Return actual methods in stable order, with every JSONL aligned to Base."""
    project = Path(project).resolve()
    runs = project/RUNS
    gt = runs/"gt_sft"/SCOPE
    methods = []
    try:
        protocol = load_protocol(project)
        entries = [(k,label,gt/"evaluation"/(k+".jsonl")) for k,label in
                   (("Base","Zero-shot"),("GT-SFT","GT-SFT"))]
        for file in sorted(runs.glob("*/pilot/96/metadata/comparison.json")):
            run = file.parents[1]
            require(run != gt and run == run.resolve(), f"invalid method location {run}")
            entries.append(validate_registration(run,protocol))
        names = set()
        order = None
        for ident,label,path in entries:
            aliases = {ident.casefold(),label.casefold()}
            require(names.isdisjoint(aliases),f"duplicate id or label {ident}")
            names.update(aliases)
            with path.open(encoding="utf-8") as f:
                rows = validate_rows((json.loads(line,object_pairs_hook=_object) for line in f if line.strip()),
                                     ident,protocol,order)
            if order is None:
                order = [r["sample_key"] for r in rows]
            methods.append(dict(id=ident,label=label,path=path,rows=rows))
    except (KeyError,TypeError,IndexError,OSError,OverflowError) as exc:
        raise ValueError(f"Invalid Pilot comparison data: {exc}") from exc
    return methods
