import pandas as pd, os
f=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(f); d=d[d.state_fips.eq(42)].copy(); d['date_local']=pd.to_datetime(d.date_local);d['year']=d.date_local.dt.year
# target years and valid metric rows only 24h supports daily concentration
x=d[(d.year.isin([2023,2024])) & d.sample_duration.eq('24-HR BLK AVG')]
g=['county_fips','site_num','poc','sample_duration']
a=x.groupby(g+['year']).agg(n=('pm25_daily_mean','count'),days=('date_local','nunique'),mean=('pm25_daily_mean','mean'), min_date=('date_local','min'),max_date=('date_local','max')).reset_index()
piv=a.pivot_table(index=g,columns='year',values='days',fill_value=0)
qual=((piv.get(2023,0)>=274)&(piv.get(2024,0)>=275))
print('streams',len(piv),'qualified',qual.sum())
print(piv[qual].to_string())
print('duration counts by site POcs')
