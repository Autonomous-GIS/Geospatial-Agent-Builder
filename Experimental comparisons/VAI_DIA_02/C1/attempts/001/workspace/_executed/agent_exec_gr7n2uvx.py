import pandas as pd, os, numpy as np
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'))
p=D[(D.state_fips==42)&(D.sample_duration=='24-HR BLK AVG')].copy(); p['date']=pd.to_datetime(p.date_local); p['year']=p.date.dt.year
keys=['state_fips','county_fips','site_num']
sd=p.groupby(keys+['year','date'],as_index=False).agg(value=('pm25_daily_mean','mean'),pocs=('poc','nunique'))
for yr in [2023,2024]:
 q=sd[sd.year.eq(yr)]
 print(yr,'pooled stationday avg',q.value.mean(),'median',q.value.median(),'June mean',q[q.date.dt.month.eq(6)].value.mean(),'June count',len(q[q.date.dt.month.eq(6)]),'max',q.value.max(),'zero count',(q.value==0).sum())
 print('monthly',q.groupby(q.date.dt.month).value.mean().round(2).to_dict())
# matched >=300 both stations
agg=sd.groupby(keys+['year']).agg(days=('date','nunique'),mean=('value','mean')).reset_index()
piv=agg.pivot(index=keys,columns='year',values=['days','mean'])
valid=(piv['days'][2023]>=300)&(piv['days'][2024]>=300); ids=piv.index[valid]
for y in [2023,2024]:
 q=sd[(sd.year==y)&sd.set_index(keys).index.isin(ids)]
 print('balanced',y,'site mean',q.groupby(keys).value.mean().mean(),'day pooled',q.value.mean())
# calc each site 2023 excluding June, compare full 2024
q=sd[(sd.year==2023)&(sd.date.dt.month!=6)&sd.set_index(keys).index.isin(ids)]
print('2023 excl june mean site avg',q.groupby(keys).value.mean().mean())
print('Rows at peak original 24blk')
print(p.nlargest(5,'pm25_daily_mean')[keys+['date_local','poc','pm25_daily_mean']].to_string(index=False))
# station-site counts with months coverage in balanced
print('38 site avg days',piv.loc[valid,('days',2023)].mean(),piv.loc[valid,('days',2024)].mean())
