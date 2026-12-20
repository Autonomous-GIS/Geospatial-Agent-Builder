import pandas as pd, pathlib, os
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(p,dtype={'state_fips':'string','county_fips':'string','site_num':'string','poc':'string'})
print('rows',len(df),'states',df.state_fips.nunique(),'years',df.date_local.str[:4].value_counts().head().to_dict())
pa=df[(df.state_fips=='42') & df.date_local.str.startswith('2024')].copy()
print('pa2024',len(pa),'counties',pa.county_fips.nunique(),'site tuples',pa[['state_fips','county_fips','site_num']].drop_duplicates().shape[0], 'channels',pa[['state_fips','county_fips','site_num','poc']].drop_duplicates().shape[0])
print(pa.dtypes)
print(pa.isna().sum().to_dict())
print('duplicate full rows',pa.duplicated().sum(),'obs key dups',pa.duplicated(['state_fips','county_fips','site_num','poc','date_local']).sum())
print('site info')
s=pa.groupby(['state_fips','county_fips','site_num'],dropna=False).agg(rows=('date_local','size'),pocs=('poc','nunique'),lat=('latitude','nunique'),lon=('longitude','nunique'),dates=('date_local','nunique')).reset_index()
print(s.to_string(index=False))
