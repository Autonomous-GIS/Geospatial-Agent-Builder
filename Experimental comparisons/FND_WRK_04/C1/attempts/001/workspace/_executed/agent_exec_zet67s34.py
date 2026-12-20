import pandas as pd, os
from pathlib import Path
d=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv')
for s in [42,53]:
 x=d[d.state_fips==s].copy()
 print('\nSTATE',s)
 print(x[x.sample_duration=='24-HR BLK AVG'].head(8).to_string(index=False))
 k=['state_fips','county_fips','site_num','poc','date_local']
 dup=x[x.duplicated(k,keep=False)].sort_values(k)
 print('dup rows',len(dup));print(dup.head(12).to_string(index=False))