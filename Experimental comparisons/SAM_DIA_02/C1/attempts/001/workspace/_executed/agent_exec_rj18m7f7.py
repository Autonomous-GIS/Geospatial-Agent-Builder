import pandas as pd, os, numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p,dtype=str)
pa=df[df.state_fips.str.zfill(2)=='42'].copy()
pa['date']=pd.to_datetime(pa.date_local,errors='coerce')
pa['year']=pa.date.dt.year
pa['value']=pd.to_numeric(pa.pm25_daily_mean,errors='coerce')
key=['county_fips','site_num','poc','date_local','sample_duration']
print('exact duplicate key rows',pa.duplicated(key,keep=False).sum(), 'duplicate groups',pa[pa.duplicated(key,False)].groupby(key).size().shape[0])
print(pd.crosstab(pa.sample_duration,pa.year))
# count site POCs durations
print('\nsite-poc-duration counts ranges')
g=pa.groupby(['county_fips','site_num','poc','sample_duration','year']).agg(n=('date_local','nunique'), min=('date_local','min'),max=('date_local','max')).reset_index()
print(g.groupby(['sample_duration','year']).n.agg(['count','min','median','max']).to_string())
# profiles selected site-level duration counts
print('\nsite 24h yearly n summary')
q=pa[pa.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].groupby(['county_fips','site_num','year']).date_local.nunique().unstack(fill_value=0)
print(q.describe().to_string())
print('\nPOC duration combos:')
print(pa.groupby(['county_fips','site_num','poc']).sample_duration.agg(lambda x:','.join(sorted(set(x)))).value_counts().to_string())