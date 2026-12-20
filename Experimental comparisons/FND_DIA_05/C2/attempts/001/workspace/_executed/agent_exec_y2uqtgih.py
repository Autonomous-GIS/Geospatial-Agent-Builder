import os,pathlib,pandas as pd,json
f=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'; d=pd.read_csv(f)
print('rows',len(d),'date',d.date_local.min(),d.date_local.max(),'states',d.state_fips.nunique(),'units',d.units.value_counts().to_dict(),'dur',d.sample_duration.value_counts().to_dict())
wa=d[d.state_fips==53].copy(); print('WA rows',len(wa),'counties',wa.county_fips.nunique(),'date',wa.date_local.min(),wa.date_local.max())
y=wa[wa.date_local.str.startswith('2024')]; print('WA 24 rows',len(y),'counties',y.county_fips.nunique(),'sites',y.site_num.nunique(),'site-poc',y.groupby(['county_fips','site_num','poc']).ngroups)
print('obs count',y.observation_count.describe(percentiles=[.1,.5,.9]).to_dict())
print('pocs',y.poc.value_counts().to_dict())
print('dur',y.sample_duration.value_counts().to_dict())
print('county keys',sorted(y.county_fips.unique().tolist()))
