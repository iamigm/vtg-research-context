"""Shared TimeLens LoRA and checkpoint utilities."""
import hashlib, os, torch
from safetensors.torch import save_file, load_file

def signature(params):
    h=hashlib.sha256()
    for k in sorted(params):
        h.update(k.encode())
        h.update(params[k].detach().float().cpu().numpy().tobytes())
    return h.hexdigest()

def store_weights(path,params):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.partial')
    save_file({k:v.detach().cpu().contiguous() for k,v in params.items()},str(tmp))
    assert signature(load_file(str(tmp)))==signature(params)
    os.replace(tmp,path)

def restore(params,weights):
    assert params.keys()==weights.keys()
    with torch.no_grad():
        for k,p in params.items():p.copy_(weights[k])
