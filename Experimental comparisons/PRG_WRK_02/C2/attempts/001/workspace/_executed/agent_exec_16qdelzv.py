import os, pathlib, rasterio, json
from rasterio.enums import Resampling
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for fn in ['elevation_tx.tif','landcover_tx.tif']:
 p=root/fn
 with rasterio.open(p) as d:
  print('\n',fn,'driver',d.driver,'shape',d.height,d.width,'count',d.count,'dtype',d.dtypes,'crs',d.crs,'transform',d.transform,'bounds',d.bounds,'nodata',d.nodata,'res',d.res,'block',d.block_shapes,'maskflags',d.mask_flag_enums)
  print('descriptions',d.descriptions,'units',d.units,'scales',d.scales,'offsets',d.offsets,'tags',d.tags())
  for i in range(1,d.count+1): print('band',i,'tags',d.tags(i))
with open(root/'counties.geojson') as f: g=json.load(f)
print('geojson',g.keys(),'crs',g.get('crs'),'features',len(g['features']))
for feat in g['features'][:2]: print(feat['properties'])
