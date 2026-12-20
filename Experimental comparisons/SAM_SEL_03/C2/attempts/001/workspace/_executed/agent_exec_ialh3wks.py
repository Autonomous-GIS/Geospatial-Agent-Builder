import os, runpy, pandas as pd
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
runpy.run_path(str(ws/'analysis.py'),run_name='__main__')
note=(ws/'decision_note.md').read_text()
print('note words',len(note.split()),'max 400')
r=pd.read_csv(ws/'results.csv',dtype={'GEOID':str})
print('results rows',len(r),'geoid width unique',sorted(set(map(len,r.GEOID))),'unique',r.GEOID.nunique(),'flags',int(r.no_internal_hospital_within_10km.sum()))
print('nearest around threshold',r.iloc[(r.nearest_distance_km-10).abs().argsort()[:6]][['GEOID','open_hospital_count_within_tract','nearest_distance_km','no_internal_hospital_within_10km']].to_string(index=False))
print('artifacts',[(x.name,x.stat().st_size) for x in [ws/'results.csv',ws/'decision_note.md',ws/'analysis.py']])