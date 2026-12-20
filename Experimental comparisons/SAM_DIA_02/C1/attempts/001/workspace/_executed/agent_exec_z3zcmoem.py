import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p,dtype=str); d=d[d.state_fips.str.zfill(2)=='42'].copy(); d['date']=pd.to_datetime(d.date_local); d['year']=d.date.dt.year
q=d[d.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])]
g=q.groupby(['county_fips','site_num','poc','sample_duration','year']).date_local.nunique().unstack(fill_value=0)
print('POC duration-year groups',len(g),'both years count distributions')
# duration group both-years with >=?
for dur,sub in g.groupby(level=3):
 x=sub.copy()
 print(dur,'poc-segments',len(x),'values years',x.groupby(level=4).size().to_dict())
 # flatten annual counts
 print(' both yr >= threshold count:',sum((x.get(2023,0)>=274)&(x.get(2024,0)>=275)))
# Site-level daily coverage and quarter minima
q['q']=q.date.dt.quarter
siteyr=q.groupby(['county_fips','site_num','year']).date.dt.date.nunique().unstack(fill_value=0)
print('site-year available',siteyr.shape, 'qualify 75%:', ((siteyr[2023]>=274)&(siteyr[2024]>=275)).sum())
siteyr['qual']= (siteyr[2023]>=274)&(siteyr[2024]>=275)
print('not qualify',siteyr[~siteyr.qual].to_string())
# quarter day coverage per site-year aggregation
z=q.groupby(['county_fips','site_num','year','q']).date_local.nunique().unstack(fill_value=0)
print('by quarter median mins')
print(z.groupby(level='year').agg(['min','median','max']).to_string())