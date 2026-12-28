"""Train and validate S/V/E with the original model. No Test inference or labels."""
from study import *
import reuse,first
import unified_report

def val_sft(engine,ss):
    start=time.monotonic()
    for e in range(1,6):
        h=sft.load_epoch(engine,e)
        rt.batch(engine,ss,('B','U') if e==5 else ('B',),R,f'Val GT-SFT epoch {e}',f'epoch_{e}',h)
    sft.load_epoch(engine,0)
    rt.cleanup()
    elapsed('GT-SFT on Val',start)
def fit_selector(split,train,dev):
    train_b={};rewards={};omitted=[]
    for s in train:
        k=s['sample_key']
        table={c:rt.cached(s,c,mandatory=False) for c in sel.ORIG}
        if not all(table.values()):
            omitted.append(k)
            continue
        b=decoding.evaluate(table['B'],s)['iou']
        train_b[k]=sel.light(table['B'])
        rewards[k]={a:decoding.evaluate(table[a],s)['iou']-b for a in sel.ACTIONS}
    dv={s['sample_key']:sel.get(s,'B') for s in dev}
    save(VAL/'technical.json',dict(incomplete_train=omitted,complete=len(rewards)))
    path=R/'policy/S/actions.json'
    selector=read(path) if path.exists() else policy.train_selector(R,train_b,rewards,dv)
    assert set(selector['train'])==set(train_b) and selector['dev']==policy.infer_selector(R,dv)
    assert len(selector['dev_epochs'])==5
    if not omitted:assert read(R/'policy/S/folds.json')['folds']==split['folds']
    # Exercise the serialized selector with perturbed label fields on real Val states.
    changed=policy.infer_selector(R,{k:dict(x,span=[[-1.,-1.]],gt=[-1.,0.],iou=.99) for k,x in dv.items()})
    assert changed==selector['dev']
    rt.stage(R,'S and four OOF folds saved',train=len(train_b),val=len(changed),omitted=len(omitted))
    return selector,rewards,omitted

def train_policy(engine,split,annotated):
    train,dev=split['train'],split['val']
    start=time.monotonic()
    rt.batch(engine,train,sel.ORIG,R,'Train B and five independent actions',allow_missing=True)
    evaluation('train',annotated['train'])
    audit_inputs('train',train)
    rt.batch(engine,dev,['B'],R,'Val initial states for S')
    selector,reward,omitted=fit_selector(split,annotated['train'],dev)
    # Commit each Val choice before loading any action. Only the epoch 5 pair goes to V/E.
    rt.batch(engine,dev,lambda s:list(dict.fromkeys(a[s['sample_key']] for a in selector['dev_epochs'])),
             R,'Val actions committed by S')
    tr,dt=sel.make_features(engine,train,selector['train'],R,'Train OOF')
    dv,dd=sel.make_features(engine,dev,selector['dev'],R,'Val fixed S')
    targets={k:reward[k][x['action']] for k,x in tr.items()}
    path=R/'policy/VE/estimates.json'
    if path.exists():ver=read(path)
    else:
        ver=policy.train_verifiers(R,tr,targets,dv)
        save(path,ver)
    if not ver['dev_epochs']:ver['dev_epochs']=[ver['dev']]*5
    assert len(ver['dev_epochs'])==5
    frozen=freeze_decisions(VAL_CHOICES,selector['dev'],ver['dev'],dd)
    # No GT is present in the ordinary inference path or forced-score matrices.
    testlike=policy.infer_verifiers(R,dv)
    permuted=policy.infer_verifiers(R,{k:dict(x,gt=[0,0],span=[[-9,-1]],iou=-1,
                       a=dict(x['a'],gt=[-3,1]),b=dict(x['b'],iou=.9,span=[[8.,9.]])) for k,x in dv.items()})
    assert testlike==permuted
    for k,d in ver['dev'].items():
        assert all(testlike[k][m]==d[m] for m in ('V','E','action','reason'))
    fixed(VAL/'leakage.json',dict(passed=True,real_val=len(dv),s_invariant=True,ve_invariant=True,
               identical_candidate_pairs=len(frozen['pairs']),train_gt_change=read(VAL/'train_smoke.json')['gt_changed_base_replays'],
               policy_checks=read(VAL/'unit.json')['policy'],original_model_restored=True))
    rows(R/'evaluation/dev.jsonl',sel.dev_eval(annotated['val'],selector,ver))
    study=dict(run_id=read(META/'run.json')['run_id'],selector_summary=selector['summary'],
               verifier_summary=ver['summary'],incomplete_train=omitted,
               scored={name:sum(bool(t['teacher']) for t in table.values()) for name,table in [('train',dt),('val',dd)]},
               val_decisions_sha256=sha(VAL_CHOICES))
    fixed(META/'development.json',study)
    elapsed('Train rollout and S/V/E including Val',start)
    rt.stage(R,'S/V/E locked on Val',train=len(tr),val=len(dv),regression=ver['summary'].get('trainable'))
    return dv,dd,frozen
def main():
    if LOCK.exists():raise PermissionError('Development closed')
    split=public_split()
    if not (VAL/'split.json').is_file() or not (VAL/'driver.json').is_file():
        import subprocess,sys
        for name,script in [('split','audit_split.py'),('driver','verify_flow.py')]:
            if not (VAL/(name+'.json')).is_file():
                subprocess.run([sys.executable,'-B',str(LIB/script)],check=True,env=dict(os.environ,CUDA_VISIBLE_DEVICES=''))
    annotated=labels(split)
    sft.verify_training(annotated)
    fixed(META/'analysis_plan.json',PARAMETERS)
    if not (META/'TimeLens_VTG.md').is_file():write(META/'TimeLens_VTG.md',SPEC.read_text())
    engine=decoding.load()
    val_sft(engine,split['val'])
    smoke=[s for s in split['train'] if s['sample_key'] in {x['sample_key'] for x in read(VAL/'train_smoke.json')['videos']}]
    assert len(smoke)==2
    fixed(VAL/'base_restored.json',dict(passed=True,after_epoch_5=first.verify_base(engine,smoke)))
    newly=reuse.adopt(R,split)
    rt.stage(R,'verified prior untrained cache',reused=newly['reused'])
    dv,dd,frozen=train_policy(engine,split,annotated)
    # Complete only the remaining zero-shot conditions and run the prespecified analysis last.
    start=time.monotonic()
    rt.batch(engine,split['val'],sampling.CONDITIONS,R,'Val remaining original conditions')
    del engine
    rt.cleanup()
    audit_inputs('val',split['val'])
    evaluation('val',annotated['val'])
    write_decisions('val',annotated['val'],dv,dd,frozen)
    info=unified_report.validation(R,dict(train=annotated['train'],val=annotated['val'],stats=split['stats'],
                    excluded=split['excluded']),require_curves=True)
    assert info['complete'] and info['curves_checked']
    assert len(lines(R/'evaluation/val/responses.jsonl'))==96*13
    elapsed('Val original conditions and prespecified analysis',start)
    freeze_lock()
if __name__=='__main__':main()
