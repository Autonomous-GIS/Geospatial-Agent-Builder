import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); df=pd.read_csv(p)
pa=df[df.state_fips.eq(42)].copy()
print('PA',pa.shape, 'counties',pa.county_fips.nunique(),'sites',pa[['state_fips','county_fips','site_num']].drop_duplicates().shape[0], 'date range',pa.date_local.min(),pa.date_local.max())
print('full row duplicate',pa.duplicated(keep=False).sum())
key=['state_fips','county_fips','site_num','poc','date_local']
print('source key duplicated rows/groups',pa.duplicated(key,keep=False).sum(),pa.groupby(key).size().value_counts().sort_index().to_dict())
site_day=['state_fips','county_fips','site_num','date_local']
print('site-day duplicate rows/groups',pa.duplicated(site_day,keep=False).sum(),pa.groupby(site_day).size().value_counts().sort_index().to_dict())
print('POCs',pa.poc.value_counts().sort_index().to_dict())
print('units',pa.units.value_counts().to_dict(),'duration',pa.sample_duration.value_counts().to_dict())
print('dates count',pa.date_local.nunique())
# duplicate source keys list with actual varying attrs
x=pa[pa.duplicated(key,keep=False)].sort_values(key)
print(x.head(30).to_string(index=False))