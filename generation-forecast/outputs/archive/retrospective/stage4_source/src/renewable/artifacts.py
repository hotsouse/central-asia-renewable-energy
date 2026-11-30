"""Technical artifact contract; no forecasting equations."""
from pathlib import Path
import os,json,hashlib,sys,importlib.metadata as md
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
BASE_TABLES='BACKTEST_PREDICTIONS BACKTEST_RESULTS BOUNDARY_SENSITIVITY CALIBRATION_DIAGNOSTICS CALIBRATION_VALIDATION CANDIDATE_PREDICTIONS DATA_QUALITY_AUDIT DIAGNOSTICS FORECAST_2025_2050_CORRECTED INNOVATION_CORRELATION LEGACY_BACKTEST_PREDICTIONS LEGACY_UNAVAILABLE MANAGEMENT_FORECAST MODEL_COMPARISON MODEL_PARAMETERS MODEL_SELECTION NOWCAST_BACKTEST OLD_VS_CORRECTED OUTER_RANKING_UNCERTAINTY PAIRED_IMPROVEMENTS PHYSICAL_PLAUSIBILITY PREPARED_DATA RANKING_UNCERTAINTY RELEASE_CHECKLIST SENSITIVITY_ANALYSIS UNCERTAINTY_PREDICTIONS UNCERTAINTY_VALIDATION'.split()
EXPECTED_TABLES={n+'.csv' for n in BASE_TABLES}|{'SENSITIVITY_STATUS.csv'}
def output_root(root=None):
 return Path(os.environ.get('RENEWABLE_OUTPUT',str((root or ROOT)/'outputs')))
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def environment():
 packages={}
 for line in (ROOT/'requirements-lock.txt').read_text().splitlines():
  if '==' in line:
   name,want=line.split('==');got=md.version(name);packages[name]=got
   if got!=want:raise RuntimeError(f'Environment mismatch: {name} {got} != {want}')
 want=(ROOT/'.python-version').read_text().strip()
 if sys.version.split()[0]!=want:raise RuntimeError(f'Python mismatch: {sys.version.split()[0]} != {want}')
 return dict(python=sys.version,packages=packages)
def require_tables(out,names):
 missing=[n for n in names if not (Path(out)/'tables'/n).is_file() or (Path(out)/'tables'/n).stat().st_size==0]
 if missing:raise ValueError('Missing required outputs: '+', '.join(sorted(missing)))
def table(path):
 if Path(path).name=='INNOVATION_CORRELATION.csv':return pd.read_csv(path,header=[0,1],index_col=[0,1])
 return pd.read_csv(path)
def validate(out,complete=True):
 out=Path(out);names={f.name for f in (out/'tables').glob('*.csv')}
 expected=EXPECTED_TABLES if complete else EXPECTED_TABLES-{'MANAGEMENT_FORECAST.csv','RELEASE_CHECKLIST.csv'}
 if names!=expected:raise ValueError(f'Output contract mismatch: missing={sorted(expected-names)} extra={sorted(names-expected)}')
 f=table(out/'tables/FORECAST_2025_2050_CORRECTED.csv')
 if len(f)!=130 or f.duplicated(['country','year']).any():raise ValueError('Forecast grid is incomplete')
 if set(f.year)!=set(range(2025,2051)) or f.groupby('country').size().tolist()!=[26]*5:raise ValueError('Forecast country/year coverage')
 if not np.isfinite(f.central_GWh).all() or (f.central_GWh<0).any():raise ValueError('Invalid forecast')
 np.testing.assert_allclose(f.central_GWh,f.hydro_other_GWh+f.solar_GWh+f.wind_GWh,rtol=1e-12)
 if not ((f.lo95_GWh<=f.lo80_GWh)&(f.lo80_GWh<=f.hi80_GWh)&(f.hi80_GWh<=f.hi95_GWh)).all():raise ValueError('Interval ordering')
 c=table(out/'tables/CALIBRATION_DIAGNOSTICS.csv');q=c[c.n_calibration>0]
 if not ((q.calibration_end<=q.origin)&(q.latest_calibration_prediction_origin<q.origin)).all():raise ValueError('Calibration chronology')
 s=table(out/'tables/MODEL_SELECTION.csv');q=s[s.stage=='final']
 if not (q.selection_cutoff==2024).all() or len(q)!=15:raise ValueError('Final selection cutoff/grid')
 if not (q.loc[q.component.str.startswith('capacity_'),'selection_unit']=='GWh').all():raise ValueError('Selection units')
 manifest=json.loads((out/'RUN_MANIFEST.json').read_text())
 if manifest['source_sha256']!=sha(ROOT/'data/raw/ELEC-C_20261019-070746.csv'):raise ValueError('Source changed')
 if not (out/'FITTED_MODELS.jsonl').is_file() or not (out/'FITTED_MODELS.jsonl').stat().st_size:raise ValueError('Missing fitted archive')
 return dict(output_contract=True,forecast_arithmetic=True,interval_order=True,calibration_chronology=True,selection_objective=True,raw_integrity=True)
