import pandas as pd, numpy as np, os
from pathlib import Path
d=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'); d['date']=pd.to_datetime(d.date_local); d['year']=d.date.dt.year
for s in [42,53]:
 x=d[(d.state_fips==s)&(d.year.isin([2023,2024]))]; z=x[x.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].groupby(['county_fips','site_num','year']).date.nunique().rename('days').reset_index(); z['coverage']=z.days/z.year.map({2023:365,2024:366})
 print('\n',s,'site-year',len(z),'cov',z.coverage.describe(percentiles=[.25,.5,.75,.9]).round(3).to_dict(), '>=75%',sum(z.coverage>=.75))
 print(z.groupby('year').coverage.agg(['count','median','min','max']).round(3))
 a=z.pivot(index=['county_fips','site_num'],columns='year',values='coverage'); print('both',a.dropna().shape[0], 'both>=75',((a[2023]>=.75)&(a[2024]>=.75)).sum())