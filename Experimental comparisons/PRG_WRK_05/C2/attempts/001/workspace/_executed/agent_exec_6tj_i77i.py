import os,sys,subprocess,json,pandas as pd
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
files=['results.csv','decision_note.md','analysis.py','test_analysis.py','skill_task_state.json','run_summary.json']
for f in files: print(f,(ws/f).stat().st_size)
df=pd.read_csv(ws/'results.csv',dtype={'GEOID':str}); print('csv',len(df),df.GEOID.is_unique,df.screen_status.value_counts().to_dict(),df.columns.tolist())
print('note words',len((ws/'decision_note.md').read_text().split()))
r=subprocess.run([sys.executable,'-m','pytest','-q','test_analysis.py'],cwd=ws,text=True,capture_output=True)
print(r.stdout.strip(),'exit',r.returncode)
