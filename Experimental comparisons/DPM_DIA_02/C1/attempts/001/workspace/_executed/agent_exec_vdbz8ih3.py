import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); df=pd.read_csv(p); pa=df[df.state_fips.eq(42)].copy(); loc=['state_fips','county_fips','site_num'];
sourcekey=loc+['poc','date_local','sample_duration']
print('source key groups',pa.groupby(sourcekey,dropna=False).size().value_counts().sort_index().to_dict(),'duprow',pa.duplicated(sourcekey,keep=False).sum())
print('loc coord distinct max',pa.groupby(loc)[['latitude','longitude']].nunique().max().to_dict(), 'bad loc', int((pa.groupby(loc)[['latitude','longitude']].nunique()>1).any(axis=1).sum()))
print('site day distinct POCs dist',pa.groupby(loc+['date_local']).poc.nunique().value_counts().sort_index().to_dict())
print('duration x count',pa.groupby('sample_duration').size().to_dict())
# site-day rows with multiple durations per POC and counts of duration combos
print('duration combo by source entity')
print(pa.groupby(loc+['poc','date_local']).sample_duration.agg(lambda s:' | '.join(sorted(s))).value_counts().to_string())
# site-day totals
print('location-days',pa.groupby(loc+['date_local']).ngroups, 'location-day-poc',pa.groupby(loc+['date_local','poc']).ngroups)
print('source keys location/day/poc collision groups',pa.groupby(loc+['date_local','poc']).size().value_counts().sort_index().to_dict())
# values compare 1h and blk avg common
wide=pa.pivot_table(index=loc+['poc','date_local'],columns='sample_duration',values='pm25_daily_mean',aggfunc='first')
sub=wide.dropna(subset=['1 HOUR','24-HR BLK AVG'])
diff=(sub['1 HOUR']-sub['24-HR BLK AVG']).abs()
print('paired',len(sub),'abs diff quantiles',diff.quantile([0,.5,.9,.99,1]).to_dict(),'equal',int((diff==0).sum()))
print('by duration all unique rows?')
