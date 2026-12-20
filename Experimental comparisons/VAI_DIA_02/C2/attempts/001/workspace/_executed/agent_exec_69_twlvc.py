import pandas as pd, numpy as np, os, pathlib
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'; d=pd.read_csv(p); d['date']=pd.to_datetime(d.date_local); d['year']=d.date.dt.year; pa=d[d.state_fips.eq(42)].copy();
for dur,g in pa.groupby('sample_duration'):
 keys=['county_fips','site_num','poc']
 sums=g.groupby(['year']+keys).pm25_daily_mean.agg(['mean','count']).reset_index()
 piv=sums.pivot(index=keys,columns='year',values='mean').dropna()
 counts=sums.pivot(index=keys,columns='year',values='count').dropna()
 print('\n',dur,'paired n',len(piv),'site year record counts',counts.mean().to_dict())
 print('site means summary 2023/24/delta',piv[2023].mean(),piv[2024].mean(),(piv[2024]-piv[2023]).mean(), 'med delta', (piv[2024]-piv[2023]).median())
 print('site mean delta quantiles', (piv[2024]-piv[2023]).quantile([0,.1,.25,.5,.75,.9,1]).to_dict())
 print('overall month means\n',g.groupby([g.date.dt.month,'year']).pm25_daily_mean.mean().unstack().to_string())
 # Same-month dates on common site monitors? grouped monthly equal weights over common IDs
 gm=g[g.set_index(keys).index.isin(piv.index)].groupby(['year',g.date.dt.month]).pm25_daily_mean.agg(['mean','count'])
