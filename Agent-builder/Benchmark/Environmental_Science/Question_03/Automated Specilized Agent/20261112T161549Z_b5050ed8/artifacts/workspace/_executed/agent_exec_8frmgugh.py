import os, json, numpy as np, pandas as pd, rasterio, pyproj
from pathlib import Path
from rasterio.transform import rowcol
from sklearn.metrics import mean_absolute_error, mean_squared_error
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
# Correct pyproj's data lookup for coordinate transformation in this environment
pyproj.datadir.set_data_dir('/usr/share/proj')
from pyproj import Transformer
mon=pd.read_json if False else None
import geopandas as gpd
allm=gpd.read_file(D/'pm25_2024_eligible_monitors.gpkg')
train=gpd.read_file(D/'epa_2024_training_sites.gpkg')
allm['state_fips']=allm.site_id.str[:2]
allm['role']=np.where(allm.site_id.isin(train.site_id),'training','withheld')
with rasterio.open(D/'epa_2024_idw_8_neighbors.tif') as ds:
 arr=ds.read(1,masked=True)
 transformer=Transformer.from_crs('EPSG:4326',ds.crs,always_xy=True)
 xs,ys=transformer.transform(allm.longitude.to_numpy(),allm.latitude.to_numpy())
 coords=list(zip(xs,ys))
 vals=np.array([v[0] for v in ds.sample(coords,masked=True)])
 allm['surface_idw8']=vals
 allm['model_error']=allm.surface_idw8-allm.pm25_ug_m3
 print('transform x/y bounds',min(xs),max(xs),min(ys),max(ys))
 print('raster valid samples:',np.ma.count(vals),'of',len(vals))
 allm['surface_valid']=~np.ma.getmaskarray(vals)
 v=allm[allm.role.eq('withheld') & allm.surface_valid].copy()
 e=v.model_error.to_numpy(dtype=float)
 print('holdout valid',len(v),'bias',e.mean(),'MAE',np.abs(e).mean(),'RMSE',np.sqrt(np.mean(e**2)),'medAE',np.median(np.abs(e)),'r',np.corrcoef(v.pm25_ug_m3,v.surface_idw8)[0,1])
 print('holdout records obs pred residual dist')
 # distance to closest training site projected km
 tx=np.array(train.geometry.x); ty=np.array(train.geometry.y)
 # transform training points
 tx,ty=transformer.transform(train.longitude.to_numpy(),train.latitude.to_numpy())
 from scipy.spatial import cKDTree
 mindist=cKDTree(np.column_stack((tx,ty))).query(np.column_stack((xs,ys)))[0]/1000
 allm['nearest_train_km']=mindist
 print(v[['site_id','state_fips','pm25_ug_m3','surface_idw8','model_error','nearest_train_km']].round(3).to_string(index=False))
 print('holdout by state\n',v.groupby('state_fips').apply(lambda q:pd.Series({'n':len(q),'bias':q.model_error.mean(),'MAE':q.model_error.abs().mean(),'RMSE':np.sqrt(np.mean(q.model_error**2))}),include_groups=False).round(3).to_string())
 print('all measured vs surface matched count',allm.surface_valid.sum())
 print('training raster errors')
 tr=allm[allm.role.eq('training') & allm.surface_valid]
 print(len(tr),tr.model_error.mean(),np.sqrt(np.mean(tr.model_error**2)))
 # Save detailed validation table
 allm[['site_id','state_fips','role','latitude','longitude','pm25_ug_m3','surface_idw8','model_error','nearest_train_km','surface_valid']].to_csv(W/'pm25_2024_monitor_surface_validation.csv',index=False)
 print('raster quantiles',np.quantile(arr.compressed(),[0,.01,.05,.25,.5,.75,.95,.99,1]))
 # summarize monitor state stats exactly
 print('station state stats')
 print(allm.groupby('state_fips').pm25_ug_m3.agg(['count','mean','median','min','max']).round(3).to_string())
 # make state record
 state={
  'objective':'Concise regional assessment of the 2024 PA/NJ/NY PM2.5 eligible monitor network and supplied IDW8 interpolated surface; separate measured annual monitor concentrations from modeled grid estimates and avoid exposure inference.',
  'definitions':{'measurement':'pm25_ug_m3 values at eligible monitor points; interpreted as supplied 2024 annual AQS PM2.5 concentrations, not daily or personal exposure','model':'supplied IDW, 8 nearest training monitors, power 2 raster; training 69 sites, withheld 18, units µg/m³; stated support training-site convex hull; screening interpolation','geography':'PA/NJ/NY represented via site ID state FIPS codes 42/34/36; all monitor geometries EPSG:4326; raster EPSG:5070, 2,260.674 m cell size'},
  'selected_method':'Inspect supplied point and raster datasets, summarize station-level values by AQS state prefix (unweighted descriptive summaries), sample raster at withheld site coordinates, and calculate holdout validation diagnostics; do not make areal exposure estimate.',
  'inputs':[{'path':'data/pm25_2024_eligible_monitors.gpkg','n':int(len(allm)),'fields':['site_id','pm25_ug_m3','latitude','longitude'],'crs':'EPSG:4326'}, {'path':'data/epa_2024_training_sites.gpkg','n':int(len(train)),'role':'IDW training points'}, {'path':'data/epa_2024_idw_8_neighbors.tif','crs':'EPSG:5070','resolution_m':2260.6744690249066,'valid_cells':int(arr.count()),'nodata':-9999}, {'path':'data/epa_2024_interpolation_methods.csv','provenance':'IDW 8-neighbor, power 2, 69 training / 18 withheld, source US EPA 2024 PM2.5 annual AQS sites; convex hull screening surface'}],
  'verified_evidence':{'state_counts':allm.groupby('state_fips').size().astype(int).to_dict(),'unique_ids':int(allm.site_id.nunique()),'range_ug_m3':[float(allm.pm25_ug_m3.min()),float(allm.pm25_ug_m3.max())],'state_summary':allm.groupby('state_fips').pm25_ug_m3.agg(['count','mean','median','min','max']).round(3).to_dict(),'raster_quantiles_ug_m3':np.quantile(arr.compressed(),[0,.01,.05,.25,.5,.75,.95,.99,1]).round(3).tolist(),'holdout_validation':{'n':int(len(v)),'bias_model_minus_measured':float(e.mean()),'mae':float(np.abs(e).mean()),'rmse':float(np.sqrt(np.mean(e**2))),'pearson_r':float(np.corrcoef(v.pm25_ug_m3,v.surface_idw8)[0,1])}},
  'artifacts':['Workspace/pm25_2024_monitor_surface_validation.csv'],
  'completed_operations':['Checked point layer cardinality, attributes, coordinate reference systems, state-code representation and duplicate IDs.','Inspected raster CRS, dimensions, nodata, grid resolution and value distribution.','Mapped held-out site coordinates to raster grid and evaluated the supplied surface against 18 withheld point measurements.'],
  'unresolved_assumptions':['Supplied values are treated as 2024 annual PM2.5 means based on filenames and source metadata; units and annual support are specified in inputs.','No county/state boundary layer or ancillary socioeconomic/population data supplied; no areal population weighting, regulatory compliance determination or exposure inference.','Unweighted station summaries are not regional spatial averages; monitor density and location are nonuniform.','Raster is a screening interpolation, with no independent external validation beyond supplied withheld sites; 2.26-km grid cell values are modeled, not measured.'],
  'validation_gates':{'holdout_validation':'completed for all 18 withheld monitors; results in validation CSV','CRS_grid_nodata':'checked','source/output reconciliation':'87 unique eligible points = 69 training + 18 withheld; checked','spatial boundary/support':'surface support metadata says training-site convex hull; study extent/data lacks region boundary for independent validation'},
  'next_action':'Report concise descriptive interpretation with explicit measured/model distinction, holdout diagnostics and limitations; avoid exposure claims.'
 }
 (W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
 print('saved validation csv, state json')
