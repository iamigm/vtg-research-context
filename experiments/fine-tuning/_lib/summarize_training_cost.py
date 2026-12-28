"""Reconcile the first two complete Train epochs with independent warm replays.

From fine-tuning run python3 -B _lib/summarize_training_cost.py after replay.
Training and replay timing distributions are intentionally kept separate.
"""
from collections import Counter
from pathlib import Path
from statistics import mean, median
import csv, json, io, math
from provenance import ART, ROOT, LIB, read, save, sha, write
from image_reasoning import core as cc
from voi import core as vc

OUT=cc.RUN/'training_profile/metrics'
NAMES=dict(A='Entropy RL',B='tIoU RL',C='Observation Only')
def avg(rows):
    return {k:mean(r.get(k,0.) for r in rows) for k in sorted(set().union(*(r.keys() for r in rows)))}

def csvout(path,rows):
    buf=io.StringIO()
    w=csv.DictWriter(buf,fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
    write(path,buf.getvalue())

def analyse_training():
    base=read(vc.META/'run.json')
    new=read(cc.META/'run.json')
    assert cc.signature()==new['code']
    for key in ['split_sha256','order_sha256','initial_sha256','model_sha256','rollouts','queries_per_update','seed']:
        assert new[key]==base[key]
    order=read(vc.ORDER)['epochs']
    ledgers={a:[] for a in NAMES}
    ids={}
    for a in NAMES:
        train=(cc.RUN if a=='C' else vc.RUN)/'training'/a
        if a!='C':
            info=read(train/'complete.json')
            assert all(sha(vc.MOD/k)==v for k,v in info['code'].items() if k!='core.py')
            assert info['groups_sha256']==sha(train/'groups.jsonl')
        for step in range(1,129):
            epoch=(step-1)//64+1
            ledger=read(train/'steps'/f'{step:04d}.json')
            assert (a,step,epoch)==(ledger['arm'],ledger['step'],ledger['epoch'])
            xs=[]
            for i in range(4):
                key=order[epoch-1][(step-1)%64*4+i]
                if a=='C':
                    assert ledger['order'][i]==key
                    f=cc.group_path('train','C',epoch,key)
                    assert ledger['groups'][key]==sha(f)
                    g=read(f)
                else:g=ledger['groups'][i]
                assert (key,step,epoch,42+4*(step-1)+i)==(g['sample_key'],g['step'],g['epoch'],g['seed'])
                assert len(g['rollouts'])==4
                assert (vc.RUN/'cache/pixels'/key/'extra.npy').is_file()
                if a=='A':ids[epoch,key]=(g['initial_input']['input_hash'],g['initial']['ids'])
                else:assert ids[epoch,key]==(g['initial_input']['input_hash'],g['initial']['ids'])
                xs.append(measure(g))
            # Optimizer/update time minus the measured sub-intervals, averaged over four groups.
            residual=(ledger['seconds']-sum(x['group'] for x in xs))/4
            for x in xs:
                x['residual']+=residual
                x['step_per_group']=ledger['seconds']/4
                ledgers[a].append(x)
    assert len(ids)==512
    return ledgers

def measure(g):
    a=g['arm']
    t=g['timing']
    group=g['seconds']
    ro=g['rollouts']
    tied=g['tied']
    assert tied==(min(g['rewards'])==max(g['rewards']))
    n=g['initial_input']['visual_tokens']
    reader_key='merged_input' if a=='C' else 'observation'
    m=sum(r[reader_key]['visual_tokens'] for r in ro)
    assert all(4*r[reader_key]['visual_tokens']==m for r in ro)
    unique=0
    if a=='C':
        prep=t['preparation']
        cold=t['baselines']
        reader=t['reader']
        assert all([s['field'] for s in rr['actions']]==['timestamp','prediction']*3 for rr in ro)
        assert all(('gradient_replay' in rr)!=tied for rr in ro)
        lens=[max(len(rr['actions'][i]['ids']) for rr in ro)-1 for i in range(6)]
        calls=sum(lens)
        prediction_calls=sum(lens[1::2])
        policy_tokens=sum(r['policy_tokens'] for r in ro)/4
        vpol=n+sum(o['observation']['visual_tokens'] for r in ro for o in r['rounds'])
        assert vpol==m-3*n
        vreplay=m if not tied else 0
        pairs=set()
        all_inputs=[r[reader_key] for r in ro]
        if cold:all_inputs.append(g['uniform_input'])
        for inp in all_inputs:
            frames=inp['frame_ids']
            pairs.update(zip(frames[::2],frames[1::2]))
        unique=len(pairs)*math.prod(g['initial_input']['hw'])//1024
        baseline_tokens=(n+g['uniform_input']['visual_tokens']) if cold else 0
    else:
        # A cache hit returns a historic duration in initial. It is never added to setup.
        cold=t['initial'] if t['setup']>=t['initial'] else 0.
        prep=t['setup']-cold+t['packing']
        reader=t['answer']
        calls=len(ro[0]['request']['digit_logits'])-1
        assert all(len(r['request']['digit_logits'])==calls+1 for r in ro)
        prediction_calls=0
        policy_tokens=sum(len(r['request']['ids']) for r in ro)/4
        vpol=n
        vreplay=0 if tied else n
        baseline_tokens=n if cold else 0
    residual=group-prep-cold-t['policy']-reader-t['backward']
    return dict(epoch=g['epoch'],seed=g['seed'],group=group,tied=tied,
                prep=prep,baseline=cold,policy=t['policy'],reader=reader,grpo=t['backward'],residual=residual,
                ar_calls=calls,prediction_calls=prediction_calls,policy_tokens_per_rollout=policy_tokens,
                initial_tokens=n,policy_visual=vpol,reader_visual=m,replay_visual=vreplay,
                baseline_visual=baseline_tokens,unique_C_visual=unique,initial_frames=g['initial_input']['frames'],
                final_frames=ro[0][reader_key]['frames'])

def summarize(rows,a):
    times=avg([{k:v for k,v in r.items() if k not in ('epoch','seed')} for r in rows])
    n=len(rows)
    active=[r for r in rows if not r['tied']]
    assert math.isclose(sum(times[k] for k in ('prep','policy','baseline','reader','grpo','residual')),times['step_per_group'],abs_tol=1e-6)
    tokens=sum(times[k] for k in ('policy_visual','reader_visual','replay_visual','baseline_visual'))
    return dict(groups=n,unique_queries=256,ties=n-len(active),baseline_uncached=sum(r['baseline']>0 for r in rows),
                grpo_if_active=mean(r['grpo'] for r in active),group_if_tied=mean(r['group'] for r in rows if r['tied']),
                group_if_active=mean(r['group'] for r in active),median_group=median(r['group'] for r in rows),
                visual_tokens=tokens,duplicate_visual_fraction=1-times['unique_C_visual']/tokens if a=='C' else None,
                means=times)

def main():
    rows=analyse_training()
    summaries={}
    raw_csv=[]
    for name,epochs in [('epoch_1',[1]),('epoch_2',[2]),('both',[1,2])]:
        block={a:summarize([x for x in rows[a] if x['epoch'] in epochs],a) for a in rows}
        summaries[name]=block
        for a,o in block.items():
            t=o['means']
            raw_csv.append(dict(window=name,method=NAMES[a],train_queries=256,query_visits=o['groups'],
                 ties=o['ties'],initial_and_uniform_reader_s=t['baseline'],setup_and_packing_s=t['prep'],
                 policy_including_online_take_s=t['policy'],final_reader_s=t['reader'],grpo_including_vision_s=t['grpo'],
                 other_s=t['residual'],step_seconds_per_query=t['step_per_group'],grpo_when_active_s=o['grpo_if_active'],
                 policy_batch_decode_calls=t['ar_calls'],policy_prefills=6 if a=='C' else 1,
                 visual_tokens_per_group=o['visual_tokens']))
    profile=read(OUT/'replay.json')
    frames=read(OUT/'cpu_frames.json')
    assert profile['complete'] and frames['complete']
    if profile['code_sha']!=sha(LIB/'profile_training_cost.py'):
        # The original replay printed each event immediately but its final JSON
        # retained an alias of the last vision_calls list. Use the per-query log.
        import hashlib
        prev=(LIB/'profile_training_cost.py').read_text().replace('vision_calls=list(self.vis),','vision_calls=self.vis,')
        assert hashlib.sha256(prev.encode()).hexdigest()==profile['code_sha']
        log=OUT.parent/'logs/replay.log'
        emitted=[json.loads(l) for l in log.read_text().splitlines() if l.startswith('{"at":')]
        replayed=[x for x in emitted if x['epoch']==2]
        assert len(replayed)==len(profile['records'])==9
        assert all({**row,'vision_calls':x['vision_calls']}==x for x,row in zip(replayed,profile['records']))
        profile.update(records=replayed,vision_calls_source='../logs/replay.log',log_sha256=sha(log))
        save(OUT/'replay.json',profile)
    assert frames['code_sha']==sha(LIB/'profile_frame_cost.py')
    res={}
    table=[]
    for a in NAMES:
        group=sorted((r for r in profile['records'] if r['arm']==a),key=lambda r:r['seed'])
        assert [x['seed'] for x in group]==[298,299,300]
        for r in group:
            orig=rows[a][r['seed']-42]
            assert r['verified'] and r['tied']==orig['tied']
            assert r['counts']['ar_calls']==orig['ar_calls'] and r['counts']['prefill']==(6 if a=='C' else 1)
            assert r['counts']['vision_policy']==(4 if a=='C' else 1)
            for what in ('policy','reader','replay'):
                assert sum(n for k,n in r['vision_calls'] if k==what)==orig[what+'_visual']
            assert r['counts'].get('vision_replay',0)==(0 if r['tied'] else (4 if a=='C' else 1))
            assert math.isclose(sum(r['components'].values()),r['seconds'],abs_tol=1e-7)
            assert math.isclose(orig['group'],r['train_seconds'])
        res[a]=dict(replay_s=mean(r['seconds'] for r in group),original_group_s=mean(r['train_seconds'] for r in group),
                    seconds=avg([r['components'] for r in group]),nested_s=avg([r['subtimers'] for r in group]),
                    counts=avg([r['counts'] for r in group]),ties=sum(r['tied'] for r in group))
        table.append(dict(method=NAMES[a],queries=3,rollouts=12,ties=res[a]['ties'],
                          **{k+'_s':v for k,v in res[a]['seconds'].items()},total_s=res[a]['replay_s'],
                          same_three_original_s=res[a]['original_group_s']))
    cpu=frames['records']
    assert len(cpu)==16 and sum(r['input_hashes_verified'] for r in cpu)==288
    detail=dict(n=16,mean_s=mean(r['seconds'] for r in cpu),nested_s=avg([r['timing'] for r in cpu]),calls=avg([r['calls'] for r in cpu]))
    csvout(OUT/'training.csv',raw_csv)
    csvout(OUT/'replay.csv',table)
    save(OUT/'summary.json',dict(methods=NAMES,scope='Charades-TimeLens pilot Train 256, epochs 1 and 2 only',
        units='seconds per query visit of four rollouts; step seconds divided by four queries',
        original=summaries,shared_gpu_replay=res,warm_cpu_frames=detail,
        definitions=dict(original='Unmodified training clocks. Policy includes online take in C. Reader and GRPO include vision. A/B prepare outside the group is in residual. A/B cache misses inferred by initial <= setup.',
            step='Excludes Val and checkpoint writes. C includes per-query record saves, A/B step timer stops before writing the step.',
            replay='First three queries of step 65. Warm-up excluded. Synchronized shared H200 with Val running. No parameter update. Vision is timed across all stages and subtracted from prefill, frozen reader and GRPO.',
            prefill='A/B _prefill, C six model forwards including multimodal fusion, minus vision.',
            decode='Policy collection minus prefill, vision and online take. Includes sampling, prompt assembly, host transfers outside the forward, KV and loop overhead.',
            preprocess='CPU input prep including setup and packing, with the 12 online take calls recovered from C policy. No raw video decoding on replay.',
            nested='Nested timers overlap and must not be summed. CPU sample is every 16th query by duration starting at zero-based index 8, warm RGB and PNG verification caches.',
            duplicates='One minus unique ordered frame pair visual tokens divided by all encoder output tokens across the same query, pooled. Not a speedup estimate.'),
        scripts={p.name:sha(p) for p in [Path(__file__),LIB/'profile_training_cost.py',LIB/'profile_frame_cost.py']}))
    print((OUT/'training.csv').read_text(),(OUT/'replay.csv').read_text(),detail)
    for name in summaries:
        print(name,[(a,o['baseline_uncached'],o['duplicate_visual_fraction'],o['means']['prediction_calls']) for a,o in summaries[name].items()])
if __name__=='__main__':main()
