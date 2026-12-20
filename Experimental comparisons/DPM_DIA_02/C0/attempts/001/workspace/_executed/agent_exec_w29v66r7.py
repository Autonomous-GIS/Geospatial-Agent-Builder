import os,pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p)
keys=['state_fips','county_fips','site_num','poc','date_local']
print('dupe full source key rows',df.duplicated(keys,keep=False).sum(),'distinct groups',df[df.duplicated(keys,keep=False)].groupby(keys).ngroups)
print('duplicate key exact records?',df.duplicated(keep=False).sum())
# duplicates by location-date excluding POC
ld=['state_fips','county_fips','site_num','date_local']
g=df.groupby(ld,dropna=False)
print('rows',len(df),'loc-days',len(g),'loc-day multiple rows', (g.size()>1).sum(),'excess rows',len(df)-len(g),'max',g.size().max())
print('poc variants in multi locday',g.poc.nunique().value_counts().sort_index().to_dict())
print('units',df.units.value_counts().to_dict(),'durations',df.sample_duration.value_counts().to_dict())
print('date range',df.date_local.min(),df.date_local.max(),'measure range',df.pm25_daily_mean.min(),df.pm25_daily_mean.max(),'obs counts',df.observation_count.describe().to_dict())
print('poc counts',df.poc.value_counts().sort_index().to_dict())
