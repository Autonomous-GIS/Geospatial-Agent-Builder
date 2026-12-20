import os,subprocess,sys,pandas as pd,json,py_compile
W=os.environ['AGENT_WORKSPACE'];D=os.environ['AGENT_DATA_DIR'];py_compile.compile(W+'/analysis.py',doraise=True)
p=subprocess.run([sys.executable,W+'/analysis.py',D,W],capture_output=True,text=True,timeout=300)
print('run',p.returncode);print(p.stdout[-1200:]);print(p.stderr[-1000:])
df=pd.read_csv(W+'/results.csv',dtype={'geoid':str});t=df[df.record_type=='tract'];c=df[df.record_type=='county'];assert len(t)==688 and len(c)==2 and t.nearest_open_hospital_km.notna().all()
assert df.population_share_in_tracts_origin_within_10km_recorded_open.notna().sum()==2
print('rows',len(df),'distance missing tract',t.nearest_open_hospital_km.isna().sum(),'note words',len(open(W+'/decision_note.md').read().split()))
