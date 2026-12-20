import pandas as pd, numpy as np, os
from pathlib import Path
d=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv')
d['date']=pd.to_datetime(d.date_local); d['year']=d.date.dt.year
for s in [42,53]:
 x=d[(d.state_fips==s)&(d.year.isin([2023,2024]))]
 print('\n',s)
 print(x.groupby(['year','sample_duration']).size().unstack(fill_value=0))
 # daily sample only
 z=x[x.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])]
 z=z.groupby(['state_fips','county_fips','site_num','year']).date.nunique().rename('days').reset_index()
 z['cov']=z.days/z.year.map({2023:365,2024:366})
 print('site-year count',len(z),'coverage quantiles',z.cov.describe(percentiles=[.25,.5,.75,.9]).round(3).to_dict(),'>=.75',sum(z.cov>=.75))
 print('year by site coverage counts',z.groupby('year').cov.agg(['count','median','min','max']).round(3).to_string())
 # shared sites with both years and coverage
 a=z.pivot(index=['county_fips','site_num'],columns='year',values='cov')
 print('both',a.dropna().shape[0], 'both>=.75', ((a[2023]>=.75)&(a[2024]>=.75)).sum())