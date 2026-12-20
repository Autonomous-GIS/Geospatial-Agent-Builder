import geopandas as gpd, os, numpy as np, pandas as pd, json
from pathlib import Path
from pyproj import Transformer
from scipy.spatial.distance import cdist
from sklearn.cluster import KMeans
from sklearn.model_selection import GroupKFold
from sklearn.metrics import mean_squared_error, mean_absolute_error
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
m=gpd.read_file(D/'pm25_2024_eligible_monitors.gpkg'); t=gpd.read_file(D/'pm25_unsampled_locations.gpkg')
tr=Transformer.from_crs(4326,5070,always_xy=True)
Xm=np.array(tr.transform(m.geometry.x.values,m.geometry.y.values)).T/1000
Xt=np.array(tr.transform(t.geometry.x.values,t.geometry.y.values)).T/1000
Y=m.pm25_ug_m3.values
# validate IDW4 globally using the same fixed spatially grouped folds
labels=KMeans(n_clusters=5,random_state=42,n_init=20).fit_predict(Xm)
cv=GroupKFold(n_splits=5); va=np.zeros(len(Y)); held_nearest=[]; held_y=[]
for train,test in cv.split(Xm,Y,labels):
 dm=cdist(Xm[test],Xm[train]); held_nearest.extend(dm.min(axis=1).tolist())
 w=1/np.maximum(dm,1e-8)**4; va[test]=(w@Y[train])/w.sum(axis=1)
rmse=float(np.sqrt(mean_squared_error(Y,va))); mae=float(mean_absolute_error(Y,va)); bias=float(np.mean(va-Y))
# target prediction, avoid exact zero distances
Dmat=cdist(Xt,Xm); nearest=Dmat.min(axis=1); nearest_idx=Dmat.argmin(axis=1)
def idwp(p):
 out=[]
 for row in Dmat:
  if row.min()<1e-8: out.append(Y[row.argmin()])
  else:
   w=1/row**p; out.append(float(w@Y/w.sum()))
 return np.array(out)
p4=idwp(4); p3=idwp(3)
# count within radii
out=t[['location_id','geometry']].copy(); out['pm25_2024_est_ug_m3']=p4; out['idw3_sensitivity_ug_m3']=p3; out['nearest_monitor_km']=nearest; out['monitors_within_50km']=(Dmat<=50).sum(axis=1); out['monitors_within_100km']=(Dmat<=100).sum(axis=1); out['spatial_support_flag']=np.where(nearest>np.quantile(held_nearest,.95),'limited_support','within_validation_distance_range')
# output CSV preserving lonlat explicitly
out['longitude']=t.geometry.x; out['latitude']=t.geometry.y
out.to_file(W/'pm25_2024_unsampled_estimates.gpkg',driver='GPKG')
out.drop(columns='geometry').to_csv(W/'pm25_2024_unsampled_estimates.csv',index=False)
summary={'model':'IDW (inverse distance weighting), power 4, projected distance in EPSG:5070 kilometers','cv':'5-fold GroupKFold using 5 K-means spatial clusters (random_state=42); folds spatially grouped; exploratory validation','cv_rmse_ug_m3':rmse,'cv_mae_ug_m3':mae,'cv_bias_prediction_minus_observed_ug_m3':bias,'cv_nearest_monitor_km_quantiles':np.quantile(held_nearest,[0,.5,.9,.95,1]).tolist(),'prediction_summary':pd.Series(p4).describe().to_dict(),'nearest_monitor_km_quantiles':np.quantile(nearest,[0,.5,.9,.95,1]).tolist(),'number_target_over_95pct_validation_nearest_distance':int((nearest>np.quantile(held_nearest,.95)).sum()),'idw3_vs_idw4_abs_difference_quantiles':np.quantile(np.abs(p3-p4),[.5,.9,.95,1]).tolist(),'prediction_range_within_observed_range':bool((p4.min()>=Y.min()) and (p4.max()<=Y.max())),'outputs':[str(W/'pm25_2024_unsampled_estimates.gpkg'),str(W/'pm25_2024_unsampled_estimates.csv')]}
print(json.dumps(summary,indent=2,default=float)); print('sample',out.drop(columns='geometry').head(5).to_string(index=False))
state=json.loads((W/'skill_task_state.json').read_text()); state['method_selected']=summary['model']; state['verified_evidence'].update({'spatial_blocked_cv':{k:summary[k] for k in ['cv_rmse_ug_m3','cv_mae_ug_m3','cv_bias_prediction_minus_observed_ug_m3','cv_nearest_monitor_km_quantiles']},'target_nearest_distance_km_quantiles':summary['nearest_monitor_km_quantiles'],'target_prediction_summary':summary['prediction_summary'],'idw3_idw4_difference_abs_quantiles':summary['idw3_vs_idw4_abs_difference_quantiles']}); state['completed_operations'] += ['Projected point coordinates to EPSG:5070 and compared global mean, linear trend, IDW powers 1–4, and trend-plus-IDW-residual candidates using five K-means spatial groups with GroupKFold.','Selected IDW power 4 based on lowest spatial-grouped CV RMSE and MAE among tested candidates; generated target estimates, distance/support indicators, and saved GeoPackage/CSV.']; state['unresolved']=['Cross-validation is based on only 87 sites and 5 spatial clusters; errors may vary geographically and do not guarantee target-site accuracy.','IDW provides no model-based prediction intervals; CV RMSE is an overall empirical error scale, not site-specific uncertainty.','IDW4 versus IDW3 sensitivity and nearest-monitor distances should accompany interpretation.']; state['validation_gates']=['All target rows must have finite estimates and retain input IDs/locations.','Confirm target spatial support relative to held-out validation nearest-monitor distances.','Inspect predictions against observed monitor range and report grouped-CV error/sensitivity.']; state['next_action']='Validate saved outputs, summarize spatial support and limits; present estimates/artifacts.'; (W/'skill_task_state.json').write_text(json.dumps(state,indent=2,default=float))