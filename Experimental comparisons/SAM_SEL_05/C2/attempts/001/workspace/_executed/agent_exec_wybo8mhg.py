import os,pathlib,json, numpy as np,pandas as pd,rasterio
from rasterio.windows import from_bounds
from pyproj import Transformer
D=pathlib.Path(os.environ['AGENT_DATA_DIR']);
# Retrieve King 2024 block averages
chunks=[]
for c in pd.read_csv(D/'pm25_daily.csv',chunksize=500000):
 mask=(c.state_fips==53)&(c.county_fips==33)&(c.date_local.str.startswith('2024'))&(c.sample_duration=='24-HR BLK AVG')
 x=c.loc[mask].copy()
 if len(x): chunks.append(x)
df=pd.concat(chunks,ignore_index=True)
print('selected',len(df),'duplicates by site date',df.duplicated(['site_num','date_local']).sum())
# Aggregate site-day if duplicate, check units & channels
print(df.groupby(['site_num','poc']).agg(n=('date_local','size'),days=('date_local','nunique'),mean=('pm25_daily_mean','mean')).to_string())
site=df.groupby(['site_num','latitude','longitude']).agg(n_days=('date_local','nunique'),site_mean=('pm25_daily_mean','mean'),site_sd=('pm25_daily_mean','std'),min_date=('date_local','min'),max_date=('date_local','max')).reset_index()
common=set.intersection(*(set(g.date_local) for _,g in df.groupby('site_num')))
print('common dates',len(common))
cm=df[df.date_local.isin(common)].groupby('site_num').pm25_daily_mean.agg(['mean','count'])
print(site.to_string(index=False));print('common means',cm.to_dict())
# Raster circles
tr=Transformer.from_crs('EPSG:4326','EPSG:5070',always_xy=True)
with rasterio.open(D/'landcover_wa.tif') as ds:
 print('tags',ds.tags(), ds.profile)
 for _,r in site.iterrows():
  x,y=tr.transform(r.longitude,r.latitude)
  print('site',r.site_num,'xy',x,y,'inside raster',ds.bounds.left<=x<=ds.bounds.right and ds.bounds.bottom<=y<=ds.bounds.top)
  for rad in [500,1000,2000,5000]:
   win=from_bounds(x-rad,y-rad,x+rad,y+rad,ds.transform).round_offsets().round_lengths()
   a=ds.read(1,window=win,boundless=True,fill_value=0)
   # center locations relative to window transform
   t=ds.window_transform(win)
   rr,cc=np.indices(a.shape); xx=t.c+(cc+.5)*t.a; yy=t.f+(rr+.5)*t.e
   circle=(xx-x)**2+(yy-y)**2<=rad**2
   vals=a[circle]; vals=vals[vals!=0]
   dev=np.isin(vals,[21,22,23,24])
   print(rad,'valid',len(vals),'devshare',dev.mean(),'cats',dict(zip(*np.unique(vals,return_counts=True))))
