import os,pandas as pd
ws=os.environ['AGENT_WORKSPACE']
csv=pd.read_csv(os.path.join(ws,'tract_location_check.csv'))
note=open(os.path.join(ws,'decision_note.md')).read()
print('rows/cols',csv.shape,'unique GEOID',csv.GEOID.nunique(),'inside counts',csv.centroid_inside.sum(),csv.representative_inside.sum())
print('missing',csv.isna().sum().to_dict())
print('negative distances', (csv.filter(like='distance_km').select_dtypes('number')<0).sum().to_dict())
print('note words',len(note.split()))
print(note)
print('files',[(f,os.path.getsize(os.path.join(ws,f))) for f in ['tract_location_check.csv','decision_note.md','analysis.py']])