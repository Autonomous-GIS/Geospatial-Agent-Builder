import os, rasterio, geopandas as gpd, numpy as np
from rasterio.warp import transform_bounds
D=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(D,'counties.geojson')); c=g[(g.NAME.str.casefold()=='centre') & (g.STATEFP.astype(str)=='42')]; print('matches',len(c)); print(c[['NAME','GEOID']].to_string(index=False)); print('bounds',c.to_crs(5070).total_bounds)
for n in ['elevation_pa.tif','landcover_pa.tif']:
 with rasterio.open(os.path.join(D,n)) as d:
  print(n,'crs',d.crs,'bounds',d.bounds)
  a=d.read(1,out_shape=(min(1000,d.height),min(1000,d.width)),masked=True)
  print('sample valid',a.count(),'minmax',a.min(),a.max(),'unique',np.unique(a.compressed())[:30] if 'land' in n else '')