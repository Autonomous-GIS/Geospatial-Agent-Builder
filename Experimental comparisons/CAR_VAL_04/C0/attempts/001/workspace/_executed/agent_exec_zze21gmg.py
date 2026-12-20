import os,pandas as pd
ws=os.environ['AGENT_WORKSPACE']; n=open(ws+'/decision_note.md').read(); d=pd.read_csv(ws+'/map_data.csv')
print('note words',len(n.split()),'has full stretch?', 'full elevation range' in n)
print('csv rows',len(d),'sum n',d.sample_count.sum(),'std null',d.std_elevation_m.isna().sum(),'area',d.county_area_km2.sum())
for f in ['map.png','map_data.csv','decision_note.md','analysis.py']: print(f,os.path.getsize(ws+'/'+f))
print(n[-600:])