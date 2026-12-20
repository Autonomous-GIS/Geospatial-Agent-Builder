import os,subprocess,sys,pandas as pd
ws=os.environ['AGENT_WORKSPACE']; data=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,ws+'/analysis.py',data+'/tracts_az.gpkg',data+'/hospitals.csv',ws+'/results.csv'],capture_output=True,text=True); print('run',r.returncode,r.stdout,r.stderr)
r=subprocess.run([sys.executable,'-m','pytest','-q',ws+'/test_analysis.py'],capture_output=True,text=True);print('tests',r.returncode,r.stdout,r.stderr)
x=pd.read_csv(ws+'/results.csv',dtype={'GEOID':str,'nearest_hospital_id':str});h=pd.read_csv(data+'/hospitals.csv',dtype={'hospital_id':str}); allowed=set(h.loc[(h.state=='AZ')&(h.status=='OPEN'),'hospital_id']);print(x.shape,x.GEOID.str.len().value_counts().to_dict(),x.GEOID.nunique(),set(x.nearest_hospital_id)<=allowed)
print('ids src sample',h[h.hospital_id.str.startswith('0')].hospital_id.head().tolist(),'result sample',x[x.nearest_hospital_id.str.startswith('0')].nearest_hospital_id.head().tolist())