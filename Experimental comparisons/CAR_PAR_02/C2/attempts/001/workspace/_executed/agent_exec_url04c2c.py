import os,pandas as pd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']);d=Path(os.environ['AGENT_DATA_DIR'])
r=pd.read_csv(d/'pm25_daily.csv');r=r[(r.state_fips==53)&(pd.to_datetime(r.date_local).dt.year==2024)&(r.sample_duration=='24-HR BLK AVG')].copy();r['site_key']=r.state_fips.astype(str).str.zfill(2)+'-'+r.county_fips.astype(str).str.zfill(3)+'-'+r.site_num.astype(str).str.zfill(4)
ind=r.groupby(['site_key','poc']).pm25_daily_mean.mean().groupby('site_key').mean()
out=pd.read_csv(w/'mapped_site_values.csv').set_index('site_key').mean_of_poc_means_ug_m3
print('max rounded diff', (ind-out).abs().max(),'diff count > 0.00005',int(((ind-out).abs()>=.00005).sum()))
print((ind-out).abs().sort_values(ascending=False).head(3).to_string())
print('\nmethods key lines:')
for x in (w/'map_methods.md').read_text().splitlines():
 if x.startswith('- This') or x.startswith('- Selected') or x.startswith('- Input county') or x.startswith('- Observation') or x.startswith('- For each') or x.startswith('- No minimum'): print(x)
