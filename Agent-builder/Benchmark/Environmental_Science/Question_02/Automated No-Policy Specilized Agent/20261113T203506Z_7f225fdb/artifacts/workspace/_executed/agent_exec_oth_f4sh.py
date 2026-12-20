import os,json
from pathlib import Path
import numpy as np, rasterio, pandas as pd
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
with rasterio.open(D/'epa_2024_idw_4_neighbors.tif') as a, rasterio.open(D/'epa_2024_idw_8_neighbors.tif') as b:
 x=a.read(1); y=b.read(1); mask=(x!=-9999)&(y!=-9999); xx=x[mask]; yy=y[mask]; delta=yy-xx
print('pixels',mask.sum(),'same masks',np.array_equal(x!=-9999,y!=-9999))
for name,z in [('8minus4',delta),('absdiff',abs(delta))]:
 print(name, 'mean',z.mean(),'median',np.median(z),'sd',z.std(),'p90/p95/p99/max',np.quantile(z,[.9,.95,.99,1]).tolist())
print('corr',np.corrcoef(xx,yy)[0,1], 'rmse',np.sqrt(np.mean(delta**2)), 'mean_abs',np.mean(abs(delta)))
for q in [.5,.75,.9,.95,.99]: print('abs > quant',q,np.quantile(abs(delta),q))
# quadrant summaries raster row and column equal grid sizes
for rname,sel in [('north',np.indices(x.shape)[0][mask]<x.shape[0]/2),('south',np.indices(x.shape)[0][mask]>=x.shape[0]/2),('west',np.indices(x.shape)[1][mask]<x.shape[1]/2),('east',np.indices(x.shape)[1][mask]>=x.shape[1]/2)]:
 print(rname, np.mean(delta[sel]),np.median(delta[sel]), np.mean(abs(delta[sel])))
print('proportions sign',np.mean(delta>0),np.mean(delta<0),np.mean(delta==0))
# raster site stats
import fiona
with fiona.open(D/'epa_2024_training_sites.gpkg') as s: sites=[dict(f['properties']) for f in s]
v=np.array([z['pm25_ug_m3'] for z in sites]);print('sites n/min/max/mean/median',len(v),v.min(),v.max(),v.mean(),np.median(v))
# state
state={'objective':'Compare supplied 2024 PM2.5 IDW surfaces using 4 vs 8 neighboring monitors and identify interpretation-critical assumptions.','definitions':{'outcome':'annual PM2.5 concentration, µg/m³','support':'training-site convex hull per methods CSV; screening interpolation','spatial_grid':'EPSG:5070, 2,260.67 m pixels'},'method':'Inspect supplied metadata, vector and aligned rasters; calculate cellwise differences and summaries.','inputs':[{'path':'data/epa_2024_interpolation_methods.csv','provenance':'supplied metadata','date':'2024','units':'PM2.5 annual µg/m³'},{'path':'data/epa_2024_training_sites.gpkg','provenance':'supplied; 69 training monitors','crs':'EPSG:4326'},{'path':'data/epa_2024_idw_4_neighbors.tif','provenance':'supplied IDW power 2 surface','crs':'EPSG:5070','resolution_m':2260.67},{'path':'data/epa_2024_idw_8_neighbors.tif','provenance':'supplied IDW power 2 surface','crs':'EPSG:5070','resolution_m':2260.67}],'verified_evidence':['Both rasters share grid, extent, nodata mask; 43,766 valid cells.','Metadata reports 69 training sites and 18 withheld, but withheld observations are not supplied.'],'operations_completed':['Raster metadata inspection','Cellwise signed/absolute difference and summary statistics'],'unresolved_assumptions':['IDW formulation indicated by metadata; exact neighbor search/tie handling unspecified.','Withheld observations unavailable for independent validation.','Study region naming/geographic interpretation not yet verified.'],'validation_gates':['Check raster alignment/mask','Do not claim predictive superiority without withheld observations'],'next_action':'Summarize difference statistics and methodological interpretation; optional map artifact.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))