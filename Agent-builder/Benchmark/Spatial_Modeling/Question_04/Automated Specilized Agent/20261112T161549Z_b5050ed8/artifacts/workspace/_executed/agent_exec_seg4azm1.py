import geopandas as gpd, os, numpy as np, pandas as pd
base=os.environ['AGENT_DATA_DIR']; a=gpd.read_file(os.path.join(base,'pm25_candidate_a.gpkg')); b=gpd.read_file(os.path.join(base,'pm25_candidate_b.gpkg')); m=gpd.read_file(os.path.join(base,'pm25_2024_eligible_monitors.gpkg'))
xy=np.array([(p.x,p.y) for p in a.geometry]);
print('unique lon/lat',len(np.unique(xy[:,0])),len(np.unique(xy[:,1])))
print('lon vals',np.sort(np.unique(xy[:,0]))[:20]); print('lat vals',np.sort(np.unique(xy[:,1]))[:20])
# nearest distances of nodes in approximate local metric (haversine)
from scipy.spatial import cKDTree
# lon scale approximate use x lon*cos(42 deg); 111.2km/deg
scale=np.array([111.2*np.cos(np.deg2rad(42)),111.2])
tr=cKDTree(xy*scale)
dist,idx=tr.query(xy,k=2)
print('grid nearest spacing km',np.percentile(dist[:,1],[0,10,25,50,75,90,100]))
# coords nonzero differences bounds
cmp=a[['location_id','predicted_ug_m3']].merge(b[['location_id','predicted_ug_m3']],on='location_id',suffixes=('_a','_b'))
cmp['delta']=cmp.predicted_ug_m3_b-cmp.predicted_ug_m3_a
z=a[['location_id','geometry']].merge(cmp[['location_id','delta']],on='location_id')
print('affected bounds',z[z.delta!=0].total_bounds, 'centroid', z[z.delta!=0].geometry.unary_union.centroid)
print('affected coordinates')
print(z[z.delta!=0].assign(lon=z.geometry.x,lat=z.geometry.y).drop(columns='geometry').sort_values(['lat','lon']).to_string(index=False))
# nearest predictions to each monitor and geodesic-ish distance
mxy=np.array([(p.x,p.y) for p in m.geometry]); md,mi=tr.query(mxy*scale,k=1)
print('monitor nearest km summary',np.percentile(md,[0,25,50,75,90,95,100]))
print('grid point nearest monitor distance?')