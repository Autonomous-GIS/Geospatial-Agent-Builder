import os,pandas as pd,numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p,parse_dates=['date_local']);w=d[(d.state_fips==53)&(d.sample_duration=='1 HOUR')].copy();w['year']=w.date_local.dt.year;w['month']=w.date_local.dt.month
site=['county_fips','site_num']
# physical-site/day averages across available POCs; distinct POC data are not counted as independent locations
sd=w.groupby(site+['date_local','year'],as_index=False).agg(pm25=('pm25_daily_mean','mean'),poc_n=('poc','nunique'),hour_n=('observation_count','sum'),poc_hour_min=('observation_count','min'),poc_hour_max=('observation_count','max'),lat=('latitude','first'),lon=('longitude','first'))
sd['month']=sd.date_local.dt.month
ss=sd.groupby(site+['year']).agg(n_days=('pm25','size'),mean=('pm25','mean'),median=('pm25','median'),days_18plus=('poc_hour_min',lambda s:np.nan),lat=('lat','first'),lon=('lon','first'),min_date=('date_local','min'),max_date=('date_local','max'),n_negative=('pm25',lambda x:(x<0).sum()),max_daily=('pm25','max'),poc_max=('poc_n','max')).reset_index()
# correct qualify daily if each source record at least 18 hourly obs; site-day uses mean across qualifying POC records only
q=w[w.observation_count>=18].groupby(site+['date_local','year'],as_index=False).agg(pm25=('pm25_daily_mean','mean'),poc_n=('poc','nunique'))
qs=q.groupby(site+['year']).agg(n_days18=('pm25','size'),mean18=('pm25','mean')).reset_index()
ss=ss.merge(qs,on=site+['year'],how='left')
wide=ss.pivot(index=site,columns='year',values=['mean','median','n_days','mean18','n_days18','max_daily'])
paired=wide['mean'].dropna();delta=paired[2024]-paired[2023]
print('sites',len(ss[ss.year==2023]),len(ss[ss.year==2024]),'paired',len(paired))
print('site-balanced',paired[2023].mean(),paired[2024].mean(),delta.mean(),100*delta.mean()/paired[2023].mean(),'median site deltas',delta.median(), 'n down/up',sum(delta<0),sum(delta>0))
print('median annual site',wide['median'].dropna().loc[paired.index][[2023,2024]].mean() if False else 'skip')
print('pooled paired site-days',sd[sd[site].apply(tuple,axis=1).isin(paired.index)].groupby('year').pm25.agg(['mean','size']).to_dict())
print('>=18 paired site mean',wide['mean18'].dropna().shape, wide['mean18'].dropna().mean().to_dict())
print('hour 18 diff mean', (wide['mean18'][2024]-wide['mean18'][2023]).dropna().mean(), 'n lower/up',((wide['mean18'][2024]-wide['mean18'][2023])<0).sum(),((wide['mean18'][2024]-wide['mean18'][2023])>0).sum())
print('annual obs counts paired',wide['n_days'].loc[paired.index].sum().to_dict(), 'mean days',wide['n_days'].loc[paired.index].mean().to_dict(),'min',wide['n_days'].loc[paired.index].min().to_dict())
print('annual negatives',ss.groupby('year').n_negative.sum().to_dict(),'all max',ss.loc[ss.max_daily.idxmax()][['county_fips','site_num','year','max_daily']].to_dict())
print('site deltas',delta.sort_values().to_string())
# monthly balanced matched physical site-month means
mm=sd[sd[site].apply(tuple,axis=1).isin(paired.index)].groupby(site+['year','month']).pm25.mean().reset_index()
mp=mm.pivot(index=site+['month'],columns='year',values='pm25').dropna(); md=mp[2024]-mp[2023]
print('matched site-month count',len(md),'monthly balanced delta',md.mean(),'month means',md.groupby('month').mean().round(3).to_dict())
# sensit exclude max day from site which sets peak
idx=sd.pm25.idxmax();print('peak row',sd.loc[idx,['county_fips','site_num','date_local','pm25']].to_dict())
# retain all sites and remove this record only
s2=sd.copy();s2=s2.drop(index=idx); annual=s2[s2[site].apply(tuple,axis=1).isin(paired.index)].groupby(site+['year']).pm25.mean().unstack('year')
print('remove max daily sensitivity site-balanced',annual.mean().to_dict(),(annual[2024]-annual[2023]).mean())
