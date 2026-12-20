import os, rasterio, geopandas as gpd, pandas as pd, numpy as np
root=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(root+'/tracts_pa.gpkg'); a=pd.read_csv(root+'/acs_pa.csv',dtype={'GEOID':str})
print('Centre county',g[g.COUNTYFP=='027'][['GEOID','NAME']].shape, g[g.COUNTYFP=='027'][['GEOID','NAME']].head().to_string(index=False))
print(a[a.county.eq(27)].shape); print(a[a.county.eq(27)][['GEOID','NAME','poverty_universe_est','below_poverty_est']].head().to_string(index=False))
with rasterio.open(root+'/landcover_pa.tif') as r:
 print('CRS',r.crs,'shape',r.shape,'transform',r.transform,'nodata',r.nodata,'dtype',r.dtypes,'bounds',r.bounds)
 print('tags',r.tags()); print('band tags',r.tags(1))
 vals,c=np.unique(r.read(1),return_counts=True); print(list(zip(vals.tolist(),c.tolist()))[:40])