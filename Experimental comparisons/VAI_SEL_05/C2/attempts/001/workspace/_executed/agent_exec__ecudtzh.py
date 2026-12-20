import pandas as pd, os, numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv');d=pd.read_csv(p,parse_dates=['date_local'])
d=d[(d.state_fips==48)&d.county_fips.isin([201,453])&(d.date_local.dt.year==2024)]
for dur,g in d.groupby('sample_duration'):
 print(dur,'min/max/median',g.pm25_daily_mean.min(),g.pm25_daily_mean.max(),g.pm25_daily_mean.median(),'p99',g.pm25_daily_mean.quantile(.99),'values>35.4',sum(g.pm25_daily_mean>35.4),'rows',len(g))
primary=d[d.sample_duration=='24-HR BLK AVG']
print('top primary',primary.nlargest(5,'pm25_daily_mean')[['county_fips','site_num','date_local','pm25_daily_mean']].to_dict('records'))
# quarterly coverage among eligible primary sites
s=primary.groupby(['county_fips','site_num','date_local']).pm25_daily_mean.mean().reset_index();
for c,g in s.groupby('county_fips'):
 cov=g.groupby('site_num').date_local.nunique(); good=cov[cov>=275].index
 print('county',c,'eligible',len(good))
 q=g[g.site_num.isin(good)].assign(q=lambda z:z.date_local.dt.quarter).groupby(['site_num','q']).date_local.nunique().unstack(fill_value=0)
 print('per-quarter minimum',q.min().to_dict(),'max',q.max().to_dict())