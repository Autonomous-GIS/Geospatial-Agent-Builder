import rasterio, json, os, importlib.util
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
r=p/'landcover_pa.tif'
with rasterio.open(r) as ds:
 print('rasterio',rasterio.__version__,'gdal',rasterio.__gdal_version__)
 print('driver',ds.driver,'shape',ds.height,ds.width,'bands',ds.count,'dtype',ds.dtypes,'crs',ds.crs,'transform',ds.transform,'bounds',ds.bounds,'nodata',ds.nodatavals,'units',ds.units,'scales',ds.scales,'offsets',ds.offsets,'block',ds.block_shapes,'maskflags',ds.mask_flag_enums)
 print('tags',ds.tags())
 with ds.open if False else open(p/'counties.geojson') as f: g=json.load(f)
print(g['type'],len(g['features']))
for feat in g['features'][:3]: print(feat['properties'])
print('county matches')
for feat in g['features']:
 pr=feat['properties']
 if any('Centre' in str(v) for v in pr.values()): print(pr)
