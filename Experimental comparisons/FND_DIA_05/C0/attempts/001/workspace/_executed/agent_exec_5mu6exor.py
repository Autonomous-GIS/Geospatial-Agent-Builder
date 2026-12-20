import pandas as pd, os
x=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/pm25_daily.csv'); x=x[(x.state_fips==53)&x.date_local.str.startswith('2024')]
# prefer block avg per site-day; only use 24H where no block average; drop 1 hour
z=x[x.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy()
z['priority']=z.sample_duration.map({'24-HR BLK AVG':0,'24 HOUR':1})
z=z.sort_values('priority').drop_duplicates(['county_fips','site_num','date_local'],keep='first')
# caveat if same site-day has multiple POCs within same duration: aggregate first appropriate priority duration
# choose rows of best duration for group then avg POCs
g=z.groupby(['county_fips','site_num','date_local'],as_index=False).pm25_daily_mean.mean()
sy=g.groupby(['county_fips','site_num']).pm25_daily_mean.mean().groupby('county_fips').mean()
mx=g.groupby('county_fips').pm25_daily_mean.max()
c=pd.concat([sy.rename('typ'),mx.rename('mx')],axis=1); c['rt']=c.typ.rank(ascending=False,method='min');c['rx']=c.mx.rank(ascending=False,method='min')
print(c[['typ','mx','rt','rx']].to_string());print('spearman',c.rt.corr(c.rx,method='spearman'),'mad',abs(c.rt-c.rx).mean())
print('count site-days',len(g),g.groupby('county_fips').date_local.nunique().min(),g.groupby('county_fips').date_local.nunique().max())