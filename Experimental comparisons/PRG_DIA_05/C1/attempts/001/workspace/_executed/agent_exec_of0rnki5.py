import os,pathlib,subprocess,sys,pandas as pd
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
a=subprocess.run([sys.executable,'analysis.py','--data-dir',os.environ['AGENT_DATA_DIR'],'--output',str(w)],cwd=w,capture_output=True,text=True)
t=subprocess.run([sys.executable,'-m','pytest','-q'],cwd=w,capture_output=True,text=True)
print('analysis',a.returncode,a.stdout,a.stderr)
print('tests',t.returncode,t.stdout,t.stderr)
r=pd.read_csv(w/'results.csv',dtype={'GEOID':str});print(r.shape,r.GEOID.str.len().value_counts().to_dict(),r.columns.tolist(),r.nearest_distance_km.min(),r.nearest_distance_km.median(),r.nearest_distance_km.max())
print('word count',len((w/'decision_note.md').read_text().split()))