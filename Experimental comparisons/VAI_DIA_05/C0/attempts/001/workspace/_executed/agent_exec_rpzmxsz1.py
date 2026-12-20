import os,subprocess,sys,pandas as pd
w=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,w+'/analysis.py'],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
d=pd.read_csv(w+'/results.csv');print(d[d.analysis=='coverage'].to_string(index=False));print(d[d.analysis=='site_detail'][['metric','miami_dade','broward','detail']].to_string(index=False));print('monthly dade minus broward positive',sum(d[d.analysis=='monthly_stability'].broward_minus_miami_dade<0))