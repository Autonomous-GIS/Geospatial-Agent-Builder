import geopandas as gpd, os, numpy as np, pandas as pd, json, importlib.util
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
m=gpd.read_file(D/'pm25_2024_eligible_monitors.gpkg'); t=gpd.read_file(D/'pm25_unsampled_locations.gpkg')
print('monitors extent',m.total_bounds,'targets extent',t.total_bounds)
print(m.pm25_ug_m3.describe().to_string()); print('missing',m.isna().sum().to_dict())
print('packages', {p:bool(importlib.util.find_spec(p)) for p in ['pykrige','sklearn','scipy','pyproj']})
from pyproj import Transformer
tr=Transformer.from_crs('EPSG:4326','EPSG:5070',always_xy=True)
xy=np.array(tr.transform(m.geometry.x.values,m.geometry.y.values)).T
print('project range km', np.ptp(xy,axis=0)/1000,'mean',xy.mean(0)/1000)
from scipy.spatial.distance import pdist
print('pair distances km quantiles',np.quantile(pdist(xy)/1000,[0,.1,.25,.5,.75,.9,1]))
state={'objective':'Estimate 2024 annual PM2.5 (µg/m³) at supplied unsampled point locations from supplied eligible monitoring sites.','definitions':{'response':'pm25_ug_m3, annual PM2.5 at monitor','temporal_support':'2024 annual','target_support':'163 supplied point locations','monitor_n':len(m),'target_n':len(t)},'method_selected':'Point interpolation from monitor-only spatial data; evaluate simple spatial interpolation candidates with spatially separated validation; no covariates available.','inputs':[{'path':str(D/'pm25_2024_eligible_monitors.gpkg'),'n':len(m),'crs':str(m.crs),'fields':list(m.columns),'provenance':'user-supplied input'},{'path':str(D/'pm25_unsampled_locations.gpkg'),'n':len(t),'crs':str(t.crs),'fields':list(t.columns),'provenance':'user-supplied input'}],'verified_evidence':{'monitor_response_summary':m.pm25_ug_m3.describe().to_dict(),'monitor_extent_lonlat':m.total_bounds.tolist(),'target_extent_lonlat':t.total_bounds.tolist(),'projected_crs':'EPSG:5070','monitor_pair_distance_quantiles_km':np.quantile(pdist(xy)/1000,[0,.1,.25,.5,.75,.9,1]).tolist()},'operations_completed':['Inspected GeoPackage schemas, geometry, CRS, counts, fields, response distribution, extents.'],'assumptions':['Annual station values are comparable and represent 2024 at their point locations.','Spatial process sufficiently smooth/stationary for local interpolation; assess via validation.'],'unresolved':['Choice and performance of interpolation method not yet validated.','Prediction uncertainty and edge/extrapolation support to quantify.'],'validation_gates':['No coordinate degree-based distance calculations; use projected metric coordinates.','Compare baseline and interpolator with spatially separated validation.','Retain original target IDs and geometry; validate prediction completeness and plausible range.'],'next_action':'Assess spatial structure, run blocked validation of candidate interpolation methods, then predict target points and save result artifact.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2,default=float))
