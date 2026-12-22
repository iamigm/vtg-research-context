"""The model never receives an annotation. Score the complete dialogue afterwards."""
import math
import torch
import baseline_core,decoding
from voi.engine import Model as Switch, sync
from voi.answers import pack,gpu,tiou,advantages
from .core import RUN,COM,read,save,digest,stage
from .frames import Frames
from . import policy

def brief(meta):
    return {k:meta[k] for k in ('frame_ids','source_pts','centers','time_strings','images','hw','added',
            'input_hash','input_tokens','visual_tokens','frames','new_frames','grid','temporal_patch_size') if k in meta}

@torch.inference_mode()
def greedy(engine,items):
    # Original 64-token greedy VTG decoder, without confidence feedback.
    x=pack(engine,items) if len(items)>1 else gpu(items[0])
    batch,n=x['input_ids'].shape
    mask=x['attention_mask']
    o=engine.model(**x,use_cache=True,logits_to_keep=1)
    ends=torch.tensor(engine.eos,device='cuda')
    finished=torch.zeros(batch,dtype=torch.bool,device='cuda')
    ids=[]
    for j in range(64):
        t=o.logits[:,-1].argmax(-1)
        ids.append(t)
        finished|=(t[:,None]==ends).any(-1)
        if j==63 or bool(finished.all()):break
        mask=torch.cat((mask,mask.new_ones(batch,1)),1)
        o=engine.model(input_ids=t[:,None],attention_mask=mask,past_key_values=o.past_key_values,
               cache_position=torch.tensor([n+j],device='cuda'),use_cache=True,logits_to_keep=1)
    outputs=[]
    for seq in torch.stack(ids,1).tolist():
        seq=seq[:next((j+1 for j,i in enumerate(seq) if i in engine.eos),len(seq))]
        text=engine.tok.decode(seq,skip_special_tokens=True,clean_up_tokenization_spaces=False)
        outputs.append(dict(ids=seq,answer=text,**decoding.parsed(text,seq[-1] in engine.eos)))
    return outputs

def reader_input(tok,merged,initial,row):
    """Keep Video → Query and insert the complete history before the user's end token."""
    ids=merged['input_ids'][0].tolist()
    lines=['\nObservation history (check against the video):','Initial prediction: '+initial['answer']]
    for j,r in enumerate(row['rounds'],1):
        lines.append(f'Round {j}')
        for a in row['actions']:
            if a['turn']!=j:continue
            lines.append(a['field'].replace('_',' ').capitalize()+': '+a['text'])
            if a['field'] in ('timestamp','retry') and policy.timestamp(a['text']) is not None:
                lines.append('Additional frames at (seconds): '+', '.join(f'{p:.6f}' for p in r['observation']['source_pts']))
    lines.append("Using the original query and all observed frames, give your final answer only in the requested format: The event happens in <start time> - <end time> seconds.")
    text='\n'.join(lines)
    end=tok.convert_tokens_to_ids(policy.END)
    cut=len(ids)-1-ids[::-1].index(end)
    seq=ids[:cut]+tok.encode(text,add_special_tokens=False)+ids[cut:]
    x=torch.tensor([seq])
    row.update(reader_history=text,reader_input_ids=seq,images_only_input_sha256=digest(ids))
    assert all(a['text'] in text for a in row['actions'])
    return dict(merged,input_ids=x,attention_mask=torch.ones_like(x))

def score(row,gt):
    row['iou']=tiou(row,gt)
    assert math.isfinite(row['iou']) and 0<=row['iou']<=1
    return row['iou']

