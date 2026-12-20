import os, runpy, pandas as pd
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
runpy.run_path(str(ws/'analysis.py'),run_name='__main__')
r=pd.read_csv(ws/'results.csv',dtype={'GEOID':'string'})
print('result shape',r.shape,'cols',r.columns.tolist())
print('eligibility',r.exact_income_comparison_eligible.value_counts(dropna=False).to_dict())
print('missing ids',r.loc[~r.income_value_available,'GEOID'].tolist())
print('special ids',r.loc[r.income_status.eq('250001_semantics_unverified'),'GEOID'].tolist())
print('WKT sample',r.geometry_wkt_epsg4326.iloc[0][:60])
print('note words',len((ws/'decision_note.md').read_text().split()))
print('artifacts',[(p.name,p.stat().st_size) for p in [ws/'results.csv',ws/'decision_note.md',ws/'analysis.py']])