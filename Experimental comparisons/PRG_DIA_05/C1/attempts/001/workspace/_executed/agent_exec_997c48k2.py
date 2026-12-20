import os,pathlib,json,subprocess,sys,pandas as pd
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for n in ['results.csv','decision_note.md','analysis.py','test_analysis.py','skill_task_state.json']:
 p=w/n;print(n,p.exists(),p.stat().st_size if p.exists() else None)
print('note words',len((w/'decision_note.md').read_text().split()))
r=subprocess.run([sys.executable,'-m','pytest','-q'],cwd=w,capture_output=True,text=True);print('pytest',r.returncode,r.stdout)
d=pd.read_csv(w/'results.csv',dtype={'GEOID':str});print(d.shape,d.GEOID.isna().sum(),d.GEOID.duplicated().sum(),d.nearest_hospital_id.isna().sum(),d.tie_tolerance_km.unique(),d.columns.tolist())
print((w/'analysis.py').read_text()[:2500])