"""Short standalone replay of committed Train groups. Never call a trainer or optimizer."""
import time, json, os, sys, collections, contextlib, functools
from pathlib import Path
import torch
from voi import engine as old, policy as op, video, core as vc
from image_reasoning import engine as cur, policy as cp, core as cc, frames as cf
from provenance import COM, read, save, sha, stamp, digest
from concurrent.futures import ThreadPoolExecutor

OUT=cc.RUN/'training_profile/metrics'
def denied(*a,**k):
    raise RuntimeError('No source writes or cache misses permitted')
def noop(*a,**k):pass
def restrict(event,args):
    if event=='open' and isinstance(args[0],(str,bytes)) and args[2] & (os.O_CREAT|os.O_TRUNC|os.O_RDWR|os.O_WRONLY):
        path=Path(os.fsdecode(args[0])).resolve()
        if path.is_relative_to(cc.ART) and not path.is_relative_to(OUT):
            raise RuntimeError(f'write outside profile: {path}')
def install():
    old.stage=cur.stage=noop
    old.save=cur.save=video.save=denied
    video.inputs.prepare_video=denied
    # Existing immutable supplemental RGB arrays, no access to the production writer lock.
    def extras(s,p,base,processor,cache_dir):
        d=vc.RUN/'cache/pixels'/s['sample_key']
        meta=read(d/'extra.json')
        ids=sorted({i for pair in video._candidates(p) for i in pair}-set(base['loc']))
        assert ids==meta['ids'] and meta['source']==s['source_sha256'] and meta['hw']==p['hw'] and meta['plan_sha256']==s['plan_sha256']
        video._checked(d/'extra.npy',meta['sha256'])
        return {i:j for j,i in enumerate(ids)},{int(i):v for i,v in meta['rgb_sha'].items()},d/'extra.npy'
    video._extras=extras
    sys.addaudithook(restrict)

