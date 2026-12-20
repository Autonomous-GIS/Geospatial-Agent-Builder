import os,subprocess,pathlib,pandas as pd,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); d=pathlib.Path(os.environ['AGENT_DATA_DIR'])
r=subprocess.run(['python',str(w/'analysis.py'),'--data-dir',str(d),'--output',str(w/'results.csv')],capture_output=True,text=True)
print('return',r.returncode,'stdout',r.stdout,'stderr',r.stderr)
if r.returncode==0:
 df=pd.read_csv(w/'results.csv',dtype={'county_fips':str}); print(df.to_string(index=False)); print('shape',df.shape,'columns',df.columns.tolist())
