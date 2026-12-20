import pandas as pd,numpy as np,pathlib,os
D=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv');x=D[D.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy();key=['state_fips','county_fips','site_num']; x['year']=pd.to_datetime(x.date_local).dt.year
sd=x.groupby(key+['date_local'],as_index=False).agg(value=('pm25_daily_mean','mean'));sd['year']=pd.to_datetime(sd.date_local).dt.year
cv=sd.groupby(key+['year']).agg(days=('value','size'),months=('date_local',lambda z:pd.to_datetime(z).dt.month.nunique())).reset_index()
for st in [42,53]:
 c=cv[cv.state_fips==st]; p=c.pivot(index=key,columns='year',values='days')
 print(st,'n',len(p),'days quantile',p.describe(percentiles=[.1,.25,.5,.75,.9]).round(1).to_dict(),'>=300 both',((p[2023]>=300)&(p[2024]>=300)).sum(),'both periods months all',c.groupby('year').months.min().to_dict())
 print('site identifiers turnover? 2023 only',(p[2024].isna()).sum(),'2024 only',(p[2023].isna()).sum())