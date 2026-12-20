import pandas as pd, pathlib, os
f=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv',dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str})
f['date_local']=pd.to_datetime(f.date_local)
y=f[(f.state_fips=='42')&(f.date_local.dt.year==2024)]
print('duration rows:');print(y.sample_duration.value_counts().to_string())
print('\nby duration sites/POCs/site-date:')
for d,g in y.groupby('sample_duration'):
 print(d,'rows',len(g),'sites',g.site_num.nunique(),'sitepoc',g[['site_num','poc']].drop_duplicates().shape[0],'site_dates',g[['site_num','date_local']].drop_duplicates().shape[0], 'dates',g.date_local.min(),g.date_local.max(),'values',g.pm25_daily_mean.min(),g.pm25_daily_mean.max())
print('\nsite POC counts')
print(y.groupby('site_num').poc.nunique().sort_values(ascending=False).to_string())
print('\nsite metadata consistency')
site=['state_fips','county_fips','site_num']
print(y.groupby(site).agg(rows=('poc','size'),pocs=('poc','nunique'),latn=('latitude','nunique'),lonn=('longitude','nunique'),county=('county_fips','nunique'),durations=('sample_duration','nunique')).to_string())
print('\nwithin site POC-date multiplicities >1')
print(y.groupby(site+['poc','date_local']).size().value_counts().sort_index().to_dict())
print('site date multiple POC rows', (y.groupby(site+['date_local']).size()>1).sum())
print('site-date-duration hourly mix etc')
