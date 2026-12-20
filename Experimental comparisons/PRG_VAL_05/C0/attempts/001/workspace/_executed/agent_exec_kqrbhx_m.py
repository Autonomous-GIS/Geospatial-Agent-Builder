import os,sys,subprocess,pandas as pd
w=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,'analysis.py'],cwd=w,text=True,capture_output=True,timeout=300)
t=subprocess.run([sys.executable,'-m','unittest','-v','test_analysis.py'],cwd=w,text=True,capture_output=True,timeout=300)
print('run code',r.returncode,'\n',r.stdout,r.stderr)
print('test code',t.returncode,'\n',t.stdout,t.stderr)
for f in ['results.csv','decision_note.md','analysis.py','test_analysis.py']:
 p=os.path.join(w,f); print(f,os.path.getsize(p))
d=pd.read_csv(os.path.join(w,'results.csv'));print('rows',len(d),'unique counties',d.county_geoid.nunique(),'total reported',d.reported_length_km.sum(),'reconciled',d.independent_reconciled_km.sum(),'outside',d.uncovered_allocated_km.sum())
assert r.returncode==0 and t.returncode==0 and len(d)==39
