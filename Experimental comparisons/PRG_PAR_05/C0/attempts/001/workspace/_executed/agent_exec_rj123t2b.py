import os, geopandas as gpd, rasterio, numpy as np
from rasterio.warp import transform_bounds
from shapely.geometry import box
D=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(D+'/tracts_wa.gpkg')
k=g[(g.STATEFP=='53')&(g.COUNTYFP=='033')]
print('King tracts',len(k),'ALAND km2',k.ALAND.sum()/1e6,'invalid',(~k.geometry.is_valid).sum())
with rasterio.open(D+'/landcover_wa.tif') as r:
 kk=k.to_crs(r.crs)
 print('extent tract',kk.total_bounds,'raster',r.bounds)
 # check area overlap coverage via bounds
 print('tracts beyond bounds',sum((geom.bounds[0]<r.bounds.left or geom.bounds[1]<r.bounds.bottom or geom.bounds[2]>r.bounds.right or geom.bounds[3]>r.bounds.top) for geom in kk.geometry))