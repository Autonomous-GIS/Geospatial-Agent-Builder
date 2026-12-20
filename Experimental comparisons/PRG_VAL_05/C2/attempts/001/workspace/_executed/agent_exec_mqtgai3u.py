import os, json, geopandas as gpd, fiona
from pathlib import Path
inp=Path(os.environ['AGENT_DATA_DIR'])
print('gpd',gpd.__version__)
print('roads layers', fiona.listlayers(inp/'roads_wa.gpkg'))
for f in [inp/'counties.geojson',inp/'roads_wa.gpkg']:
 print('\n',f.name)
 try:
  if f.suffix=='.gpkg':
   for lyr in fiona.listlayers(f):
    with fiona.open(f,layer=lyr) as src:
     print(lyr,src.schema,src.crs, len(src))
     print('sample', next(iter(src)) if len(src) else None)
  else:
   with fiona.open(f) as src:
    print(src.schema, src.crs, len(src));print(next(iter(src)))
 except Exception as e: print(type(e),e)