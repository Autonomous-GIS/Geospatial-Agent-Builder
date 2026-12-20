import os, subprocess
W=os.environ['AGENT_WORKSPACE']; p=subprocess.run(['python',W+'/analysis.py'],capture_output=True,text=True); print('exit',p.returncode); print(p.stdout); print(p.stderr[:3000])
for f in ['results.csv','decision_note.md','analysis.py']:
 q=os.path.join(W,f); print(f,os.path.getsize(q))
if p.returncode==0:
 import pandas as pd
 x=pd.read_csv(W+'/results.csv'); print(x.to_string(index=False)); note=open(W+'/decision_note.md').read(); print('words',len(note.split()))
