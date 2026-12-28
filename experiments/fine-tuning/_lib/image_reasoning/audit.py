"""Recheck saved token masks, histories, selection and hashes on CPU before publishing."""
from collections import Counter
import math
from .core import (RUN,VALID,META,ARMS,BASE,STEPS,group_path,checkpoint,read,save,
                   digest,sha,stamp,keys,signature)

FIELDS={
    'C':['timestamp','prediction'],
    'D':['purpose','timestamp','caption','assessment','prediction'],
    'E':['purpose','hypothesis','timestamp','verification','assessment','prediction']
}

def check_group(g):
    counts=Counter(groups=1)
    key=g['sample_key']
    for r in g['rollouts']:
        ids=r['context_ids']
        assert digest(ids)==r['context_sha256']
        start=r['actions'][0]['start']
        assert start>=g['initial_input']['input_tokens']+len(g['initial']['ids'])
        n=g['initial_input']['input_tokens']
        assert ids[n:n+len(g['initial']['ids'])]==g['initial']['ids']
        prev=n+len(g['initial']['ids'])
        num=0
        for a in r['actions']:
            i=a['start']
            values=a['ids']
            assert i>prev and ids[i:i+len(values)]==values and len(a['logp'])==len(values)
            assert all(math.isfinite(x) and x<=1e-6 for x in a['logp'])
            assert a['text'] in r['reader_history']
            prev=i+len(values)
            num+=len(values)
            counts['format_retries']+=int(a['field']=='retry')
            counts['truncated_turns']+=int(not a['eos'])
        assert prev==len(ids) and num==r['policy_tokens']
        assert g['initial']['answer'] in r['reader_history']
        seen=set(g['initial_input']['frame_ids'])
        for j,t in enumerate(r['rounds'],1):
            acts=[a for a in r['actions'] if a['turn']==j]
            assert [a['field'] for a in acts if a['field']!='retry']==FIELDS[g['arm']]
            assert sum(len(a['ids']) for a in acts)==t['policy_tokens']
            assert t['prediction']['ids']==acts[-1]['ids']
            selected=[a for a in acts if a['field'] in ('timestamp','retry')]
            assert t['timestamp_raw']==selected[-1]['text'] and math.isfinite(t['requested'])
            m=t['observation']
            assert m['seconds']==t['requested']
            assert len(m['frame_ids'])==len(set(m['frame_ids']))==2*g['budgets'][j-1]
            assert seen.isdisjoint(m['frame_ids']) and len(m['images'])==len(m['source_pts'])==len(m['frame_ids'])
            seen.update(m['frame_ids'])
            for p in m['source_pts']:assert f'{p:.6f}' in r['reader_history']
            counts['observations']+=1
            counts['outside_video']+=int(not m['in_range'])
            counts['invalid_updates']+=int(t['prediction']['failure'] is not None)
        assert sorted(seen)==r['merged_input']['frame_ids'] and len(seen)==len(g['uniform_input']['frame_ids'])
        if g['split']=='train':
            if not g['tied']:assert r['gradient_replay']['tokens']==num
            if g['tied']:assert g['loss']==0. and not any(g['advantages'])
        if g['split']=='test' and g['arm'] in ('D','E'):
            assert r['images_only']['ids']
            counts['ablations']+=1
        counts['rollouts']+=1
        counts['invalid_final']+=int(r['final']['failure'] is not None)
        counts['policy_tokens']+=num
    assert [r['final']['iou'] for r in g['rollouts']]==g['rewards'],key
    return counts

def verify_smoke():
    s=read(VALID/'smoke.json')
    assert s['passed'] and s['code']==signature() and len(s['greedy_checks'])==6
    summary={}
    for name in ('greedy','smoke'):
        for arm in ARMS:
            rows=Counter()
            for i in range(2):
                g=read(VALID/f'{name}_{arm}_{i}.json')
                rows.update(check_group(g.get('group',g)))
            summary[f'{name}_{arm}']=dict(rows)
    assert sum(v['rollouts'] for v in summary.values())==30
    return summary

def verify_all():
    cfg=read(META/'run.json')
    selected=read(META/'selection.json')
    config=digest(cfg)
    assert cfg['code']==signature()
    assert cfg['initial_sha256']==sha(BASE)
    stats={}
    for arm in ARMS:
        folder=RUN/'training'/arm
        c=read(folder/'complete.json')
        assert c['steps']==STEPS and c['config_sha256']==config
        steps=[read(folder/'steps'/f'{j:04d}.json') for j in range(1,STEPS+1)]
        assert digest(steps)==c['checksums']
        counts=Counter()
        for ep in range(1,4):
            seen=set()
            for st in steps[(ep-1)*64:ep*64]:
                assert st['arm']==arm and st['epoch']==ep and len(st['groups'])==4
                for k,h in st['groups'].items():
                    p=group_path('train',arm,ep,k)
                    assert k not in seen and sha(p)==h
                    seen.add(k)
                    g=read(p)
                    assert g['policy_step']==st['step']-1 and g['config_sha256']==config
                    counts.update(check_group(g))
            assert seen==set(keys('train'))
        assert counts['rollouts']==3072
        stats['train_'+arm]=dict(counts)
        for split,epochs in [('val',range(4)),('test',[selected[arm]['epoch']])]:
            counts=Counter()
            for ep in epochs:
                folder=group_path(split,arm,ep,'sample').parent.parent
                meta=read(folder/'complete.json')
                assert meta['weights_sha256']==sha(checkpoint(arm,ep))==c['checkpoints'][str(ep)]
                assert meta['config_sha256']==config and set(meta['groups'])==set(keys(split))
                for k,h in meta['groups'].items():
                    path=group_path(split,arm,ep,k)
                    assert sha(path)==h
                    g=read(path)
                    assert g['weights_sha256']==meta['weights_sha256'] and g['epoch']==ep
                    counts.update(check_group(g))
            assert counts['rollouts']==(384 if split=='val' else 256)
            stats[split+'_'+arm]=dict(counts)
    report=dict(at=stamp(),smoke=verify_smoke(),records=stats,passed=True)
    save(VALID/'trajectory_audit.json',report)
    return report

