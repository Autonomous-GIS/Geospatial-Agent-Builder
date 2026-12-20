import os, subprocess, sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True,env=os.environ.copy())
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr)
if r.returncode==0:
 import pandas as pd
 x=pd.read_csv(ws/'results.csv')
 note=(ws/'decision_note.md').read_text()
 print('results shape',x.shape,'eligible',x.income_comparison_eligible.sum(),'excluded',(~x.income_comparison_eligible).sum(),'null income excluded',x.loc[~x.income_comparison_eligible,'median_household_income_usd_est'].isna().sum())
 print('excluded',x.loc[~x.income_comparison_eligible].to_dict(orient='records'))
 print('words',len(note.split()),'files',[(f.name,f.stat().st_size) for f in [ws/'results.csv',ws/'decision_note.md',ws/'analysis.py']])
 print(note)
