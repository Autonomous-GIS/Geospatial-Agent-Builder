import rasterio, json, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
for name in ['elevation_fl.tif','landcover_fl.tif']:
 with rasterio.open(root/name) as ds:
  print(name, 'crs',ds.crs,'transform',ds.transform,'size',ds.width,ds.height,'bounds',ds.bounds,'count',ds.count,'dtype',ds.dtypes,'nodata',ds.nodata,'res',ds.res,'descriptions',ds.descriptions,'tags',ds.tags())
with open(root/'counties.geojson') as f: g=json.load(f)
print('geojson',g.keys(),len(g['features']))
print(g['features'][0].keys(),g['features'][0]['properties'])