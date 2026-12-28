"""Small immutable records and local model verification, with no network access."""
import hashlib, json, os, time, datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LIB=ROOT/'_lib'
SHARED=ROOT.parent
ART=ROOT/'artifacts'
COM=ART/'common/charades_timelens'
MODEL=Path('/home/irteam/backbones/models/Qwen3-VL-8B-Instruct')
REV='0c351dd01ed87e9c1b53cbc748cba10e6187ff3b'
def stamp():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
def encode(obj):
    return json.dumps(obj,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(',',':'))
def digest(obj):
    return hashlib.sha256(encode(obj).encode()).hexdigest()
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for buf in iter(lambda:f.read(8<<20),b''): h.update(buf)
    return h.hexdigest()
def read(p):return json.loads(Path(p).read_bytes())
def write(p,text):
    p=Path(p)
    p.parent.mkdir(exist_ok=True,parents=True)
    tmp=p.with_name('.'+p.name+'.'+str(os.getpid())+'.tmp')
    tmp.write_text(text)
    tmp.replace(p)
def save(p,obj):write(p,encode(obj)+'\n')
def fixed(p,obj):
    if p.exists():
        if read(p)!=obj:raise RuntimeError(f'Frozen file differs: {p}')
    else:save(p,obj)
def log(event,**kw):
    obj=dict(at=stamp(),event=event,**kw)
    print(encode(obj),flush=True)
    return obj
def append(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('a') as f:f.write(encode(obj)+'\n')
def verify_model():
    p=COM/'frozen_model.json'
    old=read(p) if p.exists() else {}
    files={}
    for f in sorted(MODEL.iterdir()):
        if not f.is_file():continue
        meta=(MODEL/'.cache/huggingface/download'/(f.name+'.metadata')).read_text().splitlines()
        if meta[0]!=REV:raise ValueError(f)
        info=dict(size=f.stat().st_size,mtime_ns=f.stat().st_mtime_ns)
        prior=old.get('files',{}).get(f.name,{})
        unchanged=all(v==prior.get(k) for k,v in info.items())
        checksum=prior['sha256'] if unchanged else sha(f)
        if len(meta[1])==64 and checksum!=meta[1]:raise ValueError(f'Changed weights: {f}')
        files[f.name]=dict(**info,sha256=checksum)
    assert len([k for k in files if k.endswith('.safetensors')])==4
    obj=dict(model=str(MODEL),revision=REV,files=files,sha256=digest({k:v['sha256'] for k,v in files.items()}))
    fixed(p,obj)
    return obj
if __name__=='__main__':print(verify_model()['sha256'])

def verify_code(record):
    """Check the live files corresponding to a recorded, immutable run."""
    moves=read(COM/'source_relocation.json')
    for name,expected in record.items():
        path=SHARED/name
        if path.is_file() and sha(path)==expected:continue
        move=moves.get(name)
        if not move or move['original']!=expected or sha(SHARED/move['path'])!=move['current']:
            raise ValueError('Unverified source: '+name)
    return record
