"""One H200. Shared video KV per query and length-homogeneous greedy batches."""
import os, time, sys, gc, json, traceback, collections, threading, resource, math
from study import *
import pointwise_probe_runtime as rt

def checkpoint(folder,k,m):
    return folder/m/(k+'.json')

def inputs(engine,q):
    from probability_budget_inputs import source_frames,processor_input
    from evaluation.utils import GROUNDER_PROMPT
    assert GROUNDER_PROMPT==VIDEO
    torch=engine.torch;tok=engine.tok
    start=time.monotonic()
    prior,cache,frames=source_frames(q)
    plan=cache['plans']['2']
    assert prior['order']=='video_query' and prior['fps']==2 and not prior['uses_gt'] and not plan['uses_gt']
    assert plan['duration']==q['duration'] and prior['hw']==q['hw'] and plan['frame_ids']==prior['plan']['frame_ids']
    loaded=time.monotonic()
    cpu=processor_input(engine.processor,frames,plan['frame_ids'],plan['source_pts'],cache['source_fps'],cache['N'],query=q['query'])
    processed=time.monotonic()
    h={f:rt.tensorhash(cpu[f]) for f in prior['hashes']}
    assert h==prior['hashes'] and prior['input_ids']==cpu['input_ids'][0].tolist()
    ids=prior['input_ids']; p=len(ids)-ids[::-1].index(rt.VISION_END)
    assert ids.count(rt.VIDEO_PAD)==prior['visual_tokens'] and len(ids)==q['greedy_input_tokens']
    meta=dict(sample_key=q['sample_key'],hashes=h,frame_ids=plan['frame_ids'],pts=plan['source_pts'],hw=q['hw'],
              fps=cache['source_fps'],packed=len(plan['frame_ids']),unique=plan['unique_frames'],duration=q['duration'],
              visual=prior['visual_tokens'],prefix=p,load_seconds=loaded-start,preprocess_seconds=processed-loaded)
    tensors=dict(input_ids=cpu['input_ids'][:,:p].contiguous(),pixel_values_videos=cpu['pixel_values_videos'].pin_memory(),
                 video_grid_thw=cpu['video_grid_thw'])
    return dict(prefix=p,tensors=tensors,ids=ids,meta=meta)
def tails(engine,q):
    out={}
    for m in METHODS:
        text=user_text(q,m)
        prompt=text+rt.TAIL if m[0]=='V' else engine.processor.apply_chat_template(
            [dict(role='user',content=[dict(type='text',text=text)])],tokenize=False,add_generation_prompt=True)
        if m[0]=='T':assert prompt=='<|im_start|>user\n'+text+rt.TAIL
        ids=engine.tok.encode(prompt,add_special_tokens=False)
        assert engine.tok.decode(ids,clean_up_tokenization_spaces=False)==prompt
        out[m]=ids
    return out

def generate(engine,methods,seqs,item,state):
    torch=engine.torch
    t0=time.monotonic()
    b=len(methods);length=len(seqs[methods[0]])
    vid=methods[0][0]=='V';p=item['prefix'] if vid else 0
    assert all((m[0]=='V')==vid and len(seqs[m])==length for m in methods)
    eos=engine.model.generation_config.eos_token_id
    stops=set(eos if isinstance(eos,list) else [eos])
    tokens=[[] for _ in methods]
    cache=None
    if vid:
        cache=rt.batch_cache(state['base'],b)
        engine.model.model.rope_deltas=state['rope'].clone()
    ids=torch.tensor([seqs[m] for m in methods],device='cuda',dtype=torch.long)
    fwd=0.;end=p
    for step in range(CONFIG['max_new_tokens']):
        end+=ids.shape[1]
        kw=dict(input_ids=ids,attention_mask=torch.ones((b,end),device='cuda',dtype=torch.long),use_cache=True)
        if cache is not None:kw.update(past_key_values=cache,cache_position=torch.arange(end-ids.shape[1],end,device='cuda'))
        out,dt,vision=engine.forward(**kw)
        assert vision==0
        fwd+=dt;cache=out.past_key_values
        ids=torch.log_softmax(out.logits[:,-1].float(),-1).argmax(-1,keepdim=True)
        del out,kw
        for buf,x in zip(tokens,ids.view(-1).tolist()):
            if not buf or buf[-1] not in stops:buf.append(x)
        if all(buf[-1] in stops for buf in tokens):break
    elapsed=time.monotonic()-t0
    results={}
    for m,buf in zip(methods,tokens):
        raw=engine.tok.decode(buf,skip_special_tokens=True,clean_up_tokenization_spaces=False)
        results[m]=dict(method=m,raw=raw,ids=buf,**parse_result(raw,buf[-1] in stops),
                         input_tokens=p+length,visual_tokens=item['meta']['visual'] if vid else 0,
                         batch_size=b,batch_steps=step+1,batch_wall_seconds=elapsed,batch_forward_seconds=fwd,
                         suffix_tokens=length,decoder_input_tokens=step,
                         input_sha256=digest((item['ids'][:p] if vid else [])+seqs[m]))
    return results
