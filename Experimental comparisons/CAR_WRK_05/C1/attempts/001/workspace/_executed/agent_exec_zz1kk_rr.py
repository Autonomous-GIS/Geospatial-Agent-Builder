import os, pandas as pd, json, rasterio, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(D/'pm25_daily.csv',usecols=['state_fips','county_fips','site_num','poc','latitude','longitude','date_local','pm25_daily_mean','units','observation_count','sample_duration'])
print('rows',len(df),'date',df.date_local.min(),df.date_local.max(),'years',df.date_local.str[:4].value_counts().sort_index().to_dict())
x=df[(df.state_fips==53)&(df.county_fips==33)&df.date_local.str.startswith('2024')]
print('King 2024 records',len(x),'sites',x.groupby(['site_num','poc']).ngroups,'dates',x.date_local.min(),x.date_local.max(),'valid',x.pm25_daily_mean.notna().sum())
print('units',x.units.value_counts().to_dict(),'duration',x.sample_duration.value_counts().to_dict(),'poc/site combos', x.groupby(['site_num','poc']).size().to_dict())
print('coords',x.groupby(['site_num','poc'])[['latitude','longitude']].first().to_string())
print('counties keys matching',[(f['properties']['GEOID'],f['properties']['NAME']) for f in json.load(open(D/'counties.geojson'))['features'] if f['properties'].get('GEOID')=='53033'])
with rasterio.open(D/'landcover_wa.tif') as r:
 print('wa raster value overview',r.read(1,out_shape=(1,1000,1000)).min(),r.read(1,out_shape=(1,1000,1000)).max())
