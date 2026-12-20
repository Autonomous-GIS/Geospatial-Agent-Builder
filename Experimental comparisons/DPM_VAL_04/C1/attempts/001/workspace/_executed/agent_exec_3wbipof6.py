import os,subprocess,sys,pandas as pd
w=os.environ['AGENT_WORKSPACE']; p=subprocess.run([sys.executable,os.path.join(w,'analysis.py')],capture_output=True,text=True); print(p.returncode,p.stdout,p.stderr)
if p.returncode==0:
 d=pd.read_csv(os.path.join(w,'results.csv')); print(d.tail(3).to_string(index=False)); print('tract rows',sum(d.record_type=='tract'),'file cols',d.columns.tolist())