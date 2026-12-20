import geopandas as gpd, fiona, pathlib, os, json, importlib.metadata as md
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for f in root.glob('*.gpkg'):
 print('\n',f.name, fiona.listlayers(f))
 for layer in fiona.listlayers(f):
  with fiona.open(f,layer=layer) as src:
   print(layer,len(src),src.crs,src.schema)
print({x:(md.version(x) if x in [d.metadata['Name'] for d in md.distributions()] else 'NA') for x in ['geopandas','pandas','shapely','pyogrio','matplotlib']})