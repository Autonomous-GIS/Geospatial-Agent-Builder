import os,subprocess,sys,pandas as pd,json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); r=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True,timeout=200)
print('return',r.returncode);print(r.stdout);print(r.stderr[:2000])
d=pd.read_csv(ws/'results.csv',dtype={'tract_geoid':str})
print('shape',d.shape,'types',d.record_type.value_counts().to_dict())
print(d[(d.record_type=='summary')& d.metric.str.contains('duration|nonmissing|location-dates|Developed raster|Population share')][['metric','value','unit']].to_string(index=False))
n=ws/'decision_note.md';print('note words',len(n.read_text().split()))
print('files',[(x,(ws/x).stat().st_size) for x in ['analysis.py','results.csv','decision_note.md']])
