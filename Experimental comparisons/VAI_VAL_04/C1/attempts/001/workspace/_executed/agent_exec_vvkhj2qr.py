import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p)
d['date_local']=pd.to_datetime(d.date_local,errors='coerce')
print(d.date_local.min(),d.date_local.max()); print(d.state_fips.value_counts().head(10)); x=d[(d.state_fips==42)&(d.date_local.dt.year==2024)]
print('PA 2024',x.shape,'nonmissing',x.pm25_daily_mean.notna().sum(),'sites',x[['state_fips','county_fips','site_num']].drop_duplicates().shape[0], 'sitepoc',x[['county_fips','site_num','poc']].drop_duplicates().shape[0]); print(x.sample(min(5,len(x))).to_string(index=False));
print('units',x.units.value_counts().to_dict(),'dur',x.sample_duration.value_counts().to_dict()); print('county nums',sorted(x.county_fips.unique()));