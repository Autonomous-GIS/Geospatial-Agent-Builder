import os,subprocess,sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
res=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print('exit',res.returncode,'stdout',res.stdout,'stderr',res.stderr)
print([ (p.name,p.stat().st_size) for p in ws.iterdir() if p.name in ['results.csv','decision_note.md','analysis.py']])
if res.returncode==0:
 import pandas as pd
 out=pd.read_csv(ws/'results.csv')
 print(out.shape, out.qualifies.sum(),out.contiguous_group_id.dropna().value_counts().to_dict())
 print(out[out.recommended_group][['GEOID','estimated_poverty_rate','group_population_est']].to_string(index=False))
 print((ws/'decision_note.md').read_text())
