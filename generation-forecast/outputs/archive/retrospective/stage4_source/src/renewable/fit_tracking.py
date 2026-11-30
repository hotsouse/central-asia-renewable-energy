"""Append-only fit diagnostics. Recording must not change numerical results."""
import os,json,functools,contextvars,hashlib
from pathlib import Path
import numpy as np
_context=contextvars.ContextVar('fit_input',default={})
def clean(x):
 if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
 if isinstance(x,(list,tuple,np.ndarray)):return [clean(v) for v in x]
 if isinstance(x,(np.integer,np.bool_)):return x.item()
 if isinstance(x,(float,np.floating)):return float(x) if np.isfinite(x) else None
 if x is None or isinstance(x,(str,int,bool)):return x
 return str(x)
def emit(record):
 path=os.environ.get('RENEWABLE_FITS')
 if not path:return
 row=clean({'stage':os.environ.get('RENEWABLE_STAGE','unknown'),**_context.get(),**record})
 with Path(path).open('a',encoding='utf-8') as f:f.write(json.dumps(row,allow_nan=False,sort_keys=True)+'\n')
def capture_fit(fit,series,model,ws=()):
 ret=getattr(fit,'mle_retvals',{})
 ok=bool(ret.get('converged',ret.get('success',True)))
 info=dict(event='optimizer_fit',model=model,status='converged' if ok else 'not_converged',
           parameters=getattr(fit,'params',None),parameter_names=getattr(fit,'param_names',None),
           optimizer=ret,warnings=[str(w.message) for w in ws],input_years=list(series.index),input_values=series.tolist())
 for name in ['fittedvalues','resid','level','trend','season','initial_values','aic','bic','llf']:
  try:info[name]=getattr(fit,name)
  except (AttributeError,ValueError,NotImplementedError):pass
 if hasattr(fit,'cov_params'):
  try:info['parameter_covariance']=fit.cov_params()
  except (ValueError,NotImplementedError):pass
 for name in ['predicted_state','predicted_state_cov','filtered_state','filtered_state_cov']:
  if hasattr(fit,name):info[name]=getattr(fit,name)
 emit(info)
def tracked_forecast(fn):
 @functools.wraps(fn)
 def wrapped(series,model,years):
  token=_context.set(dict(model=model,input_name=series.name,input_years=list(series.index),input_values=series.tolist(),target_years=list(years)))
  try:
   out=fn(series,model,years)
   emit(dict(event='forecast',status='available',forecast=out));return out
  except (ValueError,RuntimeError,np.linalg.LinAlgError) as e:
   emit(dict(event='forecast',status='unavailable',reason=type(e).__name__+': '+str(e)));raise
  finally:_context.reset(token)
 return wrapped
