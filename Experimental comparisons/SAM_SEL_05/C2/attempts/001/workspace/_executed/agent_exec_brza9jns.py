import os,pathlib,json,collections,numpy as np,pandas as pd,rasterio
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
# CSV subset relevant King 53/033, 2024 via chunks
chunks=[]
for c in pd.read_csv(D/'pm25_daily.csv',chunksize=400000):
 x=c[(c.state_fips==53)&(c.county_fips==33)&(c.date_local.str.startswith('2024'))]
 if len(x): chunks.append(x)
df=pd.concat(chunks,ignore_index=True) if chunks else pd.DataFrame()
print('rows',len(df),'dates',df.date_local.min(),df.date_local.max(),'sites',df.site_num.nunique(),'channels',df.groupby(['site_num','poc']).size().to_dict())
print(df.groupby(['units','sample_duration']).size())
print(df.groupby('site_num').agg(lat=('latitude','first'),lon=('longitude','first'),n=('pm25_daily_mean','size'),days=('date_local','nunique'),pocs=('poc','nunique')).to_string())
print('duplicate site-day?',df.duplicated(['site_num','date_local']).sum(),'site poc day duplicates',df.duplicated(['site_num','poc','date_local']).sum())
with rasterio.open(D/'landcover_wa.tif') as ds: print('values',np.unique(ds.read(1),return_counts=True))
with open(D/'counties.geojson') as f: gj=json.load(f)
for f in gj['features']:
 if f['properties'].get('GEOID')=='53033': print('KING',f['properties'],f['geometry']['type'])