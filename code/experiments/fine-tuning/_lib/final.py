"""Exactly one locked Test campaign. No scoring until all answers have been persisted."""
from study import *

ACTIONS=VAL/'test_actions.json'
def inventory(samples):
    frozen=read(TEST_CHOICES)
    actions=frozen['actions']
    assert set(actions)==set(frozen['pairs'])==set(frozen['decisions'])=={s['sample_key'] for s in samples}
    assert read(ACTIONS)['actions']==actions
    records={}
    for s,r in cached_set('test',samples,actions):
        k=s['sample_key']
        dest=records.setdefault(k,{})
        name=r['tag']+'/'+r['condition']
        assert name not in dest
        dest[name]=dict(response=digest(r),input_hash=r['input_hash'],generation_key=r['key'])
    for s in samples:
        k=s['sample_key'];a=actions[k]
        assert len(records[k])==9+(a!='U')
        assert sel.pair_sha(sel.get(s,'B'),sel.get(s,a))==frozen['pairs'][k]
        records[k]['fixed_scoring']=sha(R/'scoring'/k/(a+'.json'))
    return dict(run_id=read(META/'run.json')['run_id'],split_sha256=sha(cohort.MANIFEST),
                evaluation_lock_sha256=sha(LOCK),actions_sha256=sha(ACTIONS),decisions_sha256=sha(TEST_CHOICES),
                queries=len(samples),base_and_adapter=9*len(samples),additional_pa=sum(c!='U' for c in actions.values()),
                responses=records)
def restore_pairs(samples):
    frozen=read(TEST_CHOICES)
    features={};details={}
    for s in samples:
        k=s['sample_key'];a=frozen['actions'][k]
        b,x=sel.get(s,'B'),sel.get(s,a)
        z=read(R/'scoring'/k/(a+'.json'))
        assert z['candidate_sha256']==sel.pair_sha(b,x)==frozen['pairs'][k]
        features[k]=dict(action=a,b=b,a=x,m0=z['m0'],ma=z['ma'],v=z['v'])
        details[k]=z
    return features,details,frozen

def generate_test(samples):
    start=time.monotonic()
    engine=decoding.load()
    if not TEST_CHOICES.exists():
        if not ACTIONS.exists():
            rt.batch(engine,samples,['B'],R,'Test initial B only')
            b={s['sample_key']:sel.get(s,'B') for s in samples}
            actions=policy.infer_selector(R,b)
            assert set(actions)==set(b) and set(actions.values())<=set(sel.ACTIONS)
            fixed(ACTIONS,dict(actions=actions,lock=sha(LOCK),initial={k:x['key'] for k,x in b.items()}))
            rt.stage(R,'Test actions committed',count=len(actions),action_sha256=sha(ACTIONS))
        act=read(ACTIONS)
        assert act['lock']==sha(LOCK)
        actions=act['actions']
        assert {s['sample_key']:sel.get(s,'B')['key'] for s in samples}==act['initial']
        rt.batch(engine,samples,lambda s:[actions[s['sample_key']]],R,'Test selected real frames')
        te,de=sel.make_features(engine,samples,actions,R,'Test')
        pred=policy.infer_verifiers(R,te)
        freeze_decisions(TEST_CHOICES,actions,pred,de)
        rt.stage(R,'Test S, V, E decisions committed',sha256=sha(TEST_CHOICES),count=len(te))
    frozen=read(TEST_CHOICES)
    assert frozen['actions']==read(ACTIONS)['actions'] and read(ACTIONS)['lock']==sha(LOCK)
    # All policies are now committed. Any missing fixed condition can be safely generated.
    rt.batch(engine,samples,sampling.CONDITIONS,R,'Test remaining original conditions')
    def local(s):
        a=frozen['actions'][s['sample_key']]
        return [sel.placebo(a)]
    rt.batch(engine,samples,local,R,'Test selected placebo diagnostic')
    h=sft.load_epoch(engine,5)
    rt.batch(engine,samples,['B','U'],R,'Test GT-SFT epoch 5','epoch_5',h)
    sft.load_epoch(engine,0)
    del engine
    rt.cleanup()
    audit_inputs('test',samples,frozen['actions'])
    check_lock()
    fixed(SEALED,inventory(samples))
    elapsed('Test unscored inference',start)
    rt.stage(R,'all Test predictions sealed',predictions_sha256=sha(SEALED))
def verify_final():
    record=read(FINALIZED)
    assert record['evaluation_lock_sha256']==sha(LOCK) and record['predictions_sha256']==sha(SEALED)
    for name,h in record['outputs'].items():assert sha(R/name)==h
    return record
def main():
    split=public_split()
    check_lock()
    ss=split['test']
    if FINALIZED.exists():
        verify_final()
        rt.stage(R,'Test already scored, no inference or rescoring')
        return
    if not SEALED.exists():generate_test(ss)
    fixed(SEALED,inventory(ss))
    features,details,frozen=restore_pairs(ss)
    # This is the first authorized Test GT association.
    labeled=cohort.annotated(split,'test')
    evaluation('test',labeled)
    write_decisions('test',labeled,features,details,frozen)
    study=read(META/'development.json')
    study['scored']['test']=sum(bool(t['teacher']) for t in details.values())
    study.update(test_greedy_pa=read(SEALED)['additional_pa'],decisions_sha256=digest(frozen),
                 seconds=sum(x['seconds'] for x in lines(META/'elapsed.jsonl')))
    fixed(META/'study.json',study)
    counts={scope:len(lines(R/'evaluation'/scope/'responses.jsonl')) for scope in ('train','val','test')}
    assert counts['test']==2304 and counts['val']==1248 and counts['train']<=1536
    assert counts['train']==1536 or study['incomplete_train']
    checks={p:sha(R/p) for p in ('evaluation/test/responses.jsonl','evaluation/test/decisions.jsonl',
            'metadata/study.json','validation/frozen_decisions.json','validation/timestamps_test.json')}
    fixed(FINALIZED,dict(run_id=study['run_id'],evaluation_lock_sha256=sha(LOCK),predictions_sha256=sha(SEALED),
                         outputs=checks,counts=counts,basic_responses=sum(counts.values()),additional_pa=study['test_greedy_pa']))
    rt.stage(R,'Test scored once',counts=counts,additional_pa=study['test_greedy_pa'])
if __name__=='__main__':main()
