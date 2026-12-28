"""Read-only reuse of verified pair embeddings, keyed by video and pair for batching."""
from functools import lru_cache
import torch
import sampling
from safetensors.torch import load_file,save_file
from provenance import ART,REV,sha,save,read,digest
from .core import RUN
from image_reasoning_frozen.vision import Frames as FrozenFrames, pairs
from image_reasoning.engine import brief

OLD=ART/'runs/charades-timelens/image-reasoning-frozen/pilot/256/cache/vision'

class Frames(FrozenFrames):
    slot=0

    def slots(self,idx):
        # A frame number is only unique within the source video.
        return torch.cat([idx.new_full((len(idx),1),self.slot),idx],dim=1)

    def pack_ids(self,row,merged):
        x,m=super().pack_ids(row,merged)
        x['pixel_values_videos']=self.slots(x['pixel_values_videos'])
        return x,m

    def merge(self,previous):
        p=self.plan
        base,rows,used=self._history(previous)
        x,m=self.pack_ids(sampling._pack(rows,p['pts_units'],p['units_per_second'],base),True)
        assert sorted(used)==m['frame_ids']
        assert len(used)==p['N0']+2*sum(self.budgets[:len(previous)])
        if len(previous)==3:assert len(used)==p['Ntotal']
        return x,brief(m)

@lru_cache(maxsize=4096)
def checked(file,ino,size,t,expected):
    assert sha(file)==expected

def cached(vid,cpu,meta):
    grid=cpu['video_grid_thw'][0].tolist()
    key=digest([REV,meta['input_hash'],grid,'bf16-deepstack'])
    name=vid.sample['sample_key']+'.safetensors'
    for folder in (OLD,RUN/'cache/vision'):
        file=folder/name
        info=file.with_suffix('.json')
        if info.is_file():
            item=read(info)
            assert item['key']==key
            st=file.stat()
            checked(file,st.st_ino,st.st_size,st.st_mtime_ns,item['sha256'])
            f=load_file(str(file),device='cpu')
            return [f[str(i)] for i in range(len(f))],key
    return None,key

class FeatureBank:
    def __init__(self,model):
        self.q=model.model
        self.raw=self.q.get_video_features
        self.q.get_video_features=self.fetch
        assert not any(p.requires_grad for p in self.q.visual.parameters())
        self.clear()

    def clear(self):
        self.bank={}
        self.vids=[]
        self.counters=[]
        self.stats={}

    @torch.no_grad()
    def start(self,vid,cpu,meta,*,slot=0,prepared=None):
        if slot==0:self.clear()
        assert len(self.vids)==slot
        vid.slot=slot
        self.vids.append(vid)
        self.stats=dict(requests=0,encoded_pairs=0,initial_disk_hit=False)
        self.counters.append(self.stats)
        indices=pairs(meta['frame_ids'])
        layers,k=prepared if prepared is not None else cached(vid,cpu,meta)
        if layers is not None:
            layers=[v.to('cuda',non_blocking=True) for v in layers]
            self.stats['initial_disk_hit']=True
        else:
            layers=self.encode(cpu['pixel_values_videos'],slot,len(indices))
            file=RUN/'cache/vision'/(vid.sample['sample_key']+'.safetensors')
            file.parent.mkdir(parents=True,exist_ok=True)
            tmp=file.with_suffix('.partial')
            save_file({str(i):v.contiguous() for i,v in enumerate(layers)},str(tmp))
            tmp.replace(file)
            save(file.with_suffix('.json'),dict(key=k,sha256=sha(file)))
        self.add(layers,slot,indices)
        return dict(cpu,pixel_values_videos=vid.slots(torch.tensor(indices)))

    def add(self,layers,slot,indices):
        h,w=self.vids[slot].plan['hw']
        nt=h*w//1024
        assert all(not v.requires_grad and v.shape[0]==nt*len(indices) for v in layers)
        blocks=[v.split(nt) for v in layers]
        for i,k in enumerate(indices):self.bank[(slot,*k)]=tuple(v[i] for v in blocks)

    @torch.no_grad()
    def encode(self,pixels,slot,n):
        h,w=self.vids[slot].plan['hw']
        grid=torch.tensor([[n,h//16,w//16]],device='cuda')
        emb,aux=self.raw(pixels.to('cuda',non_blocking=True),grid)
        self.counters[slot]['encoded_pairs']+=n
        return [emb[0],*aux]

    @torch.no_grad()
    def prime(self,chunks):
        missing=list(dict.fromkeys(tuple(p) for x in chunks for p in x['pixel_values_videos'].tolist()
                                   if tuple(p) not in self.bank))
        for slot,vid in enumerate(self.vids):
            indices=[(a,b) for s,a,b in missing if s==slot]
            if indices:
                x=vid._pixels([i for p in indices for i in p])
                self.add(self.encode(x,slot,len(indices)),slot,indices)

    def fetch(self,pixel_values_videos,video_grid_thw):
        if pixel_values_videos.dtype!=torch.long:return self.raw(pixel_values_videos,video_grid_thw)
        idx=[tuple(p) for p in pixel_values_videos.tolist()]
        for s,_,_ in idx:self.counters[s]['requests']+=1
        values=[torch.cat(layer) for layer in zip(*(self.bank[p] for p in idx))]
        sizes=[n*h*w//4 for n,h,w in video_grid_thw.tolist()]
        assert sum(sizes)==len(values[0])
        return values[0].split(sizes),values[1:]

    @torch.no_grad()
    def verify(self,x,m):
        vid=self.vids[int(x['pixel_values_videos'][0,0])]
        pixels=vid._pixels(m['frame_ids'])
        emb,aux=self.raw(pixels.cuda(),x['video_grid_thw'].cuda())
        e2,a2=self.fetch(x['pixel_values_videos'],x['video_grid_thw'])
        ratios=[float((a.float()-b.float()).norm()/a.float().norm()) for a,b in zip([emb[0],*aux],[e2[0],*a2],strict=True)]
        assert max(ratios)<.02,ratios
        return ratios
