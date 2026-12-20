import geopandas as gpd, os, json
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 if f.endswith('.gpkg'):
  p=os.path.join(D,f)
  print('\n',f, gpd.list_layers(p))
  for lyr in gpd.list_layers(p).name:
   g=gpd.read_file(p,layer=lyr)
   print(lyr, len(g), g.crs, g.geom_type.value_counts().to_dict(),list(g.columns))
   print(g.drop(columns='geometry').head(3).to_string(index=False))
print('\nMETA',open(os.path.join(D,'nta_population_brooklyn.gpkg.metadata.json')).read())