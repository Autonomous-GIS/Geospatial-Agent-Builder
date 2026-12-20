import geopandas as gpd, os, numpy as np, pandas as pd, json
from scipy.spatial.distance import cdist
from sklearn.cluster import KMeans
from sklearn.metrics import mean_absolute_error, mean_squared_error
base=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
mon=gpd.read_file(os.path.join(base,'pm25_2024_eligible_monitors.gpkg'))
grid=gpd.read_file(os.path.join(base,'pm25_screen_grid.gpkg'))
y=mon.pm25_ug_m3.to_numpy(); lon=mon.longitude.to_numpy(); lat=mon.latitude.to_numpy()
print('stats',pd.Series(y).describe().to_dict())
print('quantiles',np.quantile(y,[0,.05,.25,.5,.75,.95,1]))
print('duplicates sites',mon.site_id.duplicated().sum(),'missing',mon.isna().sum().to_dict())
# haversine distance matrices, km
R=6371.0088
def hav(lat1,lon1,lat2,lon2):
 lat1,lon1,lat2,lon2=map(np.radians,(np.asarray(lat1),np.asarray(lon1),np.asarray(lat2),np.asarray(lon2)))
 dlat=lat2[:,None]-lat1[None,:]; dlon=lon2[:,None]-lon1[None,:]
 a=np.sin(dlat/2)**2+np.cos(lat2[:,None])*np.cos(lat1[None,:])*np.sin(dlon/2)**2
 return 2*R*np.arcsin(np.sqrt(np.clip(a,0,1)))
D=hav(lat,lon,lat,lon)
coords=np.column_stack((lon*np.cos(np.radians(lat.mean())),lat))
fold=KMeans(n_clusters=5,random_state=2024,n_init=20).fit_predict(coords)
print('fold counts',np.bincount(fold))
# folds held out geographic clusters, IDW choices
for k in [8,12,20,87]:
 for p in [1,2,3]:
  preds=np.full(len(y),np.nan)
  for f in np.unique(fold):
   tr=fold!=f; te=~tr
   d=hav(lat[tr],lon[tr],lat[te],lon[te])
   kk=min(k,tr.sum()); order=np.argsort(d,axis=1)[:,:kk]
   dd=np.take_along_axis(d,order,axis=1); vv=y[tr][order]
   ww=1/np.maximum(dd,0.1)**p
   preds[te]=(ww*vv).sum(axis=1)/ww.sum(axis=1)
  print('k,p',k,p,'mae/rmse/bias',round(mean_absolute_error(y,preds),3),round(mean_squared_error(y,preds)**.5,3),round(np.mean(preds-y),3))
# folds geographic stats distances to training
for f in np.unique(fold):
 tr=fold!=f;te=~tr; d=hav(lat[tr],lon[tr],lat[te],lon[te]); print('fold',f,'n',te.sum(),'median nearest km',np.median(d.min(axis=1)),'max',d.min(axis=1).max())
