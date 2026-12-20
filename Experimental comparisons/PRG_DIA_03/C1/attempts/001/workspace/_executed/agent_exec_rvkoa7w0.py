import rasterio, json, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(root/'landcover_pa.tif') as ds:
 print(ds.profile)
 print('bounds',ds.bounds,'crs',ds.crs,'nodata',ds.nodata,'block',ds.block_shapes,'overviews',ds.overviews(1))
 print('tags',ds.tags())
with open(root/'counties.geojson') as f: gj=json.load(f)
print('features',len(gj['features']))
print('properties sample',gj['features'][0]['properties'])
print('Centre matches',[(x['properties'], x['geometry']['type']) for x in gj['features'] if any('centre' in str(v).lower() for v in x['properties'].values())][:5])