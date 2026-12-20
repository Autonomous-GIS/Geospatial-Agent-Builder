import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
d=pd.read_csv(p)
print('rows',len(d),'date range',d.date_local.min(),d.date_local.max(),'units',d.units.value_counts().head(12).to_dict(),'duration',d.sample_duration.value_counts().head(12).to_dict())
wa=d[(d.state_fips==53)&(d.county_fips==33)]
print('King rows',len(wa),'date range',wa.date_local.min(),wa.date_local.max())
print('site pocs',wa.groupby(['site_num','poc']).size().to_string())
print('site coords',wa.groupby(['site_num']).agg(n=('date_local','size'),lat=('latitude','median'),lon=('longitude','median'),pocs=('poc','nunique'),min_date=('date_local','min'),max_date=('date_local','max'),dur=('sample_duration','nunique'),units=('units','nunique')).to_string())
print('date duplicate keys',wa.duplicated(['state_fips','county_fips','site_num','poc','date_local']).sum())
