"""Detached pilot30 runner with fresh single-user video contexts."""
from experiment_paths import source_file as _source_file
import os
for _k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[_k]='1'
os.environ['TOKENIZERS_PARALLELISM']='false'
os.environ.setdefault('PYTORCH_CUDA_ALLOC_CONF','expandable_segments:True')
import argparse,collections,fcntl,gc,json,shutil,subprocess,sys,threading,time,traceback
from pathlib import Path
from semantic_branch_core import *
SHARED=ROOT.parent/'_shared/timelens'
sys.path[:0]=[str(SHARED/'runtime/timelens_deps'),str(SHARED/'vendor/TimeLens'),str(SHARED/'_lib')]

class Progress:
 def __init__(self):
  self.start=time.monotonic();self.lock=threading.RLock();self.stop=threading.Event()
  self.state=dict(state='queued',stage='starting',scope='pilot',model=MODEL.name,completed=0,total=30,failed_queries=0,counts={},eta_seconds=None,eta_scope='observed query throughput includes past waits; future GPU wait unknown; excludes report validation')
  threading.Thread(target=self.heartbeat,daemon=True).start()
 def update(self,**values):
  with self.lock:
   self.state.update(values,timestamp=stamp(),elapsed_seconds=time.monotonic()-self.start);self.state['percentage']=100*self.state['completed']/30
   write(OUT/'metadata/status.json',self.state)
   with (OUT/'logs/progress.log').open('a') as f:f.write(json.dumps(self.state,ensure_ascii=False)+'\n')
   print(json.dumps(self.state,ensure_ascii=False),flush=True)
 def heartbeat(self):
  while not self.stop.wait(20):self.update()

def setup():
 rows=read(COHORT);counts=collections.Counter();selected=[]
 for row in rows:
  if counts[row['dataset']]<10:selected.append(row);counts[row['dataset']]+=1
 assert len(selected)==30 and set(counts.values())=={10}
 for category in ('metadata','responses','logs','validation','code'):(OUT/category).mkdir(parents=True,exist_ok=True)
 selection=dict(source_cohort=str(COHORT),source_sha256=sha(COHORT),rule=CONFIG['selection'],samples=selected,query_count=30,unique_videos=len({r['video_path'] for r in selected}),datasets=dict(counts),selection_hash=digest([r['sample_key'] for r in selected]))
 for path,value in [(OUT/'metadata/config.json',CONFIG),(OUT/'metadata/selection.json',selection)]:
  if path.exists():assert read(path)==value,f'Frozen setting changed: {path}'
  else:write(path,value)
 if any((OUT/'responses').glob('*.json')):
  provenance=read(OUT/'metadata/provenance.json')
  for entry in provenance['files']:
   if Path(entry['path']).name not in ('semantic_branch_report.py','semantic_branch_check.py'):
    assert sha(relocate_path(Path(entry['path'])))==entry['sha256'] and sha(entry['snapshot'])==entry['sha256'],'Inference source changed after responses exist'
  selfcheck();return selection
 files=[]
 for name in ('semantic_branch_core.py','semantic_branch_runtime.py','semantic_branch_report.py','semantic_branch_check.py','probability_budget_inputs.py','probability_budget_core.py','shared_selected_frames.py','adaptive_temporal_sampling.py','fps_spatial_control.py','result_layout.py'):
  source=_source_file(name, __file__)
  if source.exists():
   target=OUT/'code'/name;shutil.copyfile(source,target);files.append(dict(path=str(source),snapshot=str(target),sha256=sha(source)))
 vendor=SHARED/'vendor/TimeLens/evaluation/utils.py';target=OUT/'code/timelens_evaluation_utils.py';shutil.copyfile(vendor,target);files.append(dict(path=str(vendor),snapshot=str(target),sha256=sha(vendor)))
 inputs=[]
 for row in selected:
  source=SOURCE/'inputs'/f"{row['sample_key']}.json";inputs.append(dict(sample_key=row['sample_key'],path=str(source),sha256=sha(source)))
 write(OUT/'metadata/provenance.json',dict(timestamp=stamp(),files=files,source_inputs=inputs,config_hash=digest(CONFIG),cohort_sha256=sha(COHORT),selection_hash=selection['selection_hash'],
  backbone_manifest=dict(path='/home/irteam/backbones/manifests/qwen_small_models_download.json',sha256=sha('/home/irteam/backbones/manifests/qwen_small_models_download.json')),
  model_config_sha256=sha(MODEL/'config.json'),tokenizer_sha256=sha(MODEL/'tokenizer.json'),processor_sha256=sha(MODEL/'video_preprocessor_config.json'),
  cpu_max=Path('/sys/fs/cgroup/cpu.max').read_text().strip(),memory_max=Path('/sys/fs/cgroup/memory.max').read_text().strip(),cpuset=Path('/sys/fs/cgroup/cpuset.cpus.effective').read_text().strip()))
 selfcheck();return selection

