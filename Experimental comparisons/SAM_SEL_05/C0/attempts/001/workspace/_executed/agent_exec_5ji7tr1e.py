import os, pandas as pd, numpy as np, rasterio
from rasterio.warp import transform
from rasterio.features import geometry_mask, geometry_window
from shapely.geometry import Point
from scipy.stats import spearmanr
D=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(os.path.join(D,'pm25_daily.csv')); d['date']=pd.to_datetime(d.date_local)
d=d[(d.date.dt.year==2024)&(d.state_fips==53)&(d.county_fips==33)].copy()
q=d[d.sample_duration=='24-HR BLK AVG'].copy()
daily=q.groupby(['site_num','date'],as_index=False).pm25_daily_mean.mean()
piv=daily.pivot(index='date',columns='site_num',values='pm25_daily_mean')
print('blocks',len(q),q.groupby('site_num').size().to_dict(),'common days',piv.dropna().shape[0])
print('annual means',daily.groupby('site_num').pm25_daily_mean.mean().to_dict())
print('common means',piv.dropna().mean().to_dict())
land={}
with rasterio.open(os.path.join(D,'landcover_wa.tif')) as r:
 for rad in [500,1000,2000]:
  row={}
  for site,grp in d.groupby('site_num'):
   xx,yy=transform('EPSG:4326',r.crs,[grp.longitude.iloc[0]],[grp.latitude.iloc[0]])
   circle=Point(xx[0],yy[0]).buffer(rad)
   win=geometry_window(r,[circle.__geo_interface__]); ar=r.read(1,window=win); trf=r.window_transform(win)
   m=geometry_mask([circle.__geo_interface__],out_shape=ar.shape,transform=trf,invert=True); vals=ar[m]; vals=vals[vals!=0]
   pct=100*np.isin(vals,[21,22,23,24]).mean(); row[site]=round(pct,2)
   if rad==1000: land[site]=pct
  print(rad,row)
means=piv.dropna().mean()
print('common means',means.to_dict()); print('rho',spearmanr([land[k] for k in means.index],[means[k] for k in means.index]))
print('sorted dev',sorted(land.items(),key=lambda a:a[1]))