import geopandas as gpd, numpy as np, pandas as pd, os, json
from sklearn.cluster import KMeans
from sklearn.metrics import mean_absolute_error, mean_squared_error
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
m=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg')); grid=gpd.read_file(os.path.join(D,'pm25_screen_grid.gpkg'))
# Haversine distances in km: arrays are [lat, lon] in radians
def haversine(A,B):
    A=np.radians(np.asarray(A)); B=np.radians(np.asarray(B))
    lat1=A[:,None,0]; lon1=A[:,None,1]; lat2=B[None,:,0]; lon2=B[None,:,1]
    dlat=lat2-lat1; dlon=lon2-lon1
    h=np.sin(dlat/2)**2+np.cos(lat1)*np.cos(lat2)*np.sin(dlon/2)**2
    return 6371.0088*2*np.arcsin(np.sqrt(np.clip(h,0,1)))
coords=np.c_[m.latitude.to_numpy(),m.longitude.to_numpy()]; vals=m.pm25_ug_m3.to_numpy()
gcoords=np.c_[grid.geometry.y.to_numpy(),grid.geometry.x.to_numpy()]
Dgg=haversine(gcoords,coords); Dmm=haversine(coords,coords)
# sanity: symmetric, zero diagonal, broad distances in plausible km
assert np.allclose(Dmm,Dmm.T,atol=1e-9) and np.allclose(np.diag(Dmm),0)
# geographic folds via kmeans on spherical xyz
lat,lon=np.radians(coords[:,0]),np.radians(coords[:,1]); xyz=np.c_[np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)]
labels=KMeans(n_clusters=5,random_state=27,n_init=20).fit_predict(xyz)
print('fold sizes',np.bincount(labels).tolist())
configs=[(p,k) for p in [1,2,3] for k in [4,8,12]]
def pred_from_dist(dist, train_y, p, k):
    ix=np.argsort(dist,axis=1)[:,:k]
    dd=np.take_along_axis(dist,ix,axis=1)
    yy=np.asarray(train_y)[ix]
    # exact-site treatment (no exact coincidences expected for grid; valid for CV when target train excluded)
    exact=dd[:,0]<1e-10
    ww=1/np.maximum(dd,1e-12)**p
    pr=(ww*yy).sum(axis=1)/ww.sum(axis=1)
    if np.any(exact): pr[exact]=yy[exact,0]
    return pr
# Grid predictions
preds={}
for p,k in configs: preds[f'idw_p{p}_k{k}']=pred_from_dist(Dgg,vals,p,k)
pdf=pd.DataFrame(preds)
pdf.insert(0,'location_id',grid.location_id.to_numpy())
# CV geographically blocked and leave-one-out
cvrows=[]
for p,k in configs:
    yhat_block=np.full(len(m),np.nan)
    for f in np.unique(labels):
        tr=labels!=f; te=~tr
        yhat_block[te]=pred_from_dist(Dmm[te][:,tr],vals[tr],p,k)
    yhat_loo=np.full(len(m),np.nan)
    for i in range(len(m)):
        tr=np.arange(len(m))!=i
        yhat_loo[i]=pred_from_dist(Dmm[i:i+1,tr], vals[tr],p,k)[0]
    for cv,yhat in [('5 geographic clusters',yhat_block),('leave-one-out',yhat_loo)]:
        cvrows.append({'p':p,'k':k,'validation':cv,'n':len(vals),'RMSE':float(mean_squared_error(vals,yhat)**.5),'MAE':float(mean_absolute_error(vals,yhat)),'mean_error_pred_minus_obs':float(np.mean(yhat-vals))})
