import pandas as pd, numpy as np, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(p)
fl=df[(df.state_fips==12)&(pd.to_datetime(df.date_local).dt.year.isin([2023,2024]))].copy()
fl['year']=pd.to_datetime(fl.date_local).dt.year
print('row missing',fl.pm25_daily_mean.isna().sum(), 'negative', (fl.pm25_daily_mean<0).sum(), 'range',fl.pm25_daily_mean.min(),fl.pm25_daily_mean.max(), 'quantiles',fl.pm25_daily_mean.quantile([0,.5,.9,.95,.99,1]).to_dict())
print(fl.groupby(['year','sample_duration']).agg(n=('pm25_daily_mean','size'),mean=('pm25_daily_mean','mean'),median=('pm25_daily_mean','median')).to_string())
print('site unique',fl.groupby(['year','county_fips','site_num']).ngroups)
# daily collapse across monitors at site
k=['year','state_fips','county_fips','site_num','date_local']
daily=fl.groupby(k).agg(pm=('pm25_daily_mean','mean'),n=('pm25_daily_mean','count')).reset_index()
annual=daily.groupby(['year','state_fips','county_fips','site_num']).agg(mean=('pm','mean'),days=('pm','count'),obs=('n','sum')).reset_index()
print(annual.groupby('year').agg(sites=('site_num','size'), mean=('mean','mean'),min=('mean','min'),max=('mean','max'),q95=('mean',lambda x:x.quantile(.95))).to_string())
print('site rows',annual.shape)
print(annual.sort_values('mean').tail(10).to_string(index=False))
print('durs'); print(fl.groupby('sample_duration').pm25_daily_mean.describe().round(2))
