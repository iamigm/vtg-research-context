"""Shared immutable interfaces for the development and single final pass."""
from provenance import *
import runtime as rt
import train_sft as sft
import selected as sel
import policy,cohort,decoding,sampling,inputs

R=rt.run(rt.FAMILY)
OUT=rt.out(rt.FAMILY)
META=R/'metadata'
VAL=R/'validation'
LOCK=META/'evaluation_lock.json'
SEALED=META/'predictions_frozen.json'
FINALIZED=META/'scored.json'
TEST_CHOICES=VAL/'frozen_decisions.json'
VAL_CHOICES=VAL/'val_decisions.json'
SPEC=ROOT.parent.parent/'TimeLens_VTG.md'
PARAMETERS=dict(seed=42,epoch=5,bootstrap=dict(draws=2000,unit='video',confidence=.95,method='paired percentile',
                rank='fixed midranks',regression='refit in every draw'),confidence=decoding.FORMULA,
                confidence_secondary='1 / (mean(Hs,He)+1e-8), full vocabulary before each integer token',
                primary=['U-B vs initial confidence M2','E-V'],paired=['U-B','U-P','P-B','GT-SFT(B)-B',
                'GT-SFT(U)-U','GT-SFT(U)-GT-SFT(B)','[GT-SFT(U)-GT-SFT(B)]-[U-B]','S-U','V-S','E-V',
                'E-E_shuffle','S-Pa','best of fixed candidates','local mean, max minus B and U'],
                M0='IU-I0 ~ 1 + x, x=2*(midrank-.5)/n-1',
                M1='M0 + I0 + max(I0-k,0), k=[.3,.5,.7] + 1[I0=0] + 1[I0=1]',
                M2='M1 + log(D)',sensitivity='integer digits of both endpoints, log(GT length/D), U-P with M2',
                policy=policy.SETTINGS,answer='new iff predicted delta > 0, ties retain B',
                gating='validity, coverage and reproducibility only; no performance threshold')
def lines(path):
    return [json.loads(x) for x in path.read_text().splitlines() if x]
def rows(path,records):
    buf=''.join(encode(row)+'\n' for row in records)
    if path.exists():
        if path.read_text()!=buf:raise ValueError('frozen rows changed '+str(path))
    else:write(path,buf)
    return sha(path)
def elapsed(stage,start):
    append(META/'elapsed.jsonl',dict(stage=stage,seconds=time.monotonic()-start,at=stamp()))
def public_split():
    split=cohort.get_split()
    rt.configure()
    assert rt.setup(rt.FAMILY)['protocol_sha256']==rt.SIGNATURE
    for name,k in [('groups.json','group'),('exposure.csv','exposure'),('history.json','history'),
                   ('source_clock.json','source_clock'),('folds.json','fold')]:
        assert sha(COM/name)==split[k+'_sha256']
    return split
def labels(split,final=False):
    return dict(split,**{scope:cohort.annotated(split,scope) for scope in (['train','val','test'] if final else ['train','val'])})
def specs(scope):
    if scope=='train':return [('Base',None,sel.ORIG)]
    rules=[('Base',None,sampling.CONDITIONS)]
    for e in (range(1,6) if scope=='val' else [5]):
        rules.append((f'epoch_{e}',sha(sft.epoch_folder(e)/'adapter_model.safetensors'),('B','U') if e==5 else ('B',)))
    return rules
def cached_set(scope,ss,actions=None):
    """Validate every record on disk without reading any labels."""
    cfg=specs(scope)
    for s in ss:
        for tag,weights,conditions in cfg:
            for c in conditions:
                record=rt.cached(s,c,tag,weights,mandatory=scope!='train')
                if record is not None:
                    assert not {'span','gt','reward','iou'}.intersection(record)
                    assert record['tag']==tag and record['condition']==c and record['sample_key']==s['sample_key']
                    if tag!='Base':assert record['input_hash']==rt.cached(s,c)['input_hash']
                    yield s,record
        if actions and actions[s['sample_key']]!='U':
            yield s,rt.cached(s,sel.placebo(actions[s['sample_key']]))
def evaluation(scope,ss):
    def flatten():
        for s,row in cached_set(scope,ss):
            y=decoding.evaluate(row,s)
            yield dict(sel.light(y),scope=scope)
    return rows(R/'evaluation'/scope/'responses.jsonl',flatten())
def freeze_decisions(path,actions,decisions,details):
    assert set(actions)==set(decisions)==set(details)
    obj=dict(actions=actions,decisions=decisions,pairs={k:v['candidate_sha256'] for k,v in details.items()})
    for k,c in actions.items():
        assert c in sel.ACTIONS and c==decisions[k]['action']==details[k]['action']
        assert all(decisions[k].get(m) in (None,c,'B') for m in ('V','E','E_shuffle'))
    fixed(path,obj)
    return obj
