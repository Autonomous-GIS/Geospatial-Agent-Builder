import geopandas as gpd, pandas as pd, numpy as np, os
from shapely.ops import unary_union
D=os.environ['AGENT_DATA_DIR']
tr=gpd.read_file(os.path.join(D,'tracts_pa.gpkg')); ac=pd.read_csv(os.path.join(D,'acs_pa.csv'),dtype={'GEOID':str}); tr['GEOID']=tr.GEOID.astype(str).str.zfill(11); ac.GEOID=ac.GEOID.astype(str).str.zfill(11)
alle=tr[tr.COUNTYFP.astype(str).str.zfill(3)=='003'].merge(ac[['GEOID','total_population_est']],on='GEOID'); print('alle tracts',len(alle),'pop',alle.total_population_est.sum())
d=pd.read_csv(os.path.join(D,'pm25_daily.csv')); d['date_local']=pd.to_datetime(d.date_local,errors='coerce'); q=d[(d.state_fips==42)&(d.date_local.dt.year==2024)&d.pm25_daily_mean.notna()].copy(); print('site counts',q[['county_fips','site_num']].drop_duplicates().shape)
s=q.groupby(['state_fips','county_fips','site_num'],as_index=False).agg(lat=('latitude','median'),lon=('longitude','median'),n=('pm25_daily_mean','count'),first=('date_local','min'),last=('date_local','max'),pocs=('poc','nunique'))
print('Allegheny sites',s[s.county_fips==3].to_string(index=False));
