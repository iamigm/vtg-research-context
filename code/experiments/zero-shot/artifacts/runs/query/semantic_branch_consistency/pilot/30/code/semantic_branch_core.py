"""Frozen pilot30 protocol: semantic branches and fresh-context grounding."""
import datetime,hashlib,json,math,os,re,threading
from pathlib import Path
ROOT=Path('/home/irteam/experiments/zero-shot')
FAMILY='query/semantic_branch_consistency'
OUT=ROOT/'artifacts/runs'/FAMILY/'pilot/30'
RESULTS=ROOT/'results'/FAMILY/'pilot/30'
COHORT=ROOT/'artifacts/common/cohorts/nested_pilot_v1/pilot_300/samples.json'
SOURCE=ROOT/'artifacts/runs/rollout/deterministic/pilot/900'
MODEL=Path('/home/irteam/backbones/models/Qwen3-VL-4B-Instruct')
ARMS=['conditioned_branches','conditioned_paraphrases','unconditioned_branches']
CONFIG=dict(family=FAMILY,scope='pilot',queries=30,model=str(MODEL),model_size='4B',
 model_revision='ebb281ec70b05090aa6165b016eac8ec08e71b17',
 selection='first 10 queries per dataset from fixed pilot300, preserving original global order; no outcome filtering',
 seed=42,arms=ARMS,branches_max=3,ground_max_new_tokens=64,generator_max_new_tokens=768,
 generation=dict(do_sample=False,temperature=None,top_p=None,top_k=None,repetition_penalty=1.,use_cache=True),
 frame_sampling_fps=2,input_order='video_query',target_pixels=100352,area_tolerance=.1,
 input_policy='reuse fixed-spatial deterministic cache: identical selected frame IDs, measured PTS, H/W and normalized video tensor across calls; no dynamic total-token budget',
 resize='cached torchvision bicubic antialias uint8 from source; no resize on reuse',
 fresh_context='one user message with full video and explicit text per call; no assistant history or KV reuse',
 grounding_template='official TimeLens GROUNDER_PROMPT; only query changes',
 generator='full video and original query; conditioned arms receive fresh 4B baseline text; no GT',
 branches='up to three plausible distinct meanings; exactly one if clear; no forced ambiguity',
 paraphrases='up to three meaning-preserving rewrites; same maximum count and token budget',
 invalid='strict single event-sentence parse with EOS and finite 0<=start<end<=actual duration; no clipping/retry; malformed, truncated or rejected generated queries stay recorded and do not ground',
 selection_rule='temporal-IoU medoid among valid baseline plus valid branch predictions; maximum mean IoU to other candidates; ties baseline then generated branch order; no GT',
 gpu_policy=dict(initial_free_gib=24,runtime_headroom_gib=5,additional_prefill_estimate_gib=8,memory_cap_gib=24,batch_size=1,torch_threads=2),
 failure_policy='checkpoint failed query and stop on execution failure/OOM; wait before loading/prefill if insufficient headroom; no silent retry or reduced input',
 inference_call_upper_bound=390)
def stamp():return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,v):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);t=p.with_name(p.name+f'.{os.getpid()}.{threading.get_ident()}.tmp')
 t.write_text(json.dumps(v,ensure_ascii=False,allow_nan=False,indent=2)+'\n');t.replace(p)
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def iou(a,b):return max(0.,min(a[1],b[1])-max(a[0],b[0]))/max(1e-12,max(a[1],b[1])-min(a[0],b[0])) if a and b else 0.
def parse_ground(text,duration,eos_reached):
 number=r'(?:[0-9]+(?:\.[0-9]+)?)'
 matches=re.findall(r'The event happens in\s+('+number+r')\s*-\s*('+number+r')\s+seconds',text,flags=re.I)
 span=[float(x) for x in matches[0]] if len(matches)==1 else None
 valid=bool(span and eos_reached and all(math.isfinite(x) for x in span) and 0<=span[0]<span[1]<=duration+1e-3)
 return dict(span=span if valid else None,raw_span=span,valid=valid,parse_status='valid' if valid else 'missing_or_multiple_span' if span is None else 'truncated' if not eos_reached else 'invalid_interval')
