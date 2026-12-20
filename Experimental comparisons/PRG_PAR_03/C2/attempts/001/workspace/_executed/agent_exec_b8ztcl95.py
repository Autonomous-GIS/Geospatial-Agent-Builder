import os, subprocess, sys
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); inp=Path(os.environ['AGENT_DATA_DIR'])
r=subprocess.run([sys.executable,str(w/'analysis.py'),'--input-dir',str(inp),'--output',str(w/'results.csv')],capture_output=True,text=True)
print('rc',r.returncode,'stdout',r.stdout,'stderr',r.stderr)
if r.returncode==0:
 import pandas as pd
 df=pd.read_csv(w/'results.csv'); print('shape',df.shape); print('all inside',df.inside_travis_geometry.all(),'counts',int(df.boundary_review_0m.sum()),int(df.boundary_review_10m.sum()),'min_dist',df.boundary_distance_m.min()); print(df[['hospital_id','boundary_distance_m']].head().to_string(index=False))