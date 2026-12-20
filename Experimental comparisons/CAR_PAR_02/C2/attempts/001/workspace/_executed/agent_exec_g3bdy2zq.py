import os,pandas as pd
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(r/'pm25_daily.csv'); d=d[(d.state_fips==53)&pd.to_datetime(d.date_local).dt.year.eq(2024)]
for dur,g in d.groupby('sample_duration'):
 print('\n',dur,'rows',len(g),'sites',g.groupby(['county_fips','site_num','poc']).ngroups,'locs',g[['latitude','longitude']].drop_duplicates().shape[0], 'unique days',g.date_local.nunique(), 'range',g.pm25_daily_mean.min(),g.pm25_daily_mean.max())
 print(g.groupby(['county_fips','site_num','poc']).size().describe().round(1).to_dict())
 print(g.groupby(['county_fips','site_num','poc']).size().sort_values().head(3).to_dict())
 # sample duplicate site/date duration combos
print('\nper-site duration counts')
print(d.groupby(['county_fips','site_num','poc','sample_duration']).size().unstack(fill_value=0).to_string())
