import os, pandas as pd, numpy as np, json, rasterio
from rasterio.warp import transform_geom, transform
from rasterio.features import geometry_mask
from shapely.geometry import shape,Point
from scipy.stats import spearmanr
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE'];
d=pd.read_csv(os.path.join(D,'pm25_daily.csv')); d['date']=pd.to_datetime(d.date_local)
d=d[(d.date.dt.year==2024)&(d.state_fips==53)&(d.county_fips==33)].copy()
# prefer standardized 24hr block avg
q=d[d.sample_duration=='24-HR BLK AVG'].copy()
print('blocks',len(q),q.groupby('site_num').size().to_dict())
# average duplicates within site-date (none likely)
daily=q.groupby(['site_num','date'],as_index=False).pm25_daily_mean.mean()
piv=daily.pivot(index='date',columns='site_num',values='pm25_daily_mean')
print('common',piv.dropna().shape, 'annual means',daily.groupby('site_num').pm25_daily_mean.mean().to_dict(), 'common means',piv.dropna().mean().to_dict())
# raster
with rasterio.open(os.path.join(D,'landcover_wa.tif')) as r:
 for rad in [500,1000,2000]:
  row={}
  for site,grp in d.groupby('site_num'):
   lat=grp.latitude.iloc[0]; lon=grp.longitude.iloc[0]
   xx,yy=transform('EPSG:4326',r.crs,[lon],[lat]); circle=Point(xx[0],yy[0]).buffer(rad)
   win=rasterio.features.geometry_window(r,[circle.__geo_interface__])
   ar=r.read(1,window=win); trf=r.window_transform(win)
   mask=geometry_mask([circle.__geo_interface__],out_shape=ar.shape,transform=trf,invert=True)
   vals=ar[mask]; valid=vals!=0
   dev=np.isin(vals,[21,22,23,24])
   row[site]=(round(dev[valid].mean()*100,2),len(vals[valid]),dict(zip(*np.unique(vals[valid],return_counts=True))))
  print(rad,row)
land={}
 with rasterio.open(os.path.join(D,'landcover_wa.tif')) as r:
  for site,grp in d.groupby('site_num'):
   xx,yy=transform('EPSG:4326',r.crs,[grp.longitude.iloc[0]],[grp.latitude.iloc[0]])
   circle=Point(xx[0],yy[0]).buffer(1000)
   win=rasterio.features.geometry_window(r,[circle.__geo_interface__]); ar=r.read(1,window=win); trf=r.window_transform(win)
   m=geometry_mask([circle.__geo_interface__],out_shape=ar.shape,transform=trf,invert=True); vals=ar[m]; vals=vals[vals!=0]
   land[site]=100*np.isin(vals,[21,22,23,24]).mean()
print('land',land)
means=piv.dropna().mean()
print(spearmanr(pd.Series(land),means),means.sort_values(),pd.Series(land).sort_values())
