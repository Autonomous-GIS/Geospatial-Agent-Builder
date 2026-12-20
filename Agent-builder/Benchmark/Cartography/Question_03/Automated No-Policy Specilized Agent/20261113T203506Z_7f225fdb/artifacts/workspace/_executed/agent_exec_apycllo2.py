import geopandas as gpd, os, json
base=os.environ['AGENT_DATA_DIR']
for f in ['nta_population_brooklyn.gpkg','park_property_area_nta.gpkg']:
 p=os.path.join(base,f)
 print('\n',f, gpd.list_layers(p))
 for l in gpd.list_layers(p).name:
  x=gpd.read_file(p,layer=l)
  print('layer',l,'shape',x.shape,'crs',x.crs,'bounds',x.total_bounds)
  print(x.dtypes.to_dict())
  print(x.head(3).drop(columns='geometry',errors='ignore').to_string(index=False))
meta=os.path.join(base,'nta_population_brooklyn.gpkg.metadata.json')
print('\nmetadata',open(meta).read()[:7000])