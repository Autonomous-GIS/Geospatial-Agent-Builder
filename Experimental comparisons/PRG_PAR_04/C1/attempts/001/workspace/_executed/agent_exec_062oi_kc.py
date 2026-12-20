import rasterio, os, json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(p/'elevation_pa.tif') as ds:
 print(ds.profile); print('bounds',ds.bounds,'res',ds.res,'crs',ds.crs,'nodata',ds.nodata,'overviews',ds.overviews(1))
print((p/'counties.geojson').stat().st_size)
with open(p/'counties.geojson') as f: d=json.load(f)
print(d.keys(),len(d['features']))
print(d['features'][0].keys(),d['features'][0].get('properties'))