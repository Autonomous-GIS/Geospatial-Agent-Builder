import os,glob,json
import numpy as np, rasterio, geopandas as gpd, pandas as pd
from rasterio.warp import transform_bounds
from scipy.stats import pearsonr
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
f4=glob.glob(D+'/*idw_4*.tif')[0]; f8=glob.glob(D+'/*idw_8*.tif')[0]
with rasterio.open(f4) as a, rasterio.open(f8) as b:
 x=a.read(1); y=b.read(1); valid=(x!=a.nodata)&(y!=b.nodata)
 print('same grid?',a.crs==b.crs and a.transform==b.transform and a.width==b.width and a.height==b.height, 'common',valid.sum(), 'valid ratios',np.array_equal(valid,(y!=b.nodata)))
 d=y[valid]-x[valid]; av4=x[valid]; av8=y[valid]
 print('4 stats', np.quantile(av4,[0,.05,.25,.5,.75,.95,1]), 'mean',av4.mean())
 print('8 stats', np.quantile(av8,[0,.05,.25,.5,.75,.95,1]), 'mean',av8.mean())
 print('delta 8-4 stats',np.quantile(d,[0,.01,.05,.25,.5,.75,.95,.99,1]),'mean',d.mean(),'sd',d.std(),'mae',np.abs(d).mean(),'rmse',np.sqrt(np.mean(d*d)),'corr',pearsonr(av4,av8).statistic)
 for th in [0.1,0.25,0.5,1.0]: print('absdelta >',th, (np.abs(d)>th).sum(),(np.abs(d)>th).mean()*100,'%')
 print('increase/decrease/tie', (d>0).sum(),(d<0).sum(),(d==0).sum())
 # row/column regional chunks and centers in projected coordinate projected to lonlat
 from pyproj import Transformer
 tr=Transformer.from_crs(a.crs,'EPSG:4326',always_xy=True)
 for label, mask in [('north',np.indices(x.shape)[0] < x.shape[0]//2),('south',np.indices(x.shape)[0] >= x.shape[0]//2),('west',np.indices(x.shape)[1] < x.shape[1]//2),('east',np.indices(x.shape)[1] >= x.shape[1]//2)]:
  m=valid&mask
  print(label,'n',m.sum(),'mean4',x[m].mean(),'mean8',y[m].mean(),'delta', (y[m]-x[m]).mean(),'MAE',np.abs(y[m]-x[m]).mean())
 # extrema and difference locations
 for label,z in [('4',x),('8',y),('diff',y-x)]:
  q=(z==np.nanmax(np.where(valid,z,np.nan))) if label!='diff' else None
  if label!='diff':
   r,c=np.unravel_index(np.nanargmax(np.where(valid,z,np.nan)),z.shape); xx,yy=a.xy(r,c); lon,lat=tr.transform(xx,yy); print('max',label,z[r,c], 'pixel',r,c,'lonlat',lon,lat)
  else:
   r,c=np.unravel_index(np.nanargmax(np.where(valid,z,np.nan)),z.shape); xx,yy=a.xy(r,c); lon,lat=tr.transform(xx,yy); print('max diff',z[r,c],lon,lat)
   r,c=np.unravel_index(np.nanargmin(np.where(valid,z,np.nan)),z.shape); xx,yy=a.xy(r,c); lon,lat=tr.transform(xx,yy); print('min diff',z[r,c],lon,lat)
 # basic point range
 g=gpd.read_file(glob.glob(D+'/*.gpkg')[0]);print('site vals',g.pm25_ug_m3.describe().to_string()); print('site minmax sites',g.loc[g.pm25_ug_m3.idxmin(),['site_id','pm25_ug_m3','latitude','longitude']].to_dict(),g.loc[g.pm25_ug_m3.idxmax(),['site_id','pm25_ug_m3','latitude','longitude']].to_dict())
 # regional grid coordinate extent longitude lat
 print('geographic bounds',transform_bounds(a.crs,'EPSG:4326',*a.bounds,densify_pts=21))
