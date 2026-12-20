import os, subprocess, sys
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True)
print('exit',p.returncode); print(p.stdout); print(p.stderr)
if p.returncode: raise RuntimeError('script failed')
import pandas as pd
r=pd.read_csv(w/'results.csv')
print('result shape',r.shape,'columns',r.columns.tolist())
print('eligible',r.income_comparison_eligible.sum(),'pop',r.loc[r.income_comparison_eligible,'total_population_est'].sum(),'missing income',r.median_household_income_usd_est.isna().sum())
