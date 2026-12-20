import os,sys,subprocess,pandas as pd,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True,timeout=600)
print('run',r.returncode,r.stderr[-2000:])
if r.returncode==0:
 d=pd.read_csv(w/'results.csv',dtype={'GEOID':str}); s=json.load(open(w/'diagnostics.json'))
 print('rows',len(d),'unique ids',d.GEOID.nunique(),'rank',d.density_rank.iloc[0],d.GEOID.iloc[0],'sort descending',d.density_km_per_km2.is_monotonic_decreasing,'min duplicate reduction',d.exact_duplicate_reduction_pct.min())
 print('stats',s['n_outliers'],s['max_density_geoid'],s['n_duplicate_geom_features'],s['boundary_share_total_pct'])
 print('paths',[(f,(w/f).stat().st_size) for f in ['analysis.py','results.csv','decision_note.md','skill_task_state.json']])