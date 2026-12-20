import os,subprocess,sys,pandas as pd,csv
ws=os.environ['AGENT_WORKSPACE']; data=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,'-m','pytest','-q',ws+'/test_analysis.py'],capture_output=True,text=True)
print('tests',r.returncode,r.stdout,r.stderr)
df=pd.read_csv(ws+'/results.csv',dtype={'GEOID':str,'nearest_hospital_id':str})
h=pd.read_csv(data+'/hospitals.csv',dtype={'hospital_id':str})
print('csv',df.shape,'GEOID width',df.GEOID.str.len().value_counts().to_dict(),'unique ids',df.GEOID.nunique(),'all valid selected',set(df.nearest_hospital_id)<=set(h.loc[(h.state=='AZ')&(h.status=='OPEN'),'hospital_id']))
print('files',[ (x,os.path.getsize(ws+'/'+x)) for x in ['results.csv','decision_note.md','analysis.py','test_analysis.py']])