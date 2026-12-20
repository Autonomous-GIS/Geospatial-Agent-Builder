import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p)
d['year']=pd.to_datetime(d.date_local).dt.year
print('shape',d.shape,'years',d.year.value_counts().sort_index().to_dict())
print('states',d.state_fips.value_counts().head(10).to_dict())
f=d[(d.state_fips==12)&d.year.isin([2023,2024])]
print('Florida rows',len(f)); print('units',f.units.value_counts().to_dict()); print('dur',f.sample_duration.value_counts().to_dict()); print('missing',f.isna().sum().to_dict());
print('dates',f.date_local.min(),f.date_local.max(), 'sites',f[['county_fips','site_num']].drop_duplicates().shape[0], 'pocs',f.poc.nunique());
print('site year count',f.groupby(['year','county_fips','site_num']).size().groupby('year').agg(['count','min','max','median']).to_dict()); print(f.pm25_daily_mean.describe(percentiles=[.5,.9,.95,.99]))
print('county fips',sorted(f.county_fips.unique()))