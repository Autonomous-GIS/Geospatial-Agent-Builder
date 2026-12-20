import os, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
p=pd.read_csv(r/'pm25_daily.csv',parse_dates=['date_local'])
a=pd.read_csv(r/'acs_fl.csv')
print('PM rows',len(p),'states',p.state_fips.value_counts().head(20).to_dict(),'date',p.date_local.min(),p.date_local.max(),'units',p.units.value_counts().to_dict(),'dur',p.sample_duration.value_counts().to_dict())
print('state12 rows',len(p[p.state_fips==12]), 'unique counties',p.loc[p.state_fips==12,'county_fips'].nunique(), 'site+poc',p[p.state_fips==12].groupby(['county_fips','site_num','poc']).ngroups)
print('ACS state',a.state.value_counts().to_dict(),'rows',len(a),'counties',a[a.state==12].county.nunique(),'GEOID unique',a.GEOID.nunique(),'tract dup',a.GEOID.duplicated().sum())
print('PM nulls',p.isna().sum().to_dict(), 'PM values describe',p.pm25_daily_mean.describe(percentiles=[.01,.5,.95,.99]).to_dict(), 'negative', (p.pm25_daily_mean<0).sum())
fl=p[p.state_fips==12]
print('FL PM by year',fl.date_local.dt.year.value_counts().sort_index().to_dict())
print('FL missing counties list',sorted(set(range(1,68))-set(fl.county_fips.unique())))
print('ACS names sample',a[a.state==12].NAME.head(3).tolist())
print('ACS sums',a[a.state==12][['total_population_est','poverty_universe_est','below_poverty_est']].sum().to_dict())
print('poverty rates aggregate',a[a.state==12].below_poverty_est.sum()/a[a.state==12].poverty_universe_est.sum())
print('ACS tract dates/vintage absent columns',a.columns.tolist())
print('county geo props',gpd.read_file(r/'counties.geojson').groupby('STATEFP').size().sort_values(ascending=False).head())
