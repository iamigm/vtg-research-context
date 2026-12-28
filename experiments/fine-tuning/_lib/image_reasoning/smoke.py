"""Check real, free-running four-branch dialogues on short and long Train videos."""
import math
import torch
from .core import (ARMS,BASE,VALID,MANIFEST,read,save,stamp,stage,signature,sha,
                   allowed_labels,public_split,order,digest)
from .train import validate
from .policy import timestamp
from voi.answers import advantages

def run(model,split):
    cfg=signature()
    labels=allowed_labels('train')
    checks=[];greedy_checks=[]
    assert advantages([.25]*4)==[0.]*4
    assert timestamp('3.51 s')==3.51 and timestamp('01:20.35')==80.35
    sample0=split['train'][0]
    longest=max(split['train'],key=lambda s:s['D'])
    assert longest['D']>sample0['D']
    for arm in ARMS:
        model.reset()
        # Exercise single-sequence cached FlashAttention in addition to the four-branch path.
        for i,s in enumerate([sample0,longest]):
            k=s['sample_key']
            stage('smoke greedy start',arm=arm,sample=k)
            with torch.no_grad():
                g=model.group(s,arm,'smoke_greedy',0,42,labels[k],smoke=True)
            validate(g,s,arm,'smoke_greedy',0,labels[k])
            r=g['rollouts'][0]
            assert r['audit']['positions_checked'] and all(p.grad is None for p in model.params.values())
            save(VALID/f'greedy_{arm}_{i}.json',g)
            summary=dict(arm=arm,sample=k,peak_gib=g['peak_gib'],seconds=g['seconds'],
                         final=r['final']['answer'],requests=[t['requested'] for t in r['rounds']])
            stage('smoke greedy verified',**summary)
            greedy_checks.append(summary)
        for i,s in enumerate([sample0,longest]):
            k=s['sample_key']
            model.model.zero_grad(set_to_none=True)
            stage('smoke start',arm=arm,sample=k,seconds_of_video=s['D'])
            rec=model.group(s,arm,'train',0,42+i,labels[k],smoke=True)
            validate(rec,s,arm,'train',0,labels[k])
            params=list(model.params.values())
            assert {id(x) for x in params}=={id(x) for x in model.model.parameters() if x.requires_grad}
            assert all(p.grad is None for p in model.model.parameters() if not p.requires_grad)
            assert all(p.grad is not None for p in params)
            norm=float(torch.nn.utils.clip_grad_norm_(params,1.,error_if_nonfinite=True))
            if rec['tied']:assert norm==0
            else:
                assert norm>0
            replay=[r['gradient_replay']['replay_mean_abs'] for r in rec['rollouts']]
            for r in rec['rollouts']:
                assert r['audit']['positions_checked'] and r['audit']['policy_tokens']==r['gradient_replay']['tokens']
                assert r['gradient_replay']['replay_mean_abs']<.25,r['gradient_replay']
                for j,a in enumerate(r['rounds'],1):
                    assert len(a['observation']['images'])==2*rec['budgets'][j-1]
                    assert timestamp(a['timestamp_raw'])==a['requested']
                    fields=[v['field'] for v in r['actions'] if v['turn']==j and v['field']!='retry']
                    assert fields=={'C':['timestamp','prediction'],
                             'D':['purpose','timestamp','caption','assessment','prediction'],
                             'E':['purpose','hypothesis','timestamp','verification','assessment','prediction']}[arm]
                if arm!='C':
                    assert r['images_only']['ids']
                    assert r['rounds'][-1]['assessment'] in r['reader_history']
            rewards=rec['rewards']
            m=math.fsum(rewards)/4
            std=math.sqrt(math.fsum((r-m)**2 for r in rewards)/4)
            assert all(abs(a-(r-m)/(std+1e-6))<1e-7 for a,r in zip(rec['advantages'],rewards))
            info=dict(arm=arm,sample=k,video_id=s['video_id'],duration=s['D'],frames=rec['initial_input']['frames'],
                extra=[2*b for b in rec['budgets']],rewards=rewards,grad_norm=norm,peak_gib=rec['peak_gib'],
                first_request=rec['rollouts'][0]['rounds'][0]['timestamp_raw'],frozen_matches_previous=True,
                score_gradient_probe=rec['rollouts'][0]['gradient_replay']['score_gradient_probe'],
                max_mean_logp_error=max(replay),seconds=rec['seconds'])
            stage('smoke group verified',**info)
            save(VALID/f'smoke_{arm}_{i}.json',dict(**info,group=rec))
            checks.append(info)
            assert rec['rollouts'][0]['gradient_replay']['score_gradient_probe']>0
    model.reset()
    assert cfg==signature()
    save(VALID/'smoke.json',dict(passed=True,code=cfg,checks=checks,at=stamp(),
          split_sha256=sha(MANIFEST),initial_sha256=sha(BASE),train_queries=2,rollouts=24,greedy_checks=greedy_checks))
    stage('smoke passed',groups=6,rollouts=24)

if __name__=='__main__':
    from .engine import Model
    from provenance import verify_model,verify_code,COM
    split=public_split()
    order(split)
    verify_code(read(COM/'protocol.json')['code'])
    assert verify_model()['sha256']==read(COM/'protocol.json')['model']
    run(Model(),split)

