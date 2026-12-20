import pandas as pd, pathlib, os
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'; d=pd.read_csv(p); d=d[d.state_fips==42].copy(); d['date']=pd.to_datetime(d.date_local); d['year']=d.date.dt.year
key=['state_fips','county_fips','site_num','poc','sample_duration','date_local']
print('duplicate full key',d.duplicated(key,keep=False).sum(),'duplicate groups',d.duplicated(key).sum())
print('unique val',d.pm25_daily_mean.describe(percentiles=[.01,.5,.99]).to_dict(),'nonpositive',int((d.pm25_daily_mean<=0).sum()))
print('obs_count by duration',d.groupby('sample_duration').observation_count.agg(['min','median','max','nunique']).to_string())
print('site coords bounds',d[['latitude','longitude']].agg(['min','max']).to_dict())
print('distinct site coordinate pairs',d[['county_fips','site_num','latitude','longitude']].drop_duplicates().shape[0])