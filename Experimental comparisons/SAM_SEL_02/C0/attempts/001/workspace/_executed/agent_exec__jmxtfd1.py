import geopandas as gpd, pandas as pd, os
base=os.environ['AGENT_DATA_DIR']
for file in ['tracts_pa.gpkg','roads_pa.gpkg']:
 p=os.path.join(base,file)
 import fiona
 print('\n',file, fiona.listlayers(p))
 for lyr in fiona.listlayers(p):
  with fiona.open(p,layer=lyr) as c:
   print('layer',lyr,'count',len(c),'crs',c.crs,'schema',c.schema)
   print('sample props',next(iter(c))['properties'])