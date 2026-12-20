import os, json, numpy as np, pandas as pd, geopandas as gpd, rasterio
from pathlib import Path
from scipy.spatial import cKDTree
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
t=gpd.read_file(D/'epa_2024_training_sites.gpkg'); v=gpd.read_file(D/'epa_2024_withheld_sites.gpkg')
with rasterio.open(D/'epa_2024_idw_8_neighbors.tif') as src:
 p=np.array([x[0] for x in src.sample([(g.x,g.y) for g in v.to_crs(src.crs).geometry])]); res=src.res; crs=str(src.crs)
tm=t.to_crs(5070); vm=v.to_crs(5070)
d,_=cKDTree(np.c_[tm.geometry.x,tm.geometry.y]).query(np.c_[vm.geometry.x,vm.geometry.y]); d=d/1000
obs=v.pm25_ug_m3.to_numpy(); err=p-obs
out=pd.DataFrame({'site_id':v.site_id,'observed_ug_m3':obs,'raster_prediction_ug_m3':p,'prediction_minus_observed_ug_m3':err,'absolute_error_ug_m3':np.abs(err),'nearest_training_site_km':d})
out.to_csv(W/'withheld_site_validation.csv',index=False)
state=json.loads((W/'skill_task_state.json').read_text())
state['completed_operations'] += ['summarized absolute-error and nearest-training-distance distributions; saved per-site validation table']
state['verified_evidence']['additional']={'abs_error_median_ug_m3':float(np.median(np.abs(err))),'abs_error_90th_percentile_ug_m3':float(np.quantile(np.abs(err),.9)),'sites_abs_error_gt_0_5':int((np.abs(err)>.5).sum()),'sites_abs_error_gt_1':int((np.abs(err)>1).sum()),'overpredictions':int((err>0).sum()),'nearest_training_sites_over_25km':int((d>25).sum()),'nearest_training_sites_over_50km':int((d>50).sum()),'nearest_training_distance_bins_n':{'<10km':int((d<10).sum()),'10_to_25km':int(((d>=10)&(d<25)).sum()),'25_to_50km':int(((d>=25)&(d<50)).sum()),'>=50km':int((d>=50).sum())},'sampling':'Rasterio point sample of the supplied 8-neighbor TIFF in EPSG:5070; one containing raster cell per withheld site; 18/18 valid; cell size 2260.67 m','method_inventory_note':'CSV lists 4-neighbor alternative, but corresponding TIFF is not among supplied files; did not evaluate it.'}
state['verified_evidence']['artifact_paths']=['workspace/withheld_site_validation.csv','workspace/skill_task_state.json']
state['unresolved_assumptions']=['holdout selection design not documented beyond label deliberately withheld','annual observation uncertainty and exact AQS aggregation/provenance not supplied','test sites may be spatially dependent and not representative of unsampled locations','pixel-value extraction uses containing-cell values, not bilinear/exact point IDW evaluation']
state['next_action']='report conditional site-level validation and limits to spatial generalization'
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('saved',W/'withheld_site_validation.csv', 'size', (W/'withheld_site_validation.csv').stat().st_size)
