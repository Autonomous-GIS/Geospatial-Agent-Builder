import os, geopandas as gpd, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']
a=gpd.read_file(os.path.join(D,'pm25_candidate_a.gpkg')); b=gpd.read_file(os.path.join(D,'pm25_candidate_b.gpkg')); m=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg'))
print('same ids/order',a.location_id.equals(b.location_id), 'coords equal', np.allclose(np.array([(p.x,p.y) for p in a.geometry]),np.array([(p.x,p.y) for p in b.geometry])))
d=a[['location_id','predicted_ug_m3']].merge(b[['location_id','predicted_ug_m3']],on='location_id',suffixes=('_a','_b'))
d['diff']=d.predicted_ug_m3_b-d.predicted_ug_m3_a
for x in ['predicted_ug_m3_a','predicted_ug_m3_b','diff']:
 print(x,d[x].describe(percentiles=[.05,.25,.5,.75,.95]).to_dict())
print('equal exact', (d['diff']==0).sum(),'nonzero',sum(d['diff']!=0),'abs>1',sum(abs(d['diff'])>1))
print(d.assign(geometry=a.set_index('location_id').geometry.reindex(d.location_id).values).sort_values('diff',key=abs,ascending=False).head(20)[['location_id','predicted_ug_m3_a','predicted_ug_m3_b','diff']].to_string(index=False))
print('monitor values',m.pm25_ug_m3.describe().to_dict(), 'sites range',m.site_id.nunique())
print('fields metadata')