cv=pd.DataFrame(cvrows)
# Sensitivity and primary estimates
vals_grid=pdf.drop(columns='location_id').to_numpy()
point_range=vals_grid.max(axis=1)-vals_grid.min(axis=1)
base=pdf['idw_p2_k8'].to_numpy()
summary={'n_monitors':len(m),'n_grid':len(grid),'base':'IDW p=2, k=8',
 'monitor_value_range_ug_m3':[float(vals.min()),float(vals.max())],
 'grid_nearest_monitor_distance_km':{'median':float(np.median(Dgg.min(axis=1))),'p90':float(np.quantile(Dgg.min(axis=1),.9)),'max':float(Dgg.min(axis=1).max())},
 'base_grid_prediction_ug_m3':{'mean':float(base.mean()),'median':float(np.median(base)),'min':float(base.min()),'max':float(base.max())},
 'across_9_settings_pointwise_range_ug_m3':{'median':float(np.median(point_range)),'p90':float(np.quantile(point_range,.9)),'max':float(point_range.max()),'fraction_ge_0_5':float(np.mean(point_range>=.5)),'fraction_ge_1':float(np.mean(point_range>=1.0))},
 'base_vs_other_settings_abs_shift_ug_m3':{'median_over_points_and_other_settings':float(np.median(np.abs(vals_grid-base[:,None]))),'p90_over_points_and_other_settings':float(np.quantile(np.abs(vals_grid-base[:,None]),.9)),'max':float(np.max(np.abs(vals_grid-base[:,None])))}}
print('summary',json.dumps(summary,indent=2))
print('\nCV\n',cv.to_string(index=False))
# pointwise highest instability IDs
idx=np.argsort(point_range)[-8:][::-1]
print('\nmost sensitive',pd.DataFrame({'location_id':grid.location_id.iloc[idx].values,'base_p2k8':base[idx],'min':vals_grid.min(axis=1)[idx],'max':vals_grid.max(axis=1)[idx],'range':point_range[idx],'nearest_monitor_km':Dgg.min(axis=1)[idx]}).round(3).to_string(index=False))
# enrich grid file + save tidy predictions, validation
out=grid.copy(); out['nearest_monitor_km']=Dgg.min(axis=1); out['idw_p2_k8']=base
out['setting_min']=vals_grid.min(axis=1); out['setting_max']=vals_grid.max(axis=1); out['setting_range']=point_range
# all settings output long
long=pdf.melt(id_vars='location_id',var_name='setting',value_name='pm25_pred_ug_m3')
outgpkg=os.path.join(W,'pm25_idw_sensitivity.gpkg')
if os.path.exists(outgpkg): os.remove(outgpkg)
out.to_file(outgpkg,layer='grid_summary',driver='GPKG')
# long predictions table as CSV to keep geo package simple
pred_csv=os.path.join(W,'pm25_idw_predictions_by_setting.csv'); long.to_csv(pred_csv,index=False)
cvpath=os.path.join(W,'pm25_idw_validation.csv'); cv.to_csv(cvpath,index=False)
# update task record
with open(os.path.join(W,'skill_task_state.json')) as f: state=json.load(f)
state['completed_operations']=['Loaded and checked provided GeoPackages; 87 unique 2024 monitor points and 163 unique screening-grid points verified.','Calculated geodesic great-circle distances (haversine, Earth radius 6371.0088 km); checked distance-matrix symmetry and zero diagonal.','Predicted grid PM2.5 using 9 IDW configurations (p=1,2,3; k=4,8,12).','Validated each configuration by leave-one-out and five geographically clustered held-out folds; compared RMSE, MAE and bias.','Saved per-grid sensitivity summary and all setting predictions, plus validation metrics.']
state['verified_evidence'].update({'idw_sensitivity_summary':summary,'geographic_fold_sizes':np.bincount(labels).tolist(),'validation_csv':cvpath,'prediction_csv':pred_csv,'grid_summary_gpkg':outgpkg})
state['unresolved_assumptions'] += ['IDW power and neighbor-count grid is a screening sensitivity analysis; it does not compare covariance/kriging or regression-trend model classes.','Five spherical-coordinate K-means geographic clusters approximate contiguous regional holdouts; this is one validation geometry, not a universal deployment split.','Grid predictions are point predictions without predictive intervals; variation across settings is not a confidence interval.']
state['next_action']='Interpret sensitivity and validation, state applicability limits, and deliver workspace artifacts.'
with open(os.path.join(W,'skill_task_state.json'),'w') as f: json.dump(state,f,indent=2)
print('\nARTIFACTS',pred_csv,cvpath,outgpkg)