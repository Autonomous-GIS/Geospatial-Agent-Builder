import geopandas as gpd, os, json
base=os.environ['AGENT_DATA_DIR']
for fn in os.listdir(base):
 p=os.path.join(base,fn)
 print('\n',fn)
 import fiona
 print(fiona.listlayers(p))
 for layer in fiona.listlayers(p):
  g=gpd.read_file(p,layer=layer)
  print(layer, len(g), g.crs, g.geom_type.value_counts().to_dict(), list(g.columns))
  print(g.head(2).to_string())