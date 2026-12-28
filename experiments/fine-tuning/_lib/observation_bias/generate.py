"""No labels, adapters or optimizer. Only the detached worker writes to this run."""
from .common import *
from .intervene import Trace, windows
from voi import video, answers, policy
import numpy as np
import torch, decoding, inputs
import traceback

def now():
    torch.cuda.synchronize()
    return time.perf_counter()

@torch.inference_mode()
def unmasked(e,x,k,width):
    # Same multimodal RoPE and cache as the existing decoder, full-vocabulary argmax.
    n=x['input_ids'].shape[1]
    out=e.model.model(**x,use_cache=True,return_dict=True)
    delta,cache=out.rope_deltas,out.past_key_values
    h=out.last_hidden_state[:,-1]
    limit=max(64,2*k*(width+1))
    pos=torch.arange(n,n+limit,device=h.device)
    seq=[]; top=[]; stop='limit'
    for j in range(limit):
        z=e.model.lm_head(h).float()
        vals,ids=z.topk(5)
        top.append((vals,ids))
        t=z.argmax(-1)
        seq.append(int(t.item()))
        if seq[-1] in e.eos:
            stop='eos';break
        h=policy._continuation(e.model,t[:,None],cache,pos[j:j+1],delta)[:,-1]
    raw=e.tok.decode(seq,skip_special_tokens=False,clean_up_tokenization_spaces=False)
    text=e.tok.decode(seq[:-1] if stop=='eos' else seq,skip_special_tokens=False,clean_up_tokenization_spaces=False)
    return text,seq,dict(stop=stop,raw_with_special_tokens=raw,limit=limit,
        top_ids=torch.cat([a[1] for a in top]).tolist(),top_logits=torch.cat([a[0] for a in top]).tolist())

def request(plan,k,q,tok):
    assert tok.decode(q['ids'],clean_up_tokenization_spaces=False)==q['text']
    row=record(plan,k,q['text'],q['ids'],digit_logits=q['digit_logits'],token_logp=q['token_logp'],logp=q['logp'])
    assert not row['error'] and row['parsed_ticks']==q['ticks']
    return row

def ground(e,cpu):
    return answers.greedy(e,[cpu])[0]

@torch.inference_mode()
def measure(e,s,index,smoke):
    key=s['sample_key']
    start=now()
    torch.cuda.reset_peak_memory_stats()
    vid=video.prepare(s,e.proc,PRE/'cache/pixels')
    p=vid.plan;K=p['K'];D=p['D']
    c,b=vid.initial()
    ref=initial(s)
    assert b['input_hash']==ref['input_hash'] and K==(p['N0']+2)//4
    initial_row=ref['answer']
    if smoke:
        fresh=ground(e,c)
        assert fresh['ids']==initial_row['ids']
    prior=read(PRE/'predictions/val/A/epoch_1'/(key+'.json'))['policy_input']
    data=dict(sample_key=key,video_id=s['video_id'],query=s['query'],D=D,K=K,N=p['N0'],
        source_fps=p['source_fps'],hw=p['hw'],initial=initial_row,initial_input_hash=ref['input_hash'],
        initial_frame_ids=b['frame_ids'],initial_pts=b['source_pts'],initial_time_strings=b['time_strings'],
        initial_visual_tokens=b['visual_tokens'],initial_prompt=vid._video['prompt'],prompts={},conditions={},finals={},
        smoke=smoke,checks={},seconds={})
    rows=data['conditions']; arrays={};seed=42+index;data['seed']=seed
    for name,k in [('1',1),('3',3),('5',5),('15',15),('K',K)]:
        label='real_'+name
        t=now()
        template=video.POLICY_TEMPLATE.replace('{K}',str(k))
        cpu,m=vid.policy(initial_row['answer'],prompt=template)
        assert k==K or m['request_prompt'].count(str(k))>=2
        if name=='K':
            unmodified,actual=vid.policy(initial_row['answer'])
            assert m==actual and all(m[f]==prior[f] for f in ('input_hash','request_prompt','frame_ids','time_strings','width','max_tick','K'))
            data['checks']['prompt_hash']=m['input_hash']
        data['prompts'][name]=dict(k=k,request_prompt=m['request_prompt'],input_hash=m['input_hash'],
             input_ids=cpu['input_ids'][0].tolist(),rendered=e.tok.decode(cpu['input_ids'][0],skip_special_tokens=False,clean_up_tokenization_spaces=False))
        x=answers.gpu(cpu)
        def sample(inp=x,greedy=True):
            return policy.sample(e.model,e.tok,inp,D,k,seed=seed,greedy=greedy)
        if name in ('1','K'):
            mask,regions=windows(x,e.model,m,D,key)
            if 'regions' in data:assert data['regions']==regions
            data['regions']=regions
            for tag,arm in [('real',None),('early',0),('random1',1),('random2',2),('random3',3)]:
                condition=tag+'_'+name
                step=now()
                trace=Trace(e.model,mask,arm)
                with trace.active():q=sample()[0]
                digits,stats=trace.finish(q['text'])
                arrays[condition]=digits
                rows[condition]=dict(request(p,k,q,e.tok),attention=stats,region=arm)
                data['seconds'][condition]=now()-step
                if tag=='real' and smoke:
                    vanilla=sample()[0]
                    zero=Trace(e.model,mask,0,strength=0.)
                    with zero.active():noop=sample()[0]
                    zero.finish(noop['text'])
                    metrics={}
                    for code,row in [('native',vanilla),('strength_zero',noop)]:
                        diff=float(np.max(np.abs(np.array(q['digit_logits'])-np.array(row['digit_logits']))))
                        metrics[code]=dict(max_abs=diff,identical=q['ids']==row['ids'])
                        assert metrics[code]['identical'] and diff==0,metrics
                    data['checks'][name]=metrics
            blank=dict(x,pixel_values_videos=torch.zeros_like(x['pixel_values_videos']))
            assert torch.count_nonzero(blank['pixel_values_videos'])==0 and torch.count_nonzero(x['pixel_values_videos'])>0
            assert all(torch.equal(x[z],blank[z]) for z in x if z!='pixel_values_videos')
            rows['blank_'+name]=request(p,k,sample(blank)[0],e.tok)
            text,ids,extra=unmasked(e,x,k,m['width'])
            rows['free_'+name]=record(p,k,text,ids,**extra)
            if name=='K':
                draws=sample(greedy=False)
                assert len(draws)==4
                for i,q in enumerate(draws):rows['sample_'+str(i+1)]=request(p,k,q,e.tok)
        else:
            rows[label]=request(p,k,sample()[0],e.tok)
        data['seconds']['all_'+name]=now()-t
        if smoke:log('smoke requests',key=key,condition=name,k=k,raw=rows[label]['text'],seconds=now()-t)
    assert len(rows)==21 and len(arrays)==10
    # No patched attention survives beyond the request context. Same input IDs => reuse answer.
    t=now()
    seen={}
    for name in ['uniform','real_K','early_K','random1_K','random2_K','random3_K']:
        if name=='uniform':
            cpu,meta=vid.uniform()
        else:
            z=rows[name]
            cpu,meta=vid.observe(z['parsed_ticks'])
            assert meta['frame_ids']==z['mapping']['merged_ids'] and meta['requested_pairs']==z['mapping']['requested_pairs']
        assert len(meta['frame_ids'])==p['N0']+2*K and sum(meta['added'])==K
        assert meta['time_strings']==[f'<{a:.1f} seconds>' for a in meta['centers']]
        h=meta['input_hash']
        if h not in seen:seen[h]=(name,ground(e,cpu))
        alias,out=seen[h]
        data['finals'][name]=dict(answer=out,identical_input_to=alias,**{k:meta[k] for k in
            ('frame_ids','source_pts','time_strings','centers','added','input_hash','input_tokens','visual_tokens','hw')})
    data['seconds']['grounding']=now()-t
    data['seconds']['total']=now()-start
    data['peak_gib']=torch.cuda.max_memory_allocated()/2**30
    data['reserved_gib']=torch.cuda.max_memory_reserved()/2**30
    dst=RUN/'attention'/(key+'.npz')
    dst.parent.mkdir(parents=True,exist_ok=True)
    with dst.with_suffix('.partial').open('wb') as fh:np.savez_compressed(fh,**arrays)
    dst.with_suffix('.partial').replace(dst)
    data['attention_sha256']=sha(dst)
    return data

