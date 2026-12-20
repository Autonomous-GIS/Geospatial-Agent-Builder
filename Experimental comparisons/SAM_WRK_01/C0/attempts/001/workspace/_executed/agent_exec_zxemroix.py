import os, subprocess, pandas as pd
ws=os.environ['AGENT_WORKSPACE']; p=subprocess.run(['python',os.path.join(ws,'analysis.py')],capture_output=True,text=True); print(p.returncode,p.stdout,p.stderr[:1500]); print(os.listdir(ws));
if p.returncode==0:
 d=pd.read_csv(os.path.join(ws,'tract_results.csv')); print(d.shape,d.GEOID.nunique(),d[['poverty_rate_pct','developed_land_share_pct']].notna().sum()); print(open(os.path.join(ws,'decision_note.md')).read()); print('words',len(open(os.path.join(ws,'decision_note.md')).read().split())); print(d.head(3).to_string(index=False))