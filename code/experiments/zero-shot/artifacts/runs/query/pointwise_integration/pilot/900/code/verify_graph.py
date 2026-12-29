"""Paired replay on 50 already completed single-row generations. No predictions written."""
from study import *
from decode_graph import GraphDecoder
import inference as inf
import pointwise_probe_runtime as rt
def targets():
    # Sample across input lengths, datasets, conditions, EOS and max-length endings.
    dl=collections.defaultdict(list)
    for r in readqueries():
        if all(inf.checkpoint(A/'checkpoints',r['sample_key'],m).exists() for m in METHODS):
            dl[r['dataset']].append(r)
    rows=[]
    for ds in sorted(dl):
        g=sorted(dl[ds],key=lambda q:q['greedy_input_tokens'])
        rows += [g[0],g[len(g)//2],g[-1]]
    rows.append(min(dl['charades-timelens'],key=lambda r:digest(r['sample_key'])))
    out=[]
    for i,row in enumerate(rows):
        ms=[METHODS[i],METHODS[(i+4)%10]]
        for j in range(3):
            ms.append('T+'+LABELS[(i*3+j)%9])
        out.append((row,ms))
    return out
def run():
    start=time.monotonic()
    target=targets()
    engine=rt.load_model();torch=engine.torch
    recs=[];overheads=[]
    with torch.inference_mode():
        dec=GraphDecoder(engine)
        for row,methods in target:
            k=row['sample_key'];seqs=inf.tails(engine,row)
            item=inf.inputs(engine,row)
            state=rt.b_prefill(engine,item)
            for m in methods:
                ref=inf.load_valid(inf.checkpoint(A/'checkpoints',k,m),k,m)
                assert ref['batch_size']==1
                t0=time.monotonic()
                new=dec.generate(engine,[m],seqs,item,state)[m]
                assert new['input_sha256']==ref['input_sha256']
                same=ref['ids']==new['ids']
                diff=next((j for j,(a,b) in enumerate(zip(ref['ids'],new['ids'])) if a!=b),None)
                r=dict(key=k,method=m,exact_tokens=same,exact_text=new['raw']==ref['raw'],eos=ref['eos'],first_difference=diff,
                       old_tokens=len(ref['ids']),new_tokens=len(new['ids']),input_tokens=ref['input_tokens'],
                       old_seconds=ref['batch_wall_seconds'],new_seconds=new['batch_wall_seconds'],including_capture=time.monotonic()-t0,
                       same_parsed=parse(new['raw'])==parse(ref['raw']))
                print(json.dumps(r),flush=True);recs.append(r)
            del state,item
        for mode in 'VT':
            a=[r for r in recs if r['method'][0]==mode]
            print(mode,'exact',sum(r['exact_tokens'] for r in a),'of',len(a),
                  'seconds',sum(r['old_seconds'] for r in a),sum(r['new_seconds'] for r in a),flush=True)
        report=dict(timestamp=stamp(),elapsed=time.monotonic()-start,model=MODEL.name,code=sha(CODE/'decode_graph.py'),
                    peak_allocated_bytes=torch.cuda.max_memory_allocated(),peak_reserved_bytes=torch.cuda.max_memory_reserved(),
                    captures=dec.captures,capture_seconds=dec.capture_seconds,rows=recs,
                    passed={mode:all(r['exact_tokens'] and r['exact_text'] for r in recs if r['method'][0]==mode) for mode in 'VT'})
        write(VALID/'cuda_graph.json',report)
        print('Complete',report['passed'],flush=True)
if __name__=='__main__':run()