class Measure:
    def __init__(self,model):
        self.phase='setup'
        self.engine=model
        self.events=[]
        self.t=collections.Counter()
        self.count=collections.Counter()
        self.vis=[]
    @contextlib.contextmanager
    def timer(self,name,phase=None,cpu=False):
        before=self.phase
        if phase:self.phase=phase
        clock=time.perf_counter if cpu else old.sync
        t=clock()
        try:yield
        finally:
            dt=clock()-t
            self.t[name]+=dt
            self.count[name]+=1
            self.phase=before
    def wrap(self,owner,member,name,phase=None,cpu=False,only=None):
        fn=getattr(owner,member)
        @functools.wraps(fn)
        def measured(*args,**kwargs):
            if only is not None and not only(*args,**kwargs):return fn(*args,**kwargs)
            key=name() if callable(name) else name
            with self.timer(key,phase,cpu):
                return fn(*args,**kwargs)
        setattr(owner,member,measured)
    def attach(self):
        self.wrap(op,'sample','policy','policy')
        self.wrap(cp,'collect','policy','policy')
        self.wrap(op,'_prefill','prefill',only=lambda *a,**k:self.phase=='policy')
        self.wrap(self.engine.model,'forward','prefill',only=lambda *a,**k:self.phase=='policy')
        self.wrap(old.answers,'greedy','reader','reader')
        self.wrap(cur,'greedy','reader','reader')
        self.wrap(cp,'backward','replay','replay')
        self.wrap(op,'log_probs','replay_forward','replay')
        self.wrap(cur.Frames,'take','take',cpu=True)
        self.wrap(cur.Frames,'merge','merge',cpu=True)
        self.wrap(cur.Frames,'_images','png',cpu=True)
        self.wrap(video.inputs,'_check_pixels','pixelcheck',cpu=True)
        self.wrap(video.Video,'_pixels','pixels',cpu=True,only=lambda *a,**k:self.current=='C')
        self.wrap(self.engine.model.model.visual,'forward',lambda:'vision_'+self.phase)
        def video_input(module,args,kwargs):
            self.vis.append([self.phase,int(args[0].shape[0]//4)])
        self.engine.model.model.visual.register_forward_pre_hook(video_input,with_kwargs=True)
        def lm_input(module,args,kwargs):
            if self.phase=='policy':
                z=kwargs.get('input_ids')
                self.count['ar_calls' if z is not None else 'prompt_calls']+=1
        self.engine.model.model.language_model.register_forward_pre_hook(lm_input,with_kwargs=True)
    def run(self,arm,record,sample,gt):
        self.current=arm
        m=self.engine
        ep=record['epoch']
        ckpt=vc.BASE if ep==1 else (cc.RUN if arm=='C' else vc.RUN)/'adapters'/arm/f'epoch_{ep-1}'/'adapter_model.safetensors'
        m.reset(ckpt)
        self.t.clear();self.vis.clear();self.count.clear()
        torch.cuda.reset_peak_memory_stats()
        start=old.sync()
        if arm=='C':
            r=cur.Model.group(m,sample,'C','train',ep,record['seed'],gt)
        else:
            v=old.Model.prepare(m,sample)
            r=old.Model.group(m,v,arm,record['seed'],gt if arm=='B' else None)
        dt=old.sync()-start
        t=self.t
        assert t['reader'] and t['prefill'] and t['vision_policy'] and t['vision_reader']
        comp=dict(preprocess=dt-r['seconds']+(r['timing']['preparation']+t['take'] if arm=='C' else r['timing']['setup']+r['timing']['packing']),
            vision=sum(t['vision_'+name] for name in ('policy','reader','replay')),
            prefill=t['prefill']-t['vision_policy'],decode=r['timing']['policy']-t['take']-t['prefill'],
            reader=r['timing']['reader' if arm=='C' else 'answer']-t['vision_reader'],
            grpo=r['timing']['backward']-t['vision_replay'])
        comp['other']=dt-sum(comp.values())
        def identity(g):
            return [(rr['context_sha256'] if arm=='C' else rr['request']['ids'],
                     rr['merged_input']['input_hash'] if arm=='C' else rr['observation']['input_hash'],rr['final']['ids']) for rr in g['rollouts']]
        assert identity(r)==identity(record) and r['tied']==record['tied'] and r['rewards']==record['rewards']
        assert abs(r['loss']-record['loss'])<1e-5
        out=dict(at=stamp(),arm=arm,key=sample['sample_key'],seed=r['seed'],epoch=ep,checkpoint=sha(ckpt),seconds=dt,
              timing=r['timing'],components=comp,subtimers=dict(t),counts=dict(self.count),vision_calls=list(self.vis),
              peak_gib=torch.cuda.max_memory_allocated()/2**30,tied=r['tied'],verified=True,train_seconds=record['seconds'])
        print(json.dumps(out),flush=True)
        return out

def main():
    install()
    free,total=torch.cuda.mem_get_info()
    assert free>53*2**30,free
    torch.cuda.set_per_process_memory_fraction(46*2**30/total)
    cfg=read(cc.META/'run.json')
    assert cc.signature()==cfg['code']
    for k,v in read(vc.RUN/'training/A/complete.json')['code'].items():
        if k!='core.py':assert sha(vc.MOD/k)==v
    data={s['sample_key']:s for s in read(vc.MANIFEST)['train']}
    # Warm up only the loaders and kernels, then replay step 65 from the committed epoch 1 weights.
    model=cur.Model()
    model.pack_pool=ThreadPoolExecutor(max_workers=4)
    class Both(cur.Model):
        def baseline(self,vid,*a,**kw):
            return (cur.Model if isinstance(vid,cur.Frames) else old.Model).baseline(self,vid,*a,**kw)
    model.__class__=Both
    prof=Measure(model)
    prof.attach()
    records=[]
    todo=[(1,1,'A'),(1,1,'C')]+[(65,i,a) for i,arms in enumerate(('ABC','BCA','CAB')) for a in arms]
    for step,i,a in todo:
        key=read(vc.ORDER)['epochs'][1 if step==65 else 0][i]
        s=data[key]
        cpath=cc.group_path('train','C',2 if step==65 else 1,key)
        cfg=read(cc.META/'progress.json')
        print('live stage',cfg['event'],cfg.get('epoch'),cfg.get('done'),flush=True)
        if a=='C':
            orig=read(cpath)
            assert orig['peak_gib']<44
            assert all((cc.RUN/'cache/grounder'/key/(k+'.json')).exists() for k in 'BU')
            assert all((cc.RUN/'media'/key/f'{j:06d}.png').exists() for rr in orig['rollouts'] for j in rr['merged_input']['frame_ids'])
        else:
            orig=read(vc.RUN/'training'/a/'steps'/f'{step:04d}.json')['groups'][i]
            assert (vc.RUN/'cache/grounder'/key/'B.json').exists()
        assert orig['sample_key']==key
        gt=None if a=='A' else vc.allowed_labels('train')[key]
        video._load(s)
        d=vc.RUN/'cache/pixels'/key
        video._checked(d/'extra.npy',read(d/'extra.json')['sha256'])
        if a=='C':
            base=read(COM/'pixels'/key/'layout.json')['data']['rgb_sha']
            hashes={**base,**read(d/'extra.json')['rgb_sha']}
            for path in (cc.RUN/'media'/key).glob('*.png'):
                st=path.stat()
                cf._verify_png(path,st.st_size,st.st_mtime_ns,st.st_ino,hashes[str(int(path.stem))])
        r=prof.run(a,orig,s,gt)
        if step==65:
            records.append(r)
            save(OUT/'replay.json',dict(records=records,complete=len(records)==9,code_sha=sha(Path(__file__))))
        model.model.zero_grad(set_to_none=True)
        torch.cuda.empty_cache()
if __name__=='__main__':main()
