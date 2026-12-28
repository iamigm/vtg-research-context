"""On-policy Free Single/Grid. No labels inside collect. One append-only history per trajectory."""
from concurrent.futures import ThreadPoolExecutor
import time,torch
from PIL import Image
import baseline_core,decoding
from voi.engine import Model as Switch, sync
from voi.answers import advantages
from image_reasoning.engine import brief,score
from image_reasoning_frozen.engine import greedy
from .core import RUN,stage,digest
from .features import prepare,FeatureBank,Images
from .vision import ObservationPool,verify_observation
from . import policy as p,qa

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
        assert self.model.dtype==torch.bfloat16 and len(self.params)==144
        assert self.model.model.language_model.config._attn_implementation=='flash_attention_2'
        assert {id(x) for x in self.params.values()}=={id(x) for x in self.model.parameters() if x.requires_grad}
        self.bank=FeatureBank(self.model)
        self.images=Images(self.model)
        self.pool=ObservationPool(self.engine.proc,workers=6)
        self.cpu=ThreadPoolExecutor(max_workers=4,thread_name_prefix='initial-video')
        self.pending={}
        stage('model ready',gpu=torch.cuda.get_device_name(0),parameters=sum(p.numel() for p in self.params.values()))
    def prefetch(self,samples):
        for s in samples:
            k=s['sample_key']
            if k not in self.pending:self.pending[k]=self.cpu.submit(prepare,s,self.engine.proc)
    def close(self):
        self.pool.close()
        self.cpu.shutdown()
    @torch.no_grad()
    def collect(self,arm,vids,xs,initials,seeds,g,probe):
        # No GT, scores, answers from other trajectories, or external reader calls.
        tok=self.engine.tok
        ts=[p.Trace(x,a,tok) for x,a in zip(xs,initials) for _ in range(g)]
        on=p.Stream(self,ts,True,g,probe)
        off=p.Stream(self,ts,False,g,probe)
        with self.grounder():
            off.prefill(g)
            off.base_width=off.mask.shape[1];off.base_next=off.next.clone()
        rs=[dict(rounds=[]) for _ in ts]
        times=dict(policy=0.,images=0.,answer=0.,final=0.)
        def prompt(field,j,strings):
            assert not self.off and all(getattr(m,k) is a for m,k,a in self.modules)
            return on.generate(field,j,strings,seeds)
        for j in (1,2,3):
            tic=time.perf_counter()
            questions=prompt('question',j,[p.QUESTION]*len(vids))
            stamps=prompt('timestamp',j,[p.TIMESTAMP.format(duration=v.plan['D']) for v in vids])
            assert on.cache is not off.cache
            ti=time.perf_counter();times['policy']+=ti-tic
            jobs=[self.pool.submit(vids[i//g].sample,vids[i//g].plan,p.timestamp(a['text']),arm) for i,a in enumerate(stamps)]
            items=[job.result() for job in jobs]
            chunks=self.images.encode(items)
            if probe:
                rel=self.images.verify(chunks[0],items[0][1])
                for i,(meta,_) in enumerate(items):
                    with Image.open(RUN/meta['image']) as im:
                        assert verify_observation(meta,vids[i//g].plan,im.convert('RGB'))
                    rs[i].setdefault('feature_checks',[]).append(rel if not i else None)
            ta=time.perf_counter();times['images']+=ta-ti
            answer_prompt=p.LAYOUT[arm]+'\n'+p.IMAGE_ANSWER
            with self.grounder():
                replies=off.generate('answer',j,[answer_prompt]*len(vids),seeds,chunks)
            times['answer']+=time.perf_counter()-ta
            for r,q,s,a,(meta,_) in zip(rs,questions,stamps,replies,items):
                r['rounds'].append(dict(turn=j,task=q['text'],question_prompt=q['prompt'],timestamp_prompt=s['prompt'],
                    timestamp_raw=s['text'],requested=meta['seconds'],observation=meta,
                    policy_tokens=len(q['ids'])+len(s['ids']),policy_truncated=q['truncated'] or s['truncated'],
                    answer_prompt=answer_prompt,answer=a['text'],answer_ids=a['ids'],answer_start=a['start'],
                    answer_tokens=len(a['ids']),answer_truncated=a['truncated']))
        del on.cache
        tic=time.perf_counter()
        with self.grounder():
            finals=off.generate('final',4,[p.FINAL.format(query=v.sample['query']) for v in vids],seeds)
        times['final']=time.perf_counter()-tic
        for t,r,final in zip(ts,rs,finals):
            ix,_=t.spans()
            assert len(t.chunks)==4 and len(t.messages)==10 and len(t.actions)==6
            assert [a['field'] for a in t.messages]==['question','timestamp','answer']*3+['final']
            r.update(actions=t.actions,policy_tokens=len(ix),context_ids=t.ids,context_sha256=digest(t.ids),
                action_ranges=[[a['start'],a['start']+len(a['ids'])] for a in t.actions],image_spans=t.image_spans,
                final_prompt=final['prompt'],final_start=final['start'],final=p.parse_prediction(final))
            if probe:r['audit']=dict(on=on.checks,off=off.checks,distinct_kv=True,turn_starts=t.turn_starts)
        return rs,ts,off,times
    def _batch(self,requests,train):
        assert requests and torch.is_grad_enabled()==train
        probe=any(r.get('smoke') for r in requests)
        start=sync()
        torch.cuda.reset_peak_memory_stats()
        g=4 if train else 1
        n=len(requests)
        arm=requests[0]['arm']
        assert all(r['arm']==arm and (r['split']=='train')==train for r in requests)
        self.images.clear()
        self.prefetch([r['sample'] for r in requests])
        vids=[];xs=[];metas=[];initials=[]
        for i,r in enumerate(requests):
            s=r['sample'];a=r['initial']
            vid,cpu,m,prepared=self.pending.pop(s['sample_key']).result()
            assert a['video_id']==s['video_id'] and a['query']==s['query']
            assert a['input_hash']==m['input_hash'] and a['frame_ids']==m['frame_ids']
            x=self.bank.start(vid,cpu,m,slot=i,prepared=prepared)
            initial={k:a[k] for k in ('ids','answer','interval','eos','clock','failure')}
            if probe:
                with self.grounder():
                    actual=greedy(self.engine,[x],64)[0]
                    assert actual['ids']==a['ids'] and actual['interval']==a['interval'],(actual,a)
                initial['cache_verified']=True
                initial['visual_relative_error']=self.bank.verify(x,m)
            vids.append(vid);xs.append(x);metas.append(brief(m));initials.append(initial)
        t1=sync()
        rows,ts,off,times=self.collect(arm,vids,xs,initials,[r['seed'] for r in requests],g,probe)
        times['prefill']=sync()-t1-sum(times.values())
        times['preparation']=t1-start
        groups=[]
        for i,(req,meta,ini,x) in enumerate(zip(requests,metas,initials,xs)):
            sample=req['sample'];gt=req['gt'];part=slice(i*g,(i+1)*g);rs=rows[part]
            score(ini,gt)
            rewards=[score(row['final'],gt) for row in rs]
            tied=min(rewards)==max(rewards)
            adv=advantages(rewards) if not tied else [0.]*g
            turn=req['qa_turn'] if train else None
            bonus=[];qsec=0.
            if train:
                tick=time.perf_counter()
                for row in rs:row['_initial_frames']=meta['frame_ids']
                with self.grounder():
                    bonus=qa.score(self.engine,ts[part],rs,turn,arm,sample['query'],gt,off,i*g,probe)
                for row,a,b in zip(rs,adv,bonus):
                    row.pop('_initial_frames')
                    p.assign(row,a,turn,b)
                qsec=time.perf_counter()-tick
            timing={k:v/n for k,v in times.items()}
            timing.update(qa=qsec,backward=0.)
            groups.append(dict(sample_key=sample['sample_key'],video_id=sample['video_id'],query=sample['query'],
                duration=sample['D'],source_fps=sample['source_fps'],gt=gt,arm=arm,split=req['split'],epoch=req['epoch'],
                seed=req['seed'],initial=ini,initial_input=meta,initial_input_ids=x['input_ids'][0].tolist(),
                initial_cached=True,rollouts=rs,rewards=rewards,advantages=adv,tied=tied,loss=0.,qa_rewards=bonus,qa_turn=turn,
                timing=timing,visual_cache=dict(self.bank.counters[i]),tokens=sum(len(z['final']['ids'])+
                    sum(a['policy_tokens']+a['answer_tokens'] for a in z['rounds']) for z in rs)))
        del off
        if train:
            for i,group in enumerate(groups):
                rs=group['rollouts']
                if probe or any(any(z['token_advantages']) for z in rs):
                    assert not self.off and torch.is_grad_enabled()
                    tick=time.perf_counter()
                    group['loss']=p.backward(self.model,ts[i*g:i*g+g],rs,probe)
                    group['timing']['backward']=time.perf_counter()-tick
        elapsed=sync()-start
        for group in groups:
            group.update(batch_queries=n,batch_seconds=elapsed,seconds=elapsed/n,wall_seconds=elapsed/n,
                    peak_gib=torch.cuda.max_memory_allocated()/2**30,peak_reserved_gib=torch.cuda.max_memory_reserved()/2**30,
                    batch_encoded_images=self.images.encoded,batch_reused_images=self.images.hits)
        return groups
    def train_batch(self,requests):return self._batch(requests,True)
    @torch.no_grad()
    def eval_batch(self,requests):return self._batch(requests,False)
