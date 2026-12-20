import pandas as pd,numpy as np,os
w=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')); w=w[w.state_fips==53].copy(); w['date']=pd.to_datetime(w.date_local); w['year']=w.date.dt.year; w['priority']=w.sample_duration.map({'1 HOUR':0,'24 HOUR':1,'24-HR BLK AVG':2})
w=w.sort_values(['observation_count','priority'],ascending=[False,True]).drop_duplicates(['county_fips','site_num','date','poc'])
# dominant POC by total unique daily obs across period
cnt=w.groupby(['county_fips','site_num','poc']).date.nunique().rename('nd')
prim=cnt.reset_index().sort_values(['county_fips','site_num','nd','poc'],ascending=[True,True,False,True]).drop_duplicates(['county_fips','site_num'])
wp=w.merge(prim[['county_fips','site_num','poc']],on=['county_fips','site_num','poc'])
ss=wp.groupby(['county_fips','site_num','latitude','longitude','year']).agg(n_days=('date','nunique'),mean=('pm25_daily_mean','mean')).reset_index()
pv=ss.pivot(index=['county_fips','site_num'],columns='year',values=['n_days','mean']).reset_index(); pv.columns=['_'.join(map(str,c)).strip('_') if isinstance(c,tuple) else c for c in pv.columns]
mask=(pv.n_days_2023>=.75*365)&(pv.n_days_2024>=.75*366)
print('primary paired 75% n',mask.sum(),'changes mean', (pv.loc[mask,'mean_2024']-pv.loc[mask,'mean_2023']).mean(),'year means',pv.loc[mask,['mean_2023','mean_2024']].mean().to_dict())
print('difference in mean vs averaged pocs')
# quarter counts for site daily averaged method
sd=w.groupby(['county_fips','site_num','date','year'],as_index=False).agg(val=('pm25_daily_mean','mean')); sd['q']=pd.to_datetime(sd.date).dt.quarter
qu=sd.groupby(['county_fips','site_num','year','q']).date.nunique().unstack(fill_value=0)
maskkeys=set(map(tuple,pv.loc[mask,['county_fips','site_num']].values))
print(qu.loc[[idx for idx in qu.index if (idx[0],idx[1]) in maskkeys]].groupby(level='year').agg(['min','median']).to_string())
# any with <=75% quarter completeness?
for key in sorted(maskkeys):
 qq=qu.loc[key]; print(key,qq.to_dict())
