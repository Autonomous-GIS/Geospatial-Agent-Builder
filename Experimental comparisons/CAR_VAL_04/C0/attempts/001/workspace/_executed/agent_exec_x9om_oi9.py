import rasterio, json, os
from rasterio import open as rioopen
p=os.path.join(os.environ['AGENT_DATA_DIR'],'elevation_pa.tif')
with rioopen(p) as ds:
 print(ds.crs,ds.bounds,ds.width,ds.height,ds.count,ds.dtypes,ds.nodata,ds.res)
 print(ds.tags())
 print(ds.profile)
import geopandas as gpd
c=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'))
print(c.columns, len(c), c.crs)
print(c.head(2).to_string())
print(c[c.astype(str).apply(lambda s:s.str.contains('Centre',case=False)).any(axis=1)].to_string())