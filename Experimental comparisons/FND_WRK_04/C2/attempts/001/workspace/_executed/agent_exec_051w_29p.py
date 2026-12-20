import pandas as pd,numpy as np,pathlib,os
D=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv');D['year']=pd.to_datetime(D.date_local).dt.year;loc=['state_fips','county_fips','site_num']
for mode in ['zero','exclude']:
 z=D[D.sample_duration=='24-HR BLK AVG'].copy()
 if mode=='zero': z.loc[z.pm25_daily_mean<0,'pm25_daily_mean']=0
 else: z=z[z.pm25_daily_mean>=0]
 sd=z.groupby(loc+['date_local'],as_index=False).pm25_daily_mean.mean();sd['year']=pd.to_datetime(sd.date_local).dt.year
 ss=sd.groupby(loc+['year']).agg(days=('pm25_daily_mean','size'),annual=('pm25_daily_mean','mean')).reset_index()
 pv=ss.pivot(index=loc,columns='year',values=['days','annual'])
 valid=pv.annual[2023].notna()&pv.annual[2024].notna()&(pv.days[2023]>=300)&(pv.days[2024]>=300)
 print(mode)
 ch={}
 for st in [42,53]:
  q=pv.loc[valid & (pv.index.get_level_values('state_fips')==st)];d=q.annual[2024]-q.annual[2023]
  ch[st]=d.mean(); print(st,'n',len(d),'means',q.annual[2023].mean(),q.annual[2024].mean(),'change',d.mean())
 print('gap',ch[42]-ch[53])