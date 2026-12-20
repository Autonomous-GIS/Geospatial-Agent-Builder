import pandas as pd,numpy as np,pathlib,os
D=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv')
x=D[D.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy(); key=['state_fips','county_fips','site_num']; x['year']=pd.to_datetime(x.date_local).dt.year
print('24h recs',len(x),'duration counts',x.sample_duration.value_counts().to_dict())
print('unique site-year counts',x.groupby(['state_fips','year'])[key].apply(lambda g:g.drop_duplicates().shape[0]).to_dict())
site_day=x.groupby(key+['date_local'],as_index=False).agg(value=('pm25_daily_mean','mean'), n_poc=('poc','nunique'), n_records=('pm25_daily_mean','size'))
site_day['year']=pd.to_datetime(site_day.date_local).dt.year
coverage=site_day.groupby(key+['year']).agg(days=('value','size'),mean=('value','mean'),median=('value','median'),months=('date_local',lambda z: pd.to_datetime(z).dt.month.nunique())).reset_index()
for st in [42,53]:
 c=coverage[coverage.state_fips==st]
 print('\nstate',st,'coverage quantiles',c.groupby('year').days.quantile([0,.1,.25,.5,.75,.9,1]).round(1).to_dict())
 paired=c.pivot_table(index=key,columns='year',values='days')
 print('paired sites',len(paired),'per yr',c.groupby('year').size().to_dict(),'paired days',paired.dropna().describe().round(1).to_string())
 print('>=60 each', ((paired[2023]>=60)&(paired[2024]>=60)).sum())
 print('site year detail',c[['county_fips','site_num','year','days','months']].to_string(index=False))
