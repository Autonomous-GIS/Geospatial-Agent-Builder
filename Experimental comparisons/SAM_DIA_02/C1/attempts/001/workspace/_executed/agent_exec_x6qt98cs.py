import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p,dtype=str); d=d[d.state_fips.str.zfill(2)=='42'].copy(); d['date']=pd.to_datetime(d.date_local); d['year']=d.date.dt.year; d['q']=d.date.dt.quarter
d=d[d.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])]
g=d.groupby(['county_fips','site_num','poc','year']).date_local.nunique().unstack(fill_value=0)
idx=g.index.droplevel('year').unique()
# align both years via reindex multi-index
pocrows=[]
for (c,s,poc), sub in d.groupby(['county_fips','site_num','poc']):
 a=sub[sub.year==2023].date_local.nunique(); b=sub[sub.year==2024].date_local.nunique()
 pocrows.append((c,s,poc,a,b,sub.sample_duration.nunique(),','.join(sorted(sub.sample_duration.unique()))))
pocdf=pd.DataFrame(pocrows,columns=['county_fips','site_num','poc','n23','n24','n_dur','dur'])
pocdf['eligible']=(pocdf.n23>=274)&(pocdf.n24>=275)
print('eligible POC',pocdf.eligible.sum(),'site count',pocdf[pocdf.eligible].groupby(['county_fips','site_num']).size().shape[0])
print('site eligible vs daily coverage')
site_n=d.groupby(['county_fips','site_num','year']).date_local.nunique().unstack(fill_value=0)
site_n['pass']=(site_n[2023]>=274)&(site_n[2024]>=275)
ss=pocdf.groupby(['county_fips','site_num']).eligible.any().rename('pocpass').to_frame().join(site_n)
print(ss.groupby(['pass','pocpass']).size())
print('not site pass but poc pass',ss[(~ss['pass'])&ss.pocpass].to_string())
print('site pass but no poc pass',ss[(ss['pass'])&(~ss.pocpass)].to_string())
print('POC qualifying summary',pocdf[pocdf.eligible].to_string(index=False))