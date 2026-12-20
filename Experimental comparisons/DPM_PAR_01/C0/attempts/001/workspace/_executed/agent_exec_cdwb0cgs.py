import pandas as pd, numpy as np, os
f=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(f); p=df[df.state_fips.eq(42)].copy(); p['date_local']=pd.to_datetime(p.date_local); p=p[p.date_local.dt.year.isin([2023,2024])]
print('neg', (p.pm25_daily_mean<0).sum(), 'nonfinite',np.isfinite(p.pm25_daily_mean).all(), 'all unit unique',p.units.unique(), 'site geography changes', p.groupby(['county_fips','site_num'])[['latitude','longitude']].nunique().max().to_dict())
print('dur annual coverage records')
p['year']=p.date_local.dt.year
print(p.groupby(['year','sample_duration']).agg(rows=('pm25_daily_mean','size'), sites=('site_num','nunique'), pocs=('poc','nunique'), obs_median=('observation_count','median')).to_string())
