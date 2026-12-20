import os, json, numpy as np, pandas as pd, geopandas as gpd, matplotlib.pyplot as plt
from scipy.spatial.distance import cdist
from sklearn.cluster import KMeans
from sklearn.metrics import mean_absolute_error, mean_squared_error
w=os.environ['AGENT_WORKSPACE']; ddir=os.environ['AGENT_DATA_DIR']
mon=gpd.read_file(os.path.join(ddir,'pm25_2024_eligible_monitors.gpkg'))
grid=gpd.read_file(os.path.join(ddir,'pm25_screen_grid.gpkg'))
lat=mon.latitude.to_numpy(); lon=mon.longitude.to_numpy(); y=mon.pm25_ug_m3.to_numpy()
glat=grid.geometry.y.to_numpy(); glon=grid.geometry.x.to_numpy()
R=6371.0088
def hav(lat1,lon1,lat2,lon2):
    lat1,lon1,lat2,lon2=map(np.radians,(np.asarray(lat1),np.asarray(lon1),np.asarray(lat2),np.asarray(lon2)))
    a=np.sin((lat2[:,None]-lat1[None,:])/2)**2+np.cos(lat2[:,None])*np.cos(lat1[None,:])*np.sin((lon2[:,None]-lon1[None,:])/2)**2
    return 2*R*np.arcsin(np.sqrt(np.clip(a,0,1)))
D=hav(lat,lon,glat,glon)
# Selected screening surface: spherical/geodesic IDW, p=2, 20 nearest eligible monitor points.
k,p=20,2
ix=np.argsort(D,axis=1)[:,:k]
dk=np.take_along_axis(D,ix,axis=1); vk=y[ix]
weights=1/np.maximum(dk,0.1)**p
pred=(weights*vk).sum(axis=1)/weights.sum(axis=1)
nearest=np.argmin(D,axis=1)
nearest_d=D[np.arange(len(grid)),nearest]
# Geographic-cluster holdout CV, indicative transfer diagnostic; same simple estimator.
coords=np.column_stack((lon*np.cos(np.radians(lat.mean())),lat))
folds=KMeans(n_clusters=5,random_state=2024,n_init=20).fit_predict(coords)
cvpred=np.full(len(y),np.nan); nearest_hold=[]
for f in np.unique(folds):
    train=folds!=f; test=~train
    dt=hav(lat[train],lon[train],lat[test],lon[test])
    order=np.argsort(dt,axis=1)[:,:min(k,int(train.sum()))]
    dd=np.take_along_axis(dt,order,axis=1)
    yy=y[train][order]
    ww=1/np.maximum(dd,.1)**p
    cvpred[test]=(ww*yy).sum(axis=1)/ww.sum(axis=1)
    nearest_hold.extend(dt.min(axis=1).tolist())
cv_mae=mean_absolute_error(y,cvpred); cv_rmse=mean_squared_error(y,cvpred)**.5; cv_bias=float(np.mean(cvpred-y))
# Baseline foldwise train mean
basepred=np.zeros(len(y))
for f in np.unique(folds):
    train=folds!=f; test=~train
    basepred[test]=y[train].mean()
base_metrics={'mae':float(mean_absolute_error(y,basepred)),'rmse':float(mean_squared_error(y,basepred)**.5)}
# sensitivity in estimated grid range / max
sens={}
for kk,pp in [(12,2),(20,3),(8,2)]:
    jj=np.argsort(D,axis=1)[:,:kk]; ds=np.take_along_axis(D,jj,axis=1); yy=y[jj]
    ww=1/np.maximum(ds,.1)**pp; z=(ww*yy).sum(axis=1)/ww.sum(axis=1)
    sens[f'k{kk}_p{pp}']={'min':float(z.min()),'mean':float(z.mean()),'max':float(z.max()),'max_grid_id':str(grid.location_id.iloc[z.argmax()])}
