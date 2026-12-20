import os,pandas as pd
ws=os.environ['AGENT_WORKSPACE']; d=pd.read_csv(ws+'/map_data.csv')
print(d.head().to_string(index=False));print('rows',len(d),'count',d.sample_count.sum(),'area sums',d.county_area_km2.sum(),'std NaNs',d.std_elevation_m.isna().sum(),'elev range',d.min_elevation_m.min(),d.max_elevation_m.max())
note=open(ws+'/decision_note.md').read(); print('words',len(note.split())); print(note)
print('files',[(f,os.path.getsize(ws+'/'+f)) for f in ['analysis.py','map.png','map_data.csv','decision_note.md']])