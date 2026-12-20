import geopandas as gpd, fiona, os, pathlib, json
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
r=D/'roads_pa.gpkg'; c=D/'counties.geojson'
print('versions',gpd.__version__)
print('layers',fiona.listlayers(r))
for layer in fiona.listlayers(r):
 with fiona.open(r,layer=layer) as src:
  print('roads layer',layer,'count',len(src),'crs',src.crs,'bounds',src.bounds,'schema',src.schema)
with fiona.open(c) as src:
 print('county count',len(src),'crs',src.crs,'bounds',src.bounds,'schema',src.schema)
 print('sample props',next(iter(src))['properties'])