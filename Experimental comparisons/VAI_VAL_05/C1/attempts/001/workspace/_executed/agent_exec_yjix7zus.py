import os,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR']; p=pd.read_csv(os.path.join(D,'pm25_daily.csv'),parse_dates=['date_local'])
k=p[(p.state_fips==53)&(p.county_fips==33)&(p.date_local.dt.year==2024)]
print('rows',len(k),'missing val',k.pm25_daily_mean.isna().sum(),'missing date',k.date_local.isna().sum(),'units',k.units.value_counts(dropna=False).to_dict(),'duration',k.sample_duration.value_counts(dropna=False).to_dict())
print('negative values',int((k.pm25_daily_mean<0).sum()),'min',k.pm25_daily_mean.min(),'max',k.pm25_daily_mean.max())
print('site dates having any valid',k[k.pm25_daily_mean.notna()].groupby(['site_num','latitude','longitude']).date_local.nunique().to_dict())
print('distinct site-date with any valid',k[k.pm25_daily_mean.notna()].groupby(['site_num','latitude','longitude']).date_local.nunique().sum())
print('duplicate station date POC patterns')
print(k.groupby(['site_num','date_local']).agg(rows=('pm25_daily_mean','size'),valid=('pm25_daily_mean','count')).rows.value_counts().to_dict())