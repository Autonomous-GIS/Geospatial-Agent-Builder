import geopandas as gpd,pandas as pd,numpy as np,os
from shapely.ops import unary_union
from shapely.geometry import Point
D=os.environ['AGENT_DATA_DIR']; tr=gpd.read_file(os.path.join(D,'tracts_pa.gpkg')); ac=pd.read_csv(os.path.join(D,'acs_pa.csv'),dtype={'GEOID':str}); tr['GEOID']=tr.GEOID.astype(str).str.zfill(11); ac.GEOID=ac.GEOID.astype(str).str.zfill(11); tr['COUNTYFP']=tr.COUNTYFP.astype(str).str.zfill(3)
a=tr[tr.COUNTYFP=='003'].merge(ac[['GEOID','total_population_est']],on='GEOID'); a=a[a.total_population_est.notna()].copy()
d=pd.read_csv(os.path.join(D,'pm25_daily.csv')); d['date_local']=pd.to_datetime(d.date_local); q=d[(d.state_fips==42)&(d.date_local.dt.year==2024)&d.pm25_daily_mean.notna()]; sites=q.groupby(['state_fips','county_fips','site_num'],as_index=False).agg(lon=('longitude','median'),lat=('latitude','median'),n=('pm25_daily_mean','count'))
for crs in ['EPSG:26917']:
 aa=a.to_crs(crs); total=aa.total_population_est.sum(); print('total',total,'tracts',len(aa))
 for key,ss in [('allPA',sites),('Allegheny',sites[sites.county_fips==3])]:
  sg=gpd.GeoDataFrame(ss,geometry=gpd.points_from_xy(ss.lon,ss.lat),crs='EPSG:4326').to_crs(crs)
  u=unary_union(sg.geometry.buffer(5000).tolist())
  intersects=aa.geometry.intersects(u)
  diff=aa.geometry.difference(u)
  frac=diff.area/aa.geometry.area
  fully=frac<1e-9
  print(key,'sites',len(ss),'upper',aa.loc[intersects,'total_population_est'].sum(),intersects.sum(),'lower',aa.loc[fully,'total_population_est'].sum(),fully.sum(),'any pop tracts',aa.loc[intersects & ~fully,'total_population_est'].sum(),(intersects&~fully).sum())
  # buffer intersect population weighted area estimate maybe
  ar=aa.geometry.area
  cov=1-diff.area/ar
  ap=(aa.total_population_est*cov).sum()
  print('area proportion estimate',ap,'pct',ap/total)
  print('outside county sites which intersect target county',len(sg[sg.geometry.distance(aa.geometry.unary_union)<5000]))
