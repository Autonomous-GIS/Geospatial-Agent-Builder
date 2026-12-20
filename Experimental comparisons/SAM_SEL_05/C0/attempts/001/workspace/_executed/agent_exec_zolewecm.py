import os, subprocess, sys
W=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,os.path.join(W,'analysis.py')],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
if r.returncode==0:
 import pandas as pd
 x=pd.read_csv(os.path.join(W,'results.csv'))
 print(x.to_string(index=False))