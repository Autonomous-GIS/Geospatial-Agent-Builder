import pandas as pd, pathlib, os, json
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
d=pd.read_csv(p,parse_dates=['date_local'])
print('rows',len(d),'years',d.date_local.dt.year.value_counts().sort_index().to_dict(),'states',d.state_fips.value_counts().head(20).to_dict())
x=d[(d.state_fips==42)&(d.date_local.dt.year==2024)]
print('PA rows',len(x),'dates',x.date_local.min(),x.date_local.max(),'unique county num',x.county_fips.nunique())
print('units',x.units.value_counts().to_dict(),'durations',x.sample_duration.value_counts().to_dict(),'poc',x.poc.nunique())
print('site groups state county site',x.groupby(['state_fips','county_fips','site_num']).agg(rows=('date_local','size'),poc=('poc','nunique'),dates=('date_local','nunique'),lat=('latitude','nunique'),lon=('longitude','nunique')).to_string())
print('site identities overall',x.groupby(['state_fips','county_fips','site_num','poc']).size().shape)
print('fips county unique', sorted(x.county_fips.unique()))
print('nan values',x.isna().sum().to_dict())