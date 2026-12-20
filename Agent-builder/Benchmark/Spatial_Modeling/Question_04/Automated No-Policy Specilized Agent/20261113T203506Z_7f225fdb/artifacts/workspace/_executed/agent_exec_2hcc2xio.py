import os, geopandas as gpd, fiona
D=os.environ['AGENT_DATA_DIR']
for fn in os.listdir(D):
 p=os.path.join(D,fn)
 print('\n',fn, fiona.listlayers(p))
 for layer in fiona.listlayers(p):
  g=gpd.read_file(p,layer=layer)
  print(layer, len(g),g.geom_type.value_counts().to_dict(),g.crs, g.total_bounds)
  print(g.drop(columns='geometry').dtypes)
  print(g.drop(columns='geometry').head(3).to_string(index=False))