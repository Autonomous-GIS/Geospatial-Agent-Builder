import os,pandas as pd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'; d=pd.read_csv(p,parse_dates=['date_local']);w=d[(d.state_fips==53)&(d.sample_duration=='1 HOUR')].copy(); w['year']=w.date_local.dt.year
site=['county_fips','site_num']; all_sites=w[w.year.eq(2023)][site].drop_duplicates();all_sites24=w[w.year.eq(2024)][site].drop_duplicates();paired=all_sites.merge(all_sites24,on=site)
q=w[w.observation_count.ge(18)].groupby(site+['date_local','year']).size().reset_index(name='n')
q=q.merge(paired,on=site)
print(q.groupby('year').size().to_dict())
print('total paired site-day primary',w.merge(paired,on=site).groupby('year').apply(lambda x:x[['county_fips','site_num','date_local']].drop_duplicates().shape[0],include_groups=False).to_dict())
