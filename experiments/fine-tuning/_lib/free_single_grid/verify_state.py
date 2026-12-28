"""Read-only audit for the current run. Does not open unseen evaluation labels."""
from .core import *
import math

def check():
    cfg=read(META/'run.json')
    assert cfg['code']==signature() and cfg['initial_sha256']==sha(BASE)
    assert cfg['split_sha256']==sha(MANIFEST) and cfg['order_sha256']==sha(ORDER)
    assert cfg['schedule_sha256']==digest(read(META/'schedule.json'))
    state=dict(run_id=cfg['run_id'],last=read(META/'progress.json'),counts={},steps={})
    checks=[]
    for arm in ARMS:
        for mode in ('train','greedy'):
            first=VALID/'smoke'/f'{arm}_{mode}_0.json'
            if not first.is_file():continue
            # Logit probes are batch diagnostics on the leading example, not independent
            # measurements per trajectory. Every trajectory has separate mask/RoPE checks.
            audits=read(first)['rollouts'][0]['audit']
            for key in ['on','off']:
                checks.extend(audits[key])
            for i in (0,1):
                file=first.with_name(f'{arm}_{mode}_{i}.json')
                if not file.exists():continue
                g=read(file)
                assert g['initial']['cache_verified']
                for r in g['rollouts']:
                    assert len(r['action_ranges'])==6 and len(r['image_spans'])==3
                    assert all(r['context_ids'][lo:hi]==a['ids'] for (lo,hi),a in zip(r['action_ranges'],r['actions']))
                    assert r['image_spans'][2][1]<r['rounds'][2]['answer_start']<r['final_start']
                    if mode=='train':
                        assert r['qa']['positions_checked'] and r['gradient_replay']['positions_checked']
                        assert math.isfinite(r['gradient_replay']['replay_mean_abs'])
        steps=sorted((RUN/'training'/arm/'steps').glob('*.json'))
        state['steps'][arm]=len(steps)
        for i,step in enumerate(steps,1):
            g=read(step)
            assert g['step']==i and g['arm']==arm and len(g['groups'])==4
            assert all(sha(group_path('train',arm,g['epoch'],k))==v for k,v in g['groups'].items())
        for scope,epochs in [('val',range(4)),('test',[None])]:
            for epoch in epochs:
                folder=group_path(scope,arm,epoch,'x').parent
                if not folder.exists():continue
                assert scope!='test' or (META/'selection.json').is_file()
                done={p.stem for p in folder.glob('*.json') if not p.name.startswith('.')}
                assert done<=set(keys(scope))
                seal=folder.parent/'complete.json'
                if seal.exists():
                    row=read(seal)
                    assert done==set(row['groups'])==set(keys(scope))
                    assert all(sha(folder/(k+'.json'))==h for k,h in row['groups'].items())
                state['counts'][str(folder.relative_to(RUN))]=len(done)
    if checks:
        assert all(c['mask'] and c['rope'] for c in checks)
        state['batch_logit_probes']=dict(n=len(checks),same_top1=sum(c['top1_same'] for c in checks),
            max_relative_error=max(c['rel'] for c in checks))
    if (VALID/'smoke.json').exists():
        state['profile']={k:read(VALID/'smoke.json')[k] for k in ('train_batch_size','eval_batch_size')}
    return state

if __name__=='__main__':print(encode(check()))
