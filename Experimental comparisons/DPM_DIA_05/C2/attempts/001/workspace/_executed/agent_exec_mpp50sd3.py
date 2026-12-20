import geopandas as gpd, os, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
print('gpd',gpd.__version__)
for f in [d/'roads_wa.gpkg',d/'counties.geojson']:
 print('\n',f.name)
 if f.suffix=='.gpkg':
  import fiona
  print(fiona.listlayers(f))
  for lyr in fiona.listlayers(f):
   with fiona.open(f,layer=lyr) as c: print(lyr,len(c),c.crs, c.schema)
 else:
  x=gpd.read_file(f);print(len(x),x.crs,x.columns.tolist(),x.head(2).to_dict('records'))