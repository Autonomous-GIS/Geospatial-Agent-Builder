import geopandas as gpd, fiona, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
for f in root.glob('*.gpkg'):
 print('\n',f.name, fiona.listlayers(f))
 for layer in fiona.listlayers(f):
  with fiona.open(f,layer=layer) as src:
   print(layer,'count',len(src),'crs',src.crs,'schema',src.schema)
   for i,feat in enumerate(src):
    if i>=2: break
    print(' props',feat['properties'])