# Save CSV
out=pd.DataFrame({'location_id':grid.location_id.astype(str),'longitude':glon,'latitude':glat,'estimated_pm25_ug_m3':pred,'nearest_monitor_site_id':mon.site_id.astype(str).to_numpy()[nearest],'nearest_monitor_pm25_ug_m3':y[nearest],'nearest_monitor_distance_km':nearest_d})
out.to_csv(os.path.join(w,'pm25_2024_screening_estimates.csv'),index=False,float_format='%.4f')
# Cross-validation results file
pd.DataFrame([{'method':'IDW p=2, k=20 geographic-cluster 5-fold','MAE_ug_m3':cv_mae,'RMSE_ug_m3':cv_rmse,'bias_pred_minus_observed_ug_m3':cv_bias,'median_test_to_train_nearest_km':float(np.median(nearest_hold)),'max_test_to_train_nearest_km':float(np.max(nearest_hold))},{'method':'Foldwise training-mean baseline','MAE_ug_m3':base_metrics['mae'],'RMSE_ug_m3':base_metrics['rmse'],'bias_pred_minus_observed_ug_m3':float(np.mean(basepred-y)),'median_test_to_train_nearest_km':np.nan,'max_test_to_train_nearest_km':np.nan}]).to_csv(os.path.join(w,'pm25_2024_screening_validation.csv'),index=False,float_format='%.4f')
# map
fig,ax=plt.subplots(figsize=(10,7.2),layout='constrained')
sc=ax.scatter(glon,glat,c=pred,s=68,cmap='YlOrRd',vmin=4,vmax=10,edgecolor='white',linewidth=.35,zorder=2)
ax.scatter(lon,lat,c=y,marker='^',s=30,cmap='Greys',vmin=4,vmax=10,edgecolor='#252525',linewidth=.35,alpha=.85,zorder=3,label='2024 monitor observations')
# highlight three highest estimated grid points
hi=np.argsort(pred)[-3:]
ax.scatter(glon[hi],glat[hi],facecolors='none',edgecolors='#7f0000',s=145,linewidth=1.6,zorder=4,label='Top 3 estimated grid locations')
cb=fig.colorbar(sc,ax=ax,pad=.02,shrink=.85);cb.set_label('Estimated PM$_{2.5}$ (µg/m³)')
ax.set_title('2024 PM$_{2.5}$ — screening interpolation at supplied grid points',fontsize=14,pad=12)
ax.set_xlabel('Longitude (°)');ax.set_ylabel('Latitude (°)')
ax.set_aspect(np.cos(np.radians(np.mean(glat))))
ax.grid(color='0.8',linewidth=.5,alpha=.7);ax.legend(loc='lower left',frameon=True,fontsize=8)
ax.text(.01,.99,'IDW (power 2; 20 nearest monitors) | screening estimate, not a regulatory surface',transform=ax.transAxes,va='top',ha='left',fontsize=8,color='#333',bbox=dict(facecolor='white',alpha=.8,edgecolor='none',pad=3))
fig.savefig(os.path.join(w,'pm25_2024_screening_map.png'),dpi=220,bbox_inches='tight');plt.close(fig)
# concise task record
state={'objective':'Create a screening map of spatial variation in 2024 PM2.5 across supplied study region and summarize highest estimated locations.','definitions':{'outcome':'pm25_ug_m3 supplied monitor attribute, interpreted as the 2024 monitor summary; temporal aggregation/statistic is not documented in the files.','observational_support':'87 point monitor records; map predictions at the 163 supplied point-grid locations (not a continuous raster or polygon averages).','units':'µg/m³ inferred from field name/user request.','estimand':'Screening interpolation of PM2.5 at supplied grid locations, not causal effect or personal exposure.'},'inputs':[{'path':os.path.join(ddir,'pm25_2024_eligible_monitors.gpkg'),'verified':'87 point records; EPSG:4326; no missing fields; unique site_id; values range 3.956–10.083.'},{'path':os.path.join(ddir,'pm25_screen_grid.gpkg'),'verified':'163 point locations, EPSG:4326; region extent represented only by supplied grid, no boundary polygon.'}],'method':'Geodesic inverse-distance weighting (IDW), p=2, nearest 20 monitors, estimated separately at every supplied grid point. Selected as a simple transparent screening interpolator; no parametric variogram assumed.','operations_completed':['Inspected input layer schemas, CRS, geometry types, row counts, and distributions.','Calculated great-circle distances and grid predictions.','Ran exploratory five-fold geographic-cluster holdout validation and foldwise training-mean baseline.','Calculated IDW neighborhood/power sensitivity and nearest-monitor distances.','Created map, point estimates CSV, and validation CSV.'],'validation':{'cluster_holdout_IDW_MAE_ug_m3':float(cv_mae),'cluster_holdout_IDW_RMSE_ug_m3':float(cv_rmse),'cluster_holdout_IDW_bias_pred_minus_observed_ug_m3':cv_bias,'foldwise_mean_baseline_MAE_RMSE':base_metrics,'sensitivity':sens,'grid_nearest_monitor_distance_km':{'median':float(np.median(nearest_d)),'max':float(np.max(nearest_d))}},'artifacts':['pm25_2024_screening_map.png','pm25_2024_screening_estimates.csv','pm25_2024_screening_validation.csv'],'assumptions_and_limits':['Monitor attribute is presumed to be a 2024 summary; source averaging period, completeness, and eligibility criteria are not independently documented.','IDW is a screening approximation; no measurement error, temporal variation, covariates, emissions, terrain, meteorology, or population weighting are modeled.','No study boundary polygon was supplied; predictions are limited to the supplied grid points.','No formal prediction intervals; IDW smooths extremes and monitor density may be uneven.','Geographic-cluster CV is a diagnostic of transfer to held geographic groups, not independent external validation; fold sizes are uneven and cluster-defined.'],'validation_gates':['Verified row counts, no missing monitor values and unique IDs.','Used geodesic distances for regional extent.','Mapped exactly the supplied target grid; no silent boundary extrapolation.','Reported uncertainty limitations and held-region validation design.'],'next_action':'Report the screening map and identify upper grid estimates with units, validation diagnostic, and caveats.'}
with open(os.path.join(w,'skill_task_state.json'),'w') as f: json.dump(state,f,indent=2)
print('outputs',[(f,os.path.getsize(os.path.join(w,f))) for f in ['pm25_2024_screening_map.png','pm25_2024_screening_estimates.csv','pm25_2024_screening_validation.csv','skill_task_state.json']])
print('CV',cv_mae,cv_rmse,cv_bias,'baseline',base_metrics,'grid dist median max',np.median(nearest_d),nearest_d.max())
print('TOP')
print(out.iloc[np.argsort(pred)[::-1][:8]].to_string(index=False))