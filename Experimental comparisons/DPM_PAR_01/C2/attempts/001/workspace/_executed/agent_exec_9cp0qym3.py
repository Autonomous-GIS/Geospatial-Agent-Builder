import os,pandas as pd
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'));D=D[(D.state_fips==42)&D.date_local.str[:4].isin(['2023','2024'])]
for dur in ['24-HR BLK AVG','1 HOUR','24 HOUR']:
 x=D[D.sample_duration==dur]; site=x[['county_fips','site_num','latitude','longitude']].drop_duplicates(['county_fips','site_num'])
 print(dur,'sites',len(site),'counties',site.county_fips.nunique(),'centroid',site[['latitude','longitude']].mean().round(3).to_dict(),'ranges',site[['latitude','longitude']].min().to_dict(),site[['latitude','longitude']].max().to_dict())
print('county code set durations', {d: sorted(D.loc[D.sample_duration.eq(d),'county_fips'].unique().tolist()) for d in ['24-HR BLK AVG','1 HOUR','24 HOUR']})
print('coordinates site coverage compare')