def parse_queries(text,eos_reached,original_query='',arm=None):
 decoder=json.JSONDecoder();obj=None
 for m in re.finditer(r'\{',text):
  try:
   candidate,_=decoder.raw_decode(text[m.start():])
   if isinstance(candidate,dict) and 'queries' in candidate:obj=candidate;break
  except ValueError:pass
 result=dict(parsed=obj,status='invalid_json_schema',ambiguous=None,queries=[],rejected_queries=[],duplicate_queries=0,normalization=[])
 if not eos_reached:result['status']='truncated';return result
 if not isinstance(obj,dict) or not isinstance(obj.get('ambiguous'),bool) or not isinstance(obj.get('queries'),list):return result
 result['ambiguous']=obj['ambiguous'];raw=obj['queries']
 if not 1<=len(raw)<=3 or (arm in ('conditioned_branches','unconditioned_branches') and obj['ambiguous'] is False and len(raw)!=1):result['status']='invalid_query_count';return result
 normalized=[]
 for index,item in enumerate(raw):
  if isinstance(item,str) and item.strip():
   normalized.append(dict(query=item.strip(),interpretation='unspecified (string-only output)'))
   result['normalization'].append(dict(index=index,kind='string_to_query_object'))
  elif isinstance(item,dict) and isinstance(item.get('query'),str) and item['query'].strip():
   interpretation=item.get('interpretation')
   if interpretation is None or (isinstance(interpretation,str) and not interpretation.strip()):
    interpretation='unspecified (explanation absent)'
    result['normalization'].append(dict(index=index,kind='missing_interpretation'))
   elif not isinstance(interpretation,str):return result
   normalized.append(dict(query=item['query'].strip(),interpretation=interpretation.strip()))
  else:return result
 seen=set()
 for item in normalized:
  q=item['query']
  # Explicit timestamp leakage filter. It is a mechanical guard, not semantic validation.
  times=re.findall(r'\b\d+(?:\.\d+)?\s*(?:seconds?|secs?|minutes?|mins?|frames?)\b|\b\d{1,2}:\d{2}(?::\d{2})?\b',q,flags=re.I)
  if any(t.lower() not in original_query.lower() for t in times):
   result['rejected_queries'].append(dict(**item,reason='new_numeric_timestamp'));continue
  if q in seen:result['duplicate_queries']+=1;continue
  seen.add(q);result['queries'].append(item)
 result['status']='valid' if not result['rejected_queries'] and not result['duplicate_queries'] else 'valid_filtered'
 return result
def generator_prompt(query,baseline,arm):
 text=('Inspect the full video and original query. Write queries for an independent temporal grounder. '
       'Do not put timestamps, frame numbers, the proposed answer or instructions about where to search into rewritten queries. '
       'Retain the requested actor, action, object and temporal relations. Do not invent visible facts or silently change the task.\n'
       f'Original query: {json.dumps(query,ensure_ascii=False)}\n')
 if arm!='unconditioned_branches':text+=f'A previous independent grounder proposed: {json.dumps(baseline,ensure_ascii=False)}. This may be wrong; inspect the full video and do not assume it is correct.\n'
 if arm=='conditioned_paraphrases':
  text+=('Return one to three meaning-preserving paraphrases of the original query. Describe the SAME interpretation and target event; vary wording only. '
         'Do not introduce alternative meanings or occurrences. Set ambiguous to whether the original query admits multiple reasonable meanings, but keep all paraphrases equivalent. ')
 else:
  text+=('Decide whether the query genuinely admits distinct plausible meanings in this video. If so, return up to three explicit queries representing them. '
         'Distinguish actor, action sense, object, occurrence or boundary meaning only when supported. '
         'If the query is clear return exactly one faithful query and ambiguous=false. Do not invent ambiguity or fill the list with synonyms. ')
 return text+'Return only JSON: {"ambiguous":true or false,"queries":[{"query":"standalone query","interpretation":"brief intended meaning"}]}.'

