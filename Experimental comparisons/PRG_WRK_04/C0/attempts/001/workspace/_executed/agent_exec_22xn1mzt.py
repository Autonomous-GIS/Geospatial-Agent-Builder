import os, rasterio, json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(p/'landcover_pa.tif') as ds:
 print(ds.profile)
 print('bounds',ds.bounds,'crs',ds.crs,'nodata',ds.nodata,'unique sample?')
 print('tags',ds.tags())
 print('band tags',ds.tags(1))
with open(p/'counties.geojson') as f: d=json.load(f)
print('features',len(d['features']))
for x in d['features'][:2]: print(x['properties'])