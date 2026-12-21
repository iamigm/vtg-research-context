"""After the GPU process exits, validate and report before publishing the pilot."""
import datetime, hashlib, json, os, subprocess, sys, traceback
from pathlib import Path
os.environ["CUDA_VISIBLE_DEVICES"]=""
from baseline_report import ROOT, R, OUT, generate

def read(p):
    return json.loads(p.read_text())

def write(p, obj):
    tmp=p.with_suffix(".pending")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False)+"\n")
    tmp.replace(p)

def state(stage, **extra):
    obj=dict(stage=stage,run_id=read(R/'metadata/config.json')['run_id'],
             timestamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),**extra)
    print(json.dumps(obj,ensure_ascii=False),flush=True)
    write(R/'metadata/status.json',obj)

def main():
    state('reporting')
    audit=read(R/'validation/comparison.json')
    assert audit["passed"] and audit["dev_responses"]==576 and audit["pilot_responses"]==192
    assert len(read(R/'validation/checkpoints.json')["checkpoints"])==5
    assert read(R/'validation/dev_check.json')['passed']
    result=generate()
    assert result['complete'] and result['run_id']==audit['run_id']
    assert all((OUT/name).is_file() for name in ["REPORT.md","APPENDIX.md","SPECIFICATION.md"])
    state("validating viewer",report=str(OUT/"REPORT.md"))
    subprocess.run([sys.executable,'-B',str(ROOT/'_lib/baseline_publish.py')],cwd=ROOT,check=True)
    assert (R/'validation/viewer.json').is_file()
    files=[ROOT/'run.sh',*sorted((ROOT/'_lib').glob('*.py'))]
    write(R/'validation/source.json',{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    state("complete",completed=320,total=320,progress=100,train_epochs=5,training_exposures=1280,
          dev_responses=576,pilot_responses=192,report=str(OUT/'REPORT.md'))

if __name__=='__main__':
    try:main()
    except Exception as exc:
        state("postprocessing failed",error=repr(exc))
        traceback.print_exc()
        sys.exit(1)
