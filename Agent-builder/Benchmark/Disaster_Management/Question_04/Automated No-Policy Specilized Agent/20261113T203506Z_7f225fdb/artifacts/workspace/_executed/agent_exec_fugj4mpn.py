import geopandas as gpd, os, pandas as pd
base=os.environ['AGENT_DATA_DIR']
for f in os.listdir(base):
 p=os.path.join(base,f)
 print('\nFILE',f)
 if f.endswith('.gpkg'):
  import fiona
  print('layers', fiona.listlayers(p))
  for layer in fiona.listlayers(p):
   g=gpd.read_file(p,layer=layer)
   print(layer, len(g),g.crs, g.geom_type.value_counts().to_dict(),g.columns.tolist())
   print(g.head(3).to_string())
 else:
  print(pd.read_csv(p).to_string())