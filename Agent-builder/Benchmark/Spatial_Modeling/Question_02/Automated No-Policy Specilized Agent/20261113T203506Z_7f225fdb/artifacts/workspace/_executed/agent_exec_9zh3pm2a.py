import os, json, numpy as np, pandas as pd, geopandas as gpd
from scipy.spatial.distance import cdist
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
m=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg'))
g=gpd.read_file(os.path.join(D,'pm25_screen_grid.gpkg'))
# Haversine distances in km; coordinates stored lon,lat degrees.
def havdist(a,b):
 a=np.radians(a); b=np.radians(b)
 dlat=b[None,:,1]-a[:,None,1]; dlon=b[None,:,0]-a[:,None,0]
 z=np.sin(dlat/2)**2+np.cos(a[:,None,1])*np.cos(b[None,:,1])*np.sin(dlon/2)**2
 return 6371.0088*2*np.arcsin(np.sqrt(np.clip(z,0,1)))
xy=m[['longitude','latitude']].to_numpy(); y=m.pm25_ug_m3.to_numpy()
gxy=np.array([[p.x,p.y] for p in g.geometry])
Dloo=havdist(xy,xy); np.fill_diagonal(Dloo,np.inf)
Dgrid=havdist(gxy,xy)
rows=[]; predcols={}
for p in [1.0,1.5,2.0,2.5,3.0]:
 for k in [4,8,12,87]:
  def pred(dist, vals):
   ix=np.argsort(dist,axis=1)[:,:min(k,dist.shape[1])]
   dd=np.take_along_axis(dist,ix,axis=1)
   yy=vals[ix]
   w=1/np.maximum(dd,1e-12)**p
   return (w*yy).sum(axis=1)/w.sum(axis=1)
  yp=pred(Dloo,y)
  yg=pred(Dgrid,y)
  mae=np.mean(np.abs(yp-y)); rmse=np.sqrt(np.mean((yp-y)**2)); bias=np.mean(yp-y)
  label=f'p{p:g}_k{k}'
  rows.append({'setting':label,'power':p,'neighbors':k,'LOO_MAE':mae,'LOO_RMSE':rmse,'LOO_bias':bias,
               'grid_mean':yg.mean(),'grid_sd':yg.std(ddof=1),'grid_min':yg.min(),'grid_max':yg.max()})
  predcols[label]=yg
res=pd.DataFrame(rows)
base=predcols['p2_k8']; arr=np.column_stack(list(predcols.values()))
spread=arr.max(axis=1)-arr.min(axis=1)
sd=arr.std(axis=1,ddof=1)
summary={'n_monitors':len(m),'n_grid':len(g),'monitor_values_mean':float(y.mean()),'monitor_values_sd':float(y.std(ddof=1)),
         'baseline':'p2_k8','baseline_grid_mean':float(base.mean()),'baseline_grid_sd':float(base.std(ddof=1)),
         'mean_abs_diff_vs_baseline':float(np.mean(np.abs(arr[:,list(predcols).index('p2_k8')]-base))),
         'max_abs_diff_vs_baseline':float(np.max(np.abs(arr[:,list(predcols).index('p2_k8')]-base))),
         'mean_within_location_range_all_settings':float(spread.mean()),'median_within_location_range':float(np.median(spread)),
         'p95_within_location_range':float(np.quantile(spread,.95)),'max_within_location_range':float(spread.max()),
         'overall_mean_pred_min':float(min(x.mean() for x in predcols.values())), 'overall_mean_pred_max':float(max(x.mean() for x in predcols.values()))}
# output artifacts
res.to_csv(os.path.join(W,'pm25_idw_sensitivity_cv.csv'),index=False)
out=g.copy()
for k,v in predcols.items(): out[k]=v
out['setting_range']=spread; out['setting_sd']=sd
out.to_file(os.path.join(W,'pm25_idw_sensitivity.gpkg'),driver='GPKG')
print('summary',json.dumps(summary,indent=2))
print(res.sort_values('LOO_RMSE').to_string(index=False,float_format=lambda x:f'{x:.3f}'))