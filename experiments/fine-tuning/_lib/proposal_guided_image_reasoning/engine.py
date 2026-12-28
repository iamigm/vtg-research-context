"""One Qwen3-VL, a trainable observation policy and two stateless frozen roles."""
from concurrent.futures import ThreadPoolExecutor
import time,torch
import baseline_core,decoding
from voi.engine import Model as Switch, sync
from voi.answers import advantages
from image_reasoning.engine import brief,score
from image_reasoning_frozen.engine import greedy
from .core import RUN,stage,digest
from .vision import Frames,FeatureBank,cached

class Model(Switch):
    def __init__(self):
        self.engine=decoding.load()
        torch.set_num_threads(1)
        self.model=self.engine.model
        self.params=baseline_core.install(self.model)
        self.model.eval()
        self.modules=[(l.self_attn,k,getattr(l.self_attn,k)) for l in self.model.model.language_model.layers for k in ('q_proj','v_proj')]
        self.off=False
        self.reset()
        assert self.model.dtype==torch.bfloat16
        assert self.model.model.language_model.config._attn_implementation=='flash_attention_2'
        assert len(self.params)==144
        self.bank=FeatureBank(self.model)
        self.cpu=ThreadPoolExecutor(max_workers=4,thread_name_prefix='video-prepare')
        self.pending={}
        stage('model ready',gpu=torch.cuda.get_device_name(0),parameters=sum(p.numel() for p in self.params.values()))

    @torch.no_grad()
    def frozen(self,items,limit):
        with self.grounder():
            assert self.off and not any(p.requires_grad for p in self.model.parameters())
            return greedy(self.engine,items,limit)

    def _prepare(self,sample):
        vid=Frames(sample,self.engine.proc,RUN)
        x,m=vid.initial()
        return vid,x,m,cached(vid,x,m)

    def prefetch(self,samples):
        for s in samples:
            k=s['sample_key']
            if k not in self.pending:self.pending[k]=self.cpu.submit(self._prepare,s)

    def _act(self,requests,vids,initials,xs,train,smoke):
        from . import qa,policy
        tok=self.engine.tok
        size=4 if train else 1
        traces=[policy.Trace(x,initial,tok) for x,initial in zip(xs,initials) for _ in range(size)]
        chat=policy.Dialogue(self.engine,traces,[r['seed'] for r in requests],not train)
        rows=[dict(rounds=[]) for _ in traces]
        times=dict(policy=0.,frames=0.,reasoner=0.)
        for turn in (1,2,3):
            now=time.perf_counter()
            assert not self.off and all(getattr(l,k) is a for l,k,a in self.modules)
            prompts=[policy.question(v.sample['query'],ini,r.get('proposals',()) if turn==1 else ())
                     for v,ini,r in zip(vids,initials,requests)]
            tasks=chat.ask('question',turn,prompts)
            stamps=chat.ask('timestamp',turn,[policy.TIMESTAMP.format(duration=v.plan['D']) for v in vids])
            ts=time.perf_counter()
            times['policy']+=ts-now
            def one_video(index):
                vid=vids[index]
                results=[]
                for i in range(index*size,(index+1)*size):
                    row,q,s=rows[i],tasks[i],stamps[i]
                    req=policy.seconds(s['text'])
                    extra,m=vid.take(req,[h['observation'] for h in row['rounds']])
                    iso,prompt=qa.isolate(tok,extra,q['text'])
                    row['rounds'].append(dict(turn=turn,task=q['text'],task_label=q['header'],timestamp_raw=s['text'],
                        requested=req,observation=m,policy_tokens=len(q['ids'])+len(s['ids']),
                        policy_truncated=q['truncated'] or s['truncated'],reasoner_prompt=prompt,
                        reasoner_input_ids=iso['input_ids'][0].tolist()))
                    results.append((extra,iso))
                return results
            chunks,questions=zip(*(pair for batch in self.cpu.map(one_video,range(len(vids))) for pair in batch))
            self.bank.prime(chunks)
            te=time.perf_counter()
            times['frames']+=te-ts
            # The active policy KV object is private and is never given to frozen().
            saved_cache=chat.cache
            saved_len=saved_cache.get_seq_length()
            answers=self.frozen(questions,48)
            assert chat.cache is saved_cache and chat.cache.get_seq_length()==saved_len
            del saved_cache
            for r,t,a,c in zip(rows,traces,answers,chunks):
                h=r['rounds'][-1]
                h.update(answer=a['answer'],answer_ids=a['ids'],answer_tokens=len(a['ids']),
                         answer_truncated=not a['eos'],verdict='')
                t.observe(c,h['task_label']+' '+h['task'],h['answer'])
                h['environment_span']=t.observed[-1]
            times['reasoner']+=time.perf_counter()-te
        del chat
        finals=[]
        for i,(r,t) in enumerate(zip(rows,traces)):
            ix,_=t.spans()
            assert all(not any(a<=k<b for k in ix) for a,b in t.observed)
            r.update(actions=t.actions,policy_tokens=len(ix),context_ids=t.ids,context_sha256=digest(t.ids),
                     action_ranges=[[a['start'],a['start']+len(a['ids'])] for a in t.actions])
            merged,meta=vids[i//size].merge([m['observation'] for m in r['rounds']])
            full,history=qa.reader(tok,merged,r['rounds'])
            r.update(merged_input=meta,reader_history=history,reader_input_ids=full['input_ids'][0].tolist())
            if train:r['_merged_cpu']=merged
            finals.append(full)
            if smoke:r['audit']=t.audit(self.model)
        return rows,traces,finals,times

    def _batch(self,requests,train):
        from . import qa,policy
        assert requests and torch.is_grad_enabled()==train
        smoke=any(r.get('smoke',False) for r in requests)
        start=sync()
        torch.cuda.reset_peak_memory_stats()
        size=4 if train else 1
        nq=len(requests)
        keys=[r['sample']['sample_key'] for r in requests]
        assert len(set(keys))==nq
        for r in requests:
            assert r['arm'] in ('A','B') and (r['arm']=='B' or not r.get('proposals'))
            assert (r['split']=='train')==train
            if train:assert r['qa_turn'] in (1,2,3)
        self.prefetch([r['sample'] for r in requests])
        vids=[];xs=[];ims=[]
        for i,k in enumerate(keys):
            vid,cpu,im,prepared=self.pending.pop(k).result()
            x=self.bank.start(vid,cpu,im,slot=i,prepared=prepared)
            vids.append(vid);xs.append(x);ims.append(im)
        t1=time.perf_counter()
        initials=[]
        for i,r in enumerate(requests):
            # Accept no source annotations, proposal scores or auxiliary
            # metadata across this boundary, even for a Phase 1 record.
            init=r.get('initial')
            if init is None:init=self.frozen([xs[i]],64)[0]
            initial={k:init[k] for k in ('ids','answer','interval','failure','eos')}
            initial['clock']=init.get('clock',False)
            if smoke:
                raw=self.frozen([xs[i]],64)[0]
                assert initial['ids']==raw['ids'] and initial['interval']==raw['interval']
            initials.append(initial)
        t2=time.perf_counter()
        # Only public interval lists and sampling seeds cross the policy boundary.
        public=[dict(seed=r['seed'],proposals=r.get('proposals',())) for r in requests]
        rows,traces,finals,times=self._act(public,vids,initials,xs,train,smoke)
        t3=time.perf_counter()
        answers=self.frozen(finals,64)
        t4=time.perf_counter()
        times.update(preparation=t1-start,initial=t2-t1,reader=t4-t3,
                     merge=t3-t2-sum(times.values()),qa=0.,backward=0.)
        groups=[]
        # No annotations enter any generated prompt. CE is teacher-forced
        # strictly after all free generations, using only the chosen prefix.
        for i,(req,vid,im,x,initial) in enumerate(zip(requests,vids,ims,xs,initials)):
            sample=req['sample']
            gt=req['gt']
            part=slice(i*size,(i+1)*size)
            rs=rows[part]
            score(initial,gt)
            rewards=[]
            for r,answer in zip(rs,answers[part]):
                r['final']=answer
                rewards.append(score(answer,gt))
            adv=advantages(rewards)
            tied=min(rewards)==max(rewards)
            if tied:assert not any(adv)
            loss=0.
            qa_turn=req['qa_turn'] if train else None
            qa_rewards=[]
            qa_seconds=backward_seconds=0.
            if train:
                tic=time.perf_counter()
                with self.grounder():
                    assert self.off
                    qa_rewards=qa.score(self.engine,vid,rs,qa_turn,gt,smoke)
                qa_seconds=time.perf_counter()-tic
                for r,a,b in zip(rs,adv,qa_rewards):
                    del r['_merged_cpu']
                    policy.assign(r,a,qa_turn,b)
                if any(any(r['token_advantages']) for r in rs) or smoke:
                    assert not self.off and torch.is_grad_enabled()
                    tic=time.perf_counter()
                    loss=policy.backward(self.model,traces[part],rs,smoke)
                    backward_seconds=time.perf_counter()-tic
            if smoke:
                rs[0]['feature_rel_error']=self.bank.verify(finals[part.start],rs[0]['merged_input'])
                from image_reasoning.frames import Frames as Reference
                ref=Reference(sample,self.engine.proc,RUN)
                prev=[]
                for h in rs[0]['rounds']:
                    _,m=ref.take(h['requested'],prev)
                    assert m['frame_ids']==h['observation']['frame_ids']
                    prev.append(m)
                refx,meta=ref.merge(prev)
                full,_=qa.reader(self.engine.tok,refx,rs[0]['rounds'])
                assert torch.equal(full['input_ids'],finals[part.start]['input_ids'])
                assert meta['source_pts']==rs[0]['merged_input']['source_pts']
            timing={k:v/nq for k,v in times.items()}
            timing.update(qa=qa_seconds,backward=backward_seconds)
            groups.append(dict(sample_key=keys[i],video_id=sample['video_id'],query=sample['query'],
                duration=sample['D'],source_fps=sample['source_fps'],gt=gt,arm=req['arm'],split=req['split'],epoch=req['epoch'],
                seed=req['seed'],initial=initial,initial_input=brief(im),initial_input_ids=x['input_ids'][0].tolist(),
                initial_cached=req.get('initial') is not None,rollouts=rs,rewards=rewards,advantages=adv,tied=tied,loss=loss,
                qa_rewards=qa_rewards,qa_turn=qa_turn,proposals=list(req.get('proposals',())),
                timing=timing,budgets=list(vid.budgets),visual_cache=self.bank.counters[i]))
        elapsed=sync()-start
        for g in groups:
            g.update(batch_queries=nq,batch_seconds=elapsed,seconds=elapsed/nq,wall_seconds=elapsed/nq,
                     peak_gib=torch.cuda.max_memory_allocated()/2**30,
                     peak_reserved_gib=torch.cuda.max_memory_reserved()/2**30)
        return groups

    def train_batch(self,requests):
        return self._batch(requests,True)

    @torch.no_grad()
    def eval_batch(self,requests):
        return self._batch(requests,False)

    def group(self,sample,arm,split,epoch,seed,gt,smoke=False,*,proposals=(),qa_turn=None,initial=None):
        requests=[dict(sample=sample,arm=arm,split=split,epoch=epoch,seed=seed,gt=gt,smoke=smoke,
                       proposals=proposals,qa_turn=qa_turn,initial=initial)]
        return (self.train_batch if split=='train' else self.eval_batch)(requests)[0]

