import geopandas as gpd, fiona, os
p=os.environ['AGENT_DATA_DIR']
for f in ['tracts_az.gpkg','roads_az.gpkg']:
 path=os.path.join(p,f)
 print('\n',f, fiona.listlayers(path))
 for lyr in fiona.listlayers(path):
  with fiona.open(path,layer=lyr) as c:
   print(lyr,len(c),c.schema,c.crs)
   for x in list(c)[:2]: print(dict(x['properties']))