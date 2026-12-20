import os,subprocess,sys
w=os.environ['AGENT_WORKSPACE'];d=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,w+'/analysis.py','--data-dir',d,'--output',w+'/results.csv'],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
import pandas as pd
x=pd.read_csv(w+'/results.csv')
print(x.shape, x[['distance_to_county_boundary_m','boundary_review_0m','boundary_review_10m','inside_or_on_county']].describe(include='all').to_string())
print(x.loc[x.boundary_review_10m,['hospital_id','name','distance_to_county_boundary_m']].to_string(index=False))