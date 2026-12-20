import geopandas as gpd, os
root=os.environ['AGENT_DATA_DIR']
for f in os.listdir(root):
 p=os.path.join(root,f)
 print('\n',f,os.path.getsize(p))
 if f.endswith('.gpkg'):
  import fiona
  print(fiona.listlayers(p))
  for lyr in fiona.listlayers(p):
   with fiona.open(p,layer=lyr) as x: print(lyr,len(x),x.schema,x.crs)
