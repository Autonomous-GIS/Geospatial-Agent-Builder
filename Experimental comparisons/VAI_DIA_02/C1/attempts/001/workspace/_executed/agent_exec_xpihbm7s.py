import pandas as pd, os, numpy as np
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'))
p=D[(D.state_fips==42)&(D.sample_duration=='24-HR BLK AVG')].copy(); p['date']=pd.to_datetime(p.date_local); p['year']=p.date.dt.year
ks=['county_fips','site_num','poc']
a=p.groupby(ks+['year']).agg(days=('date','nunique'),mean=('pm25_daily_mean','mean')).reset_index()
piv=a.pivot(index=ks,columns='year',values=['days','mean'])
valid=(piv['days'][2023]>=300)&(piv['days'][2024]>=300)
print('matched POC n >=300',valid.sum())
for threshold in [300,180,1]:
 v=(piv['days'][2023]>=threshold)&(piv['days'][2024]>=threshold)
 d=piv.loc[v,('mean',2024)]-piv.loc[v,('mean',2023)]
 print(threshold,len(d),piv.loc[v,('mean',2023)].mean(),piv.loc[v,('mean',2024)].mean(),d.mean(),d.median())
