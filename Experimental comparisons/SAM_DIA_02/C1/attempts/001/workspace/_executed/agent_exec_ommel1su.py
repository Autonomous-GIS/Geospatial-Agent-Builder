import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p,dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str})
print(df.shape)
print('state values',df.state_fips.value_counts().head(10).to_dict())
pa=df[df.state_fips.str.zfill(2)=='42'].copy()
print('PA rows',len(pa),'sites',pa[['state_fips','county_fips','site_num']].drop_duplicates().shape[0], 'pocs',pa[['county_fips','site_num','poc']].drop_duplicates().shape[0])
for col in ['units','sample_duration']:
 print(col,pa[col].value_counts(dropna=False).to_dict())
print('years',pd.to_datetime(pa.date_local,errors='coerce').dt.year.value_counts().sort_index().to_dict())
print('date minmax',pa.date_local.min(),pa.date_local.max())
print('n counties',pa.county_fips.nunique())
print('sample sites')
print(pa.groupby(['county_fips','site_num']).agg(rows=('date_local','size'),pocs=('poc','nunique'),start=('date_local','min'),end=('date_local','max')).to_string())