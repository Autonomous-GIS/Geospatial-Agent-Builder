import os, json
for f in ['counties.geojson','roads_wa.gpkg']:
 p=os.path.join(os.environ['AGENT_DATA_DIR'],f); print(f,os.path.getsize(p))
try:
 import geopandas as gpd
 for f in ['counties.geojson','roads_wa.gpkg']:
  p=os.path.join(os.environ['AGENT_DATA_DIR'],f)
  x=gpd.read_file(p); print('\n',f,x.shape,x.crs,list(x.columns)); print(x.head(3).drop(columns='geometry',errors='ignore').to_string())
  print('geom',x.geometry.geom_type.value_counts().to_dict(),'bounds',x.total_bounds)
except Exception as e: print(type(e),e)