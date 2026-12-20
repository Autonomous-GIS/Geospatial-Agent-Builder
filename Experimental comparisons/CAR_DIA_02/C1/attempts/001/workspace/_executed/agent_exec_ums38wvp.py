import geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']
for f in ['tracts_az.gpkg','roads_az.gpkg']:
 path=os.path.join(p,f)
 import fiona
 print('\nFILE',f,'layers',fiona.listlayers(path))
 for lyr in fiona.listlayers(path):
  with fiona.open(path,layer=lyr) as src:
   print('schema',src.schema,'crs',src.crs,'n',len(src))
   print('first properties', next(iter(src))['properties'])