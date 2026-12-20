import os, geopandas as gpd, numpy as np, pandas as pd
from sklearn.neighbors import BallTree
from shapely.geometry import MultiPoint, Point
D=os.environ['AGENT_DATA_DIR']; e=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg')); s=gpd.read_file(os.path.join(D,'pm25_screen_grid.gpkg'))
coords=np.radians(e[['latitude','longitude']].to_numpy()); q=np.radians(np.c_[s.geometry.y,s.geometry.x]); tree=BallTree(coords,metric='haversine'); d,idx=tree.query(q,k=1); km=d[:,0]*6371.0088
print('nearest screen distance km quantiles',np.quantile(km,[0,.1,.25,.5,.75,.9,.95,1]).round(2).tolist())
for t in [25,50,75,100,150]: print('above',t,(km>t).sum(),'of',len(km))
# screen points within convex hull in lon lat
hull=MultiPoint(list(zip(e.longitude,e.latitude))).convex_hull
inside=np.array([hull.covers(p) for p in s.geometry])
print('inside hull',inside.sum(),'outside',(~inside).sum())
print('outside nearest',np.quantile(km[~inside],[0,.5,1]).round(2).tolist() if (~inside).any() else None)
# location IDs and nearest detail farthest
out=s.copy(); out['nearest_km']=km; out['nearest_id']=e.iloc[idx[:,0]].site_id.to_numpy(); out['inside_hull']=inside
print(out.nlargest(10,'nearest_km')[['location_id','nearest_km','nearest_id','inside_hull']].to_string(index=False))
# nearest neighbor monitor distances
_,di=tree.query(coords,k=2); nn=di[:,1]*6371.0088
print('monitor NN km quantiles',np.quantile(nn,[0,.25,.5,.75,.9,.95,1]).round(2).tolist())
# coordinate minmax by monitor and screening, distances each location per monitor area
print('screen nearest dist avg',km.mean().round(2))
# site count by state plus annual means etc
print(e.assign(state=e.site_id.str[:2].map({'34':'NJ','36':'NY','42':'PA'})).groupby('state').pm25_ug_m3.agg(['count','mean','median','min','max']).round(2).to_string())
