import pandas as pd, os,json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); df=pd.read_csv(p)
x=df[(df.state_fips==42)&(df.county_fips==3)].copy(); x['date']=pd.to_datetime(x.date_local); x=x[x.date.dt.year==2024]
print('sites',sorted(x.site_num.unique()))
for site,z in x.groupby('site_num'):
 print(site,'rows',len(z),'dates',z.date.nunique(),'POCs',z.poc.nunique(),'dur',z.sample_duration.value_counts().to_dict(),'ranges',z.pm25_daily_mean.min(),z.pm25_daily_mean.mean(),z.pm25_daily_mean.max(),'dup site-date',z.duplicated(['date']).sum())
 print('  daily site dates by duration',z.groupby('sample_duration').date.nunique().to_dict(),'obs counts',z.groupby('sample_duration').observation_count.agg(['min','median','max']).to_dict('index'))
print('nulls',x.isna().sum().to_dict(),'negative',int((x.pm25_daily_mean<0).sum()),'zero',int((x.pm25_daily_mean==0).sum()))
