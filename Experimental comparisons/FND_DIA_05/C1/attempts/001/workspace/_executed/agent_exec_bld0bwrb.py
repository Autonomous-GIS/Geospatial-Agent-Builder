import pandas as pd,os
D=os.environ['AGENT_DATA_DIR']; w=pd.read_csv(os.path.join(D,'pm25_daily.csv'),parse_dates=['date_local']); w=w[(w.state_fips==53)&(w.date_local.dt.year==2024)]
poc=w.groupby(['county_fips','site_num','date_local','poc'],as_index=False).pm25_daily_mean.mean()
sd=poc.groupby(['county_fips','site_num','date_local'],as_index=False).agg(site_day=('pm25_daily_mean','mean'),n_poc=('poc','nunique'))
site=sd.groupby(['county_fips','site_num']).site_day.mean().rename('site_mean').reset_index()
c=sd.groupby('county_fips').site_day.agg(peak='max',site_days='size').join(site.groupby('county_fips').site_mean.mean().rename('typical'))
c['pr']=c.peak.rank(ascending=False,method='min'); c['tr']=c.typical.rank(ascending=False,method='min')
print(c.sort_values('pr').to_string()); print('spear',c.peak.corr(c.typical,method='spearman'))
# compare alternative metrics differences
print('mean difference old-new?')