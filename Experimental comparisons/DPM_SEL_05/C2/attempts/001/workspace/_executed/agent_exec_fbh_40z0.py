import pandas as pd, os, json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(p,dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str})
print('rows',len(df),'dates',df.date_local.min(),df.date_local.max())
pa=df[(df.state_fips=='42') & df.date_local.str.startswith('2024')].copy()
print('PA rows',len(pa),'days',pa.date_local.nunique(),'sites',pa[['state_fips','county_fips','site_num']].drop_duplicates().shape[0], 'monitors',pa[['state_fips','county_fips','site_num','poc']].drop_duplicates().shape[0])
print('counties',pa.county_fips.nunique(),sorted(pa.county_fips.unique()))
print('units',pa.units.value_counts(dropna=False).to_dict(),'dur',pa.sample_duration.value_counts(dropna=False).to_dict())
print('missings',pa.isna().sum().to_dict())
site=['state_fips','county_fips','site_num']
print('coords per site distribution',pa.groupby(site).apply(lambda x:x[['latitude','longitude']].drop_duplicates().shape[0]).value_counts().to_dict())
print('coords >1')
print(pa.groupby(site).agg(rows=('date_local','size'), coords=('latitude','nunique'), lat=('latitude','min'), lon=('longitude','min')).query('coords>1').to_string())
print('dupe monitor dates',pa.duplicated(site+['poc','date_local'],keep=False).sum())
print('site keys different counties same state/site', pa.groupby(['state_fips','site_num']).county_fips.nunique().loc[lambda x:x>1].to_dict())
print('value stats',pa.pm25_daily_mean.describe())