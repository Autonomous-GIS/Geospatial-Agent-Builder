import os,pandas as pd
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'))
D=D[(D.state_fips==42)&D.date_local.str[:4].isin(['2023','2024'])].copy(); D['year']=D.date_local.str[:4]
for dur in D.sample_duration.unique():
 x=D[D.sample_duration==dur]
 # site years
 s=x.groupby(['county_fips','site_num','year']).agg(rows=('pm25_daily_mean','size'),days=('date_local','nunique'),first=('date_local','min'),last=('date_local','max'))
 print('\n',dur,'site-year',len(s),'sites',s.reset_index().groupby('year').size().to_dict())
 print(s.groupby('year').days.describe(percentiles=[.1,.25,.5,.75,.9]).round(1).to_string())
 print('site count by year',s.reset_index().groupby('year').apply(lambda z:z[['county_fips','site_num']].drop_duplicates().shape[0]).to_dict())
