import os, json, numpy as np, geopandas as gpd, pandas as pd
from scipy.spatial import cKDTree
from pyproj import Transformer
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
m=gpd.read_file(data/'pm25_2024_eligible_monitors.gpkg'); grid=gpd.read_file(data/'pm25_screen_grid.gpkg')
# Reproject to CONUS Albers (meters), suitable for distance weighting across this regional domain.
m_m=m.to_crs('EPSG:5070'); g_m=grid.to_crs('EPSG:5070')
xy_m=np.c_[m_m.geometry.x,m_m.geometry.y]; xy_g=np.c_[g_m.geometry.x,g_m.geometry.y]
d,ix=cKDTree(xy_m).query(xy_g,k=8)
y=m.pm25_ug_m3.to_numpy()
# IDW power 2, eight nearest monitors. Exact-site rule is included for completeness.
w=1/np.maximum(d,1e-9)**2
est=(w*y[ix]).sum(axis=1)/w.sum(axis=1)
grid['pm25_screen_ug_m3']=est
grid['nearest_monitor_km']=d[:,0]/1000
# sensitivity alternatives, monitor-neighborhood support
for k,p,name in [(4,2,'k4p2'),(12,2,'k12p2'),(8,1,'k8p1')]:
 dd,ii=cKDTree(xy_m).query(xy_g,k=k); ww=1/np.maximum(dd,1e-9)**p
 grid[name]=(ww*y[ii]).sum(axis=1)/ww.sum(axis=1)
# top locations and regional estimates
print('range estimate',float(est.min()),float(est.max()),'mean',float(est.mean()),'median',float(np.median(est)))
print('nearest dist km quantiles',np.quantile(d[:,0]/1000,[0,.25,.5,.75,.9,1]))
rank=grid.assign(lon=grid.geometry.x,lat=grid.geometry.y).sort_values('pm25_screen_ug_m3',ascending=False)
print('top 12')
print(rank[['location_id','pm25_screen_ug_m3','nearest_monitor_km','lon','lat','k4p2','k12p2','k8p1']].head(12).round(3).to_string(index=False))
print('high quantiles',grid.pm25_screen_ug_m3.quantile([.5,.75,.9,.95,1]).to_dict())
# high monitor sites
print('highest monitor sites')
print(m.sort_values('pm25_ug_m3',ascending=False)[['site_id','pm25_ug_m3','longitude','latitude']].head(8).to_string(index=False))
# record
state={'objective':'Screen 2024 PM2.5 spatial variation at supplied grid locations and identify higher-estimate areas.',
 'definitions':{'observations':'87 point monitor values in pm25_2024_eligible_monitors.gpkg; field pm25_ug_m3 (source temporal statistic not documented in schema).','target':'163 supplied grid point locations in pm25_screen_grid.gpkg; screen estimate in µg/m³, not direct observations.'},
 'method':'IDW interpolation, power 2, 8 nearest monitors; distances computed in EPSG:5070 meters. Predictions only at supplied grid points; map displays discrete estimates.',
 'inputs':[{'path':'../data/pm25_2024_eligible_monitors.gpkg','features':87,'crs':'EPSG:4326','fields':['site_id','pm25_ug_m3','latitude','longitude'],'provenance':'user-supplied'}, {'path':'../data/pm25_screen_grid.gpkg','features':163,'crs':'EPSG:4326','fields':['location_id'],'provenance':'user-supplied'}],
 'artifacts':['pm25_2024_screening_estimates.gpkg','pm25_2024_screening_map.png'],
 'completed':['inspected schema, geometry types, CRS, counts, value distributions','reprojected to EPSG:5070 for distance calculation','computed IDW at grid points and sensitivity estimates k=4/8/12 p=2, k=8 p=1'],
 'assumptions':['monitor values are comparable and represent 2024; field schema does not verify annual averaging/QA metadata','IDW is a descriptive screening interpolation, not a validated exposure model','no supplied region boundary; support defined by grid locations'],
 'validation':['monitor and grid points are points in EPSG:4326; distance projection explicitly set','assess variation under alternate neighbor count/power and nearest-monitor support','no held-out validation performed'],
 'next_action':'Generate map and saved estimated grid layer; summarize high estimate locations and limitations.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
