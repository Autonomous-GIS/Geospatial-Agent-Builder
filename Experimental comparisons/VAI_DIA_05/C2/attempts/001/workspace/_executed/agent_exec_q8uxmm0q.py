import pandas as pd,os,numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv');d=pd.read_csv(p);d['date_local']=pd.to_datetime(d.date_local)
x=d[(d.state_fips==12)&d.county_fips.isin([11,86])&(d.date_local.dt.year==2024)].copy();x['county']=x.county_fips.map({11:'Broward',86:'Miami-Dade'})
# primary POC3
a=x[(x.poc==3)&(x.sample_duration=='24-HR BLK AVG')]
print('POC3 block avg site stats')
print(a.groupby(['county','site_num']).pm25_daily_mean.agg(['count','mean','median','std','max']).to_string())
for label,z in [('block',a),('onehr',x[(x.poc==3)&(x.sample_duration=='1 HOUR')]),('all24',x[x.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])])]:
 site=z.groupby(['county','site_num','date_local'],as_index=False).pm25_daily_mean.mean()
 county=site.groupby('county').pm25_daily_mean.mean()
 sw=site.groupby(['county','site_num']).pm25_daily_mean.mean().groupby('county').mean()
 print('\n',label,'rows',len(z),'means daily site-day',county.to_dict(),'siteweighted',sw.to_dict(),'diff M-B',county.get('Miami-Dade')-county.get('Broward'),sw.get('Miami-Dade')-sw.get('Broward'))
 print('common dates',site.groupby('county').date_local.nunique().to_dict())
# paired date site daily means at counties, across sites
z=a.groupby(['county','date_local']).pm25_daily_mean.mean().unstack('county')
print('\ncounty daily means',z.mean(), 'diff', (z['Miami-Dade']-z['Broward']).mean(), 'quantiles', (z['Miami-Dade']-z['Broward']).quantile([0,.05,.25,.5,.75,.95,1]).to_dict())
# site leave outs
site=a.groupby(['county','site_num','date_local']).pm25_daily_mean.mean().groupby(['county','site_num']).mean()
for county in ['Broward','Miami-Dade']:
 print(county,site[county].to_dict())
# annual individual site means then leave-one
for c,grp in a.groupby('county'):
 ss=grp.groupby('site_num').pm25_daily_mean.mean();print(c,'site means',ss.to_dict(),'equal mean',ss.mean())
