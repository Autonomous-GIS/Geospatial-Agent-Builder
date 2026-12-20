# compact calculate with circles, selected block avg
import os,pathlib,numpy as np,pandas as pd,rasterio
from rasterio.windows import from_bounds
from pyproj import Transformer
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); chunks=[]
for c in pd.read_csv(D/'pm25_daily.csv',chunksize=500000):
 m=(c.state_fips==53)&(c.county_fips==33)&c.date_local.str.startswith('2024')&(c.sample_duration=='24-HR BLK AVG')
 if m.any(): chunks.append(c[m])
df=pd.concat(chunks,ignore_index=True); ag=df.groupby('site_num').agg(mean=('pm25_daily_mean','mean'),days=('date_local','nunique'),lat=('latitude','first'),lon=('longitude','first')).reset_index()
common=set.intersection(*(set(g.date_local) for _,g in df.groupby('site_num'))); commonmean=df[df.date_local.isin(common)].groupby('site_num').pm25_daily_mean.mean()
trans=Transformer.from_crs(4326,5070,always_xy=True)
shares={}
with rasterio.open(D/'landcover_wa.tif') as ds:
 for _,s in ag.iterrows():
  x,y=trans.transform(s.lon,s.lat)
  for rad in [500,1000,2000,5000]:
   win=from_bounds(x-rad,y-rad,x+rad,y+rad,ds.transform).round_offsets().round_lengths()
   a=ds.read(1,window=win,boundless=True,fill_value=0); t=ds.window_transform(win)
   rr,cc=np.indices(a.shape); xx=t.c+(cc+.5)*30; yy=t.f-(rr+.5)*30
   vals=a[((xx-x)**2+(yy-y)**2<=rad**2)&(a!=0)]
   shares[(int(s.site_num),rad)]=np.isin(vals,[21,22,23,24]).mean()
for rad in [500,1000,2000,5000]:
 xx=np.array([shares[(int(s),rad)] for s in ag.site_num]); yy=ag['mean'].to_numpy()
 print(rad,'shares',xx.round(4),'means',yy.round(4),'pearson',np.corrcoef(xx,yy)[0,1], 'ranks',pd.Series(xx).rank().corr(pd.Series(yy).rank()),'common r',np.corrcoef(xx,[commonmean[s] for s in ag.site_num])[0,1])
 # regression slope per 10 point
 print('slope per 10pp',np.polyfit(xx,yy,1)[0]*.1)
print('sites',ag[['site_num','mean','days']].to_dict('records'),'common',len(common))
# pair distances / span
coords=np.array([trans.transform(lon,lat) for lon,lat in zip(ag.lon,ag.lat)])
from scipy.spatial.distance import pdist
print('pair distances m',pdist(coords).round().astype(int))
# total PM means ranges etc
print('site stats',ag['mean'].min(),ag['mean'].max(),ag['mean'].std(ddof=1))
