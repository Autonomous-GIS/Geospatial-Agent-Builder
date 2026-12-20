import os, geopandas as gpd, pandas as pd, numpy as np
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
cand=pd.read_csv(base/'epa_pm25_2024_panjny_candidate_rows.csv')
mon=gpd.read_file(base/'pm25_2024_eligible_monitors.gpkg')
grid=gpd.read_file(base/'pm25_screen_grid.gpkg')
print('eligible count/state distribution via prefix', mon.site_id.str[:2].value_counts().to_dict())
print('monitor mean summary',mon.pm25_ug_m3.describe(percentiles=[.1,.25,.5,.75,.9]).to_dict())
print('site rows / selections')
print(cand.groupby(['Sample Duration','Metric Used','Pollutant Standard']).size().to_string())
print('annual metric rows',cand[cand['Metric Used'].str.contains('Annual',case=False,na=False)].shape)
print('monitor locations')
for label,d in [('monitor',mon),('grid',grid)]:
 print(label,'bounds',d.total_bounds.tolist())
 print('by state based on site_id prefix' if label=='monitor' else 'grid ids',d.head(0))
 print(d[['latitude','longitude']].describe().to_string() if 'latitude' in d else d.geometry.apply(lambda g:g.y).describe().to_string())
# grid coords range & spacings
coords=np.c_[grid.geometry.x,grid.geometry.y]
print('grid first coords',[(grid.location_id.iloc[i],round(coords[i,0],4),round(coords[i,1],4)) for i in range(min(12,len(grid)))])
print('grid unique lon/lat',len(set(coords[:,0])),len(set(coords[:,1])))
print('nearest distances haversine km per grid')
# haversine
from sklearn.neighbors import BallTree
R=6371.0088
bt=BallTree(np.radians(np.c_[mon.latitude,mon.longitude]),metric='haversine')
d,ix=bt.query(np.radians(np.c_[grid.geometry.y,grid.geometry.x]),k=1)
km=d[:,0]*R
print(pd.Series(km).describe(percentiles=[.1,.25,.5,.75,.9,.95,.99]).to_dict())
# Site state nearest monitor allocation and distances, bounding grouping based grid coordinates in states impossible absent boundaries
print('farthest 15 screen sites')
ixs=np.argsort(km)[-15:][::-1]
print([(grid.location_id.iloc[i],round(coords[i,0],3),round(coords[i,1],3),round(km[i],1),mon.site_id.iloc[ix[i,0]],round(float(mon.pm25_ug_m3.iloc[ix[i,0]]),2)) for i in ixs])