def guard(event,args):
    if event!='open' or not isinstance(args[0],(str,bytes)):return
    s=os.fsdecode(args[0])
    if 'ground_truth/' in s or s.endswith('/charades-timelens.json') or '/evaluation/' in s and s.endswith(('.json','.jsonl')) or 'predictions/test/' in s:
        raise PermissionError('GT/Test access during Val generation: '+s)

def main():
    sys.addaudithook(guard)
    samples=val()
    cfg=read(META/'run.json')
    assert cfg['order']==[s['sample_key'] for s in samples]
    code={p.name:sha(p) for p in [HERE/'common.py',HERE/'generate.py',HERE/'intervene.py']}
    fixed(META/'generation.json',dict(code=code,run=sha(META/'run.json'),attention_axes=['digit','layer 8:21','head','visual/early/random1/random2/random3','pre/post'],
          method='native FA2 + FP32 delta of softmax probabilities times V at selected causal rows',random_windows='three distinct fixed starts outside first 10%, aligned to visual blocks',
          strict='width, count, grammar, range, EOS for mask-free generation',sampling='T=1 Gumbel-max, seed=42+Val index, batch=4'))
    e=None
    start=time.perf_counter()
    files={}
    checks=[]
    for i,s in enumerate(samples):
        key=s['sample_key'];path=RUN/'predictions'/(key+'.json')
        if not path.exists():
            if e is None:
                progress('loading frozen Qwen3-VL',gpu=torch.cuda.get_device_name(0))
                e=decoding.load()
                torch.set_num_threads(1)
                assert not any(z.requires_grad for z in e.model.parameters())
            progress('Val inference',done=i,total=96,video=s['video_id'],seconds=s['D'],smoke=i<2)
            row=measure(e,s,i,i<2)
            save(path,row)
        row=read(path)
        assert row['sample_key']==key and row['query']==s['query'] and row['smoke']==(i<2)
        assert len(row['conditions'])==21 and len(row['finals'])==6 and row['attention_sha256']==sha(RUN/'attention'/(key+'.npz'))
        files[key]=sha(path)
        if i<2:checks.append(dict(key=key,D=row['D'],checks=row['checks'],N=row['N'],K=row['K'],sha256=files[key]))
        if i==1:
            assert checks[0]['D']!=checks[1]['D']
            fixed(RUN/'validation/smoke.json',dict(passed=True,checks=checks,gt_access=False))
            progress('smoke passed, continuing Val 96',checks=checks)
        progress('Val saved',done=i+1,total=96,elapsed_s=round(time.perf_counter()-start,1),sample_s=round(row['seconds']['total'],2),
            peak_gib=row['peak_gib'],key=key)
    fixed(META/'predictions_frozen.json',dict(files=files,generation=sha(META/'generation.json'),split_sha256=cfg['split_sha256']))
    progress('Val 96 sealed',count=len(files))
if __name__=='__main__':
    try:main()
    except BaseException:
        progress('error',trace=traceback.format_exc());raise
