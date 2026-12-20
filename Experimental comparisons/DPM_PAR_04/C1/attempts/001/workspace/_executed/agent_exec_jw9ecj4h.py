import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p); d=d[pd.to_datetime(d.date_local).dt.year.eq(2024)]
print(d[(d.state_fips==48)&(d.county_fips==453)].groupby(['site_num','poc']).agg(records=('date_local','size'),lat_min=('latitude','min'),lat_max=('latitude','max'),lon_min=('longitude','min'),lon_max=('longitude','max'),lat=('latitude','first'),lon=('longitude','first')).to_string())
for c in ['site_num','poc']:
 print(c, sorted(d[(d.state_fips==48)&(d.county_fips==453)][c].unique()))
print('county 453 distinct id coords'); print(d[(d.state_fips==48)&(d.county_fips==453)].groupby(['site_num'])[['latitude','longitude']].nunique())
print('county sites records',d[(d.state_fips==48)&(d.county_fips==453)].groupby('site_num').size().to_dict())