class Model(Switch):
    def __init__(self):
        # Reuse switching and exact saved initial adapter; keep all logging here.
        self.engine=decoding.load()
        torch.set_num_threads(1)
        self.model=self.engine.model
        self.params=baseline_core.install(self.model)
        self.model.eval()
        self.modules=[(layer.self_attn,k,getattr(layer.self_attn,k)) for layer in self.model.model.language_model.layers for k in ('q_proj','v_proj')]
        self.off=False
        self.reset()
        assert self.model.dtype==torch.bfloat16
        assert self.model.model.language_model.config._attn_implementation=='flash_attention_2'
        assert len(self.params)==144
        stage('model ready',gpu=torch.cuda.get_device_name(0),parameters=sum(p.numel() for p in self.params.values()))

    def reader(self,items):
        with self.grounder():
            assert self.off and not any(p.requires_grad for p in self.model.parameters())
            return greedy(self.engine,items)

    def baseline(self,vid,cond,live=False):
        cpu,meta=vid.initial() if cond=='B' else vid.uniform()
        path=RUN/'cache/grounder'/vid.sample['sample_key']/(cond+'.json')
        if path.exists() and not live:
            stored=read(path)
            assert stored['input_hash']==meta['input_hash'] and stored['sha256']==digest(stored['answer'])
            return stored['answer'],brief(meta),0.
        t=sync()
        row=self.reader([cpu])[0]
        seconds=sync()-t
        row.update(seconds=seconds)
        if not live:save(path,dict(answer=row,sha256=digest(row),input_hash=meta['input_hash']))
        else:
            previous=read(COM/'responses/Base'/vid.sample['sample_key']/(cond+'.json'))['response']
            assert previous['input_hash']==meta['input_hash'] and row['ids']==previous['ids'],(cond,previous['answer'],row['answer'])
        return row,brief(meta),seconds

    def group(self,sample,arm,split,epoch,seed,gt,smoke=False):
        t=sync()
        torch.cuda.reset_peak_memory_stats()
        train=split=='train'
        vid=Frames(sample,self.engine.proc,RUN)
        initial,im,sa=self.baseline(vid,'B',smoke)
        uniform,um,sb=self.baseline(vid,'U',smoke)
        t1=sync()
        assert not self.off
        rows,traces=policy.collect(self.engine,vid,initial,arm,seed,not train)
        t2=sync()
        inputs=[];bare=[]
        for row,trace in zip(rows,traces):
            previous=[r['observation'] for r in row['rounds']]
            merged,meta=vid.merge(previous)
            row['merged_input']=brief(meta)
            assert len(set(meta['frame_ids']))==vid.plan['Ntotal']
            inputs.append(reader_input(self.engine.tok,merged,initial,row))
            bare.append(merged)
            if smoke:row['audit']=trace.audit(self.model)
        t3=sync()
        outputs=self.reader(inputs)
        ablate=(split=='test' or smoke) and arm in ('D','E')
        alt=self.reader(bare) if ablate else None
        t4=sync()
        rewards=[]
        # This is the first use of gt. It is never part of any model call.
        score(initial,gt);score(uniform,gt)
        for i,(r,final) in enumerate(zip(rows,outputs)):
            r['final']=final
            rewards.append(score(final,gt))
            if ablate:
                r['images_only']=alt[i]
                score(alt[i],gt)
            for a in r['rounds']:score(a['prediction'],gt)
        adv=advantages(rewards)
        tied=min(rewards)==max(rewards)
        if tied:assert not any(adv)
        loss=0.
        if train and (not tied or smoke):
            for row,tr,a in zip(rows,traces,adv):
                row['gradient_replay']=policy.backward(self.model,tr,a,probe=smoke and tr is traces[0])
                loss+=row['gradient_replay']['loss']/4
        t5=sync()
        return dict(sample_key=sample['sample_key'],video_id=sample['video_id'],query=sample['query'],
             duration=sample['D'],source_fps=sample['source_fps'],gt=gt,arm=arm,split=split,epoch=epoch,
             seed=seed,initial=initial,uniform=uniform,initial_input=im,uniform_input=um,
             rollouts=rows,rewards=rewards,advantages=adv,tied=tied,loss=loss,seconds=t5-t,
             peak_gib=torch.cuda.max_memory_allocated()/2**30,
             timing=dict(baselines=sa+sb,preparation=t1-t-sa-sb+t3-t2,policy=t2-t1,
                         reader=t4-t3,backward=t5-t4),budgets=list(vid.budgets))

