import geopandas as gpd, os
from pathlib import Path
for f in Path(os.environ['AGENT_DATA_DIR']).glob('*.gpkg'):
 print('\n',f.name)
 import fiona
 print(fiona.listlayers(f))
 for layer in fiona.listlayers(f):
  with fiona.open(f,layer=layer) as c: print(layer,len(c),c.schema,c.crs)
