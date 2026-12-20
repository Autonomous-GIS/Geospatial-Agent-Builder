import pandas as pd,os,numpy as np
D=os.environ['AGENT_DATA_DIR']; ac=pd.read_csv(os.path.join(D,'acs_fl.csv'),dtype={'GEOID':str,'state':str,'county':str,'tract':str}); pm=pd.read_csv(os.path.join(D,'pm25_daily.csv'))
print('ACS',ac.shape,ac.county.nunique(),ac.GEOID.nunique(),ac[['total_population_est','poverty_universe_est','below_poverty_est']].isna().sum().to_dict())
print('ACS duplicate geoid',ac.GEOID.duplicated().sum(),'counties',sorted(ac.county.unique()))
print('sums negatives', (ac[['poverty_universe_est','below_poverty_est']]<0).sum().to_dict(),'below>univ',(ac.below_poverty_est>ac.poverty_universe_est).sum())
fl=pm[pm.state_fips.eq(12)].copy();fl['year']=pd.to_datetime(fl.date_local).dt.year
for yr,g in fl.groupby('year'):
 print('\nYEAR',yr,'records',len(g),'counties',g.county_fips.nunique(),'sites',g[['county_fips','site_num']].drop_duplicates().shape[0])
 print(g.groupby('county_fips').agg(recs=('pm25_daily_mean','size'), sites=('site_num','nunique'), dates=('date_local','nunique')).to_string())
print('dupe keys site p county date',fl.duplicated(['county_fips','site_num','date_local']).sum(),'poc duplicate exact',fl.duplicated(['county_fips','site_num','poc','date_local']).sum())
print(fl.groupby(['sample_duration','observation_count']).size().head(30).to_string())