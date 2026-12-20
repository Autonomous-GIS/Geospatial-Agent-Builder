import geopandas as gpd, pandas as pd, os
r=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(r+'/counties.geojson'); c=c[c.STATEFP=='04']; roads=gpd.read_file(r+'/roads_az.gpkg',rows=2); print(len(c)); print(c[['GEOID','NAME','CENSUSAREA']].to_string(index=False));
import rasterio, numpy as np
with rasterio.open(r+'/landcover_az.tif') as ds:
 a=ds.read(1); vals,cnt=np.unique(a,return_counts=True); print(list(zip(vals,cnt))[:40],len(vals))