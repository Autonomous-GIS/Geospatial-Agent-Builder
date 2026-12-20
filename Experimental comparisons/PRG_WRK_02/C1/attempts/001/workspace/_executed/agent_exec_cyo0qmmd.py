import rasterio, json, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
for f in ['elevation_tx.tif','landcover_tx.tif']:
 with rasterio.open(root/f) as d:
  print(f,'crs',d.crs,'size',d.width,d.height,'count',d.count,'dtype',d.dtypes,'nodata',d.nodata,'bounds',d.bounds,'res',d.res,'transform',d.transform,'block',d.block_shapes,'scale',d.scales,'offset',d.offsets,'tags',d.tags())
with open(root/'counties.geojson') as f: j=json.load(f)
print('geojson keys',j.keys(),'features',len(j['features']))
for x in j['features'][:3]: print(x.get('properties'))