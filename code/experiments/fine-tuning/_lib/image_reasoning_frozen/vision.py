"""Immutable frame preparation plus frozen Qwen3-VL pair embeddings including DeepStack."""
import torch, sampling, inputs
from safetensors.torch import load_file,save_file
from .core import RUN,REV,sha,save,read,digest
from image_reasoning.frames import Frames as Original,closest
from image_reasoning.engine import brief

def pairs(ids):
    return list(zip(ids[::2],ids[1::2]))

class Frames(Original):
    def pack_ids(self,row,merged):
        p=self.plan
        ids=row['frame_ids']
        assert ids==sorted(set(ids)) and row['source_pts']==[p['pts'][i] for i in ids]
        h,w=p['hw']; t=len(ids)//2
        labels=[f'<{v:.1f} seconds>' for v in row['centers']]
        span='<|vision_start|>'+'<|video_pad|>'*(h*w//1024)+'<|vision_end|>'
        text=''.join(s+span for s in labels)
        if merged:text=self._video['prompt'].replace('<|vision_start|><|video_pad|><|vision_end|>',text,1)
        seq=self.processor.tokenizer.encode(text,add_special_tokens=False)
        x=torch.tensor([seq])
        cpu=dict(input_ids=x,attention_mask=torch.ones_like(x),video_grid_thw=torch.tensor([[t,h//16,w//16]]),
                 pixel_values_videos=torch.tensor(pairs(ids)))
        meta=dict(**row,images=self._images(ids),time_strings=labels,frames=len(ids),hw=p['hw'],
                  visual_tokens=t*h*w//1024,new_frames=2*sum(row['added']),input_tokens=len(seq),
                  input_hash=digest([p['source_sha256'],p['hw'],ids,seq]))
        return cpu,meta

    def take(self,seconds,previous):
        p=self.plan
        base,_,used=self._history(previous)
        q=closest(p,seconds,self.budgets[len(previous)],used)
        row=sampling._pack([(pair,[seconds],True) for pair in q],p['pts_units'],p['units_per_second'],base)
        x,m=self.pack_ids(row,False)
        m.update(seconds=seconds,turn=len(previous)+1,requested_pairs=[list(v) for v in q],in_range=0<=seconds<=p['D'])
        return x,m

    def merge(self,previous):
        p=self.plan
        base,rows,used=self._history(previous)
        x,m=self.pack_ids(sampling._pack(rows,p['pts_units'],p['units_per_second'],base),True)
        assert sorted(used)==m['frame_ids'] and len(used)==p['Ntotal']
        return x,brief(m)

class FeatureBank:
    """The index tensors never enter the vision encoder. They select ordered
    original pairs, with weights and CPU pixels fixed for this one source."""
    def __init__(self,model):
        self.q=model.model
        self.raw=self.q.get_video_features
        self.q.get_video_features=self.fetch
        assert not any(p.requires_grad for p in self.q.visual.parameters())

    @torch.no_grad()
    def start(self,vid,cpu,meta):
        self.vid=vid
        self.bank={}
        self.stats=dict(requests=0,encoded_pairs=0,initial_disk_hit=False)
        self.nt=meta['visual_tokens']//(len(meta['frame_ids'])//2)
        self.grid=cpu['video_grid_thw'][0].tolist()
        indices=pairs(meta['frame_ids'])
        file=RUN/'cache/vision'/(vid.sample['sample_key']+'.safetensors')
        k=digest([REV,meta['input_hash'],self.grid,'bf16-deepstack'])
        info=file.with_suffix('.json')
        if info.exists():
            item=read(info)
            assert item['key']==k and sha(file)==item['sha256']
            f=load_file(str(file),device='cuda:0')
            layers=[f[str(i)] for i in range(len(f))]
            self.stats['initial_disk_hit']=True
        else:
            layers=self.encode(cpu['pixel_values_videos'],len(indices))
            file.parent.mkdir(parents=True,exist_ok=True)
            tmp=file.with_suffix('.partial')
            save_file({str(i):v.contiguous() for i,v in enumerate(layers)},str(tmp))
            tmp.replace(file)
            save(info,dict(key=k,sha256=sha(file)))
        self.add(layers,indices)
        return dict(cpu,pixel_values_videos=torch.tensor(indices))
    def add(self,layers,indices):
        assert all(not v.requires_grad and v.shape[0]==self.nt*len(indices) for v in layers)
        blocks=[v.split(self.nt) for v in layers]
        for i,k in enumerate(indices):self.bank[k]=tuple(v[i] for v in blocks)
    @torch.no_grad()
    def encode(self,pixels,n):
        grid=torch.tensor([[n,*self.grid[1:]]],device='cuda')
        emb,aux=self.raw(pixels.to('cuda'),grid)
        self.stats['encoded_pairs']+=n
        return [emb[0],*aux]
    @torch.no_grad()
    def prime(self,chunks):
        missing=list(dict.fromkeys(tuple(p) for x in chunks for p in x['pixel_values_videos'].tolist()
                                   if tuple(p) not in self.bank))
        if missing:
            x=self.vid._pixels([i for p in missing for i in p])
            self.add(self.encode(x,len(missing)),missing)
    def fetch(self,pixel_values_videos,video_grid_thw):
        if pixel_values_videos.dtype!=torch.long:return self.raw(pixel_values_videos,video_grid_thw)
        idx=[tuple(p) for p in pixel_values_videos.tolist()]
        self.stats['requests']+=len(idx)
        values=[torch.cat(layer) for layer in zip(*(self.bank[p] for p in idx))]
        sizes=[n*self.nt for n in video_grid_thw[:,0].tolist()]
        assert sum(sizes)==len(values[0])
        return values[0].split(sizes),values[1:]
    @torch.no_grad()
    def verify(self,x,m):
        reference=Original(self.vid.sample,self.vid.processor,RUN)
        # Check actual patch packing and unrounded clock, independently of cached lookup.
        pixels=reference._pixels(m['frame_ids'])
        emb,aux=self.raw(pixels.cuda(),x['video_grid_thw'].cuda())
        e2,a2=self.fetch(x['pixel_values_videos'],x['video_grid_thw'])
        ratios=[]
        for a,b in zip([emb[0],*aux],[e2[0],*a2],strict=True):
            denom=a.float().norm()
            ratios.append(float((a.float()-b.float()).norm()/denom))
        assert max(ratios)<.02,ratios
        return ratios

