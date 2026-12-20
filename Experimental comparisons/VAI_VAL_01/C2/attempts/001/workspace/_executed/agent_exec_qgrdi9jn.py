import os,pandas as pd
from pathlib import Path
p=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv',parse_dates=['date_local']); x=p[(p.state_fips==12)&(p.sample_duration!='1 HOUR')]
ct=x.groupby(['county_fips','site_num','date_local']).sample_duration.nunique()
print('site-days both 24h types',int((ct>1).sum()),'of',len(ct))
print('24-HR sample duration values',x.sample_duration.value_counts().to_dict())
# overlap 1h and 24h site-date
z=p[p.state_fips.eq(12)].groupby(['county_fips','site_num','date_local']).sample_duration.nunique(); print('all duration mixed site-days',int((z>1).sum()))
