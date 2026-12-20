import os,pandas as pd,json
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); f=r/'pm25_daily.csv'
df=pd.read_csv(f)
print('rows',len(df),'date minmax',df.date_local.min(),df.date_local.max())
print('states',df.state_fips.value_counts().head(12).to_dict())
print('units',df.units.value_counts(dropna=False).to_dict())
print('duration',df.sample_duration.value_counts(dropna=False).to_dict())
print('2024 Washington rows',len(df[(df.state_fips==53)&pd.to_datetime(df.date_local).dt.year.eq(2024)]))
w=df[(df.state_fips==53)&pd.to_datetime(df.date_local).dt.year.eq(2024)].copy()
print('cols types',df.dtypes.to_dict())
print('site counts state/county/site/poc',w.groupby(['state_fips','county_fips','site_num','poc']).ngroups,'unique coordinate',w[['latitude','longitude']].drop_duplicates().shape[0])
print('county counts',w.county_fips.nunique(),'date range',w.date_local.min(),w.date_local.max())
print('unit/duration',w.units.value_counts().to_dict(),w.sample_duration.value_counts().to_dict())
print('null',w.isna().sum().to_dict())
print('duplicate key',w.duplicated(['state_fips','county_fips','site_num','poc','date_local']).sum())
print('value summary',w.pm25_daily_mean.describe(percentiles=[.01,.5,.95,.99]).to_dict())
print('sample groups',w.groupby(['county_fips','site_num','poc']).size().describe().to_dict())
print('geo count',len(json.loads((r/'counties.geojson').read_text())['features']))
