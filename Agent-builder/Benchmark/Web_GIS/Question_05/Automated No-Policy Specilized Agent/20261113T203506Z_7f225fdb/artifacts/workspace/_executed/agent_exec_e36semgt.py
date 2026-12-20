import geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']
for fn in os.listdir(D):
 p=os.path.join(D,fn)
 print('\n',fn)
 try:
  import fiona
  print('layers',fiona.listlayers(p))
  for layer in fiona.listlayers(p):
   g=gpd.read_file(p,layer=layer)
   print(layer, len(g),g.crs, g.geom_type.value_counts().to_dict(), list(g.columns))
   print(g.head(2).to_string(index=False))
 except Exception as e: print(type(e),e)