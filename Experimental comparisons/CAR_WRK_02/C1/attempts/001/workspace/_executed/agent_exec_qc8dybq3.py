import pandas as pd, json, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(root/'pm25_daily.csv')
print(df.shape, df.date_local.min(),df.date_local.max())
print(df.groupby(df.state_fips).size().sort_values(ascending=False).head(15))
fl=df[df.state_fips==12]
print('FL rows',fl.shape,'dates',fl.date_local.min(),fl.date_local.max(),'years',pd.to_datetime(fl.date_local).dt.year.value_counts().sort_index().to_dict())
print('units',fl.units.value_counts().to_dict(),'duration',fl.sample_duration.value_counts().to_dict())
print('sites',fl.groupby(['state_fips','county_fips','site_num','poc']).agg(lat=('latitude','first'),lon=('longitude','first'),n=('date_local','size')).reset_index().to_string(index=False))
j=json.load(open(root/'counties.geojson')); print(j.keys(),len(j['features'])); print(j['features'][0]['properties']); print(j['features'][0]['geometry']['type'])