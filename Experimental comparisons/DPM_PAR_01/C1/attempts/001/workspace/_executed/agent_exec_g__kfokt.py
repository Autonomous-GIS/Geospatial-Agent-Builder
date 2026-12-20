import pandas as pd,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p)
x=d[(d.state_fips==42)&d.date_local.str[:4].isin(['2023','2024'])].copy(); x['year']=x.date_local.str[:4].astype(int)
print(x.groupby(['year','sample_duration']).agg(rows=('pm25_daily_mean','size'),sites=('site_num','nunique'),mean=('pm25_daily_mean','mean')).to_string())
# site duration types
print('\nsite count duration exclusive presence')
print(x.groupby(['county_fips','site_num']).sample_duration.apply(lambda z:','.join(sorted(z.unique()))).value_counts().to_string())
print('\nsite-year-day counts via day collapsed duration')
print(x.groupby(['year','sample_duration']).apply(lambda g:g[['county_fips','site_num','date_local']].drop_duplicates().shape[0]).to_string())
