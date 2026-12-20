import os,pandas as pd
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(r/'pm25_daily.csv'); d=d[(d.state_fips==53)&pd.to_datetime(d.date_local).dt.year.eq(2024)]
valid=d[d.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])]
print('duration group unique keys each',valid.groupby('sample_duration').apply(lambda g:g.duplicated(['state_fips','county_fips','site_num','poc','date_local']).sum()).to_dict())
print(valid.groupby(['county_fips','site_num','poc','sample_duration']).agg(n=('pm25_daily_mean','size'),days=('date_local','nunique'),mean=('pm25_daily_mean','mean'),lat=('latitude','first'),lon=('longitude','first')).to_string())
import geopandas as gpd
geo=gpd.read_file(r/'counties.geojson')
print('gpd',gpd.__version__,'crs',geo.crs,'features',len(geo),'states',geo.STATEFP.unique()[:20])
print('WA',geo[geo.STATEFP.astype(str).str.zfill(2)=='53'][['GEOID','NAME','STATEFP','COUNTYFP']].head().to_string(index=False),'n',len(geo[geo.STATEFP.astype(str).str.zfill(2)=='53']))
print('WA bounds',geo[geo.STATEFP.astype(str).str.zfill(2)=='53'].total_bounds)