import os, json, warnings, numpy as np, pandas as pd, geopandas as gpd
from scipy.spatial.distance import cdist
from sklearn.cluster import KMeans
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel, DotProduct
from sklearn.metrics import mean_absolute_error, mean_squared_error
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
m=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg')); t=gpd.read_file(os.path.join(D,'pm25_unsampled_locations.gpkg'))
latm=np.array([p.y for p in m.geometry]); lonm=np.array([p.x for p in m.geometry]); latt=np.array([p.y for p in t.geometry]); lont=np.array([p.x for p in t.geometry])
lat0=np.mean(np.r_[latm,latt]); lon0=np.mean(np.r_[lonm,lont])
def xy(lon,lat): return np.c_[lon*111.32*np.cos(np.deg2rad(lat0)),lat*111.32]
Xm=xy(lonm,latm); Xt=xy(lont,latt); ctr=Xm.mean(axis=0); X=(Xm-ctr)/100.; XT=(Xt-ctr)/100.; y=m.pm25_ug_m3.to_numpy()
# Validate data and coverage
assert m.site_id.is_unique and t.location_id.is_unique and np.isfinite(y).all()
assert np.isfinite(Xm).all() and np.isfinite(Xt).all()
assert np.max(np.abs(np.array([p.x for p in m.geometry])-m.longitude.to_numpy())) < 1e-8
assert np.max(np.abs(np.array([p.y for p in m.geometry])-m.latitude.to_numpy())) < 1e-8
# Spatially clustered out-of-region folds; hold entire coordinate clusters out.
fold=KMeans(n_clusters=5,n_init=20,random_state=12).fit_predict(X)
oof=np.full(len(y),np.nan); oof_sd=np.full(len(y),np.nan); idw_oof=np.full(len(y),np.nan); mean_oof=np.full(len(y),np.nan)
fold_rows=[]
with warnings.catch_warnings():
 warnings.simplefilter('ignore')
 for k in range(5):
  tr=fold!=k; te=~tr
  mean_oof[te]=y[tr].mean()
  d=cdist(X[te],X[tr]); w=1/np.maximum(d,1e-6)**2; idw_oof[te]=(w@y[tr])/w.sum(axis=1)
  kernel=DotProduct(sigma_0=0.1,sigma_0_bounds=(1e-3,2.0))+ConstantKernel(1.0,(.05,20))*Matern(length_scale=1.0,length_scale_bounds=(.1,10),nu=1.5)+WhiteKernel(noise_level=.15,noise_level_bounds=(.005,2.0))
  gp=GaussianProcessRegressor(kernel=kernel,normalize_y=True,n_restarts_optimizer=2,random_state=5).fit(X[tr],y[tr])
  oof[te],oof_sd[te]=gp.predict(X[te],return_std=True)
  # nearest held-out monitor to training monitor distances
  fold_rows.append({'fold':int(k),'n_test':int(te.sum()),'n_train':int(tr.sum()),'rmse_gp':float(np.sqrt(np.mean((y[te]-oof[te])**2))),'rmse_idw':float(np.sqrt(np.mean((y[te]-idw_oof[te])**2))),'mean_test_to_train_nearest_km':float(cdist(X[te]*100+ctr,X[tr]*100+ctr).min(axis=1).mean())})
# Fit selected model to all monitor records and estimate targets
kernel=DotProduct(sigma_0=0.1,sigma_0_bounds=(1e-3,2.0))+ConstantKernel(1.0,(.05,20))*Matern(length_scale=1.0,length_scale_bounds=(.1,10),nu=1.5)+WhiteKernel(noise_level=.15,noise_level_bounds=(.005,2.0))
with warnings.catch_warnings():
 warnings.simplefilter('ignore')
 gp=GaussianProcessRegressor(kernel=kernel,normalize_y=True,n_restarts_optimizer=5,random_state=8).fit(X,y)
