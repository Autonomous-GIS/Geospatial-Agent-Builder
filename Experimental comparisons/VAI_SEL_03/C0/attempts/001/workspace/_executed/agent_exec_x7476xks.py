import os, pandas as pd, pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(ws/'tract_location_check.csv')
note=(ws/'decision_note.md').read_text()
print('rows',len(df),'unique GEOID',df.GEOID.nunique(),'columns',len(df.columns))
print('nulls',df.isna().sum().sum(),'outside flags',(~df.centroid_inside_tract).sum(),(~df.representative_inside_tract).sum(),'switch',df.nearest_hospital_changed.sum())
print('word count',len(note.split()))
print('outputs',[(p.name,p.stat().st_size) for p in ws.iterdir() if p.name in ['tract_location_check.csv','decision_note.md','analysis.py']])
print(note)