import os, json, numpy as np, pandas as pd, rasterio, pyproj, warnings
from pathlib import Path
import geopandas as gpd
from pyproj import Transformer
from scipy.spatial import cKDTree
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
allm=gpd.read_file(D/'pm25_2024_eligible_monitors.gpkg'); train=gpd.read_file(D/'epa_2024_training_sites.gpkg')
allm['state_fips']=allm.site_id.str[:2]; allm['role']=np.where(allm.site_id.isin(train.site_id),'training','withheld')
with rasterio.open(D/'epa_2024_idw_8_neighbors.tif') as ds:
 arr=ds.read(1,masked=True)
 tf=Transformer.from_crs('EPSG:4326',ds.crs,always_xy=True)
 xs,ys=tf.transform(allm.longitude.to_numpy(),allm.latitude.to_numpy())
 sampled=list(ds.sample(list(zip(xs,ys)),masked=True))
 vals=np.ma.concatenate(sampled)
 print('samples raw sample count, masked',len(vals),np.ma.getmaskarray(vals).sum(), 'nan',np.isnan(vals.filled(np.nan)).sum())
 allm['surface_idw8']=vals.filled(np.nan).astype(float)
 tx,ty=tf.transform(train.longitude.to_numpy(),train.latitude.to_numpy())
 allm['nearest_train_km']=cKDTree(np.column_stack((tx,ty))).query(np.column_stack((xs,ys)))[0]/1000
 allm['model_error']=allm.surface_idw8-allm.pm25_ug_m3
 allm['surface_valid']=np.isfinite(allm.surface_idw8)
 v=allm[allm.role.eq('withheld') & allm.surface_valid].copy()
 e=v.model_error.to_numpy(float)
 print('holdout',len(v),'bias',e.mean(),'MAE',np.abs(e).mean(),'RMSE',np.sqrt(np.mean(e**2)),'medAE',np.median(np.abs(e)),'r',np.corrcoef(v.pm25_ug_m3,v.surface_idw8)[0,1])
 print(v[['site_id','state_fips','pm25_ug_m3','surface_idw8','model_error','nearest_train_km']].round(3).to_string(index=False))
 print('holdout by state\n',v.groupby('state_fips').apply(lambda q:pd.Series({'n':len(q),'bias':q.model_error.mean(),'MAE':q.model_error.abs().mean(),'RMSE':np.sqrt(np.mean(q.model_error**2))}),include_groups=False).round(3).to_string())
 print('all samples',int(allm.surface_valid.sum()),'training valid',int((allm.role.eq('training')&allm.surface_valid).sum()))
 print('state stats\n',allm.groupby('state_fips').pm25_ug_m3.agg(['count','mean','median','min','max']).round(3).to_string())
 print('obs summary',allm.pm25_ug_m3.describe(percentiles=[.1,.25,.5,.75,.9]).round(3).to_dict())
 print('grid q',np.quantile(arr.compressed(),[0,.01,.05,.25,.5,.75,.95,.99,1]).round(3).tolist(),'grid valid count',arr.count())
 allm[['site_id','state_fips','role','latitude','longitude','pm25_ug_m3','surface_idw8','model_error','nearest_train_km','surface_valid']].to_csv(W/'pm25_2024_monitor_surface_validation.csv',index=False)
 summary=allm.groupby('state_fips').pm25_ug_m3.agg(['count','mean','median','min','max']).round(3)
 state={
  'objective':'Concise regional assessment of the 2024 PA/NJ/NY PM2.5 eligible monitor network and supplied IDW8 interpolated surface; distinguish measured point concentrations from modeled grid values and avoid unsupported exposure claims.',
  'definitions':{'measurement':'pm25_ug_m3 supplied at eligible monitor points; source metadata identifies US EPA 2024 annual AQS PM2.5 monitor sites','model':'supplied inverse-distance-weighted (IDW) raster using 8 nearest training sites, power 2; 69 training sites and 18 withheld sites; screening interpolation over training-site convex hull','geography':'state FIPS from site ID prefix: 34 NJ, 36 NY, 42 PA; points EPSG:4326; raster EPSG:5070, 2,260.674 m cell resolution'},
  'selected_method':'Summarize monitor observations by state and for the full network (unweighted, site-level descriptive summaries); sample raster at withheld point coordinates; calculate holdout diagnostics. No regional area- or population-weighted estimate.',
  'inputs':[{'path':'data/pm25_2024_eligible_monitors.gpkg','n':int(len(allm)),'crs':'EPSG:4326','fields':['site_id','pm25_ug_m3','latitude','longitude']},{'path':'data/epa_2024_training_sites.gpkg','n':int(len(train)),'role':'IDW training sites'},{'path':'data/epa_2024_idw_8_neighbors.tif','crs':'EPSG:5070','resolution_m':2260.6744690249066,'valid_cells':int(arr.count()),'nodata':-9999},{'path':'data/epa_2024_interpolation_methods.csv','provenance':'IDW, 8 neighbors, power 2, 69 training and 18 withheld, source US EPA 2024 annual AQS sites; stated support: training-site convex hull'}],
  'verified_evidence':{'unique_monitors':int(allm.site_id.nunique()),'counts_by_state_fips':allm.groupby('state_fips').size().astype(int).to_dict(),'monitor_range_ug_m3':[float(allm.pm25_ug_m3.min()),float(allm.pm25_ug_m3.max())],'monitor_mean_median_ug_m3':[float(allm.pm25_ug_m3.mean()),float(allm.pm25_ug_m3.median())],'state_summary':summary.to_dict(),'surface_quantiles_ug_m3':np.quantile(arr.compressed(),[0,.01,.05,.25,.5,.75,.95,.99,1]).round(3).tolist(),'holdout_validation':{'n':int(len(v)),'bias_model_minus_measurement_ug_m3':round(float(e.mean()),3),'mae_ug_m3':round(float(np.abs(e).mean()),3),'rmse_ug_m3':round(float(np.sqrt(np.mean(e**2))),3),'median_absolute_error_ug_m3':round(float(np.median(np.abs(e))),3),'correlation':round(float(np.corrcoef(v.pm25_ug_m3,v.surface_idw8)[0,1]),3)}},
  'artifacts':['Workspace/pm25_2024_monitor_surface_validation.csv'],
  'completed_operations':['Checked point counts, unique site IDs, state prefixes, attributes and point CRS.','Inspected raster CRS, dimensions, nodata, pixel resolution and value distribution.','Transformed all 87 site points into raster CRS and sampled raster; compared supplied 8-neighbor IDW to 18 withheld monitor points.'],
  'unresolved_assumptions':['Values are interpreted as 2024 annual PM2.5 concentrations based on input metadata; supplied data do not provide finer daily/event temporal support.','Station summaries are unweighted and are not a spatially representative or areal mean; network density and placement vary across states.','Raster is a screening interpolation; holdout validation uses 18 points from same supplied network and is not independent external validation.','No administrative boundaries, population data, regulatory design values or personal exposure information supplied; cannot infer exposure, compliance, causes or population risk.'],
  'validation_gates':{'counts':'87 unique sites reconcile to 69 training +18 withheld','crs_grid_nodata':'checked; sampled all 87 monitor locations in raster support','holdout':'completed on 18 withheld stations; validation table saved','output_readback':'CSV written; verify in next action'},
  'next_action':'Read back and verify saved validation artifact, then report concise findings.'}
 (W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
 print('saved')