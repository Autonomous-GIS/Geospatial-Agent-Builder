import geopandas as gpd, os, pathlib
r=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for fn in r.iterdir():
 print('\n',fn.name)
 import fiona
 print(fiona.listlayers(fn))
 for lay in fiona.listlayers(fn):
  with fiona.open(fn,layer=lay) as src:
   print(lay,len(src),src.crs,src.schema)
