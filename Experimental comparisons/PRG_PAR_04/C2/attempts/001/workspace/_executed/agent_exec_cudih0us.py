import os, json, rasterio, pathlib, importlib.metadata as md
from rasterio.enums import Resampling
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(D/'elevation_pa.tif') as s:
 print('raster',s.crs,s.width,s.height,s.count,s.dtypes,s.nodata,s.bounds,s.transform)
 print('res',s.res,'units',s.units,'scales',s.scales,'offsets',s.offsets,'mask flags',s.mask_flag_enums)
 print('tags',s.tags())
 print('block',s.block_shapes)
# geojson overview
j=json.load(open(D/'counties.geojson'))
print(j.keys(), len(j['features']), 'crs',j.get('crs'))
for f in j['features']:
 p=f['properties']; print(p)
 if str(p).lower().find('centre')>=0: print('GEOM',f['geometry']['type'])
print('rasterio',rasterio.__version__,'GDAL',rasterio.__gdal_version__)
