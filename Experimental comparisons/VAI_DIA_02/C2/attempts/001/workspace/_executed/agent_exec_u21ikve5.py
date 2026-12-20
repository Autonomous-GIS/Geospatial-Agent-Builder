import pandas as pd, numpy as np, os, pathlib
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'; df=pd.read_csv(p); df['date']=pd.to_datetime(df.date_local); df['year']=df.date.dt.year; pa=df[df.state_fips.eq(42)].copy()
for dur,g in pa.groupby('sample_duration'):
 print('\n',dur)
 print(g.groupby('year').pm25_daily_mean.agg(['count','mean','median','std','min','max']).to_string())
 ids={y:set(map(tuple,g[g.year.eq(y)][['county_fips','site_num','poc']].drop_duplicates().values)) for y in (2023,2024)}
 print('site/poc counts',len(ids[2023]),len(ids[2024]),'common',len(ids[2023]&ids[2024]))
 print('sites count',g.groupby('year').apply(lambda x:x[['county_fips','site_num']].drop_duplicates().shape[0]).to_dict())
 print('month rows\n',g.groupby([g.date.dt.month,'year']).size().unstack(fill_value=0).to_string())
 print('max row',g.loc[g.pm25_daily_mean.idxmax(),['county_fips','site_num','poc','date_local','pm25_daily_mean','observation_count']].to_dict())
 print('>35',int((g.pm25_daily_mean>35).sum()),'zeros',int((g.pm25_daily_mean==0).sum()),'neg',int((g.pm25_daily_mean<0).sum()))
print('\nsite IDs all duration per year site-only')
for y,g in pa.groupby('year'):
 print(y,g.groupby('sample_duration')[['county_fips','site_num']].apply(lambda d:len(set(map(tuple,d.values)))).to_dict())
