import os, rasterio, numpy as np, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
with rasterio.open(os.path.join(D,'landcover_wa.tif')) as r:
 a=r.read(1); vals,c=np.unique(a,return_counts=True); print('values/counts',list(zip(vals.tolist(),c.tolist()))[:100])
df=pd.read_csv(os.path.join(D,'pm25_daily.csv')); print(df.dtypes); print('dates',df.date_local.min(),df.date_local.max()); print('county-fips counts',df.groupby(['state_fips','county_fips']).size().sort_values(ascending=False).head(20).to_dict())
df['date']=pd.to_datetime(df.date_local); d=df[(df.state_fips==53)&(df.county_fips==33)&(d.date.dt.year==2024)]
print('King records',len(d),'sites',d.groupby(['site_num','poc']).size().to_dict()); print('sitecoords',d.groupby(['site_num','poc']).agg(lat=('latitude','first'),lon=('longitude','first'),ndays=('date','nunique'), n=('pm25_daily_mean','count'),min=('date','min'),max=('date','max')).to_string())