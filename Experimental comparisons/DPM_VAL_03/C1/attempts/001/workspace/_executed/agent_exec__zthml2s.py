import os,subprocess,sys,pandas as pd
ws=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,os.path.join(ws,'analysis.py')],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr[:1000])
v=pd.read_csv(os.path.join(ws,'validation.csv')); print(v[v.status=='FAIL'][['test_id','failure_count','feature_ids','details']].to_string(index=False))