def selfcheck():
 assert parse_ground('The event happens in 2 - 5 seconds.',10,True)['span']==[2.,5.]
 for text,eos in [('The event happens in 5 - 2 seconds.',True),('The event happens in 2 - 11 seconds.',True),('The event happens in 2 - 5 seconds.',False),('nothing',True)]:assert not parse_ground(text,10,eos)['valid']
 assert parse_queries('{"ambiguous":false,"queries":[{"query":"the action","interpretation":"same"}]}',True)['queries']
 assert not parse_queries('{"ambiguous":true,"queries":[]}',True)['queries']
 assert not parse_queries('{}',False)['queries']
 assert parse_queries('{"ambiguous":false,"queries":["action"]}',True)['queries'][0]['query']=='action'
 assert parse_queries('{"ambiguous":false,"queries":[{"query":"action"}]}',True)['queries'][0]['interpretation']=='unspecified (explanation absent)'
 assert not parse_queries('{"ambiguous":false,"queries":[123]}',True)['queries']
 assert not parse_queries('{"ambiguous":false,"queries":[{"query":"action at 5 seconds","interpretation":"same"}]}',True,'action')['queries']
 write(OUT/'validation/helpers.json',dict(passed=True,checks=['ground_parser','generator_schema','invalid_and_truncated_preserved','timestamp_rejection'],timestamp=stamp()))

