"""The model never receives an annotation. Score the complete dialogue afterwards."""
import math
import torch
import baseline_core,decoding
from voi.engine import Model as Switch, sync
from voi.answers import pack,gpu,tiou,advantages
from .core import RUN,COM,read,save,digest,stage
from .vision import Frames,FeatureBank
from . import policy
from image_reasoning.engine import Model as Original,score

def brief(meta):
    return {k:meta[k] for k in ('frame_ids','source_pts','centers','time_strings','images','hw','added',
            'input_hash','input_tokens','visual_tokens','frames','new_frames','grid','temporal_patch_size') if k in meta}

@torch.inference_mode()
def greedy(engine,items,limit=64):
    # Original 64-token greedy VTG decoder, without confidence feedback.
    x=pack(engine,items) if len(items)>1 else gpu(items[0])
    batch,n=x['input_ids'].shape
    mask=x['attention_mask']
    o=engine.model(**x,use_cache=True,logits_to_keep=1)
    ends=torch.tensor(engine.eos,device='cuda')
    finished=torch.zeros(batch,dtype=torch.bool,device='cuda')
    ids=[]
    for j in range(limit):
        t=o.logits[:,-1].argmax(-1)
        ids.append(t)
        finished|=(t[:,None]==ends).any(-1)
        if j==limit-1 or bool(finished.all()):break
        mask=torch.cat((mask,mask.new_ones(batch,1)),1)
        o=engine.model(input_ids=t[:,None],attention_mask=mask,past_key_values=o.past_key_values,
               cache_position=torch.tensor([n+j],device='cuda'),use_cache=True,logits_to_keep=1)
    outputs=[]
    for seq in torch.stack(ids,1).tolist():
        seq=seq[:next((j+1 for j,i in enumerate(seq) if i in engine.eos),len(seq))]
        text=engine.tok.decode(seq,skip_special_tokens=True,clean_up_tokenization_spaces=False)
        outputs.append(dict(ids=seq,answer=text,**decoding.parsed(text,seq[-1] in engine.eos)))
    return outputs

def with_ids(cpu,seq):
    ids=torch.tensor([seq])
    return dict(cpu,input_ids=ids,attention_mask=torch.ones_like(ids))

def isolated(tok,x,task,arm):
    # No parent chat, original question, absolute times or previous observations.
    seq=x['input_ids'][0].tolist()
    start=tok.convert_tokens_to_ids('<|vision_start|>')
    end=tok.convert_tokens_to_ids('<|vision_end|>')
    spans=[]
    for i,v in enumerate(seq):
        if v==start:spans+=seq[i:seq.index(end,i)+1]
    prompt=policy.PROMPTS[arm][0]+task
    ids=tok.encode(policy.USER.lstrip(),add_special_tokens=False)+spans+tok.encode(prompt+policy.ANSWER,add_special_tokens=False)
    return with_ids(x,ids),prompt

def final_context(tok,cpu,rounds):
    seq=cpu['input_ids'][0].tolist()
    end=tok.convert_tokens_to_ids(policy.END)
    cut=len(seq)-1-seq[::-1].index(end)
    lines=['','Additional visual evidence:']
    for r in rounds:
        times=', '.join(f'{v:.6f}' for v in r['observation']['source_pts'])
        lines.extend([f"Requested time: {r['requested']} seconds. Observed frame times (seconds): {times}",
                      r['task_label']+' '+r['task'], 'Answer: '+r['answer']])
    lines.append("Use the video and the evidence above to answer the original localization question in the requested format only.")
    text='\n'.join(lines)
    return with_ids(cpu,seq[:cut]+tok.encode(text,add_special_tokens=False)+seq[cut:]),text

