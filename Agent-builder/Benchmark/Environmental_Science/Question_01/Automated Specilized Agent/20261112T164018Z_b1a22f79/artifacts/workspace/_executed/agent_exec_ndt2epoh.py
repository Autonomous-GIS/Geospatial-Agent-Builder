import os,pandas as pd,geopandas as gpd,numpy as np
D=os.environ['AGENT_DATA_DIR'];W=os.environ['AGENT_WORKSPACE']; e=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg')); s=gpd.read_file(os.path.join(D,'pm25_screen_grid.gpkg')); near=pd.read_csv(os.path.join(W,'pm25_screen_location_nearest_monitor.csv'),dtype={'nearest_site_id':str,'location_id':str})
print('nearest site id string membership:',set(near.nearest_site_id)<=set(e.site_id.astype(str)))
# independently recompute using vectorized haversine, validate nearest id and distances
from sklearn.neighbors import BallTree
sites=np.radians(e[['latitude','longitude']].to_numpy()); pts=np.radians(np.c_[s.geometry.y,s.geometry.x]); dist,ind=BallTree(sites,metric='haversine').query(pts,k=1)
ids=e.iloc[ind[:,0]].site_id.astype(str).to_numpy(); dkm=dist[:,0]*6371.0088
m=near.set_index('location_id').loc[s.location_id]
print('recomputed IDs exactly match:',np.all(ids==m.nearest_site_id.to_numpy()))
print('max distance discrepancy km:',float(np.max(np.abs(dkm-m.nearest_distance_km_spherical.to_numpy()))))
print('candidate methods file:')
print(pd.read_csv(os.path.join(D,'epa_2024_interpolation_methods.csv')).to_string(index=False))
print('workspace files:',sorted(os.listdir(W))[:10])