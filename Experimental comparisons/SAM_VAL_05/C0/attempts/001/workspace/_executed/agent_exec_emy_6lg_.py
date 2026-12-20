import os, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,os.path.join(ws,'analysis.py')],capture_output=True,text=True,timeout=120)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr[-1500:])
if r.returncode==0:
 import pandas as pd
 print(pd.read_csv(os.path.join(ws,'results.csv')).to_string(index=False))