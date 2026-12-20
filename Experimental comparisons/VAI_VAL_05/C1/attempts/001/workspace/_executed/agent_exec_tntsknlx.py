import os,subprocess,sys,pandas as pd
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True,timeout=200)
print('exit',r.returncode); print(r.stdout); print(r.stderr[:1000])
d=pd.read_csv(ws/'results.csv')
print('CSV shape',d.shape,'columns',d.columns.tolist(),'missing values in metric/value',d.metric.isna().sum(),d.value.isna().sum())
print(d[(d.record_type=='summary') & d.metric.str.contains('raw rows|site-days|developed|centroid <=')][['metric','value','unit']].to_string(index=False))
print('Note word count',len((ws/'decision_note.md').read_text().split()))