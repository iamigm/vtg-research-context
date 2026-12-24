"""Read-only integrity audit, including the committed prefix of an active run."""
import json, math
from collections import Counter,defaultdict
import numpy as np
from . import core as c
from . import rewards

def same(a,b):
    assert math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-12),(a,b)

def inspect_training(g):
    prior=g['candidates']
    assert prior['prior_sha256']==c.digest([prior['intervals'],prior['p0']])
    if not prior['reason']:
        assert 2<=len(prior['intervals'])<=9
        lp=np.array(prior['logp'])
        prob=np.exp(lp-lp.max())
        np.testing.assert_allclose(prob/prob.sum(),prior['p0'],atol=1e-14)
        assert all(ids[-1]==prior['eos_id'] for ids in prior['teacher_ids'])
        same(float(np.exp(lp).sum()),prior['mass'])
    nodes={n['id']:n for n in g['nodes']}
    assert len(nodes)==6
    if 'common_G_diagnostic' in g:nodes['common_G']=g['common_G_diagnostic']
    pairs=defaultdict(list)
    ids=defaultdict(set)
    for r in g['rollouts']:
        branch=r['rounds'][g['branch_turn']-1]
        observed=[a for a in r['messages'] if 'logp' in a]
        assert len(observed)==3 and all(a['turn']==g['branch_turn'] for a in observed)
        for a in observed:
            assert a['advantage']==nodes[a['node_id']]['advantage']
            ids[a['node_id']].add((a['start'],tuple(a['ids'])))
        if 'B' in branch['nodes']:
            prev=([g['initial']]+[t['prediction'] for t in r['rounds']])[g['branch_turn']-1]
            same(nodes[branch['nodes']['B']]['reward'],r['final']['iou']-prev['iou'])
    for n in g['nodes']:
        assert sum(len(seq) for start,seq in ids[n['id']])==n['tokens']
        pairs[n['field'],n['parent']].append(n)
        if n['field']=='G' and n.get('joint'):
            result=rewards.belief(prior['intervals'],prior['p0'],n['q'])
            for key in ('evpi','jsd'):same(result[key],n[key])
            if n.get('gate'):
                gate=n['gate']
                expected,_=rewards.gate(gate['premise'],gate['interpretation'],result['evpi'])
                assert expected==n['reward']
        if n['field']=='a' and n.get('likelihood'):
            assert n['before_image']
            h=nodes[n['parent']]
            result=rewards.observation(h['joint'],n['likelihood'])
            same(result['eig'],n['reward'])
            assert result['eig']<=h['jsd']+1e-10
    assert len(pairs)==3 and len(ids)==6
    for pair in pairs.values():
        assert len(pair)==2
        a,b=pair
        if a['advantage'] is None or b['advantage'] is None:
            assert a['advantage'] is b['advantage'] is None
            assert any(x['reward'] is None or x['comparison']=='duplicate_pair' for x in pair)
        elif a['identity']==b['identity']:assert a['advantage']==b['advantage']==0.
        else:
            same((a['reward']-b['reward'])/2,a['advantage'])
            same(-a['advantage'],b['advantage'])

def audit():
    import torch
    from .train import validate,events
    from safetensors.torch import load_file
    torch.set_num_threads(1)
    config=c.read(c.META/'run.json')
    assert config['code']==c.signature() and config['split_sha256']==c.SPLIT==c.sha(c.MANIFEST)
    assert config['run_id']==c.RUN_ID and config['initial_sha256']==c.sha(c.BASE)
    assert c.read(c.VALID/'smoke.json')['config_sha256']==c.digest(config)
    assert c.read(c.VALID/'smoke_view.json')['branches']
    plan=c.read(c.META/'schedule.json')
    assert c.digest(plan)==config['schedule_sha256']
    samples={s['sample_key']:s for section in c.public_split().values() for s in section}
    assert len(samples)==608 and len({s['video_id'] for s in samples.values()})==608
    batches=events()
    completed=0
    paths=Counter()
    active=Counter()
    used=defaultdict(set)
    labels={}
    results=defaultdict(list)
    for event in batches:
        scope,epoch,keys=event['split'],event['epoch'],event['keys']
        if scope not in labels:labels[scope]=c.allowed_labels(scope)
        assert set(keys)<=set(c.keys(scope)) and not used[scope,epoch].intersection(keys)
        used[scope,epoch].update(keys)
        if scope=='train':
            completed+=1
            assert len(used['val',epoch-1])==96 and completed==event['step']
            step=c.read(c.RUN/'training/steps'/f'{completed:04d}.json')
            assert step['order']==keys and len(keys)==4
            assert sorted(plan[k][epoch-1]['kind'] for k in keys)==['Ga','Ga','aB','aB']
        for key in keys:
            path=c.group_path(scope,epoch,key)
            g=c.read(path)
            assert g['config_sha256']==c.digest(config)
            scores=validate(g,samples[key],c.ARM,scope,epoch,labels[scope][key])
            paths[scope]+=len(scores)
            if scope=='train':
                assert c.sha(path)==step['groups'][key] and g['step']==completed
                sch=plan[key][epoch-1]
                assert (g['branch_type'],g['branch_turn'],g['seed'])==(sch['kind'],sch['turn'],sch['seed'])
                inspect_training(g)
                active.update(n['comparison'] for n in g['nodes'])
            else:
                results[scope,epoch].extend(scores)
    changed=None
    if completed:
        state=torch.load(c.RUN/'training/resume.pt',weights_only=True,map_location='cpu')
        assert state['config_sha256']==c.digest(config) and state['step']>=completed
        assert c.sha(c.RUN/'training/steps'/('%04d.json'%state['step']))==state['step_sha256']
        assert len(state['params'])==len(state['opt']['state'])==144
        assert all(int(v['step'])==state['step'] for v in state['opt']['state'].values())
        base=load_file(str(c.BASE))
        changed=sum(not torch.equal(t,base[k]) for k,t in state['params'].items())
        assert all(torch.isfinite(x).all() for x in state['params'].values())
    for (scope,epoch),scores in results.items():
        seal=c.group_path(scope,epoch,c.keys(scope)[0]).parent.parent/'complete.json'
        if len(scores)==len(c.keys(scope)) and seal.exists():
            r=c.read(seal)
            same(r['miou'],math.fsum(scores)/len(scores))
            for t in (.3,.5,.7):same(r['recall'][str(t)],sum(v>=t for v in scores)/len(scores))
            assert r['weights_sha256']==c.sha(c.checkpoint(epoch))
            for key,h in r['groups'].items():assert h==c.sha(c.group_path(scope,epoch,key))
    if paths['test']:
        best=max(range(4),key=lambda e:(math.fsum(results['val',e]),-e))
        assert completed==192 and best==c.read(c.META/'selection.json')[c.ARM]['epoch']
        assert len(used['test',best])==paths['test']<=256
    return dict(run_id=c.RUN_ID,at=c.stamp(),verified=True,optimizer_steps=completed,paths=dict(paths),
                node_comparisons=dict(active),changed_adapter_tensors=changed,
                counts={f'{s}_{e}':len(v) for (s,e),v in used.items()})

if __name__=='__main__':
    print(c.encode(audit()))

