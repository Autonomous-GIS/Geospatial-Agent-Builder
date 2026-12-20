import geopandas as gpd, fiona, os
p=os.environ['AGENT_DATA_DIR']
print('road layers',fiona.listlayers(os.path.join(p,'roads_pa.gpkg')))
for fn in ['roads_pa.gpkg','counties.geojson']:
 path=os.path.join(p,fn)
 print('\n',fn)
 if fn.endswith('gpkg'):
  for layer in fiona.listlayers(path):
   with fiona.open(path,layer=layer) as src: print(layer,len(src),src.crs,src.schema)
 else:
  with fiona.open(path) as src: print(len(src),src.crs,src.schema)
