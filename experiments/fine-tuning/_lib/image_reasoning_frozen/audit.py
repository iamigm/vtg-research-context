"""Independent CPU reconstruction from permitted inputs and verification of the ledgers."""
from .core import *
from .policy import PROMPTS,HEADER,USER,END,ANSWER
from functools import lru_cache
from collections import Counter

@lru_cache(None)
def tokenizer():
    from transformers import AutoTokenizer
    return AutoTokenizer.from_pretrained(MODEL,local_files_only=True)
@lru_cache(4096)
def enc(text):
    return tokenizer().encode(text,add_special_tokens=False)

def check(g):
    # No label is used to construct any of the three contexts.
    meta=g['initial_input']
    raw=meta['hw'][0]*meta['hw'][1]//1024
    vis='<|vision_start|>'+'<|video_pad|>'*raw+'<|vision_end|>'
    def frames(m):
        return ''.join(a+vis for a in m['time_strings'])
    user=USER.lstrip()
    from evaluation.utils import GROUNDER_PROMPT
    prompt=GROUNDER_PROMPT.format(g['query'])
    ini=enc(user+frames(meta)+prompt+ANSWER)
    assert ini==g['initial_input_ids']
    counts=Counter()
    for r in g['rollouts']:
        assert len(r['actions'])==6 and len(r['rounds'])==3
        ids=ini+g['initial']['ids']
        expected=[]
        merged=r['merged_input']
        lines=['','Additional visual evidence:']
        def close():
            if ids[-1]!=tokenizer().convert_tokens_to_ids(END):ids.extend(enc(END))
        for i,h in enumerate(r['rounds']):
            actions=r['actions'][i*2:i*2+2]
            for a,role in zip(actions,['question' if g['arm']=='A' else 'hypothesis','timestamp']):
                close()
                prompt_i=PROMPTS[role][0].format(duration=g['duration'])
                assert a['field']==role and a['prompt']==prompt_i and a['header']==HEADER[role]
                ids.extend(enc(USER+prompt_i+ANSWER+HEADER[role]))
                assert a['start']==len(ids) and len(a['ids'])==len(a['logp'])<=PROMPTS[role][1]
                ids.extend(a['ids'])
                expected.append([a['start'],len(ids)])
            obs=h['observation']
            task=actions[0]['text']
            assert task==h['task'] and h['timestamp_raw']==actions[1]['text']
            iso=enc(user)+enc(vis)*(len(obs['frame_ids'])//2)+enc(PROMPTS[g['arm']][0]+task+ANSWER)
            assert iso==h['reasoner_input_ids']
            assert h['answer']==tokenizer().decode(h['answer_ids'],skip_special_tokens=True,clean_up_tokenization_spaces=False)
            start=len(ids)
            close()
            ids.extend(enc(USER+'New frames:\n')+enc(frames(obs)))
            ids.extend(enc('\n'+HEADER[actions[0]['field']]+' '+task+'\nImage evidence: '+h['answer']+END))
            assert [start,len(ids)]==h['environment_span']
            times=', '.join(f'{v:.6f}' for v in obs['source_pts'])
            lines.extend([f"Requested time: {h['requested']} seconds. Observed frame times (seconds): {times}",
                          h['task_label']+' '+task,'Answer: '+h['answer']])
            counts['rounds']+=1
        assert ids==r['context_ids'] and digest(ids)==r['context_sha256']
        assert r['action_ranges']==expected and sum(b-a for a,b in expected)==r['policy_tokens']
        lines.append("Use the video and the evidence above to answer the original localization question in the requested format only.")
        assert '\n'.join(lines)==r['reader_history']
        final=enc(user+frames(merged)+prompt+ANSWER)
        cut=final.index(tokenizer().convert_tokens_to_ids(END))
        assert final[:cut]+enc(r['reader_history'])+final[cut:]==r['reader_input_ids']
        if 'gradient_replay' in r:assert r['gradient_replay']['tokens']==r['policy_tokens']
        counts['paths']+=1
    return counts

def smoke_check():
    s=read(VALID/'smoke.json')
    assert s['code']==signature() and s['passed']
    counts=Counter()
    for a in ARMS:
        for i in [0,1]:
            for scope in ('train','greedy'):
                counts.update(check(read(VALID/f'{scope}_{a}_{i}.json')))
    assert counts['rounds']==60 and counts['paths']==20
    save(VALID/'role_inputs.json',dict(passed=True,**counts))
    return counts

def verify_all():
    from .train import validate
    cfg=read(META/'run.json')
    selected=read(META/'selection.json')
    split=public_split()
    result={}
    smoke_check()
    for arm in ARMS:
        folder=RUN/'training'/arm
        c=read(folder/'complete.json')
        steps=[read(folder/'steps'/f'{j:04d}.json') for j in range(1,STEPS+1)]
        assert digest(steps)==c['checksums']
        for scope,epochs in [('val',range(4)),('train',range(1,4)),('test',[selected[arm]['epoch']])]:
            counts=Counter()
            labels=allowed_labels(scope)
            for ep in epochs:
                if scope=='train':
                    hashes={k:h for st in steps if st['epoch']==ep for k,h in st['groups'].items()}
                else:
                    header=read(group_path(scope,arm,ep,'x').parent.parent/'complete.json')
                    assert header['weights_sha256']==sha(checkpoint(arm,ep))==c['checkpoints'][str(ep)]
                    hashes=header['groups']
                assert set(hashes)==set(keys(scope))
                for s in split[scope]:
                    k=s['sample_key']; p=group_path(scope,arm,ep,k)
                    assert hashes[k]==sha(p)
                    g=read(p)
                    assert g['config_sha256']==digest(cfg)
                    validate(g,s,arm,scope,ep,labels[k])
                    counts.update(check(g))
            result[arm+'_'+scope]=dict(counts)
    save(VALID/'trajectory_audit.json',dict(passed=True,records=result,at=stamp()))
if __name__=='__main__':print(smoke_check())

