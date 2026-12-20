import os, sys, subprocess
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR']); env=os.environ.copy(); env['PYTHONPATH']=str(w)
t=subprocess.run([sys.executable,'-m','unittest','-v','test_nearest.py'],cwd=w,env=env,capture_output=True,text=True)
print('TEST',t.returncode); print(t.stdout); print(t.stderr)
r=subprocess.run([sys.executable,str(w/'nearest_hospital.py')],cwd=w,env=env,capture_output=True,text=True)
print('RUN',r.returncode,r.stdout,r.stderr)
out=w/'king_nearest_hospital.csv'
print('exists',out.exists(), 'bytes',out.stat().st_size if out.exists() else None)
if out.exists():
 import pandas as pd
 df=pd.read_csv(out)
 print('shape',df.shape,'cols',df.columns.tolist())
 print('classes', {c:df[c].value_counts().to_dict() for c in df if c.startswith('near_far_')}, 'changed',int(df.classification_changed.sum()))
 print('dist range',df.nearest_hospital_distance_km.min(),df.nearest_hospital_distance_km.max())
 print(df.head(3).to_string(index=False))