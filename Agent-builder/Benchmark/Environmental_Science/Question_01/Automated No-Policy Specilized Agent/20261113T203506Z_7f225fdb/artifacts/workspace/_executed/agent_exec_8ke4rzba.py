import os, pandas as pd, geopandas as gpd, numpy as np
D=os.environ['AGENT_DATA_DIR']; m=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg')); q=gpd.read_file(os.path.join(D,'pm25_screen_grid.gpkg'))
print('site IDs state codes counts',m.site_id.astype(str).str[:2].value_counts().sort_index().to_dict())
print('PM stats',m.pm25_ug_m3.describe().to_dict())
print('by prefix')
m['statecode']=m.site_id.astype(str).str[:2]
print(m.groupby('statecode').pm25_ug_m3.agg(['count','mean','min','max','std']).to_string())
# nearest distance haversine
from scipy.spatial.distance import cdist
coords=np.radians(q[['geometry']].geometry.apply(lambda p:[p.x,p.y]).tolist())
mon=np.radians(m.geometry.apply(lambda p:[p.x,p.y]).tolist())
# vector haversine pairwise
lat1=coords[:,1,None]; lon1=coords[:,0,None]; lat2=mon[None,:,1]; lon2=mon[None,:,0]
a=np.sin((lat2-lat1)/2)**2+np.cos(lat1)*np.cos(lat2)*np.sin((lon2-lon1)/2)**2
d=6371*2*np.arcsin(np.sqrt(a))
near=d.min(axis=1)
print('grid nearest km quantiles',pd.Series(near).describe(percentiles=[.25,.5,.75,.9,.95]).to_dict())
print('grid > distances', {x:int((near>x).sum()) for x in [25,50,75,100,150]})
# each monitor nearest another? no
# grid coordinates summary and each points
print('monitor bounds',m.total_bounds,'grid bounds',q.total_bounds)
print('grid coordinates sample',q[['location_id']].assign(lon=q.geometry.x,lat=q.geometry.y).head(12).to_string(index=False))