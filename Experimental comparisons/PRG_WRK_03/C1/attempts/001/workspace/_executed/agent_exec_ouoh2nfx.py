import os,subprocess,sys
w=os.environ['AGENT_WORKSPACE']; p=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,w+'/analysis.py','--input-dir',p,'--output',w+'/results.csv'],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
if r.returncode==0:
 import pandas as pd
 df=pd.read_csv(w+'/results.csv',dtype={'county_fips':'string'}); print(df.to_string(index=False)); print('shape',df.shape)
