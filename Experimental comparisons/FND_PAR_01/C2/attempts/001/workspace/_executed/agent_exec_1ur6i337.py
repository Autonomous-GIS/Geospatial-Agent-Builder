import geopandas as gpd, pandas as pd, json, os, pathlib, importlib.metadata as md
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print('versions', {x:md.version(x) for x in ['geopandas','shapely','pyproj','pyogrio']})
for f in ['roads_tx.gpkg','counties.geojson']:
 p=root/f
 try:
  import pyogrio
  print(f, pyogrio.list_layers(p))
 except Exception as e: print('layers error',repr(e))
h=pd.read_csv(root/'hospitals.csv', nrows=5)
print('hospital cols', list(h.columns)); print(h.to_string(index=False))
print('hospital dtypes',pd.read_csv(root/'hospitals.csv', nrows=0).dtypes)
c=gpd.read_file(root/'counties.geojson')
print('county crs',c.crs,'cols',list(c.columns),'rows',len(c)); print(c.head().to_string())
