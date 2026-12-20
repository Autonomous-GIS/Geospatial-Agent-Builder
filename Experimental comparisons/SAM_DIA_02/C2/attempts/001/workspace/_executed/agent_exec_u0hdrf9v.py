import os, pathlib, pandas as pd, json, numpy as np
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); f=root/'pm25_daily.csv'
df=pd.read_csv(f)
print('rows',len(df),'states',df.state_fips.nunique(),'dates',df.date_local.min(),df.date_local.max())
pa=df[df.state_fips.eq(42)].copy()
print('PA rows',len(pa),'sites',pa[['state_fips','county_fips','site_num']].drop_duplicates().shape[0], 'POCs',pa.poc.nunique())
print('date years',pd.to_datetime(pa.date_local).dt.year.value_counts().sort_index().to_dict())
print('units',pa.units.value_counts(dropna=False).to_dict(), 'duration',pa.sample_duration.value_counts(dropna=False).to_dict())
print('nulls',pa.isna().sum().to_dict())
print('coordinate/site metadata variant counts')
print(pa.groupby(['county_fips','site_num']).agg(rows=('date_local','size'),pocs=('poc','nunique'),lat_n=('latitude','nunique'),lon_n=('longitude','nunique'),start=('date_local','min'),end=('date_local','max')).to_string())
print('\nyear POC rows/site')
pa['year']=pd.to_datetime(pa.date_local).dt.year
print(pa.groupby(['county_fips','site_num','poc','year']).size().unstack('year',fill_value=0).to_string())
