import os,pandas as pd,numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv');d=pd.read_csv(p,parse_dates=['date_local']); w=d[(d.state_fips==53)&(d.sample_duration=='1 HOUR')].copy();w['year']=w.date_local.dt.year;w['month']=w.date_local.dt.month
k=['county_fips','site_num','poc']
ss=w.groupby(k+['year']).agg(n=('pm25_daily_mean','size'),mean=('pm25_daily_mean','mean'),median=('pm25_daily_mean','median'),valid18=('observation_count',lambda x:(x>=18).sum())).reset_index()
piv=ss.pivot(index=k,columns='year',values=['n','mean','median','valid18'])
print('physical sites 2023/24',w[w.year==2023][['county_fips','site_num']].drop_duplicates().shape[0],w[w.year==2024][['county_fips','site_num']].drop_duplicates().shape[0], 'paired',len(set(map(tuple,w[w.year==2023][['county_fips','site_num']].drop_duplicates().values))&set(map(tuple,w[w.year==2024][['county_fips','site_num']].drop_duplicates().values))))
print('paired series n ranges year23',piv['n'][2023].describe().to_dict(),'year24',piv['n'][2024].describe().to_dict())
delv=piv['mean'][2024]-piv['mean'][2023]
print('counts direction', (delv<0).sum(),(delv>0).sum(),(delv==0).sum())
print('median annual site mean:',piv['mean'][[2023,2024]].median().to_dict(),'median delta',delv.median())
# monthly station-year means; only site-months present both years, then compare same sites each month and average monthly means equally across month within station
m=w.groupby(k+['year','month']).agg(mean=('pm25_daily_mean','mean'),n=('pm25_daily_mean','size')).reset_index()
mp=m.pivot(index=k+['month'],columns='year',values='mean').dropna()
md=mp[2024]-mp[2023]
print('paired site-months',len(md),'month equal matched station means overall',md.mean(),'monthly direction counts',md.groupby('month').mean().round(3).to_dict())
# average site-specific 12 months equally if all 12 available each year
mc=m.pivot(index=k+['month'],columns='year',values='mean')
matched=mc.dropna().reset_index()
counts=matched.groupby(k).month.nunique()
full=counts[counts.eq(12)].index
print('series with all 12 matched months',len(full))
if len(full):
 f=matched.set_index(k+['month']).loc[full]
 print('equal month delta average', (f[2024]-f[2023]).mean())
print('duration block matched summary')
b=w # no
