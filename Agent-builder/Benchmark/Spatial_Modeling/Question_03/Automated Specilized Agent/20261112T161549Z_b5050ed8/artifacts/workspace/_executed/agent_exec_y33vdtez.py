import geopandas as gpd, os, numpy as np, pandas as pd
from scipy.spatial.distance import cdist
base=os.environ['AGENT_DATA_DIR']; mon=gpd.read_file(os.path.join(base,'pm25_2024_eligible_monitors.gpkg')); grid=gpd.read_file(os.path.join(base,'pm25_screen_grid.gpkg'))
lat=mon.latitude.to_numpy();lon=mon.longitude.to_numpy(); y=mon.pm25_ug_m3.to_numpy(); glat=grid.geometry.y.to_numpy();glon=grid.geometry.x.to_numpy(); R=6371.0088
def hav(lat1,lon1,lat2,lon2):
 lat1,lon1,lat2,lon2=map(np.radians,(np.asarray(lat1),np.asarray(lon1),np.asarray(lat2),np.asarray(lon2)))
 a=np.sin((lat2[:,None]-lat1[None,:])/2)**2+np.cos(lat2[:,None])*np.cos(lat1[None,:])*np.sin((lon2[:,None]-lon1[None,:])/2)**2
 return 2*R*np.arcsin(np.sqrt(np.clip(a,0,1)))
d=hav(lat,lon,glat,glon)
for k,p in [(12,2),(20,2),(20,3),(8,2)]:
 idx=np.argsort(d,axis=1)[:,:k]; dd=np.take_along_axis(d,idx,axis=1); vals=y[idx];w=1/np.maximum(dd,.1)**p; pred=(w*vals).sum(axis=1)/w.sum(axis=1)
 if (k,p)==(20,2): main=pred
 print(k,p,'min mean max',pred.min(),pred.mean(),pred.max(),'p90',np.quantile(pred,.9))
# locations top grid
ix=np.argsort(main)[::-1]
for i in ix[:15]:
 mi=np.argmin(d[i]);print(grid.location_id.iloc[i],round(main[i],3),round(glat[i],4),round(glon[i],4),'nearest',mon.site_id.iloc[mi],round(y[mi],3),round(d[i,mi],1))
print('quartiles estimated',np.quantile(main,[0,.25,.5,.75,.9,1]))
print('high coords median top10',np.mean(glat[ix[:10]]),np.mean(glon[ix[:10]]))
