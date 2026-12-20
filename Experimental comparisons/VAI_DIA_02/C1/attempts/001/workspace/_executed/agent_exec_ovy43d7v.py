import pandas as pd, os, numpy as np
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'))
p=D[D.state_fips.eq(42)].copy(); p['date']=pd.to_datetime(p.date_local); p['year']=p.date.dt.year
for y in [2023,2024]:
 q=p[p.year==y]
 print('\nYEAR',y,'peak rows')
 print(q.nlargest(6,'pm25_daily_mean')[['county_fips','site_num','poc','date_local','pm25_daily_mean','sample_duration','observation_count']].to_string(index=False))
 print('quantiles', q.pm25_daily_mean.quantile([0,.5,.9,.95,.99,.999,1]).to_dict())
 print('monthly means')
 print(q.groupby(q.date.dt.month).pm25_daily_mean.agg(['count','mean','median']).to_string())
 print('site-dur counts')
 print(q.groupby(['sample_duration']).agg(sites=('site_num',lambda s: q.loc[s.index,['county_fips','site_num']].drop_duplicates().shape[0]), pairs=('poc','nunique'), days=('date_local','nunique')).to_string())
print('\nsite duration year coverage counts')
print(p.groupby(['county_fips','site_num','sample_duration','year']).size().unstack('year').fillna(0).describe().to_string())