import pandas as pd, os, numpy as np
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'));x['date_local']=pd.to_datetime(x.date_local);x=x[(x.date_local.dt.year==2024)&(x.state_fips==48)&x.county_fips.isin([201,453])]
for dur in ['24-HR BLK AVG','1 HOUR','24 HOUR']:
 d=x[x.sample_duration==dur]
 print('\n',dur)
 good=[]
 for c,g in d.groupby('county_fips'):
  sc=g.groupby('site_num').date_local.nunique(); eligible=sc[sc>=275].index
  gg=g[g.site_num.isin(eligible)]; sites=gg.groupby('site_num').pm25_daily_mean.mean()
  print(c,'all rows',len(g),'all sites',g.site_num.nunique(),'coverage',sc.to_dict(),'eligible',list(eligible),'eligible records',len(gg),'recmean',gg.pm25_daily_mean.mean() if len(gg) else None,'eqsite',sites.mean() if len(sites) else None, 'site vals', sites.round(3).to_dict())
  good.append(gg.assign(county_fips=c))
 sd=pd.concat(good).groupby(['county_fips','date_local','site_num']).pm25_daily_mean.mean().reset_index()
 # county/date site equal
 daily=sd.groupby(['county_fips','date_local']).pm25_daily_mean.mean().reset_index().pivot(index='date_local',columns='county_fips',values='pm25_daily_mean')
 if len(daily.columns)==2:
  shared=daily.dropna(); diff=shared[201]-shared[453]
  print('paired days',len(shared),'means',shared.mean().to_dict(),'delta',diff.mean(),'median',diff.median(),'positive fraction', (diff>0).mean())
