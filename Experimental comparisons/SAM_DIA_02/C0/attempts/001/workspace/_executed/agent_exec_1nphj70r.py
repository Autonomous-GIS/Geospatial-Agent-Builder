import pandas as pd, os
f=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(f)
print(df.shape, df.dtypes.to_dict())
print('states',df.state_fips.value_counts().to_dict())
pa=df[df.state_fips==42].copy(); print('PA',pa.shape,'years',pd.to_datetime(pa.date_local).dt.year.value_counts().to_dict())
print('unique sites',pa[['county_fips','site_num']].drop_duplicates().shape, 'POCs',pa[['county_fips','site_num','poc']].drop_duplicates().shape)
print('units',pa.units.value_counts().to_dict(),'duration',pa.sample_duration.value_counts().to_dict())
