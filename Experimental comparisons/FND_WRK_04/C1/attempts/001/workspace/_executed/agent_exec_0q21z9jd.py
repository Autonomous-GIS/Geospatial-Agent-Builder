import os,pandas as pd,numpy as np
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']);df=pd.read_csv(base/'pm25_daily.csv');df['date']=pd.to_datetime(df.date_local);df['year']=df.date.dt.year;df=df[df.state_fips.isin([42,53])&df.year.isin([2023,2024])]
keys=['state_fips','county_fips','site_num'];x=df[df.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy();x['pri']=x.sample_duration.map({'24-HR BLK AVG':0,'24 HOUR':1});x=x.sort_values('pri').drop_duplicates(keys+['poc','date']);daily=x.groupby(keys+['date','year'],as_index=False).pm25_daily_mean.mean();sy=daily.groupby(keys+['year']).agg(val=('pm25_daily_mean','mean'),nd=('date','nunique')).reset_index();sy['cov']=sy.nd/sy.year.map({2023:365,2024:366});c=sy.pivot(index=keys,columns='year',values='cov');elig=c.index[(c[2023]>=.75)&(c[2024]>=.75)]
# recompute excluding any negative date-site values, simply exclude negative POC values prior aggregation
xx=x[x.pm25_daily_mean>=0].groupby(keys+['date','year'],as_index=False).pm25_daily_mean.mean();ss=xx.groupby(keys+['year']).agg(val=('pm25_daily_mean','mean'),nd=('date','nunique')).reset_index();ss['cov']=ss.nd/ss.year.map({2023:365,2024:366});cc=ss.pivot(index=keys,columns='year',values='cov');el=cc.index[(cc[2023]>=.75)&(cc[2024]>=.75)]
for data,e,name in [(sy,elig,'main'),(ss,el,'exclude_negative')]:
 print(name)
 for st in [42,53]:
  z=data.set_index(keys);z=z[z.index.isin(e)].reset_index();z=z[z.state_fips==st].pivot(index=keys,columns='year',values='val');print(st,len(z),(z[2024]-z[2023]).mean(),z[2023].mean(),z[2024].mean())
# primary counts / counts based county
r=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'regional_change.csv')
print('existing rows',len(r))
