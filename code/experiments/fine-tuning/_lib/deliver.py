"""Postprocessing and publication from the immutable checkpoint and prediction ledgers."""
import os
os.environ['CUDA_VISIBLE_DEVICES']=''
from provenance import *
import cohort,documentation

def main():
    run=cohort.RUN
    out=documentation.OUT
    meta=run/'metadata'
    scored=read(meta/'scored.json')
    assert scored['evaluation_lock_sha256']==sha(meta/'evaluation_lock.json')
    assert scored['predictions_sha256']==sha(meta/'predictions_frozen.json')
    for path,h in scored['outputs'].items():assert sha(run/path)==h
    split=cohort.get_split()
    annotated=dict(split,**{scope:cohort.annotated(split,scope) for scope in ('train','val','test')})
    from presentation import report, baseline
    analysis=baseline.generate(run,out,annotated)
    assert analysis['passed'] and analysis['complete'] and analysis['greedy']==scored['basic_responses']
    measures=documentation.describe()
    report.describe(out)
    from presentation import gt_focus
    gt_focus.generate(run,out,annotated)
    from presentation.wording import clean
    for path in out.glob("*.md"):
        write(path, clean(path.read_text()))
    log('analysis and experiment specification verified',basic=analysis['greedy'])
    import publish
    view=publish.generate(run,out,annotated)
    assert view['complete'] and view['queries']==256 and view['val_queries']==96 and not view['errors']
    figures={p.relative_to(run).as_posix():sha(p) for p in (run/'figures').rglob('*') if p.suffix in ('.png','.pdf')}
    assert figures and all(str(Path(p).with_suffix('.pdf')) in figures and str(Path(p).with_suffix('.png')) in figures for p in figures)
    files={k:sha(out/k) for k in ('REPORT.md','APPENDIX.md','SPECIFICATION.md','detail.html')}
    check=dict(complete=True,at=stamp(),run_id=scored['run_id'],documents=files,figures=figures,
               analysis_path='validation/baseline.json',analysis_sha256=sha(run/'validation/baseline.json'),viewer_sha256=sha(run/'validation/viewer.json'),
               elapsed_seconds=measures['wall_seconds'],viewer=view['viewer'],release=sha(meta/'scored.json'))
    save(run/'validation/complete.json',check)
    save(meta/'progress.json',log('report and viewer complete',run_id=check['run_id'],documents=list(files),
          figures=len(figures)//2,viewer=view['viewer']))
if __name__=='__main__':main()
