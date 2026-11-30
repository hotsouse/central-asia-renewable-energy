"""Fresh end-to-end execution; an existing destination is never reused."""
from pathlib import Path
import argparse,os,sys,json,subprocess,time,datetime
from renewable.artifacts import ROOT,environment,sha,validate,EXPECTED_TABLES
STAGES=['run_pipeline.py','calibration.py','boundary_sensitivity.py','model_sensitivity.py','check_output_tables.py','release_summary.py']
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 out=a.output.resolve()
 if out.exists():raise ValueError('Refusing to reuse output directory: '+str(out))
 envinfo=environment()
 out.mkdir(parents=True);(out/'tables').mkdir()
 env=dict(os.environ,RENEWABLE_OUTPUT=str(out),RENEWABLE_FITS=str(out/'FITTED_MODELS.jsonl'),PYTHONDONTWRITEBYTECODE='1',PYTHONIOENCODING='utf-8',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
 source={f.relative_to(ROOT).as_posix():sha(f) for folder in ['src','data','legacy'] for f in (ROOT/folder).rglob('*') if f.is_file() and '__pycache__' not in f.parts}
 ledger=dict(started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),environment=envinfo,source_hashes=source,stages=[],status='RUNNING',archive_input_policy='Only immutable legacy/outputs/tables/forecast_2025_2050.csv is read for OLD_VS_CORRECTED; no archived current outputs are staged.')
 def save(): (out/'EXECUTION_LEDGER.json').write_text(json.dumps(ledger,indent=2))
 save()
 try:
  with (out/'FULL_RUN.log').open('w',encoding='utf-8') as log:
   for stage in STAGES:
    env['RENEWABLE_STAGE']=stage;start=time.time();before={f.name:sha(f) for f in (out/'tables').glob('*.csv')}
    command=[sys.executable,'-B',str(ROOT/'src'/stage)]
    log.write('\nSTAGE '+stage+'\n');log.flush();print('STAGE '+stage,flush=True)
    rc=subprocess.run(command,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT).returncode
    ledger['stages'].append(dict(script=stage,command=command,exit_code=rc,seconds=time.time()-start,input_table_hashes=before,output_table_hashes={f.name:sha(f) for f in (out/'tables').glob('*.csv')}));save()
    if rc:raise RuntimeError(f'{stage} failed: {rc}')
   ledger['checks']=validate(out)
   tests=[sys.executable,'-B','-m','pytest','tests','-q','-p','no:cacheprovider','--basetemp',str(out/'pytest_temp')]
   with (out/'TESTS.log').open('w',encoding='utf-8') as testlog:rc=subprocess.run(tests,cwd=ROOT,env=env,stdout=testlog,stderr=subprocess.STDOUT).returncode
   ledger['test_exit_code']=rc
   if rc:raise RuntimeError('Tests failed; see TESTS.log')
  if any(sha(ROOT/name)!=h for name,h in source.items()):raise RuntimeError('Source mutated during execution')
  ledger['artifact_hashes']={f.relative_to(out).as_posix():sha(f) for f in out.rglob('*') if f.is_file() and 'pytest_temp' not in f.parts and f.name!='EXECUTION_LEDGER.json'}
  ledger['status']='PASS'
 except Exception as e:
  ledger['status']='FAIL';ledger['error']=str(e);raise
 finally:
  ledger['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
 print('TECHNICAL EXECUTION PASS; sensitivity completeness is reported separately.',flush=True)
if __name__=='__main__':main()
