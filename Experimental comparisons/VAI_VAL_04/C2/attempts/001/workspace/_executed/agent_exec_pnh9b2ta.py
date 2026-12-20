import os,pandas as pd, geopandas as gpd,pathlib,numpy as np
r=pathlib.Path(os.environ['AGENT_DATA_DIR'])
acs=pd.read_csv(r/'acs_pa.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str})
print('acs rows',len(acs),'duplicate GEOID',acs.GEOID.duplicated().sum(),'null pop',acs.total_population_est.isna().sum(),'sum',acs.total_population_est.sum(),'county count',acs.county.nunique())
print('Allegheny rows',len(acs[acs.county=='3']),acs[acs.county=='3'][['GEOID','total_population_est']].head(),acs[acs.county=='3'].total_population_est.sum())
df=pd.read_csv(r/'pm25_daily.csv',parse_dates=['date_local'])
print('records',len(df),'date range',df.date_local.min(),df.date_local.max(),'states',df.state_fips.unique()[:20], 'units',df.units.value_counts().head().to_dict(),'durations',df.sample_duration.value_counts().to_dict())
d=df[(df.state_fips==42)&(df.date_local.dt.year==2024)]
print('PA 2024 rows',len(d),'sites keys',d[['state_fips','county_fips','site_num']].drop_duplicates().shape[0], 'poc keys',d[['state_fips','county_fips','site_num','poc']].drop_duplicates().shape[0])
print(d.pm25_daily_mean.describe(percentiles=[.01,.5,.99])); print('null',d.pm25_daily_mean.isna().sum(),'negative',(d.pm25_daily_mean<0).sum())
print(d[['state_fips','county_fips','site_num','latitude','longitude']].drop_duplicates().head())
