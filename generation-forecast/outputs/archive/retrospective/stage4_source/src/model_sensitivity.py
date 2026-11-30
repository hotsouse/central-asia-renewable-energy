"""Joint hydro sensitivities; failed fits remain explicitly unavailable."""
from pathlib import Path
import logging
import numpy as np
import pandas as pd
from renewable.artifacts import output_root
from renewable.data import load_data
from renewable.models import HYDRO,forecast_series
from renewable.uncertainty import make_plan,simulate,hydro_variances
from renewable.fit_tracking import emit
ROOT=Path(__file__).resolve().parents[1]
def main():
 tab=output_root(ROOT)/'tables';_,panels,_=load_data(ROOT/'data/raw/ELEC-C_20261019-070746.csv')
 records=pd.read_csv(tab/'CANDIDATE_PREDICTIONS.csv');plan,_=make_plan(panels,records,2024,2025)
 years=np.arange(2025,2051);rows=[];statuses=[]
 old=pd.read_csv(tab/'SENSITIVITY_ANALYSIS.csv');old=old[~old.case.str.startswith('hydro_')]
 for model in HYDRO:
  failures=[]
  for country,p in panels.items():
   try:
    forecast_series(p.hydro_other.loc[:2024],model,years)
    hydro_variances(p.hydro_other.loc[:2024],model,years,0.)
   except (ValueError,RuntimeError,np.linalg.LinAlgError) as e:
    failures.append(country+': '+type(e).__name__+': '+str(e))
  sims=None
  if not failures:
   mp={c:{**p,'hydro_other':model} for c,p in plan.items()}
   try:sims,_,_=simulate(panels,records,2024,years,mp,cap_origin=2025,nsim=4000)
   except (ValueError,RuntimeError,np.linalg.LinAlgError) as e:failures.append(type(e).__name__+': '+str(e))
  reason='; '.join(failures)
  for country in panels:
   available=sims is not None
   statuses.append(dict(case='hydro_'+model,country=country,model=model,status='available' if available else 'unavailable',reason=reason,
      policy='joint_scenario_unavailable_if_any_country_fit_fails_no_substitution'))
   for j,y in enumerate(years):
    x=sims[country]['total'][:,j] if available else None
    rows.append(dict(case='hydro_'+model,country=country,year=y,central_GWh=x.mean() if available else np.nan,
     lo80_GWh=np.quantile(x,.1) if available else np.nan,hi80_GWh=np.quantile(x,.9) if available else np.nan,
     status='unweighted_model_assumption_sensitivity_not_probability_scenario' if available else 'unavailable',reason=reason))
  # Save after every attempted case, including failures; never inherit archived hydro rows.
  pd.concat([old,pd.DataFrame(rows)],ignore_index=True).to_csv(tab/'SENSITIVITY_ANALYSIS.csv',index=False)
  pd.DataFrame(statuses).to_csv(tab/'SENSITIVITY_STATUS.csv',index=False)
  emit(dict(event='sensitivity_case',model=model,status='unavailable' if failures else 'available',reason=reason))
  print('Sensitivity',model,'UNAVAILABLE: '+reason if failures else 'available',flush=True)
if __name__=='__main__':main()
