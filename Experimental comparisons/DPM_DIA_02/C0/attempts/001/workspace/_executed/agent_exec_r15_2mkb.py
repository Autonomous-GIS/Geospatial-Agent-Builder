import os,pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p); pa=d[d.state_fips==42]
keys=['state_fips','county_fips','site_num','poc','date_local','sample_duration','units']
g=pa.groupby(keys,dropna=False).size()
print('full identity groups',len(g),'duplicate groups',int((g>1).sum()),'extra records',int((g-1).clip(lower=0).sum()),'max',g.max())
# variation in ancillary fields under key excluding units
k=['state_fips','county_fips','site_num','poc','date_local','sample_duration']
print('without unit duplicates',pa.duplicated(k,keep=False).sum())
# Compare duration values relationships
wide=pa.pivot_table(index=['state_fips','county_fips','site_num','poc','date_local'],columns='sample_duration',values='pm25_daily_mean',aggfunc='first')
print(wide.count().to_dict())
print('paired hourly/block',wide[['1 HOUR','24-HR BLK AVG']].dropna().shape)
print('min max negative by duration',pa.groupby('sample_duration').pm25_daily_mean.agg(['count','min','max']).to_string())
# row location date groups and counts by duration
ld=['state_fips','county_fips','site_num','date_local']
print(pa.groupby(ld).size().describe().to_dict())
print(pa.groupby(['sample_duration']).groupby if False else '')