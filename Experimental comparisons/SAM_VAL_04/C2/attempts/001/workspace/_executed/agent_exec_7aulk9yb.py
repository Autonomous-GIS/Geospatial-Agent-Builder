import os, pathlib, sqlite3, pandas as pd, json, numpy as np
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
con=sqlite3.connect(D/'tracts_az.gpkg')
tables=pd.read_sql_query("select name from sqlite_master where type='table'",con).name.tolist()
print('gpkg tables',tables)
for t in ['gpkg_contents','gpkg_metadata','gpkg_metadata_reference']:
 if t in tables:
  try:
   df=pd.read_sql_query(f'SELECT * FROM {t}',con)
   print(t,df.shape,df.head(5).to_dict('records'))
  except Exception as e: print(t,e)
con.close()
h=pd.read_csv(D/'hospitals.csv',nrows=0)
print('hospital fields',h.columns.tolist())
print('output line count',sum(1 for _ in open(W/'results.csv')))
r=pd.read_csv(W/'results.csv',dtype={'GEOID':str,'projected_nearest_hospital_ids':str,'geodesic_nearest_hospital_ids':str})
print('all GEOID format',r.GEOID.str.fullmatch(r'04\d{9}').all(),'dist nonneg', (r[['projected_distance_km','geodesic_distance_km','absolute_distance_difference_m']]>=0).all().to_dict())
print('nearest ids equal', (r.projected_nearest_hospital_ids==r.geodesic_nearest_hospital_ids).all(), 'nearest dist min max',r.geodesic_distance_km.min(),r.geodesic_distance_km.max())
print('ties',r.projected_tie_count_1mm.max(),r.geodesic_tie_count_1mm.max())
print('note words',len((W/'decision_note.md').read_text().split()))