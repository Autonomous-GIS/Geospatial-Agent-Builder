import pandas as pd,os
D=os.environ['AGENT_DATA_DIR']; w=pd.read_csv(os.path.join(D,'pm25_daily.csv'),parse_dates=['date_local']);w=w[(w.state_fips==53)&(w.date_local.dt.year==2024)]
poc=w.groupby(['county_fips','site_num','date_local','poc'],as_index=False).pm25_daily_mean.mean(); sd=poc.groupby(['county_fips','site_num','date_local'],as_index=False).pm25_daily_mean.mean().rename(columns={'pm25_daily_mean':'x'})
site=sd.groupby(['county_fips','site_num']).x.mean(); c=sd.groupby('county_fips').x.agg(['mean','max']); c['eq_site']=site.groupby('county_fips').mean(); c['rank_mean']=c['mean'].rank(ascending=False); c['rank_eq']=c.eq_site.rank(ascending=False); print(c.sort_values('rank_eq').to_string())
print('peak/typical')
print((c['max']/c.eq_site).sort_values(ascending=False).to_string())