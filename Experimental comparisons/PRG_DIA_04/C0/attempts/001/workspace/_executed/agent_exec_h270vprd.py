import os, subprocess, sys
W=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,os.path.join(W,'analysis.py')],capture_output=True,text=True,env=os.environ,timeout=120)
print('exit',r.returncode,'out',r.stdout,'err',r.stderr[:2000])
if r.returncode==0:
 import pandas as pd
 df=pd.read_csv(os.path.join(W,'results.csv')); print('shape',df.shape,'columns',df.columns.tolist());print(df.head(4).to_string(index=False)); print(open(os.path.join(W,'decision_note.md')).read()); print('files',[(f,os.path.getsize(os.path.join(W,f))) for f in ['analysis.py','results.csv','decision_note.md']])