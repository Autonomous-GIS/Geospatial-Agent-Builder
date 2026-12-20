import subprocess, os, pathlib, json, pandas as pd
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run(['python',str(ws/'analysis.py')],capture_output=True,text=True)
print('return',p.returncode,p.stdout,p.stderr[:1500])
if p.returncode==0:
 d=pd.read_csv(ws/'boundary_diagnosis.csv'); print('shape',d.shape,'types',d.record_type.value_counts().to_dict()); print(d[d.record_type=='summary'][['diagnostic','value','unit']].to_string(index=False)); print('tracts',d[d.record_type=='tract'].shape,'duplicate IDs',d[d.record_type=='tract'].GEOID.duplicated().sum(),'missing geom',d[d.record_type=='tract'].geometry_area_km2.isna().sum())