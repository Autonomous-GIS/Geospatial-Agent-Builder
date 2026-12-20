import os, json, numpy as np, pandas as pd, geopandas as gpd, rasterio
from pathlib import Path
from rasterio.enums import Resampling
from shapely.geometry import Point
from scipy.spatial import cKDTree, distance
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
train=gpd.read_file(D/'epa_2024_training_sites.gpkg'); test=gpd.read_file(D/'epa_2024_withheld_sites.gpkg')
assert set(train.site_id).isdisjoint(test.site_id)
with rasterio.open(D/'epa_2024_idw_8_neighbors.tif') as src:
 xy=[(g.x,g.y) for g in test.to_crs(src.crs).geometry]
 vals=np.array([v[0] for v in src.sample(xy, masked=True)])
 print('sample vals',vals)
 print('valid',np.isfinite(vals).sum(), 'nodata',src.nodata)
 # coordinates projected for distances
 tr= train.to_crs('EPSG:5070'); te=test.to_crs('EPSG:5070')
 tree=cKDTree(np.c_[tr.geometry.x,tr.geometry.y]); d,idx=tree.query(np.c_[te.geometry.x,te.geometry.y],k=1)
 ob=test.pm25_ug_m3.to_numpy(); ok=np.isfinite(vals) & (vals!=src.nodata)
 pred=vals[ok]; obs=ob[ok]; res=pred-obs
 print('metrics n',len(obs),'obs min max mean sd',obs.min(),obs.max(),obs.mean(),obs.std(ddof=1))
 print('pred min max mean sd',pred.min(),pred.max(),pred.mean(),pred.std(ddof=1))
 print('bias pred-observed',res.mean(),'MAE',mean_absolute_error(obs,pred),'RMSE',mean_squared_error(obs,pred)**.5,'R2',r2_score(obs,pred),'corr',np.corrcoef(obs,pred)[0,1])
 print('mean baseline mae/rmse',mean_absolute_error(obs,np.repeat(train.pm25_ug_m3.mean(),len(obs))),mean_squared_error(obs,np.repeat(train.pm25_ug_m3.mean(),len(obs)))**.5, 'trainmean',train.pm25_ug_m3.mean())
 print('nearest dist km quantiles',np.quantile(d/1000,[0,.25,.5,.75,1]))
 # convex hull membership
 hull=tr.unary_union.convex_hull
 print('hull area km2',hull.area/1e6,'within hull', [hull.covers(g) for g in te.geometry].count(True), 'test outside',sum(not hull.covers(g) for g in te.geometry))
 print('test table')
 for i,row in test.iterrows():
  j=i
  print(row.site_id, 'obs',round(ob[j],3),'pred',None if not np.isfinite(vals[j]) else round(vals[j],3),'err',None if not np.isfinite(vals[j]) else round(vals[j]-ob[j],3),'nnkm',round(d[j]/1000,2))
 print('Raster sample no-data coords?', [(test.site_id.iloc[i], vals[i]) for i in range(len(vals)) if not np.isfinite(vals[i]) or vals[i]==src.nodata])
 # save summary tasks
 task={'objective':'Assess reliability of supplied 2024 PM2.5 IDW (8 neighbors, power 2) surface at deliberately withheld monitoring sites; assess spatial coverage and transfer to unsampled locations.', 'definitions':{'target':'annual PM2.5 at withheld EPA AQS sites, µg/m³','test_n':len(test),'train_n':len(train),'surface':'epa_2024_idw_8_neighbors.tif','method':'extract supplied raster at withheld site locations; compare to withheld observed values; spatial coverage via projected nearest-training-site distance and training convex hull'},'inputs':[{'path':'data/epa_2024_training_sites.gpkg','date':'2024','units':'µg/m³','crs':'EPSG:4326','provenance':'provided data'}, {'path':'data/epa_2024_withheld_sites.gpkg','date':'2024','units':'µg/m³','crs':'EPSG:4326','provenance':'provided data'}, {'path':'data/epa_2024_idw_8_neighbors.tif','date':'2024','units':'µg/m³','crs':'EPSG:5070','cell_size_m':2260.67,'provenance':'provided data'}, {'path':'data/epa_2024_interpolation_methods.csv','provenance':'provided data'}], 'completed_operations':['inspected schemas/CRS/raster metadata','confirmed training and withheld IDs disjoint','sampled raster at withheld locations','computed withheld prediction errors and descriptive accuracy metrics','measured nearest training site distances and training convex hull coverage'], 'verified_evidence':{},'unresolved_assumptions':['holdout selection design not documented beyond label deliberately withheld','annual observation uncertainty and exact AQS aggregation/provenance not supplied','test sites may be spatially dependent and not representative of unsampled locations'], 'validation_gates':['Confirm all withheld sites receive valid raster predictions','Check extraction method/cell resolution','Report sample size and errors with units','Assess support and limits to spatial extrapolation'], 'next_action':'review computed statistics and finalize conditional interpretation'}
 task['verified_evidence']={'metrics':{'n':int(len(obs)),'bias_prediction_minus_observed':float(res.mean()),'MAE_ug_m3':float(mean_absolute_error(obs,pred)),'RMSE_ug_m3':float(mean_squared_error(obs,pred)**.5),'R2':float(r2_score(obs,pred)),'correlation':float(np.corrcoef(obs,pred)[0,1]),'train_mean_baseline_MAE':float(mean_absolute_error(obs,np.repeat(train.pm25_ug_m3.mean(),len(obs)))),'train_mean_baseline_RMSE':float(mean_squared_error(obs,np.repeat(train.pm25_ug_m3.mean(),len(obs)))**.5)},'nearest_train_distance_km_quantiles':np.quantile(d/1000,[0,.25,.5,.75,1]).tolist(),'withheld_within_training_convex_hull':int(sum(hull.covers(g) for g in te.geometry)),'withheld_count':len(te),'raster_resolution_m':2260.674}
(W/'skill_task_state.json').write_text(json.dumps(task,indent=2))
