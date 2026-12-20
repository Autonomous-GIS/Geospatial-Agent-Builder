import os,sys,subprocess,pandas as pd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); env=os.environ.copy(); env['PYTHONPATH']=str(w)
r=subprocess.run([sys.executable,'-m','unittest','-v','test_nearest.py'],cwd=w,env=env,capture_output=True,text=True)
print('tests',r.returncode, r.stderr.strip().splitlines()[-1] if r.stderr else r.stdout.strip())
r2=subprocess.run([sys.executable,str(w/'nearest_hospital.py')],cwd=w,env=env,capture_output=True,text=True)
print('build',r2.returncode,r2.stdout.strip(),r2.stderr.strip())
df=pd.read_csv(w/'king_nearest_hospital.csv')
print('rows',len(df),'unique GEOIDs',df.GEOID.nunique(),'missing hospital ids',df.nearest_hospital_id.isna().sum(),'distance min/max',round(df.nearest_hospital_distance_km.min(),3),round(df.nearest_hospital_distance_km.max(),3))
print('counts',df.near_far_10km.value_counts().to_dict(),df.near_far_25km.value_counts().to_dict(),'changed',int(df.classification_changed.sum()))
print('files',[(f.name,f.stat().st_size) for f in [w/'nearest_hospital.py',w/'king_nearest_hospital.csv',w/'test_nearest.py']])