"""Strict nonempty contract and numeric comparison of two fresh run directories."""
from pathlib import Path
import argparse,json
import pandas as pd
from renewable.artifacts import EXPECTED_TABLES,table,sha
def compare(reference,candidate):
 rows=[]
 for root in [reference,candidate]:
  names={p.name for p in (Path(root)/'tables').glob('*.csv')}
  if names!=EXPECTED_TABLES:raise ValueError(f'Incomplete/extra outputs in {root}: missing={sorted(EXPECTED_TABLES-names)} extra={sorted(names-EXPECTED_TABLES)}')
 for name in sorted(EXPECTED_TABLES):
  a=Path(reference)/'tables'/name;b=Path(candidate)/'tables'/name
  row=dict(file=name,byte_identical=sha(a)==sha(b),numerically_equal=False)
  try:pd.testing.assert_frame_equal(table(a),table(b),check_exact=False,rtol=1e-12,atol=1e-10);row['numerically_equal']=True
  except (AssertionError,pd.errors.EmptyDataError) as e:row['difference']=str(e)[:1000]
  rows.append(row)
 return dict(all_tables_equal=bool(rows) and all(r['numerically_equal'] for r in rows),n_tables=len(rows),byte_identical_count=sum(r['byte_identical'] for r in rows),tables=rows,tolerance=dict(rtol=1e-12,atol=1e-10))
def main():
 p=argparse.ArgumentParser();p.add_argument('reference',type=Path);p.add_argument('candidate',type=Path);p.add_argument('--save',type=Path,required=True);a=p.parse_args()
 try:r=compare(a.reference,a.candidate)
 except (ValueError,OSError) as e:r=dict(all_tables_equal=False,error=str(e))
 a.save.write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items() if k!='tables'}))
 if not r['all_tables_equal']:raise SystemExit(1)
if __name__=='__main__':main()
