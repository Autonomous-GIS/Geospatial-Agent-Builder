import os, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']; p=subprocess.run([sys.executable,os.path.join(ws,'analysis.py')],capture_output=True,text=True)
print('exit',p.returncode,'stdout',p.stdout,'stderr',p.stderr[:3000])
if p.returncode==0:
 import pandas as pd
 x=pd.read_csv(os.path.join(ws,'results.csv')); print(x.to_string(index=False)); print('rows',len(x),'count sum',x.pixel_count.sum(),'pct sum',x.pixel_pct.sum())