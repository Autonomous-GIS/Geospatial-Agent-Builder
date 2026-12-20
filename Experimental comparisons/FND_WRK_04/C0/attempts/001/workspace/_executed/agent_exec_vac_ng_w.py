import pandas as pd,numpy as np,os
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'),parse_dates=['date_local']); q=D[(D.state_fips.isin([42,53]))&D.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])].copy(); q['year']=q.date_local.dt.year
sd=q.groupby(['state_fips','county_fips','site_num','date_local','year'],as_index=False).pm25_daily_mean.mean(); sy=sd.groupby(['state_fips','county_fips','site_num','year']).pm25_daily_mean.mean().reset_index(name='m'); c=sy.groupby(['state_fips','county_fips','year']).m.mean().unstack('year')
rng=np.random.default_rng(20260615); B=50000
for s in (42,53):
 x=c.loc[s].dropna(subset=[2023,2024]); d=(x[2024]-x[2023]).to_numpy(); b=rng.choice(d,(B,len(d)),replace=True).mean(1); print(s,d.mean(),np.quantile(b,[.025,.975]),(d<0).sum(),len(d))