import os, geopandas as gpd, rasterio
from rasterio.warp import transform_bounds
base=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(base,'tracts_az.gpkg'))
g=g[(g.STATEFP=='04')&(g.COUNTYFP=='005')].to_crs(5070)
print('tracts',len(g),'bounds',g.total_bounds,'valid',g.geometry.is_valid.all(),'geomarea km2',g.geometry.area.sum()/1e6)
with rasterio.open(os.path.join(base,'landcover_az.tif')) as r:
 print('tif bounds',r.bounds)
