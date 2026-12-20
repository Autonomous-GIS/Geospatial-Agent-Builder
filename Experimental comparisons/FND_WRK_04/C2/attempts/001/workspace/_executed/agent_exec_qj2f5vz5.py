import pandas as pd,numpy as np,pathlib,os
D=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv')
D['date']=pd.to_datetime(D.date_local,errors='raise')
D['year']=D.date.dt.year
for st in [42,53]:
 print('\nstate',st)
 for dur in ['24-HR BLK AVG','24 HOUR','1 HOUR']:
  z=D[(D.state_fips==st)&(D.sample_duration==dur)]
  sd=z.groupby(['state_fips','county_fips','site_num','date_local'],as_index=False).pm25_daily_mean.mean()
  cov=sd.groupby(['state_fips','county_fips','site_num','year']).size().unstack('year')
  both=cov.dropna() if 2023 in cov and 2024 in cov else cov.iloc[0:0]
  print(dur,'records',len(z),'loc-days',len(sd),'locations',sd[['county_fips','site_num']].drop_duplicates().shape[0],'paired loc',len(both),'both >=300',((both>=300).all(axis=1).sum()) if len(both) else 0)
 # main multiple records same loc day duration mix
 z=D[(D.state_fips==st)&D.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])]
 a=z.groupby(['county_fips','site_num','date_local']).agg(records=('pm25_daily_mean','size'),durations=('sample_duration','nunique'),pocs=('poc','nunique'))
 print('main site-days >1 rows',int((a.records>1).sum()),'mixed durations',int((a.durations>1).sum()),'multiple POC',int((a.pocs>1).sum()))
