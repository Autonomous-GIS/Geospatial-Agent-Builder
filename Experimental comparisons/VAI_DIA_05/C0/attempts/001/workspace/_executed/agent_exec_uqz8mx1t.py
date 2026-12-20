import pandas as pd, numpy as np,os
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'));x['date_local']=pd.to_datetime(x.date_local); x=x[(x.state_fips==12)&x.county_fips.isin([11,86])&(x.date_local.dt.year==2024)]
x=x[x.sample_duration=='24-HR BLK AVG']
# County/site summaries
for c,g in x.groupby('county_fips'):
 print('\n',c,'sites',g.site_num.nunique(),'rows',len(g),'coverage dates',g.date_local.nunique())
 print(g.groupby('site_num').agg(n=('pm25_daily_mean','count'),mean=('pm25_daily_mean','mean'),sd=('pm25_daily_mean','std'),lat=('latitude','first'),lon=('longitude','first')).to_string())
# daily county equal site avg; shared dates
p=x.pivot_table(index='date_local',columns=['county_fips','site_num'],values='pm25_daily_mean')
for c in [11,86]:
 print(c,'site-balanced',x.groupby('site_num').pm25_daily_mean.mean().mean(), 'daily rows means',p[c].mean(axis=1).mean())
cm=x.groupby(['county_fips',x.date_local.dt.month]).pm25_daily_mean.mean().unstack(0)
print('monthly delta 86-11');print((cm[86]-cm[11]).to_string())
print('county means',x.groupby('county_fips').pm25_daily_mean.mean().to_dict())
# equal-site calendar-month weighting county difference
# site means
sm=x.groupby(['county_fips','site_num']).pm25_daily_mean.mean().reset_index()
print('equal sites difference',sm.groupby('county_fips').pm25_daily_mean.mean().to_dict())
# leave-one-out equal-site
for c,g in sm.groupby('county_fips'):
 means=[]
 for s in g.site_num:
  a=g[g.site_num!=s].pm25_daily_mean.mean(); means.append((s,a))
 print('loo',c,means)
# Month daily mean all sites, season deltas
print('month means',cm.to_dict())
# day means counties difference daily; correlations / paired
by=x.groupby(['county_fips','date_local']).pm25_daily_mean.mean().unstack(0)
diff=by[86]-by[11]
print('paired',len(diff.dropna()),diff.mean(),diff.median(),diff.quantile([.1,.25,.75,.9]),(diff>0).mean(),diff.std())
# each site's location spread
