import pandas as pd, numpy as np, os
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')); x['date_local']=pd.to_datetime(x.date_local)
x=x[(x.date_local.dt.year==2024)&(x.state_fips==48)&x.county_fips.isin([201,453])]
for dur,g0 in x.groupby('sample_duration'):
 print('\nDUR',dur)
 for c,g in g0.groupby('county_fips'):
  site=g.groupby('site_num').pm25_daily_mean.mean()
  print(c,'rows',len(g),'sites',len(site),'rec_mean',g.pm25_daily_mean.mean(),'equalSite',site.mean(),'siteRange',site.min(),site.max(),'county site mean vals',site.round(3).to_dict(),'neg',sum(g.pm25_daily_mean<0),'zero',sum(g.pm25_daily_mean==0))
 # matching calendar-date county means, each site equal on each date
 site_day=g.groupby(['county_fips','date_local','site_num']).pm25_daily_mean.mean().reset_index()
 day=site_day.groupby(['county_fips','date_local']).pm25_daily_mean.mean().unstack(0)
 shared=day.dropna()
 print('shared',len(shared),'all date paired means',shared.mean().to_dict(),'delta county201-453', (shared[201]-shared[453]).mean(), 'delta med', (shared[201]-shared[453]).median())
 # paired identical-site 1:1? date means and differences
# primary details site 24h
p=x[x.sample_duration=='24-HR BLK AVG']
print('\nprimary site stats')
for c,g in p.groupby('county_fips'):
 site=g.groupby('site_num').agg(n=('pm25_daily_mean','size'),mean=('pm25_daily_mean','mean'),first=('date_local','min'),last=('date_local','max'),lat=('latitude','first'),lon=('longitude','first'))
 print(c,site.to_string())
# year-wide duplicates across unit/duration? unique rows format
