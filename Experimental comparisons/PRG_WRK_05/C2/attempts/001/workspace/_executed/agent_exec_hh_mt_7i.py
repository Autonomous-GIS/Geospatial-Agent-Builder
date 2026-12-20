import os,sys,json,subprocess
from pathlib import Path
import pandas as pd, numpy as np
ws=Path(os.environ['AGENT_WORKSPACE']); b=Path(os.environ['AGENT_DATA_DIR'])
r=pd.read_csv(ws/'results.csv',dtype={'GEOID':str})
s=json.load(open(ws/'run_summary.json'))
# Independently reproduce screening counts and sensitivity using only the saved tract outputs.
valid=r.poverty_rate.notna(); q=lambda p:r.loc[valid,'poverty_rate'].quantile(p)
checks=[]
for p,d in [(0.50,10),(0.75,5),(0.75,10),(0.75,15),(0.90,10)]:
 yes=valid&(r.poverty_rate>=q(p))&(r.nearest_open_hospital_km>d)
 checks.append((p,d,int(yes.sum()),int(r.loc[yes,'total_population_est'].sum())))
print('summary',s)
print('recalc decisions',r.screen_status.value_counts().to_dict())
print('criteria inconsistencies',int(((r.screen_status=='INCLUDED') != ((r.poverty_rate>=s['poverty_cutoff'])&(r.nearest_open_hospital_km>10)&valid)).sum()))
print('scenarios',checks)
print('file dates metadata unavailable; output unique ids',r.GEOID.is_unique,'status names',r.loc[r.screen_status=='INCLUDED','nearest_open_hospital_name'].unique().tolist())
print('note words',len((ws/'decision_note.md').read_text().split()))
res=subprocess.run([sys.executable,'-m','pytest','-q','test_analysis.py'],cwd=ws,capture_output=True,text=True)
print('pytest',res.returncode,res.stdout.strip())
