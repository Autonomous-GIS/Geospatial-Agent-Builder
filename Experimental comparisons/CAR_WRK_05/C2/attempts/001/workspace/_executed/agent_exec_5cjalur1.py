import os, pandas as pd, geopandas as gpd, rasterio, numpy as np
D=os.environ['AGENT_DATA_DIR']; f=os.path.join(D,'pm25_daily.csv')
d=pd.read_csv(f); print('rows',len(d),'date',d.date_local.min(),d.date_local.max(),'years',d.date_local.str[:4].value_counts().sort_index().to_dict())
print('units',d.units.value_counts().to_dict(),'durations',d.sample_duration.value_counts().to_dict())
print('county fips states',d[['state_fips','county_fips']].drop_duplicates().shape)
d24=d[d.date_local.str.startswith('2024')].copy(); print('2024 rows',len(d24),'unique sites',d24[['state_fips','county_fips','site_num','latitude','longitude']].drop_duplicates().shape[0]); print('WA records',len(d24[(d24.state_fips==53)]))
s=d24[d24.state_fips==53].groupby(['county_fips','site_num','latitude','longitude']).agg(rows=('pm25_daily_mean','size'),valid=('pm25_daily_mean','count'),avg=('pm25_daily_mean','mean'),min=('pm25_daily_mean','min'),max=('pm25_daily_mean','max')).reset_index(); print(s.to_string(index=False))
g=gpd.read_file(os.path.join(D,'counties.geojson')); print(g[g.NAME.str.lower().eq('king')][['GEOID','STATEFP','COUNTYFP','NAME']].to_string(index=False))
with rasterio.open(os.path.join(D,'landcover_wa.tif')) as r:
 print('raster',r.crs,r.bounds,r.width,r.height,r.count,r.dtypes,r.nodata,r.transform)
 print('dataset tags',r.tags()); print('band tags',r.tags(1)); a=r.read(1); vals,c=np.unique(a,return_counts=True); print('values',list(zip(vals.tolist(),c.tolist()))[:100])