import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
d=pd.read_csv(p)
w=d[(d.state_fips==53)&d.date_local.str.startswith('2024')].copy()
for dur,g in w.groupby('sample_duration'):
 print('\n',dur,'rows',len(g),'sites',g[['county_fips','site_num','poc']].drop_duplicates().shape[0], 'dates',g.date_local.nunique(),'range',g.pm25_daily_mean.min(),g.pm25_daily_mean.max())
 print('per county rows',g.county_fips.nunique(),'dups site/day/poc',g.duplicated(['county_fips','site_num','poc','date_local']).sum())
 print(g.nlargest(8,'pm25_daily_mean')[['county_fips','site_num','poc','latitude','longitude','date_local','pm25_daily_mean','observation_count']].to_string(index=False))
print('\nsite/duration groups')
print(w.groupby(['county_fips','site_num','sample_duration']).size().describe())
print('non-number',pd.to_numeric(w.pm25_daily_mean,errors='coerce').isna().sum())
