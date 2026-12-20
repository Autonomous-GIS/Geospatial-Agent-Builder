import pandas as pd,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv');d=pd.read_csv(p); d['date_local']=pd.to_datetime(d.date_local)
x=d[(d.state_fips==12)&d.county_fips.isin([11,86])&(d.date_local.dt.year==2024)].copy()
x['county']=x.county_fips.map({11:'Broward',86:'Miami-Dade'})
print(pd.crosstab([x.county,x.sample_duration],x.poc))
print('\nsite duration rows')
print(x.groupby(['county','site_num','poc','sample_duration']).size().to_string())
# selected duration 24-HR and 24 HOUR, site-day duplicate? summary by county aggregated site-days
for dur,z in x.groupby('sample_duration'):
 print(dur, len(z), z.groupby('county').date_local.nunique().to_dict(), 'site-days unique', z.groupby('county').apply(lambda a:a[['site_num','date_local']].drop_duplicates().shape[0]).to_dict(), 'means',z.groupby('county').pm25_daily_mean.mean().to_dict())
# Examine duplicate records with multiple durations on same site/day
u=x.groupby(['county','site_num','date_local']).agg(n=('pm25_daily_mean','size'),dur=('sample_duration','nunique'),poc=('poc','nunique'),vals=('pm25_daily_mean','count')).reset_index()
print('same site-day more than 1 rows',u.n.gt(1).sum(),'dur>1',u.dur.gt(1).sum(),'counts',u.groupby('county').n.value_counts().to_dict())