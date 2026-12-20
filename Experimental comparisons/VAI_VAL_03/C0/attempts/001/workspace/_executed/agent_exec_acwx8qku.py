import os, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,os.path.join(ws,'analysis.py')],capture_output=True,text=True); print('exit',r.returncode);print(r.stdout);print(r.stderr[:3000])
if r.returncode==0:
 import pandas as pd
 d=pd.read_csv(os.path.join(ws,'association_check.csv'));print(d.to_string(index=False))