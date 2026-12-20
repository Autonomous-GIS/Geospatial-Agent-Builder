import os,geopandas as gpd,rasterio,numpy as np
from rasterio.features import rasterize
from rasterio.windows import from_bounds
base=os.environ['AGENT_DATA_DIR'];g=gpd.read_file(os.path.join(base,'tracts_az.gpkg'));g=g[(g.STATEFP=='04')&(g.COUNTYFP=='005')].to_crs(5070)
with rasterio.open(os.path.join(base,'landcover_az.tif')) as s:
 w=from_bounds(*g.total_bounds,transform=s.transform).round_offsets().round_lengths(); arr=s.read(1,window=w,masked=True); ids=rasterize([(geom,i+1) for i,geom in enumerate(g.geometry)],out_shape=arr.shape,transform=s.window_transform(w),dtype='uint16')
 data=arr.data;valid=~np.ma.getmaskarray(arr);print('hist',dict(zip(*np.unique(data[valid],return_counts=True))));
 c=np.bincount(ids[valid & (ids>0)],minlength=len(g)+1)[1:];d=np.bincount(ids[valid & (ids>0) & np.isin(data,[21,22,23,24])],minlength=len(g)+1)[1:]
 for i in np.argsort(d/c)[-12:][::-1]: print(g.iloc[i].GEOID,int(c[i]),int(d[i]),round(100*d[i]/c[i],3))
 print('sums',c.sum(),d.sum(),np.mean(100*d/c))