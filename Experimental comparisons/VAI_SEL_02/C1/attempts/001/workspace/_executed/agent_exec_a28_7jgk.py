import pandas as pd, numpy as np, os
from scipy import stats
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p); w=d[d.state_fips==53].copy(); w['date']=pd.to_datetime(w.date_local); w['year']=w.date.dt.year
w['keysite']=w.county_fips.astype(str)+'-'+w.site_num.astype(str)
# Resolve duplicate representations of same daily monitor stream: hourly-derived daily mean preferred to rounded block-mean counterpart; otherwise retain record.
priority={'1 HOUR':0,'24 HOUR':1,'24-HR BLK AVG':2}
w['priority']=w.sample_duration.map(priority).fillna(99)
# Same site, date, POC has duplicate duration representations; max count selects hourly when available, priority tie break
w=w.sort_values(['observation_count','priority'],ascending=[False,True]).drop_duplicates(['county_fips','site_num','date','poc'],keep='first')
# Average unique POCs on same location/day; each calendar day then equal weight in annual summary
sd=w.groupby(['county_fips','site_num','latitude','longitude','date','year'],as_index=False).agg(daily_site_mean=('pm25_daily_mean','mean'),n_poc=('poc','nunique'))
s=sd.groupby(['county_fips','site_num','latitude','longitude','year']).agg(n_days=('date','nunique'),mean=('daily_site_mean','mean'),sd_day=('daily_site_mean','std'),max=('daily_site_mean','max'),min=('daily_site_mean','min')).reset_index()
s['coverage_pct']=s.apply(lambda r: 100*r.n_days/(366 if r.year==2024 else 365),axis=1)
piv=s.pivot(index=['county_fips','site_num','latitude','longitude'],columns='year',values=['n_days','mean','coverage_pct','sd_day']).reset_index()
piv.columns=['_'.join(map(str,c)).strip('_') if isinstance(c,tuple) else c for c in piv.columns]
# print
print('site-days',len(sd),'site-years',len(s),'n sites',s.groupby('year').site_num.count().to_dict())
print('site year counts days',s.groupby('year').n_days.describe().to_string())
print('pair completeness count 75%:',((piv['coverage_pct_2023']>=75)&(piv['coverage_pct_2024']>=75)).sum())
print(piv[['county_fips','site_num','n_days_2023','coverage_pct_2023','mean_2023','n_days_2024','coverage_pct_2024','mean_2024']].to_string(index=False))
# summary across all pair/all eligible
for name,mask in [('all paired',piv.mean_2023.notna()&piv.mean_2024.notna()),('>=75%',(piv.coverage_pct_2023>=75)&(piv.coverage_pct_2024>=75))]:
 x=piv.loc[mask].copy(); dx=x.mean_2024-x.mean_2023
 print(name,'n',len(x),'means',x.mean_2023.mean(),x.mean_2024.mean(),'change mean',dx.mean(),'median',dx.median(),'sd delta',dx.std(ddof=1),'minmax',dx.min(),dx.max(),'tci',stats.t.interval(.95,len(dx)-1,loc=dx.mean(),scale=stats.sem(dx)) if len(dx)>1 else None)
print('pooled record annual means raw',d[d.state_fips==53].assign(year=pd.to_datetime(d[d.state_fips==53].date_local).dt.year).groupby('year').pm25_daily_mean.mean().to_dict())
print('pooled dedup daily records annual means',sd.groupby('year').daily_site_mean.mean().to_dict())
# year quarter coverage >=75% sites each year
sd['quarter']=sd.date.dt.quarter
q=sd.groupby(['county_fips','site_num','year','quarter']).date.nunique().unstack('quarter',fill_value=0)
print('quarter day counts minimum',q.min().to_dict())
