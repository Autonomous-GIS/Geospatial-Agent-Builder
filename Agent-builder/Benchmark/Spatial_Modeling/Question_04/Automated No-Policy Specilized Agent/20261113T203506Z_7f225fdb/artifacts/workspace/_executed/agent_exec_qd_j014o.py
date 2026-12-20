import os, geopandas as gpd, numpy as np, pandas as pd, json, math
from scipy.spatial.distance import cdist
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
a=gpd.read_file(os.path.join(D,'pm25_candidate_a.gpkg')); b=gpd.read_file(os.path.join(D,'pm25_candidate_b.gpkg')); m=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg'))
coords=lambda g: np.deg2rad(np.array([(p.x,p.y) for p in g.geometry]))
P=coords(a); M=coords(m)
# haversine km
lat1=M[:,0,None];lon1=M[:,1,None];lat2=P[None,:,0];lon2=P[None,:,1]
dlat=lat2-lat1;dlon=lon2-lon1
h=np.sin(dlat/2)**2+np.cos(lat1)*np.cos(lat2)*np.sin(dlon/2)**2
Dkm=6371*2*np.arcsin(np.sqrt(h))
ix=Dkm.argmin(axis=1); dist=Dkm[np.arange(len(m)),ix]
obs=m.pm25_ug_m3.to_numpy(); pa=a.predicted_ug_m3.to_numpy()[ix]; pb=b.predicted_ug_m3.to_numpy()[ix]
delta=pb-pa
out=pd.DataFrame({'site_id':m.site_id,'observed':obs,'pred_a_nn':pa,'pred_b_nn':pb,'error_a':pa-obs,'error_b':pb-obs,'delta_b_minus_a':delta,'nearest_distance_km':dist,'nearest_location_id':a.location_id.iloc[ix].to_numpy(),'longitude':m.longitude,'latitude':m.latitude})
def met(err):return {'n':len(err),'bias':float(np.mean(err)),'MAE':float(np.mean(abs(err))),'RMSE':float(np.sqrt(np.mean(err**2)))}
print('all',met(out.error_a),met(out.error_b),'n same nearest',sum(delta==0),'n changed',sum(delta!=0),'mean delta',delta.mean())
print('dist km quantiles',np.quantile(dist,[0,.25,.5,.75,.9,1]))
for name,sel in [('affected',delta!=0),('unaffected',delta==0)]:
 z=out[sel]; print(name,len(z),met(z.error_a),met(z.error_b), 'obs mean',z.observed.mean(),'delta mean',z.delta_b_minus_a.mean())
print('affected monitor rows');print(out[out.delta_b_minus_a!=0].sort_values('longitude').to_string(index=False))
print('max discrepancy regions monitors',out.groupby(pd.cut(out.longitude,4)).agg(n=('site_id','count'),mean_delta=('delta_b_minus_a','mean'),n_changed=('delta_b_minus_a',lambda x:sum(x!=0))).to_string())
