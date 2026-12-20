import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p,dtype=str); d=d[d.state_fips.str.zfill(2)=='42'].copy(); d['date']=pd.to_datetime(d.date_local); d['year']=d.date.dt.year
q=d[d.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])].copy(); q['q']=q.date.dt.quarter
g=q.groupby(['county_fips','site_num','poc','sample_duration','year']).date_local.nunique().unstack(fill_value=0)
for dur in q.sample_duration.unique():
 sub=g.xs(dur,level='sample_duration')
 a=sub[2023] if 2023 in sub else pd.Series(dtype='int')
 b=sub[2024] if 2024 in sub else pd.Series(dtype='int')
 idx=a.index.union(b.index); a=a.reindex(idx,fill_value=0); b=b.reindex(idx,fill_value=0)
 print(dur,'POCs',len(idx),'both>=274/275',((a>=274)&(b>=275)).sum(),'both nonzero',((a>0)&(b>0)).sum())
siteyr=q.groupby(['county_fips','site_num','year']).date_local.nunique().unstack(fill_value=0)
print('site-year coverage n',siteyr.shape)
qual=(siteyr.get(2023,0)>=274)&(siteyr.get(2024,0)>=275)
print('qual',qual.sum(), '/',len(siteyr)); print(siteyr[~qual].to_string())
z=q.groupby(['county_fips','site_num','year','q']).date_local.nunique().unstack(fill_value=0)
print('quarters')
print(z.to_string())