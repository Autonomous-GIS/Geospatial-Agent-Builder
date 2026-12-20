import pandas as pd, pathlib, os
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'; d=pd.read_csv(p,parse_dates=['date_local']); x=d[(d.state_fips==42)&(d.date_local.dt.year==2024)].copy()
g=['state_fips','county_fips','site_num','poc','date_local']
print('duplicate key records',x.duplicated(g,keep=False).sum(),'duplicate groups',x.duplicated(g).sum())
print('unique loc',x[['state_fips','county_fips','site_num']].drop_duplicates().shape[0])
coords=x.groupby(['state_fips','county_fips','site_num']).agg(lat=('latitude','first'),lon=('longitude','first'), distinctcoord=('latitude','nunique')).reset_index()
print('same coordinates distinct site identifiers',coords.duplicated(['lat','lon'],keep=False).sum())
print('coord distinct',coords[['lat','lon']].drop_duplicates().shape[0])
# timing/details sample duration distribution group
print(x.groupby('sample_duration').pm25_daily_mean.agg(['count','min','max','mean']).round(2))
