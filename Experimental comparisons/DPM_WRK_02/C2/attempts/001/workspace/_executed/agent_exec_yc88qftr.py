import os,pathlib,hashlib,json,platform,geopandas,shapely,pyogrio,pyproj
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); base=pathlib.Path(os.environ['AGENT_DATA_DIR'])
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
for p in [base/'roads_az.gpkg',base/'tracts_az.gpkg',ws/'maricopa_roads_by_tract.gpkg',ws/'tract_road_inventory.csv',ws/'prepare_maricopa_roads.py']:
 print(p.name,p.stat().st_size,sha(p))
print('versions',platform.python_version(),geopandas.__version__,shapely.__version__,pyogrio.__version__,pyogrio.__gdal_version_string__,pyproj.__version__,pyproj.proj_version_str)