def preflight():
 """CPU-only reads all 30 cached inputs and verifies frame contents before GPU work."""
 from search.probability_budget_inputs import source_frames
 from result_layout import relocate_path
 from adaptive_temporal_sampling import tensorhash
 from transformers import AutoProcessor
 from search.probability_budget_inputs import processor_input
 processor=AutoProcessor.from_pretrained(MODEL,local_files_only=True,do_resize=False)
 records=[]
 for row in read(OUT/'metadata/selection.json')['samples']:
  public={k:row[k] for k in ('sample_key','dataset','video_path','query','duration')}
  prior,cache,frames=source_frames(public);plan=cache['plans']['2']
  assert .9<=cache['actual_pixels']/CONFIG['target_pixels']<=1.1
  assert len(frames)==len(plan['frame_ids']) and all(Path(row['video_path']).exists() for _ in [0])
  cpu=processor_input(processor,frames,plan['frame_ids'],plan['source_pts'],cache['source_fps'],cache['N'],query=row['query'])
  hashes={k:tensorhash(v) for k,v in cpu.items()}
  nontext={k:v for k,v in hashes.items() if k not in ('input_ids','attention_mask')}
  assert all(prior['hashes'][k]==v for k,v in nontext.items()),row['sample_key']
  records.append(dict(sample_key=row['sample_key'],hw=cache['hw'],packed_frames=len(frames),input_tokens=int(cpu.input_ids.shape[1]),visual_tokens=int(cpu.video_grid_thw.prod())//4,nontext_hashes=nontext,cache_metadata=str(relocate_path(Path(prior['cache_metadata']))),cache_metadata_sha256=sha(relocate_path(Path(prior['cache_metadata'])))))
  print(json.dumps(dict(stage='cpu_preflight',completed=len(records),total=30,sample_key=row['sample_key']),ensure_ascii=False),flush=True)
  del frames,cpu;gc.collect()
 result=dict(passed=True,queries=30,records=records,max_input_tokens=max(r['input_tokens'] for r in records),max_visual_tokens=max(r['visual_tokens'] for r in records),timestamp=stamp(),config_hash=digest(CONFIG))
 write(OUT/'validation/cpu_preflight.json',result);return result

def wait_gpu(progress,required_gib,stage):
 import torch
 while True:
  free,_=torch.cuda.mem_get_info()
  if free>=required_gib*2**30:return
  progress.update(state='queued',stage=stage,gpu_free_gib=free/2**30,required_free_gib=required_gib);time.sleep(20)

def infer(model,processor,frames,cache,text,kind,progress,query=None):
 import torch
 from adaptive_temporal_sampling import tensorhash
 from search.probability_budget_inputs import processor_input
 from evaluation.utils import GROUNDER_PROMPT
 plan=cache['plans']['2'];cpu=processor_input(processor,frames,plan['frame_ids'],plan['source_pts'],cache['source_fps'],cache['N'],query=query,direct_text=None if query is not None else text)
 prompt=GROUNDER_PROMPT.format(query) if query is not None else text
 limit=CONFIG['ground_max_new_tokens'] if query is not None else CONFIG['generator_max_new_tokens']
 hashes={k:tensorhash(v) for k,v in cpu.items()};nontext={k:v for k,v in hashes.items() if k not in ('input_ids','attention_mask')}
 n=int(cpu.input_ids.shape[1]);cfg=model.config.text_config
 kv_gib=(n+limit)*cfg.num_hidden_layers*2*cfg.num_key_value_heads*cfg.head_dim*2/2**30
 wait_gpu(progress,kv_gib+CONFIG['gpu_policy']['additional_prefill_estimate_gib']+CONFIG['gpu_policy']['runtime_headroom_gib'],'waiting_prefill_memory')
 progress.update(state='running',stage=kind,input_tokens=n,estimated_kv_gib=kv_gib)
 ids=cpu.input_ids[0].tolist();gpu=cpu.to('cuda');torch.cuda.reset_peak_memory_stats();torch.cuda.synchronize();start=time.monotonic()
 with torch.inference_mode():result=model.generate(**gpu,max_new_tokens=limit,**CONFIG['generation'])
 torch.cuda.synchronize();elapsed=time.monotonic()-start;generated=result[0,n:].tolist();eos=model.generation_config.eos_token_id;eos=eos if isinstance(eos,list) else [eos];reached=bool(generated and generated[-1] in eos)
 record=dict(kind=kind,prompt=prompt,fresh_context=True,context_roles=['user'],input_ids=ids,input_hashes=hashes,nontext_hashes=nontext,generated_ids=generated,
  text=processor.tokenizer.decode(generated,skip_special_tokens=True,clean_up_tokenization_spaces=False),eos_reached=reached,truncated=not reached,max_new_tokens=limit,
  cost=dict(wall_seconds=elapsed,input_tokens=n,generated_tokens=len(generated),peak_allocated_bytes=torch.cuda.max_memory_allocated(),peak_reserved_bytes=torch.cuda.max_memory_reserved()))
 if query is not None:record.update(query=query,**parse_ground(record['text'],cache['duration'],reached))
 del result,gpu,cpu;gc.collect();torch.cuda.empty_cache();return record

def response_ready(data,row):
 if not data.get('complete') or data.get('failed') or data.get('config_hash')!=digest(CONFIG) or 'baseline' not in data:return False
 if set(data.get('arms',{}))!=set(ARMS):return False
 for arm in ARMS:
  result=data['arms'][arm];generator=result.get('generator')
  if not generator:return False
  parsed=parse_queries(generator['text'],generator['eos_reached'],row['query'],arm)
  if result.get('queries')!=parsed['queries'] or result.get('status')!=parsed['status']:return False
  if [x['query'] for x in result.get('groundings',[])]!=[x['query'] for x in parsed['queries']]:return False
 return True

def raw_call_hash(call):return digest({k:v for k,v in call.items() if k not in ('parsed','status')})

def verify_original_calls():
 path=OUT/'metadata/query_normalization_original_calls.json'
 if not path.exists():return
 count=0
 for original in read(path)['records']:
  data=read(OUT/'responses'/f"{original['sample_key']}.json")
  for entry in original['calls']:
   if entry['kind']=='baseline':call=data['baseline']
   else:
    arm,kind=entry['kind'].split('/')
    if kind=='generator':call=data['arms'][arm]['generator']
    else:call=next(x for x in data['arms'][arm]['groundings'] if x['query']==entry['query'])
   assert raw_call_hash(call)==entry['sha256'],('Original inference mutated',original['sample_key'],entry['kind'])
   count+=1
 write(OUT/'validation/query_normalization_reuse.json',dict(passed=True,original_calls_verified=count,source_manifest_sha256=sha(path),timestamp=stamp()))

def process(row,model,processor,progress):
 from search.probability_budget_inputs import source_frames
 from result_layout import relocate_path
 key=row['sample_key'];destination=OUT/'responses'/f'{key}.json';start=time.monotonic()
 public={k:row[k] for k in ('sample_key','dataset','video_path','query','duration')}
 prior,cache,frames=source_frames(public);plan=cache['plans']['2'];assert .9<=cache['actual_pixels']/CONFIG['target_pixels']<=1.1
 data=read(destination) if destination.exists() else None
 previous_wall=0.
 if data is not None:
  assert data['config_hash']==digest(CONFIG)
  previous_wall=data.get('cost',{}).get('wall_seconds',0.)
  if not previous_wall:
   old_calls=([data['baseline']] if 'baseline' in data else [])+[c for a in data.get('arms',{}).values() for c in ([a['generator']] if 'generator' in a else [])+a.get('groundings',[])]
   previous_wall=sum(c['cost']['wall_seconds'] for c in old_calls)
  assert data['input']['source_input_sha256']==sha(SOURCE/'inputs'/f'{key}.json')
  assert data['input']['cache_metadata_sha256']==sha(relocate_path(Path(prior['cache_metadata'])))
  data.update(complete=False,failed=False)
 else:
  data=dict(sample_key=key,dataset=row['dataset'],complete=False,failed=False,config_hash=digest(CONFIG),
   input=dict(source_input=str(SOURCE/'inputs'/f'{key}.json'),source_input_sha256=sha(SOURCE/'inputs'/f'{key}.json'),cache_metadata=str(relocate_path(Path(prior['cache_metadata']))),
    cache_metadata_sha256=sha(relocate_path(Path(prior['cache_metadata']))),cache_key=cache['key'],source_video_sha256=cache['source_sha256'],hw=cache['hw'],frame_ids=plan['frame_ids'],
    timestamps=plan['source_pts'],duration=cache['duration'],frame_sampling_fps=2,unique_frames=plan['unique_frames'],packed_frames=len(plan['frame_ids']),visual_tokens=int(prior['visual_tokens']),uses_gt=False),arms={})
 write(destination,data);calls=[];new_calls=0;reused_calls=0
 baseline=data.get('baseline')
 if baseline is None:
  baseline=infer(model,processor,frames,cache,None,'baseline',progress,query=public['query']);data['baseline']=baseline;new_calls+=1
 else:reused_calls+=1
 data['input']['nontext_hashes']=baseline['nontext_hashes']
 assert all(prior['hashes'][k]==v for k,v in baseline['nontext_hashes'].items()),'Source video tensor changed'
 calls.append(baseline);write(destination,data)
 for arm in ARMS:
  result=data['arms'].get(arm,{})
  generator=result.get('generator')
  if generator is None:
   prompt=generator_prompt(public['query'],baseline['text'],arm)
   generator=infer(model,processor,frames,cache,prompt,arm+'_generation',progress);new_calls+=1
  else:reused_calls+=1
  assert generator['nontext_hashes']==baseline['nontext_hashes']
  parsed=parse_queries(generator['text'],generator['eos_reached'],public['query'],arm)
  generator.update(parsed=parsed['parsed'],status=parsed['status'])
  saved={g['query']:g for g in result.get('groundings',[])}
  assert set(saved).issubset({q['query'] for q in parsed['queries']}),'Normalization unexpectedly removed an existing grounding'
  result.update(generator=generator,queries=parsed['queries'],ambiguous=parsed['ambiguous'],status=parsed['status'],
    duplicate_queries=parsed['duplicate_queries'],rejected_queries=parsed['rejected_queries'],normalization=parsed['normalization'])
  # Preserve previous grounding records until their successors are individually saved.
  result['groundings']=list(saved.values());data['arms'][arm]=result;calls.append(generator);write(destination,data)
  ordered=[]
  for index,item in enumerate(result['queries']):
   grounded=saved.get(item['query'])
   if grounded is None:
    grounded=infer(model,processor,frames,cache,None,arm+'_grounding',progress,query=item['query'])
    grounded.update(source_generation=index,interpretation=item['interpretation']);new_calls+=1
   else:reused_calls+=1
   assert grounded['nontext_hashes']==baseline['nontext_hashes']
   ordered.append(grounded);calls.append(grounded)
   result['groundings']=ordered+[g for q,g in saved.items() if q not in {x['query'] for x in ordered}]
   write(destination,data)
  result['groundings']=ordered;write(destination,data)
 data.update(complete=True,timestamp=stamp(),parser_compatibility='query_objects_and_strings',
  cost=dict(calls=len(calls),generated_tokens=sum(c['cost']['generated_tokens'] for c in calls),input_tokens=sum(c['cost']['input_tokens'] for c in calls),
    model_wall_seconds=sum(c['cost']['wall_seconds'] for c in calls),wall_seconds=previous_wall+time.monotonic()-start,
    new_calls_this_resume=new_calls,reused_calls_this_resume=reused_calls))
 write(destination,data);verify_original_calls();del frames;return data

def validate():
 from evaluation.utils import GROUNDER_PROMPT
 selection=read(OUT/'metadata/selection.json');completed=calls=0
 for row in selection['samples']:
  data=read(OUT/'responses'/f"{row['sample_key']}.json");assert response_ready(data,row);assert data['complete'] and data['config_hash']==digest(CONFIG);assert not data.get('failed'),(row['sample_key'],data.get('error'));assert set(data['arms'])==set(ARMS)
  records=[data['baseline']]
  for arm in ARMS:
   result=data['arms'][arm];assert len(result['queries'])==len(result['groundings'])<=3;records+=[result['generator']]+result['groundings']
  for call in records:
   assert call['fresh_context'] and call['context_roles']==['user'];assert call['nontext_hashes']==data['input']['nontext_hashes'];assert call['cost']['generated_tokens']==len(call['generated_ids'])
   if call.get('query') is not None:assert call['prompt']==GROUNDER_PROMPT.format(call['query'])
  assert data['cost']['calls']==len(records);calls+=len(records);completed+=1
 verify_original_calls()
 assert completed==30 and calls<=390
 write(OUT/'validation/inference.json',dict(passed=True,queries=completed,calls=calls,fresh_single_user_contexts=True,identical_video_inputs=True,fixed_cohort_sha256=sha(COHORT),timestamp=stamp()))

def worker():
 progress=Progress()
 try:
  with (OUT/'metadata/run.lock').open('a') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
   for entry in read(OUT/'metadata/provenance.json')['files']:
    if Path(entry['path']).name not in ('semantic_branch_report.py','semantic_branch_check.py'):assert sha(relocate_path(Path(entry['path'])))==entry['sha256'] and sha(entry['snapshot'])==entry['sha256'],'Scientific code changed while queued'
   check=read(OUT/'validation/cpu_preflight.json');assert check['passed'] and check['config_hash']==digest(CONFIG)
   import torch,transformers
   from transformers import AutoProcessor,AutoModelForImageTextToText
   torch.set_num_threads(CONFIG['gpu_policy']['torch_threads']);torch.manual_seed(CONFIG['seed']);torch.cuda.manual_seed_all(CONFIG['seed'])
   wait_gpu(progress,CONFIG['gpu_policy']['initial_free_gib'],'waiting_gpu')
   _,total=torch.cuda.mem_get_info();torch.cuda.set_per_process_memory_fraction(CONFIG['gpu_policy']['memory_cap_gib']*2**30/total)
   progress.update(state='running',stage='loading_model');start=time.monotonic()
   processor=AutoProcessor.from_pretrained(MODEL,local_files_only=True,do_resize=False)
   model=AutoModelForImageTextToText.from_pretrained(MODEL,local_files_only=True,dtype=torch.bfloat16,attn_implementation='flash_attention_2',device_map={'':'cuda:0'}).eval()
   write(OUT/'metadata/environment.json',dict(python=sys.version,executable=sys.executable,torch=torch.__version__,transformers=transformers.__version__,gpu=torch.cuda.get_device_name(),model_load_seconds=time.monotonic()-start,attention='flash_attention_2',timestamp=stamp()))
   rows=read(OUT/'metadata/selection.json')['samples'];completed=0;counts=collections.Counter();durations=[]
   for row in rows:
    path=OUT/'responses'/f"{row['sample_key']}.json"
    if path.exists() and response_ready(read(path),row):
     old=read(path);assert old['config_hash']==digest(CONFIG) and not old.get('failed');completed+=1;counts[row['dataset']]+=1;continue
    progress.update(stage='preparing_input',sample_key=row['sample_key'],dataset=row['dataset'],completed=completed)
    try:data=process(row,model,processor,progress)
    except BaseException:
     data=read(path) if path.exists() else dict(sample_key=row['sample_key'],dataset=row['dataset'],config_hash=digest(CONFIG))
     data.update(complete=False,failed=True,error=traceback.format_exc(),timestamp=stamp());write(path,data);raise
    completed+=1;counts[row['dataset']]+=1;durations.append(data['cost']['wall_seconds'])
    progress.update(stage='query_complete',completed=completed,counts=dict(counts),eta_seconds=sum(durations)/len(durations)*(30-completed))
    if completed==1:write(OUT/'validation/first_query.json',dict(passed=True,sample_key=row['sample_key'],calls=data['cost']['calls'],source='first production query retained in pilot30',timestamp=stamp()))
   del model,processor;gc.collect();torch.cuda.empty_cache();progress.update(stage='reporting',completed=30)
   validate();subprocess.run([sys.executable,str(ROOT/'_lib/semantic_branch_report.py'),'--final'],check=True)
   subprocess.run([sys.executable,str(ROOT.parent/'_lib/build_index.py')],check=True)
   subprocess.run([sys.executable,str(ROOT.parent/'_lib/refresh_result_servers.py')],check=True)
   subprocess.run([sys.executable,str(ROOT/'_lib/semantic_branch_check.py')],check=True)
   from artifact_store import register
   register('semantic_branch_consistency.pilot30.responses','predictions',OUT/'responses','Fresh-context semantic branches, conditioned paraphrases and unconditioned branches; fixed 30-query diagnostic pilot','semantic_branch_runtime.py',str(OUT/'metadata/selection.json'),'complete')
   progress.update(state='complete',stage='complete',completed=30,eta_seconds=0)
 except BaseException:progress.update(state='failed',stage='failed',error=traceback.format_exc());raise
 finally:progress.stop.set()

def launch():
 launcher=OUT/'metadata/launcher.json'
 if launcher.exists():
  pid=read(launcher)['pid']
  try:
   if b'semantic_branch_runtime.py' in Path(f'/proc/{pid}/cmdline').read_bytes():raise RuntimeError(f'Already running: {pid}')
  except FileNotFoundError:pass
 setup()
 check=read(OUT/'validation/cpu_preflight.json');assert check['passed'] and check['config_hash']==digest(CONFIG)
 write(OUT/'metadata/status.json',dict(state='queued',stage='starting',completed=0,total=30,scope='pilot',timestamp=stamp()))
 with (OUT/'logs/run.log').open('ab',buffering=0) as stream:
  child=subprocess.Popen([sys.executable,'-u',str(Path(__file__).resolve()),'worker'],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True,env=dict(os.environ,PYTHONUNBUFFERED='1'))
 result=dict(pid=child.pid,detached=True,log=str(OUT/'logs/run.log'),status=str(OUT/'metadata/status.json'),timestamp=stamp());write(launcher,result);print(json.dumps(result,ensure_ascii=False),flush=True)

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('action',choices=['setup','preflight','launch','worker','validate','selfcheck']);args=parser.parse_args();globals()[args.action]()
