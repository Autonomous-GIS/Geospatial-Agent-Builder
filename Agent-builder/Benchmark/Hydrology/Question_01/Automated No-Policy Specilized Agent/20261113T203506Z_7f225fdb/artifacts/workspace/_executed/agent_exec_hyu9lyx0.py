import geopandas as gpd, os, rasterio, rasterio.warp
from pyproj import Transformer
D=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(D,'H02_regional.gpkg')); o=gpd.read_file(os.path.join(D,'conestoga_outlet.gpkg'))
r=rasterio.open(os.path.join(D,'H01_lancaster_dem.tif'))
print('transform bbox',rasterio.warp.transform_bounds(r.crs,'EPSG:4326',*r.bounds))
try:
 gg=g.to_crs('EPSG:26918'); oo=o.to_crs('EPSG:26918'); print('proj works',oo.geometry.iloc[0].distance(gg[gg.huc12=='020503061107'].geometry.iloc[0].boundary))
except Exception as e: print(type(e),e)
