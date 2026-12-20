import os,pandas as pd,numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
d=pd.read_csv(p,parse_dates=['date_local']); w=d[(d.state_fips==53)&(d.sample_duration=='1 HOUR')].copy();w['year']=w.date_local.dt.year
keys=['county_fips','site_num','poc']
s=w.groupby(keys+['year']).agg(n_days=('pm25_daily_mean','size'),mean=('pm25_daily_mean','mean'),median=('pm25_daily_mean','median'),sd=('pm25_daily_mean','std'),n_hr18=('observation_count',lambda z:(z>=18).sum()),n_hr24=('observation_count',lambda z:(z==24).sum()),lat=('latitude','first'),lon=('longitude','first'),min_date=('date_local','min'),max_date=('date_local','max'),n_neg=('pm25_daily_mean',lambda z:(z<0).sum()),max=('pm25_daily_mean','max')).reset_index()
print('distinct physical paired',len(s[s.year==2023].merge(s[s.year==2024],on=['county_fips','site_num'],suffixes=('_23','_24'))[['county_fips','site_num']].drop_duplicates()))
print(s.groupby('year').agg(series=('site_num','size'),days_mean=('n_days','mean'),days_min=('n_days','min'),days_med=('n_days','median'),hour18_mean=('n_hr18','mean'),negatives=('n_neg','sum'),max=('max','max')).to_string())
wide=s.pivot(index=keys,columns='year',values=['mean','median','n_days','n_hr18'])
paired=wide['mean'].dropna(); delta=paired[2024]-paired[2023]
print('paired count, mean delta, median delta, min max',len(delta),delta.mean(),delta.median(),delta.min(),delta.max())
print('mean changes percent relative',100*delta.mean()/paired[2023].mean())
print('pair site n physical',paired.reset_index().groupby(['county_fips','site_num']).size().shape[0], 'paired physical site, POCs >1',paired.reset_index().groupby(['county_fips','site_num']).size().gt(1).sum())
print('site means',paired.to_string())
# range months and count year-day distributions
print('monthly mean for paired stations with sites balanced, hourly filter >=18 and all')
for thresh in [1,18]:
 q=w[w.observation_count>=thresh]
 sm=q.groupby(keys+['year','month'] if False else keys+['year']).pm25_daily_mean.mean()
# month stats statewide and matched sites, ensure same locations and months
w['month']=w.date_local.dt.month
# all site identities paired both years
both=set(s[s.year==2023][keys].apply(tuple,axis=1)) & set(s[s.year==2024][keys].apply(tuple,axis=1))
q=w[w[keys].apply(tuple,axis=1).isin(both)]
m=q.groupby(['year','month']).agg(n=('pm25_daily_mean','size'),mean=('pm25_daily_mean','mean'))
print(m.to_string())