def write_decisions(scope,ss,features,details,frozen):
    def scored():
        for s in ss:
            k=s['sample_key']
            assert frozen['pairs'][k]==details[k]['candidate_sha256']
            yield sel.final_row(s,features[k],details[k],frozen['decisions'][k],scope)
    return rows(R/'evaluation'/scope/'decisions.jsonl',scored())
def audit_inputs(scope,ss,actions=None):
    records=[]
    for s in ss:
        cs=list(sel.ORIG if scope=='train' else sampling.CONDITIONS)
        if actions and actions[s['sample_key']]!='U':cs.append(sel.placebo(actions[s['sample_key']]))
        meta={c:read(rt.paths(s,c)[1]) for c in cs if rt.paths(s,c)[1].exists()}
        if not meta and scope=='train':continue
        audit=inputs.cross_check(cohort.load_plan(s),meta)
        assert audit['passed'] and audit['max_time_rounding']<.050001
        if scope!='train':assert audit['pilot_complete'] and len(meta)==len(cs)
        records.append(audit)
    rows(VAL/'time_checks'/(scope+'.jsonl'),records)
    fixed(VAL/('timestamps_'+scope+'.json'),dict(videos=len(records),scope=scope,passed=True,
          conditions=sum(len(d['conditions']) for d in records),
          max_time_rounding=max(d['max_time_rounding'] for d in records),
          max_decoder_pts_error=max(d['max_decoder_pts_error'] for d in records)))
def lock_content():
    cfg=read(META/'run.json')
    paths=[ROOT/p for p in ('run.sh','env.sh','launch.py')]
    paths+=[p for p in LIB.glob('*.py') if p.name not in ('deliver.py','publish.py','validate_view.py','documentation.py')]
    paths+=[COM/p for p in ['split_manifest.json','split_audit.json','protocol.json','frozen_model.json','exposure.csv','folds.json']]
    paths+=[META/p for p in ('run.json','config.json','training_protocol.json','order.json','development.json','analysis_plan.json')]
    paths+=[VAL/p for p in ('train_smoke.json','smoke.json','base_restored.json','checkpoints.json','exposures.json','reuse.json','split.json','driver.json',
                            'val_analysis.json','val_decisions.json','leakage.json','timestamps_train.json','timestamps_val.json')]
    paths+=[R/'training/GT-SFT.jsonl',R/'evaluation/dev.jsonl',R/'evaluation/train/responses.jsonl',
            R/'evaluation/val/responses.jsonl',R/'evaluation/val/decisions.jsonl']
    for folder in [R/'adapters',R/'policy/S',R/'policy/VE']:
        paths.extend(p for p in folder.rglob('*') if p.is_file() and not p.name.startswith('.'))
    assert all((R/p).is_file() for p in ('policy/S/full/frozen.json','policy/VE/frozen.json',
               'adapters/epoch_5/adapter_model.safetensors','policy/S/folds.json'))
    verify_code(read(COM/'protocol.json')['code'])
    verify_code(read(META/'config.json')['code'])
    return dict(run_id=cfg['run_id'],protocol_sha256=rt.SIGNATURE,split_sha256=sha(cohort.MANIFEST),
                selection='fixed epoch 5',test_queries=256,spec_sha256=sha(META/'TimeLens_VTG.md'),
                files={str(p.relative_to(ROOT)):sha(p) for p in sorted(paths)},analysis=PARAMETERS)
def check_lock():
    if not LOCK.is_file():raise PermissionError('Test requires a completed Val pass and evaluation_lock')
    if read(LOCK)!=lock_content():raise ValueError('Code, weights, preprocessing or Val records changed after lock')
    rt.TEST_ACCESS=True
def freeze_lock():
    assert not LOCK.exists() and not SEALED.exists()
    assert read(VAL/'val_analysis.json')['curves_checked']
    assert read(VAL/'leakage.json')['passed']
    assert read(VAL/'split.json')['passed'] and read(VAL/'driver.json')['passed']
    assert read(VAL/'reuse.json')['complete'] and not read(VAL/'reuse.json')['test_accessed']
    for key in rt.TEST_KEYS:
        assert not (COM/'inputs'/key).exists() and not (COM/'pixels'/key).exists()
        assert not (COM/'responses/Base'/key).exists()
    fixed(LOCK,lock_content())
    rt.stage(R,'Val verified and epoch 5 locked',sha256=sha(LOCK),test_queries=256)
