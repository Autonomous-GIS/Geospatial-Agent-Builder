import pandas as pd, os
f=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(f); p=d[d.state_fips.eq(42)].copy();
print(p.groupby(['sample_duration','observation_count']).size().sort_values(ascending=False).head(15))
# per record date/site/POC duration overlap counts
print('site-day rows',p.groupby(['county_fips','site_num','date_local']).size().describe().to_dict())
print('site-day duration patterns')
pat=p.groupby(['county_fips','site_num','date_local']).sample_duration.agg(lambda x: '+'.join(sorted(x))).value_counts()
print(pat.head(20).to_string())
print('POC duration cross')
print(pd.crosstab(p.poc,p.sample_duration).to_string())
# uniqueness under duration
print('dup date/site/poc/dur', p.duplicated(['county_fips','site_num','poc','date_local','sample_duration']).sum())
# coverage distinct site/year and annual days
p['year']=pd.to_datetime(p.date_local).dt.year
print('site/year rows and days',p.groupby(['county_fips','site_num','year']).date_local.nunique().describe())
print('site/year num sites',p.groupby('year').apply(lambda x:x.groupby(['county_fips','site_num']).ngroups).to_dict())
