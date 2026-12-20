import os,pathlib,pandas as pd
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'; d=pd.read_csv(p); w=d[(d.state_fips==53)&d.date_local.str.startswith('2024')].copy()
print(pd.crosstab(w.sample_duration,w.poc))
print(w.groupby('sample_duration').pm25_daily_mean.describe().round(2).to_string())
print('rows per county duration')
print(pd.crosstab(w.county_fips,w.sample_duration).to_string())
print('sample rows')
print(w[w.county_fips==33].sort_values(['site_num','date_local']).head(15).to_string(index=False))
# daily collisions same site date, inspect
k=['state_fips','county_fips','site_num','date_local']
c=w.groupby(k).agg(rows=('poc','size'),pocs=('poc','nunique'),dur=('sample_duration','nunique'), vals=('pm25_daily_mean','nunique'))
print('site date groups',len(c),'multichannel',sum(c.rows>1),'different durations',sum(c.dur>1),'rows each',c.rows.value_counts().to_dict())
