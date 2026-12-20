import pandas as pd, numpy as np, geopandas as gpd, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(p)
print('rows',len(df),'date range',df.date_local.min(),df.date_local.max())
print('Florida rows',sum(df.state_fips.eq(12)))
f=df[df.state_fips.eq(12)].copy()
print('FL years',pd.to_datetime(f.date_local).dt.year.value_counts().sort_index().to_dict())
for col in ['units','sample_duration']:
 print(col,f[col].value_counts(dropna=False).to_dict())
print('nulls',f.isna().sum().to_dict())
print('values',f.pm25_daily_mean.describe(percentiles=[.01,.5,.95,.99]).to_dict(),'negatives',int((f.pm25_daily_mean<0).sum()))
key=['state_fips','county_fips','site_num','poc']
print('coords variation within monitor',f.groupby(key)[['latitude','longitude']].nunique().max().to_dict())
f['year']=pd.to_datetime(f.date_local).dt.year
print('monitor counts',f.groupby('year').apply(lambda d:d[key].drop_duplicates().shape[0],include_groups=False).to_dict())
print('site counts',f.groupby('year').apply(lambda d:d[key[:3]].drop_duplicates().shape[0],include_groups=False).to_dict())
print('duplicate monitor-date rows', f.duplicated(key+['date_local']).sum())
print('site year counts by monitor obs quantile',f.groupby(['year']+key).size().groupby(level=0).describe().to_string())
print('monitor keys years',f.groupby(key).year.nunique().value_counts().to_dict())