class Model(Original):
    def __init__(self):
        super().__init__()
        self.bank=FeatureBank(self.model)

    @torch.no_grad()
    def frozen(self,items,limit):
        with self.grounder():
            assert self.off and not any(p.requires_grad for p in self.model.parameters())
            return greedy(self.engine,items,limit)

    def initial_answer(self,vid,x,meta,live):
        path=RUN/'cache/grounder'/(vid.sample['sample_key']+'.json')
        if path.exists() and not live:
            old=read(path)
            assert old['input_hash']==meta['input_hash'] and old['sha256']==digest(old['answer'])
            return old['answer'],True
        result=self.frozen([x],64)[0]
        if live:
            old=read(COM/'responses/Base'/vid.sample['sample_key']/'B.json')['response']
            assert old['input_hash']==meta['input_hash'] and result['ids']==old['ids']
        else:save(path,dict(answer=result,sha256=digest(result),input_hash=meta['input_hash']))
        return result,False

    def act(self,vid,x,initial,arm,seed,greedy_eval,smoke):
        tok=self.engine.tok
        field='question' if arm=='A' else 'hypothesis'
        traces=[policy.Trace(x,initial,tok) for _ in range(1 if greedy_eval else 4)]
        chat=policy.Dialogue(self.engine,traces,seed,greedy_eval)
        rows=[dict(rounds=[]) for _ in traces]
        times=dict(policy=0.,frames=0.,reasoner=0.)
        for turn in (1,2,3):
            now=sync()
            assert not self.off and all(getattr(l,k) is a for l,k,a in self.modules)
            tasks=chat.ask(field,turn,vid.plan['D'])
            stamps=chat.ask('timestamp',turn,vid.plan['D'])
            ts=sync()
            times['policy']+=ts-now
            chunks=[];questions=[]
            for row,q,s in zip(rows,tasks,stamps):
                req=policy.seconds(s['text'])
                extra,m=vid.take(req,[v['observation'] for v in row['rounds']])
                iso,prompt=isolated(tok,extra,q['text'],arm)
                chunks.append(extra);questions.append(iso)
                row['rounds'].append(dict(turn=turn,task=q['text'],task_label=q['header'],timestamp_raw=s['text'],
                     requested=req,observation=m,policy_tokens=len(q['ids'])+len(s['ids']),
                     policy_truncated=q['truncated'] or s['truncated'],reasoner_prompt=prompt,
                     reasoner_input_ids=iso['input_ids'][0].tolist()))
            self.bank.prime(chunks)
            te=sync()
            times['frames']+=te-ts
            answers=self.frozen(questions,48)
            for r,t,a,c in zip(rows,traces,answers,chunks):
                h=r['rounds'][-1]
                h.update(answer=a['answer'],answer_ids=a['ids'],answer_tokens=len(a['ids']),answer_truncated=not a['eos'],
                         verdict=policy.verdict(a['answer']) if arm=='B' else '')
                t.observe(c,h['task_label']+' '+h['task'],h['answer'])
                h['environment_span']=t.observed[-1]
            times['reasoner']+=sync()-te
        del chat
        finals=[]
        for r,t in zip(rows,traces):
            ix,lp=t.spans()
            assert all(not any(a<=i<b for i in ix) for a,b in t.observed)
            r.update(actions=t.actions,policy_tokens=len(ix),context_ids=t.ids,context_sha256=digest(t.ids),
                     action_ranges=[[a['start'],a['start']+len(a['ids'])] for a in t.actions])
            merged,meta=vid.merge([m['observation'] for m in r['rounds']])
            full,history=final_context(tok,merged,r['rounds'])
            r.update(merged_input=meta,reader_history=history,reader_input_ids=full['input_ids'][0].tolist())
            finals.append(full)
            if smoke:r['audit']=t.audit(self.model)
        return rows,traces,finals,times

    def group(self,sample,arm,split,epoch,seed,gt,smoke=False):
        start=sync()
        torch.cuda.reset_peak_memory_stats()
        train=split=='train'
        vid=Frames(sample,self.engine.proc,RUN)
        cpu,im=vid.initial()
        x=self.bank.start(vid,cpu,im)
        t1=sync()
        initial,cached=self.initial_answer(vid,x,im,smoke)
        t2=sync()
        rows,traces,finals,times=self.act(vid,x,initial,arm,seed,not train,smoke)
        t3=sync()
        answers=self.frozen(finals,64)
        t4=sync()
        # First use of the annotation, once the trajectories and final answers exist.
        score(initial,gt)
        rewards=[]
        for r,answer in zip(rows,answers):
            r['final']=answer
            rewards.append(score(answer,gt))
        adv=advantages(rewards)
        tied=min(rewards)==max(rewards)
        if tied:assert not any(adv)
        loss=0.
        if train and (not tied or smoke):
            assert not self.off and torch.is_grad_enabled()
            loss=policy.backward(self.model,traces,rows,adv,smoke)
        t5=sync()
        times.update(preparation=t1-start,initial=t2-t1,reader=t4-t3,backward=t5-t4,
                     merge=t3-t2-sum(times.values()))
        if smoke:
            rows[0]['feature_rel_error']=self.bank.verify(finals[0],rows[0]['merged_input'])
            from image_reasoning.frames import Frames as Reference
            ref=Reference(sample,self.engine.proc,RUN)
            prev=[]
            for v in rows[0]['rounds']:
                _,m=ref.take(v['requested'],prev)
                assert m['frame_ids']==v['observation']['frame_ids']
                prev.append(m)
            refx,refmeta=ref.merge(prev)
            f,_=final_context(self.engine.tok,refx,rows[0]['rounds'])
            assert torch.equal(f['input_ids'],finals[0]['input_ids'])
            assert refmeta['source_pts']==rows[0]['merged_input']['source_pts']
        return dict(sample_key=sample['sample_key'],video_id=sample['video_id'],query=sample['query'],
             duration=sample['D'],source_fps=sample['source_fps'],gt=gt,arm=arm,split=split,epoch=epoch,
             seed=seed,initial=initial,initial_input=brief(im),initial_input_ids=x['input_ids'][0].tolist(),
             initial_cached=cached,rollouts=rows,rewards=rewards,advantages=adv,tied=tied,loss=loss,
             seconds=t5-start,peak_gib=torch.cuda.max_memory_allocated()/2**30,timing=times,
             budgets=list(vid.budgets),visual_cache=self.bank.stats)