mu,sd=gp.predict(XT,return_std=True)
# Exact great-circle distance check for approximation
rad=np.pi/180
lat1=latm[:,None]*rad; lon1=lonm[:,None]*rad; lat2=latt[None,:]*rad; lon2=lont[None,:]*rad
# haversine target x monitor
h=np.sin((lat2-lat1)/2)**2+np.cos(lat1)*np.cos(lat2)*np.sin((lon2-lon1)/2)**2
Dkm=6371.0088*2*np.arcsin(np.sqrt(np.clip(h,0,1)))
nearest=Dkm.min(axis=0)
# Target output
out=t.copy(); out['pm25_est_2024_ug_m3']=mu; out['gp_predictive_sd_ug_m3']=sd; out['approx_95_lower']=mu-1.96*sd; out['approx_95_upper']=mu+1.96*sd; out['nearest_monitor_km']=nearest
csv=os.path.join(W,'pm25_2024_target_estimates.csv'); gpkg=os.path.join(W,'pm25_2024_target_estimates.gpkg')
out.drop(columns='geometry').to_csv(csv,index=False,float_format='%.4f')
out.to_file(gpkg,layer='pm25_2024_target_estimates',driver='GPKG',index=False)
# Report validation and final diagnostics
metrics={}
for name,p in [('GP_linear_plus_Matern',oof),('IDW_p2',idw_oof),('regional_mean',mean_oof)]:
 err=p-y
 metrics[name]={'MAE':float(np.mean(np.abs(err))),'RMSE':float(np.sqrt(np.mean(err**2))),'mean_error_prediction_minus_observed':float(np.mean(err))}
metrics['GP_linear_plus_Matern']['approx_95_interval_coverage_using_oof_sd']=float(np.mean((y>=oof-1.96*oof_sd)&(y<=oof+1.96*oof_sd)))
metrics['GP_linear_plus_Matern']['approx_68_interval_coverage_using_oof_sd']=float(np.mean((y>=oof-oof_sd)&(y<=oof+oof_sd)))
summary={'monitor_count':len(m),'target_count':len(t),'selected_model':'Gaussian process regression with additive linear (DotProduct) and Matérn-3/2 spatial covariance plus WhiteKernel nugget; fitted by marginal likelihood, normalized outcome.','fitted_kernel':str(gp.kernel_),'coordinate_method':'local equirectangular x/y in km centered near mean latitude of these NE US sites; ~ regionally appropriate distance approximation; geodesic coverage distances checked separately.','spatial_cv':{'design':'5-fold K-means clusters on monitor coordinates, holding each spatial cluster out; folds are unequal in size. Scores pool all held-out site predictions.','fold_sizes':np.bincount(fold).tolist(),'metrics':metrics,'fold_diagnostics':fold_rows},'prediction_summary':{'mean':float(mu.mean()),'median':float(np.median(mu)),'min':float(mu.min()),'max':float(mu.max()),'mean_predictive_sd':float(sd.mean()),'nearest_monitor_km_min_median_p90_max':[float(nearest.min()),float(np.median(nearest)),float(np.quantile(nearest,.9)),float(nearest.max())]},'caveats':['Supplied fields do not document annual aggregation/completeness rules, monitor measurement uncertainty, or temporal coverage; estimates assume pm25_ug_m3 is the intended 2024 annual site measure.','Location-only interpolation: no meteorology, emissions, elevation, land use or other covariates; spatial association does not identify sources or causal effects.','Predictive SD and normal intervals are conditional on the fitted GP and do not fully propagate covariance/hyperparameter or source-data uncertainty; spatial CV performance is the empirical check.','The five-fold spatial CV clusters are uneven (including one 4-site fold), so pooled errors are a limited screening estimate, not a guarantee for every target site.','No extrapolation beyond the geographic region is claimed; local distance scale is approximate, with geodesic distance used for nearest-monitor reporting.'],'artifacts':{'csv':os.path.basename(csv),'gpkg':os.path.basename(gpkg)}}
with open(os.path.join(W,'pm25_2024_estimation_diagnostics.json'),'w') as f: json.dump(summary,f,indent=2)
print(json.dumps({'kernel':str(gp.kernel_),'cv_metrics':metrics,'folds':fold_rows,'target_summary':summary['prediction_summary'],'artifacts':[csv,gpkg,os.path.join(W,'pm25_2024_estimation_diagnostics.json')],'sample':out[['location_id','pm25_est_2024_ug_m3','gp_predictive_sd_ug_m3','nearest_monitor_km']].head(8).to_dict(orient='records')},indent=2))