import os,subprocess,sys,pandas as pd
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
if r.returncode==0:
 d=pd.read_csv(ws/'results.csv'); print('shape',d.shape,'qual',d.qualifies.sum(),'groups',d.groupby('contiguous_group_id',dropna=True).agg(n=('GEOID','size'),pop=('group_population_est','first')).to_dict('index'))
 print('recommend',d[d.recommended_group][['GEOID','estimated_poverty_rate','group_population_est']].to_dict('records'))
 note=(ws/'decision_note.md').read_text(); print('words',len(note.split())); print(note)