def save_cost(row):
    with (COST/'events.jsonl').open('a') as f:f.write(json.dumps(dict(timestamp=stamp(),**row))+'\n')
def run_query(engine,q,methods,folder,limit,stage,progress):
    k=q['sample_key'];t0=time.monotonic();torch=engine.torch
    seqs=tails(engine,q)
    vs=[m for m in methods if m[0]=='V'];state=None;item=None
    if vs:
        item=inputs(engine,q)
        assert seqs['V+none']==item['ids'][item['prefix']:]
        state=rt.b_prefill(engine,item)
        meta=item['meta']
        if stage!='single_check':write(COST/'inputs'/(k+'.json'),meta)
        save_cost(dict(stage=stage,key=k,event='prefill',**meta,forward_seconds=state['seconds'],vision_seconds=state['vision'],
                       transfer_seconds=state['transfer'],computed_tokens=item['prefix'],kv_bytes=state['kv_bytes']))
    groups=collections.defaultdict(list)
    for m in methods:groups[m[0],len(seqs[m])].append(m)
    result={}
    for (mode,length),group in groups.items():
        p=item['prefix'] if mode=='V' else 0
        size=min(len(group),limit,max(1,rt.KV_BUDGET//((p+length+512)*rt.KV_BYTES_PER_TOKEN)))
        while group:
            batch=group[:size]
            retry=False
            try:pred=generate(engine,batch,seqs,item,state)
            except Exception as exc:
                if len(batch)==1 or not rt.out_of_memory(engine,exc):raise
                size=max(1,len(batch)//2);retry=True
                save_cost(dict(event='oom_retry',stage=stage,key=k,batch=batch,new_size=size))
            if retry:
                gc.collect();torch.cuda.empty_cache();continue
            a=pred[batch[0]]
            save_cost(dict(event='generation',stage=stage,key=k,batch=batch,forward_seconds=a['batch_forward_seconds'],
                       wall_seconds=a['batch_wall_seconds'],computed_tokens=len(batch)*(a['suffix_tokens']+a['decoder_input_tokens']),
                       input_tokens=sum(r['input_tokens'] for r in pred.values()),output_tokens=sum(len(r['ids']) for r in pred.values())))
            for m,r in pred.items():
                share=state['seconds']/len(vs) if mode=='V' else 0.
                r.update(sample_key=k,config=digest(CONFIG),timestamp=stamp(),stage=stage,
                         seconds=r['batch_forward_seconds']/len(batch)+share,prefix_share_seconds=share,
                         computed_input_tokens=(p/len(vs) if mode=='V' else 0)+length)
                write(checkpoint(folder,k,m),r)
                result[m]=r
            del group[:len(batch)]
            if stage=='main':progress.add(q,batch)
    save_cost(dict(event='query',stage=stage,key=k,wall_seconds=time.monotonic()-t0,
              peak_allocated_bytes=torch.cuda.max_memory_allocated(),peak_reserved_bytes=torch.cuda.max_memory_reserved(),
              peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
    return result
def load_valid(path,k,m):
    if not path.exists():return None
    r=read(path)
    assert r['config']==digest(CONFIG) and r['method']==m and r['sample_key']==k
    return r
def smoke(engine,rows,progress):
    keys=read(META/'manifest.json')['smoke_keys']
    by={r['sample_key']:r for r in rows}
    for attempt in (1,2):
        folder=VALID/f'smoke_{attempt}'
        report=VALID/f'smoke_{attempt}.json'
        if report.exists():
            if read(report)['passed']:return folder,read(report)
            continue
        stage='smoke_'+str(attempt)
        limit=10 if attempt==1 else 1
        if attempt==2:
            gc.collect();engine.torch.cuda.empty_cache()
            engine.model.model.rope_deltas=None
        progress.update(stage=stage,smoke_completed=0,smoke_total=380,batch_limit=limit)
        tested=[];errors=[]
        for key in keys:
            try:
                missing=[m for m in METHODS if not load_valid(checkpoint(folder,key,m),key,m)]
                if missing:run_query(engine,by[key],missing,folder,limit,stage,progress)
                tested.extend([load_valid(checkpoint(folder,key,m),key,m) for m in METHODS])
                progress.update(smoke_completed=len(tested),sample_key=key)
            except Exception:
                errors.append(dict(key=key,exception=traceback.format_exc()))
                print(errors[-1]['exception'],flush=True)
                break
        ok=sum(r['parse_ok'] for r in tested);valid=sum(r['valid'] for r in tested)
        data=dict(attempt=attempt,queries=keys,answers=len(tested),parsed=ok,valid=valid,parse_rate=ok/380,errors=errors,
                  passed=not errors and len(tested)==380 and ok>=361,limit=limit,
                  failures=[(r['sample_key'],r['method'],r['raw']) for r in tested if not r['parse_ok']])
        write(report,data)
        progress.update(smoke_result={k:data[k] for k in ['answers','parsed','valid','parse_rate','passed']},smoke_error=errors and errors[-1] or None)
        if data['passed']:return folder,data
    raise SmokeFailed('Two smoke attempts failed. See validation/smoke_1.json and smoke_2.json')
class SmokeFailed(Exception):pass
def check(engine,rows,base,sm,progress):
    report=VALID/'batch_single.json'
    if report.exists():return read(report)
    by={q['sample_key']:q for q in rows}
    keys=sm['queries'];pairs=[];progress.update(stage='batch_single',check_completed=0,check_total=50)
    # Each query supplies at least one V and T row. Add ten extra alternating rows.
    for i,k in enumerate(keys):
        methods=[]
        for mode in 'VT':
            eligible=[m for m in METHODS if m[0]==mode and (read(checkpoint(base,k,m))['batch_size']>1 or sm['limit']==1)]
            ix=i%len(eligible)
            methods.append(eligible[ix])
            if i%2==0 and mode=='VT'[(i//2)%2]:methods.append(eligible[(ix+1)%len(eligible)])
        single=VALID/'single'
        missing=[m for m in methods if not load_valid(checkpoint(single,k,m),k,m)]
        if missing:run_query(engine,by[k],missing,single,1,'single_check',progress)
        for m in methods:
            b=read(checkpoint(base,k,m));s=read(checkpoint(single,k,m))
            assert b['input_sha256']==s['input_sha256']
            pairs.append(dict(sample_key=k,method=m,batch_size=b['batch_size'],batched=b['pair'],single=s['pair'],changed=b['pair']!=s['pair']))
        progress.update(check_completed=len(pairs),sample_key=k)
    assert len(pairs)==50
    diff=sum(p['changed'] for p in pairs)
    result=dict(rows=pairs,n=50,different=diff,rate=diff/50,limit=1 if diff>1 or sm['limit']==1 else 10)
    write(report,result);return result
def execute(progress):
    rows=prepare()
    frozen(META/'execution.json',dict(design=digest(CONFIG),code={p.name:sha(p) for p in [CODE/'study.py',CODE/'inference.py']}))
    progress.update(stage='loading',pid=os.getpid())
    engine=rt.load_model();torch=engine.torch
    env=rt.environment(engine)
    assert 'H200' in env['gpu'] and torch.cuda.device_count()==1
    for n in ('torch','transformers','flash_attn','dtype','attention'):assert env[n]==read(P/'metadata/environment.json')[n]
    write(META/'environment.json',env)
    save_cost(dict(stage='load',event='load',seconds=engine.load_seconds))
    with torch.inference_mode():
        folder,sm=smoke(engine,rows,progress)
        chk=check(engine,rows,folder,sm,progress)
        limit=chk['limit']
        promote=(limit==sm['limit'])
        base=A/'checkpoints'
        if promote:
            for k in sm['queries']:
                for m in METHODS:
                    dst=checkpoint(base,k,m);dst.parent.mkdir(parents=True,exist_ok=True)
                    if not dst.exists():os.link(checkpoint(folder,k,m),dst)
        todo=[]
        for q in rows:
            key=q['sample_key']
            done=[m for m in METHODS if load_valid(checkpoint(base,key,m),key,m)]
            if done:progress.add(q,done)
            if len(done)<19:todo.append((q,[m for m in METHODS if m not in done]))
        progress.update(stage='main',batch_limit=limit,smoke_included=promote,batch_different=chk['different'],batch_checked=50,
                        batch_mismatch=chk['rate'],smoke_attempt=sm['attempt'],smoke_parsed=sm['parsed'])
        start=time.monotonic()
        for j,(q,missing) in enumerate(todo):
            progress.current(q['sample_key'])
            run_query(engine,q,missing,base,limit,'main',progress)
            if (j+1)%5==0 or j<2:
                progress.update(eta_seconds=(time.monotonic()-start)/(j+1)*(len(todo)-j-1))
        torch.cuda.synchronize()
        write(COST/'inference.json',dict(finished=stamp(),peak_allocated_bytes=torch.cuda.max_memory_allocated(),
            peak_reserved_bytes=torch.cuda.max_memory_reserved(),peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            model_load_seconds=engine.load_seconds,smoke_included=promote,smoke_attempt=sm['attempt'],batch_limit=limit))
    del engine
    gc.collect();torch.cuda.empty_cache()
    assert progress.data['completed']==17100
    progress.update(stage='inference_complete',eta_seconds=0)

