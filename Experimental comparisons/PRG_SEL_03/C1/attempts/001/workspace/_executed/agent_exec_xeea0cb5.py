import os, subprocess
w=os.environ['AGENT_WORKSPACE']
r=subprocess.run(['python',os.path.join(w,'analysis.py')],capture_output=True,text=True,timeout=180)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr[:3000])
if r.returncode==0:
 import pandas as pd
 df=pd.read_csv(os.path.join(w,'results.csv'))
 print(df.shape,df.columns.tolist(),df.head(3).to_string(index=False))
 print('duplicate LINEARID',df.LINEARID.duplicated().sum(),'length',df.within_county_length_m.sum(),'county codes',df.county_geoid.value_counts().head().to_dict(),'state',df.state_code.value_counts().head().to_dict())