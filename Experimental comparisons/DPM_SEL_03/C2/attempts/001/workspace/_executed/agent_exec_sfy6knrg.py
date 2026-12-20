import geopandas as gpd, fiona, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
print('gpd',gpd.__version__)
print('gpkg layers',fiona.listlayers(root/'roads_pa.gpkg'))
for lyr in fiona.listlayers(root/'roads_pa.gpkg'):
 with fiona.open(root/'roads_pa.gpkg',layer=lyr) as s:
  print('layer',lyr,'count',len(s),'crs',s.crs,'schema',s.schema)
with fiona.open(root/'counties.geojson') as s:
 print('counties',len(s),'crs',s.crs,'schema',s.schema)
 print('first',next(iter(s))['properties'])