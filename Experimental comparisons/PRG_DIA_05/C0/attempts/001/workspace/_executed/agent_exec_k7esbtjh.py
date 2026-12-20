import os, subprocess, sys
root=os.environ['AGENT_PROJECT_ROOT']; ws=os.environ['AGENT_WORKSPACE']; data=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,ws+'/analysis.py',data+'/tracts_az.gpkg',data+'/hospitals.csv',ws+'/results.csv'],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
if r.returncode==0:
 import pandas as pd
 x=pd.read_csv(ws+'/results.csv'); print(x.shape,x.head(3).to_string(index=False)); print(x.distance_km.describe(percentiles=[.5,.9,.95,.99]).to_string());print(x.nearest_hospital_id.nunique())