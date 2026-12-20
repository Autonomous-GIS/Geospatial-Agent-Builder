import os
for f in os.listdir(os.environ['AGENT_DATA_DIR']):
 p=os.path.join(os.environ['AGENT_DATA_DIR'],f);print(f,os.path.getsize(p))
mods=['geopandas','rasterio','shapely','numpy','pandas','fiona','pyproj']
for m in mods:
 try:
  x=__import__(m);print(m,getattr(x,'__version__','?'))
 except Exception as e: print(m,'NO',e)