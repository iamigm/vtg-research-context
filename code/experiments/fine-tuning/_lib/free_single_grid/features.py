"""Read-only 2 FPS video bank. Image tensors are produced by the official processor."""
from pathlib import Path
from collections import OrderedDict
import torch,numpy as np
from voi import video
from proposal_guided_image_reasoning.vision import Frames as Previous,FeatureBank,cached
from .core import RUN,COM,read,sha,digest

class InitialVideo(Previous):
    def __init__(self,sample,processor):
        self.sample=video._public(sample)
        self.processor=processor
        self.run=RUN
        plan,base,path=video._load(sample)
        self.plan=plan
        self._video=dict(base,plan=plan,rgb=np.load(path,mmap_mode='r'))
        self.folder=RUN/'media'/sample['sample_key']
        self.folder.mkdir(exist_ok=True,parents=True)
        self._initial=None
        self._saved={}

def prepare(sample,processor):
    video=InitialVideo(sample,processor)
    x,m=video.initial()
    layers,key=cached(video,x,m)
    # The two previous runs together cover the 608 videos. Avoid old bank's write path.
    if layers is None:raise FileNotFoundError('Missing verified 2 FPS features: '+sample['sample_key'])
    return video,x,m,(layers,key)

class Images:
    """Batch distinct images through ViT once. Each integer handle is one real image."""
    def __init__(self,model):
        self.q=model.model
        self.raw=self.q.get_image_features
        self.q.get_image_features=self.fetch
        self.recent=OrderedDict()
        self.clear()
    def clear(self):
        self.tensors=[]
        self.recent.clear()
        self.encoded=0
        self.hits=0
    @torch.no_grad()
    def encode(self,items):
        missing={meta['image_sha256']:cpu for meta,cpu in items if meta['image_sha256'] not in self.recent}
        self.hits+=len(items)-len(missing)
        if missing:
            grids=torch.cat([x['image_grid_thw'] for x in missing.values()])
            sizes=[int(g.prod())//4 for g in grids]
            assert len(grids)==len(missing) and all(int(g[0])==1 for g in grids)
            patches=torch.cat([x['pixel_values'] for x in missing.values()])
            emb,aux=self.raw(patches.to('cuda',non_blocking=True),grids.to('cuda',non_blocking=True))
            for key,values in zip(missing,zip(emb,*(a.split(sizes) for a in aux)),strict=True):
                self.recent[key]=values
            self.encoded+=len(missing)
        chunks=[]
        for meta,x in items:
            feat=self.recent[meta['image_sha256']]
            assert len(feat[0])==meta['visual_tokens']
            handle=len(self.tensors)
            self.tensors.append(feat)
            chunks.append(dict(pixel_values=torch.tensor([handle]),image_grid_thw=x['image_grid_thw']))
        return chunks
    def fetch(self,pixel_values,image_grid_thw):
        if pixel_values.dtype!=torch.long:return self.raw(pixel_values,image_grid_thw)
        rows=[self.tensors[i] for i in pixel_values.tolist()]
        vals=list(zip(*rows))
        return vals[0],[torch.cat(z) for z in vals[1:]]
    @torch.no_grad()
    def verify(self,chunk,cpu):
        ref,aux=self.raw(cpu['pixel_values'].cuda(),cpu['image_grid_thw'].cuda())
        actual,others=self.fetch(**chunk)
        ratios=[float((a.float()-b.float()).norm()/a.float().norm().clamp_min(1e-8)) for a,b in zip([ref[0],*aux],[actual[0],*others],strict=True)]
        assert max(ratios)<.02,ratios
        return ratios
