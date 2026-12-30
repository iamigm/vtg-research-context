if __name__ == "__main__" and not __package__:
    import sys as _sys
    from pathlib import Path as _Path
    _sys.path.insert(0, str(next(p / "_lib" for p in _Path(__file__).resolve().parents
                                 if (p / "_lib").is_dir() and (p / "artifacts").is_dir())))

from search import check_snapshot_output
from experiment_paths import source_file as _source_file
from result_layout import relocate_path as _relocate_path
import datetime,os,signal,subprocess,sys,time,traceback
from search.probability_budget_core import *

def main():
 check_snapshot_output(OUT)
 p=OUT/'metadata/observation_handoff.json';control=read(p)
 try:
  deadline=time.monotonic()+600
  while True:
   state=read(OUT/'metadata/status.json')
   if state.get('sample_key')!=control['old_key'] and state.get('stage')=='preparing_input':break
   if time.monotonic()>deadline:raise RuntimeError('No query boundary observed in ten minutes; worker was not interrupted')
   time.sleep(.01)
  # Stop only the tracked worker/supervisor at the start of the next input.
  os.kill(control['worker_pid'],signal.SIGSTOP)
  completed={r.stem:sha(r) for r in (OUT/'queries').glob('*.json') if read(r).get('complete')}
  control.update(state='reloading_observation_recording',boundary_status=state,completed_queries=len(completed),completed_query_hashes=completed,stopped_at=stamp());write(p,control)
  os.kill(control['supervisor_pid'],signal.SIGTERM);os.kill(control['worker_pid'],signal.SIGINT);os.kill(control['worker_pid'],signal.SIGCONT)
  for i in range(300):
   try:
    if Path(f'/proc/{control["worker_pid"]}/stat').read_text().split()[2]=='Z':break
   except FileNotFoundError:break
   time.sleep(.1)
  else:raise RuntimeError('Old worker did not stop; refusing to launch a duplicate')
  manifest=read(OUT/'metadata/manifest.json')
  for name in ('probability_budget_search.py','probability_budget_runtime.py'):
   source=_source_file(name, __file__);target=OUT/'code'/name;tmp=target.with_name(target.name+'.update.tmp');tmp.write_bytes(source.read_bytes());tmp.replace(target)
   for f in manifest['files']:
    if _relocate_path(Path(f['snapshot'])).resolve()==target.resolve():f['sha256']=sha(target)
  write(OUT/'metadata/manifest.json',manifest)
  # Smoke validates the recording change on real native KV paths without writing progress.
  command="from search.probability_budget_runtime import load_model,smoke; model,processor,_=load_model(); smoke(model,processor,lambda **kw: print(kw,flush=True))"
  env=dict(os.environ,PYTHONPATH=str(ROOT/'_lib'),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
  subprocess.run([sys.executable,'-c',command],env=env,cwd=ROOT,check=True)
  assert all(sha(OUT/'queries'/f'{key}.json')==value for key,value in completed.items())
  subprocess.run([sys.executable,str(OUT/'code/probability_budget_manage.py'),'launch'],env=env,cwd=ROOT,check=True)
  control.update(state='resumed',resumed_at=stamp(),all_completed_query_hashes_preserved=True,new_launcher=read(OUT/'metadata/launcher.json'));write(p,control)
  print('OBSERVATION_RECORDING_RESUMED',len(completed),flush=True)
 except BaseException:
  control.update(state='failed',error=traceback.format_exc(),timestamp=stamp());write(p,control);raise


if __name__ == '__main__':
    main()
