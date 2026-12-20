import pandas as pd, numpy as np, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p); d['date']=pd.to_datetime(d.date_local); d['year']=d.date.dt.year; pa=d[d.state_fips.eq(42)].copy()
# keys
for key in [['county_fips','site_num','poc','date'],['county_fips','site_num','date'],['latitude','longitude','poc','date']]:
 dup=pa.duplicated(key,keep=False)
 print(key,'rows dup',int(dup.sum()),'dup groups',int(pa[dup].groupby(key).ngroups))
print('\nper year durations')
print(pd.crosstab(pa.year,pa.sample_duration).to_string())
print('\nper year measurement stats')
print(pa.groupby('year').pm25_daily_mean.agg(['count','mean','median','std','min','max']).to_string())
print('\nby year x duration')
print(pa.groupby(['year','sample_duration']).pm25_daily_mean.agg(['count','mean','median','min','max']).to_string())
print('\nsite-year counts range')
sy=pa.groupby(['county_fips','site_num','year']).agg(rows=('pm25_daily_mean','size'),days=('date','nunique'),pocs=('poc','nunique'),duration=('sample_duration',lambda x:','.join(sorted(x.unique()))),mean=('pm25_daily_mean','mean'))
print(sy.groupby(level=2).agg({'rows':['count','median','min','max'],'days':['median','min','max']}))
print('site-year unique sites',pa.groupby('year')[['county_fips','site_num']].apply(lambda x:x.drop_duplicates().shape[0]).to_dict())