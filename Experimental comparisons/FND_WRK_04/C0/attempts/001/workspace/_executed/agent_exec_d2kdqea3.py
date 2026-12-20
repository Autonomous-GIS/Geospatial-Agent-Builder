import pandas as pd, numpy as np, os
base=os.environ['AGENT_DATA_DIR']
D=pd.read_csv(os.path.join(base,'pm25_daily.csv'),parse_dates=['date_local'])
q=D[D.sample_duration.isin(['24 HOUR','24-HR BLK AVG']) & D.state_fips.isin([42,53])].copy(); q['year']=q.date_local.dt.year
sd=q.groupby(['state_fips','county_fips','site_num','date_local','year'],as_index=False).pm25_daily_mean.mean()
sy=sd.groupby(['state_fips','county_fips','site_num','year']).agg(site_mean=('pm25_daily_mean','mean'),valid_days=('pm25_daily_mean','size'),months=('date_local',lambda x:x.dt.month.nunique())).reset_index()
# county annual means of sites
cy=sy.groupby(['state_fips','county_fips','year']).agg(county_mean=('site_mean','mean'),site_count=('site_mean','size'),day_min=('valid_days','min')).reset_index()
pop=pd.read_csv(os.path.join(base,'county_population.csv'))
print(pop[pop.state_fips.isin([42,53])].shape, pop[pop.state_fips.isin([42,53])].groupby('state_fips').size().to_dict())
for state in [42,53]:
 t=cy[cy.state_fips==state].pivot(index='county_fips',columns='year',values='county_mean')
 print('\nstate',state,'counties', t.notna().sum().to_dict(),'paired',t.dropna().shape[0])
 print('eq all county-year',cy[cy.state_fips==state].groupby('year').county_mean.mean().to_dict())
 print('paired county means', t.dropna().mean().to_dict(), 'delta', (t[2024]-t[2023]).mean())
 print('pop weight pairs')
 mm=t.dropna().join(pop[pop.state_fips==state].set_index('county_fips').population_2024)
 print((mm[[2023,2024]].mul(mm.population_2024,axis=0).sum()/mm.population_2024.sum()).to_dict(), 'delta', (((mm[2024]-mm[2023])*mm.population_2024).sum()/mm.population_2024.sum()))
 print('county changes quantiles', (t[2024]-t[2023]).describe().to_dict())
