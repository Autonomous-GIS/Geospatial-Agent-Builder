import pandas as pd, numpy as np, os, pathlib
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(p)
df['year']=pd.to_datetime(df.date_local).dt.year
pa=df[df.state_fips.eq(42)].copy()
print('PA shape',pa.shape)
print('duration year\n',pa.groupby(['year','sample_duration']).agg(rows=('pm25_daily_mean','size'),obsmean=('observation_count','mean'),sites=('site_num','nunique')).to_string())
print('unique site id site/poc/year',pa.groupby('year').apply(lambda x:x[['county_fips','site_num','poc']].drop_duplicates().shape[0]).to_dict())
print('site count site-only',pa.groupby('year').apply(lambda x:x[['county_fips','site_num']].drop_duplicates().shape[0]).to_dict())
print('duplicate key full site-poc-date-duration',pa.duplicated(['state_fips','county_fips','site_num','poc','date_local','sample_duration']).sum())
print('dup site poc date',pa.duplicated(['county_fips','site_num','poc','date_local']).sum())
print('unique dur per site/day counts', pa.groupby(['county_fips','site_num','poc','date_local']).sample_duration.nunique().value_counts().to_dict())
print('all row means per year',pa.groupby('year').pm25_daily_mean.agg(['count','mean','median','std','min','max']).to_string())
print('duration values',pa.sample_duration.value_counts().to_dict())
print('observation count by duration',pa.groupby('sample_duration').observation_count.describe().to_string())
print('out of state coord ranges',pa[['latitude','longitude']].agg(['min','max']).to_string())
print('site summaries year',pa.groupby(['year','sample_duration']).pm25_daily_mean.mean().to_string())
