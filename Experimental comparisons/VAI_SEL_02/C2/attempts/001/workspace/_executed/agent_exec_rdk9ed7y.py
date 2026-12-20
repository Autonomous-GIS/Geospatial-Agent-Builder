import os,pandas as pd,numpy as np
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(p, parse_dates=['date_local'])
print('rows',len(df),'date',df.date_local.min(),df.date_local.max())
print('state counts',df.state_fips.value_counts().to_dict())
print('unit',df.units.value_counts(dropna=False).to_dict(),'duration',df.sample_duration.value_counts(dropna=False).to_dict())
print('year rows',df.assign(year=df.date_local.dt.year).groupby(['state_fips','year']).size().to_string())
print('site count by state',df.groupby('state_fips').apply(lambda x:x[['county_fips','site_num','poc']].drop_duplicates().shape[0]).to_dict())
print('minmax',df.pm25_daily_mean.min(),df.pm25_daily_mean.max(),'neg',int((df.pm25_daily_mean<0).sum()),'missing',df.isna().sum().to_dict())
print('duplicates composite',df.duplicated(['state_fips','county_fips','site_num','poc','date_local']).sum())
print('sample states/site',df.groupby(['state_fips','county_fips','site_num','poc']).agg(n=('date_local','size'),start=('date_local','min'),end=('date_local','max'),lat=('latitude','first'),lon=('longitude','first')).head(12).to_string())
