import os,pandas as pd,numpy as np,json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); p=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv';d=pd.read_csv(p,parse_dates=['date_local']);w=d[d.state_fips.eq(53)].copy();w['year']=w.date_local.dt.year
for (y,dur),g in w.groupby(['year','sample_duration']):
 print(y,dur,len(g),'sites',g[['county_fips','site_num']].drop_duplicates().shape[0], 'POC series',g[['county_fips','site_num','poc']].drop_duplicates().shape[0])
print('input nulls',d.isna().sum().sum(),'total duplicates exact row?',d.duplicated().sum(),'primary raw negative by year')
x=w[w.sample_duration=='1 HOUR']; print(x.groupby('year').agg(rows=('pm25_daily_mean','size'),negative=('pm25_daily_mean',lambda z:(z<0).sum()),max=('pm25_daily_mean','max'),hourcount_min=('observation_count','min'),hourcount_median=('observation_count','median'),hourcount24=('observation_count',lambda z:(z==24).sum())).to_string())
csv=pd.read_csv(ws/'wa_pm25_year_comparison.csv');print(csv.head(2).to_string(index=False));print('site rows',len(csv)-1,'summary delta',csv.iloc[0].difference_2024_minus_2023_ug_m3,'mean rows delta',csv.iloc[1:].difference_2024_minus_2023_ug_m3.mean())
