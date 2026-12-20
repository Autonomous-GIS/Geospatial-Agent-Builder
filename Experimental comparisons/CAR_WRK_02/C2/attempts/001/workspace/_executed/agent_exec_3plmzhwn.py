import pandas as pd, numpy as np, geopandas as gpd, os
from pathlib import Path
from collections import Counter
root=Path(os.environ['AGENT_DATA_DIR'])
f=pd.read_csv(root/'pm25_daily.csv'); f=f[f.state_fips.eq(12)].copy(); f['date']=pd.to_datetime(f.date_local); f['year']=f.date.dt.year
# Keep 24-hour periods; one-hour records appear paired with the 24-HR block averages at the same monitor/date
f=f[f.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy()
# count POC overlap per site-day
skey=['state_fips','county_fips','site_num']
print('filtered rows',len(f),'by year',f.groupby('year').size().to_dict())
print('site counts',f.groupby('year').apply(lambda d:d[skey].drop_duplicates().shape[0],include_groups=False).to_dict())
print('monitor counts',f.groupby('year').apply(lambda d:d[skey+['poc']].drop_duplicates().shape[0],include_groups=False).to_dict())
print('site-day multi POC frequencies',f.groupby(skey+['date']).poc.nunique().value_counts().to_dict())
print('poc counts/site yearly max',f.groupby(['year']+skey).poc.nunique().describe().to_dict())
print('site coords repeated variation',f.groupby(skey)[['latitude','longitude']].nunique().max().to_dict())
print('coordinates bounds',f[['longitude','latitude']].agg(['min','max']).to_dict())
# Filtered source duration by year
print(pd.crosstab(f.year,f.sample_duration).to_dict())
# Site daily average, then annual summaries
site_day=f.groupby(['year']+skey+['date'],as_index=False).agg(daily_pm25=('pm25_daily_mean','mean'),latitude=('latitude','first'),longitude=('longitude','first'),poc_n=('poc','nunique'),monitor_record_n=('pm25_daily_mean','size'))
annual=site_day.groupby(['year']+skey,as_index=False).agg(annual_mean=('daily_pm25','mean'),daily_count=('daily_pm25','size'),valid_record_count=('monitor_record_n','sum'),poc_count=('poc_n','max'),first_date=('date','min'),last_date=('date','max'),latitude=('latitude','first'),longitude=('longitude','first'))
print('annual summary count',len(annual))
print(annual.groupby('year').annual_mean.agg(['count','mean','min','max']).to_string())
print('daily count summary',annual.groupby('year').daily_count.describe().to_string())
print('site row sample',annual.head().to_string(index=False))
# county join check
geo=gpd.read_file(root/'counties.geojson'); fl=geo[geo.STATEFP.astype(str).str.zfill(2)=='12'].copy()
print('FL counties',len(fl),'geoid unique',fl.GEOID.nunique(),'geom valid',fl.geometry.is_valid.all(),'crs',fl.crs)
print('site counties not in polygons',sorted(set(f.county_fips.astype(int).map(lambda n:'12'+f'{n:03d}'))-set(fl.GEOID)))
# point inside which state bounds; geo state tests
points=gpd.GeoDataFrame(annual,geometry=gpd.points_from_xy(annual.longitude,annual.latitude),crs='EPSG:4326')
print('point bounds',points.total_bounds,'all inside FL union',points.geometry.within(fl.geometry.union_all()).all())
