import pandas as pd, os, numpy as np, math
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p,dtype=str); d=d[d.state_fips.str.zfill(2)=='42'].copy(); d['date']=pd.to_datetime(d.date_local); d['year']=d.date.dt.year; d['value']=pd.to_numeric(d.pm25_daily_mean); d=d[d.sample_duration.isin(['24 HOUR','24-HR BLK AVG']) & d.year.isin([2023,2024])]
c=d.groupby(['county_fips','site_num','poc','year']).date.nunique().unstack(fill_value=0).reset_index();
for y in (2023,2024):
 if y not in c:c[y]=0
q=c[(c[2023]>=274)&(c[2024]>=275)].copy(); q['mincov']=np.minimum(q[2023]/365,q[2024]/366); q=q.sort_values(['county_fips','site_num','mincov',2023,2024,'poc'],ascending=[True,True,False,False,False,True]).drop_duplicates(['county_fips','site_num'])
sel=d.merge(q[['county_fips','site_num','poc']],on=['county_fips','site_num','poc'])
sel['md']=sel.date.dt.strftime('%m-%d')
a=sel.groupby(['county_fips','site_num','year','md']).value.mean().unstack('year')
print('selected',len(q),'min paired',a.dropna().groupby(level=[0,1]).size().min(),'min coverage annual',q[2023].min(),q[2024].min())
print('selected POCs changed from all eligible? site',q.groupby(['county_fips','site_num']).size().shape)
print(q[['county_fips','site_num','poc',2023,2024]].head(10).to_string(index=False))