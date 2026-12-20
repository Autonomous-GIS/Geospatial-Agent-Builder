import os, pandas as pd, numpy as np, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(root/'pm25_daily.csv',parse_dates=['date_local'])
assert len(df)==278056
assert df.date_local.min()==pd.Timestamp('2023-01-01') and df.date_local.max()==pd.Timestamp('2024-12-31')
assert df['units'].nunique()==1 and df['units'].iloc[0]=='Micrograms/cubic meter (LC)'
assert set(df.sample_duration.unique())=={'1 HOUR','24 HOUR','24-HR BLK AVG'}
w=df[(df.state_fips==53)&(df.sample_duration=='1 HOUR')].copy();w['year']=w.date_local.dt.year
keys=['county_fips','site_num']
# Independently recompute physical-site daily means, matched panel, and comparison.
sd=w.groupby(keys+['date_local','year']).pm25_daily_mean.mean().rename('daily').reset_index()
sy=sd.groupby(keys+['year']).daily.agg(['mean','size']).reset_index()
wide=sy.pivot(index=keys,columns='year',values='mean').dropna()
delta=wide[2024]-wide[2023]
assert len(wide)==20
calculated={'n_sites':len(wide),'mean_2023':wide[2023].mean(),'mean_2024':wide[2024].mean(),'difference':delta.mean(),'percent':100*delta.mean()/wide[2023].mean(),'down':int((delta<0).sum()),'up':int((delta>0).sum()),'site_days':sd[sd[keys].apply(tuple,axis=1).isin(wide.index)].groupby('year').size().to_dict()}
csv=pd.read_csv(ws/'wa_pm25_year_comparison.csv')
assert len(csv)==21
s=csv.iloc[0]
assert int(s.paired_sites)==calculated['n_sites']
assert np.isclose(s.mean_daily_2023_ug_m3,calculated['mean_2023'],atol=1e-6)
assert np.isclose(s.mean_daily_2024_ug_m3,calculated['mean_2024'],atol=1e-6)
assert np.isclose(s.difference_2024_minus_2023_ug_m3,calculated['difference'],atol=1e-6)
assert int(s.site_days_2023)==calculated['site_days'][2023] and int(s.site_days_2024)==calculated['site_days'][2024]
assert int(s.sites_lower_2024)==calculated['down'] and int(s.sites_higher_2024)==calculated['up']
# Each CSV site row must match independently computed pair.
siteout=csv.iloc[1:].set_index(keys)
for site,r in wide.iterrows():
 row=siteout.loc[site]
 assert np.isclose(row.mean_daily_2023_ug_m3,r[2023],atol=1e-6)
 assert np.isclose(row.mean_daily_2024_ug_m3,r[2024],atol=1e-6)
# verify artifacts readable, task record reflects evidence and recommendation claims.
rec=(ws/'recommendation.md').read_text()
state=json.loads((ws/'skill_task_state.json').read_text())
assert all(k in rec for k in ['7.468','6.010','−1.459','20 matched'])
assert state['validation_gates']['summary_reproduces_site_rows']
print('independent validation',calculated)
print('artifacts',[(f.name,f.stat().st_size) for f in [ws/'wa_pm25_year_comparison.csv',ws/'recommendation.md',ws/'skill_task_state.json']])
print('CSV headers',list(csv.columns))
