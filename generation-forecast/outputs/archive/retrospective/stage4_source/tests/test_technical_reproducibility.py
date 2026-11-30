import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from verify_outputs import compare
from release_summary import build_management,CASES
from renewable.artifacts import EXPECTED_TABLES,output_root
from renewable.fit_tracking import capture_fit

def test_empty_and_missing_output_rejected(tmp_path):
 with pytest.raises(ValueError):compare(tmp_path/'a',tmp_path/'b')

def test_incomplete_and_extra_contract_rejected(tmp_path):
 for name in ['a','b']:
  tab=tmp_path/name/'tables';tab.mkdir(parents=True)
  for f in EXPECTED_TABLES:(tab/f).write_text('x\n1\n')
 (tmp_path/'b/tables/extra.csv').write_text('x\n1\n')
 with pytest.raises(ValueError):compare(tmp_path/'a',tmp_path/'b')
 (tmp_path/'b/tables/extra.csv').unlink()
 (tmp_path/'b/tables/MODEL_SELECTION.csv').unlink()
 with pytest.raises(ValueError):compare(tmp_path/'a',tmp_path/'b')

def test_unavailable_envelope_never_reported_complete():
 f=pd.DataFrame([dict(country='A',year=2030,status='forecast',central_GWh=100.,hydro_other_GWh=80.,solar_GWh=10.,wind_GWh=10.)])
 s=pd.DataFrame([dict(country='A',year=2030,case=c,central_GWh=90.+i,status='available') for i,c in enumerate(CASES)])
 s.loc[0,['central_GWh','status']]=[np.nan,'unavailable']
 with pytest.raises(ValueError):build_management(f,s)
 m=build_management(f,s,allow_unavailable=True)
 assert not m.envelope_complete.iloc[0] and m.n_assumption_cases.iloc[0]==23
 assert np.isnan(m.assumption_low_GWh.iloc[0]) and np.isnan(m.assumption_high_GWh.iloc[0])

def test_nonconverged_fit_saved_without_success(tmp_path,monkeypatch):
 path=tmp_path/'fit.jsonl';monkeypatch.setenv('RENEWABLE_FITS',str(path))
 class Fit:
  params=np.array([1.]);param_names=['a'];mle_retvals=dict(converged=False,iterations=50,warnflag=1)
 capture_fit(Fit(),pd.Series([1.,2.],index=[2020,2021]),'ar1trend')
 r=json.loads(path.read_text());assert r['status']=='not_converged' and r['optimizer']['iterations']==50

def test_no_early_summary_and_no_output_reuse():
 import run_all
 assert run_all.STAGES.index('model_sensitivity.py')<run_all.STAGES.index('release_summary.py')
 assert 'release_summary.py' not in (Path(run_all.ROOT)/'src/run_pipeline.py').read_text()

def test_fit_archive_and_explicit_sensitivity_status(root):
 out=output_root(root);status=pd.read_csv(out/'tables/SENSITIVITY_STATUS.csv')
 assert len(status)==45 and not status.duplicated(['case','country']).any()
 s=pd.read_csv(out/'tables/SENSITIVITY_ANALYSIS.csv')
 unavailable=status[status.status=='unavailable']
 for r in unavailable.itertuples():
  q=s[(s.case==r.case)&(s.country==r.country)]
  assert len(q)==26 and q.central_GWh.isna().all() and q.status.eq('unavailable').all()
 fits=[json.loads(x) for x in (out/'FITTED_MODELS.jsonl').read_text().splitlines()]
 assert any(x.get('event')=='optimizer_fit' and 'parameters' in x for x in fits)


def test_existing_run_directory_is_rejected_before_writes(tmp_path,monkeypatch):
 import run_all,sys
 out=tmp_path/'existing';out.mkdir();marker=out/'sentinel.txt';marker.write_text('preserve')
 monkeypatch.setattr(sys,'argv',['run_all.py','--output',str(out)])
 with pytest.raises(ValueError,match='Refusing to reuse'):run_all.main()
 assert marker.read_text()=='preserve' and list(out.iterdir())==[marker]

def test_failed_optimizer_never_emits_available_forecast(tmp_path,monkeypatch):
 from renewable import models
 path=tmp_path/'failure.jsonl';monkeypatch.setenv('RENEWABLE_FITS',str(path))
 class Fit:
  params=np.array([1.]);param_names=['const'];mle_retvals=dict(converged=False,iterations=50,warnflag=1)
 class Engine:
  def fit(self):return Fit()
 monkeypatch.setattr(models,'ARIMA',lambda *a,**kw:Engine())
 with pytest.raises(ValueError,match='Optimizer did not converge'):
  models.forecast_series(pd.Series(np.arange(10.),index=np.arange(2000,2010)),'ar1trend',[2010])
 rows=[json.loads(x) for x in path.read_text().splitlines()]
 assert any(x['status']=='not_converged' for x in rows)
 assert any(x['status']=='unavailable' for x in rows)
 assert not any(x['status']=='available' for x in rows)
