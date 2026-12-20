import fiona, os, json, geopandas as gpd
root=os.environ['AGENT_DATA_DIR']
for f in ['roads_wa.gpkg','counties.geojson']:
 p=os.path.join(root,f)
 print('\n',f)
 try:
  print('layers', fiona.listlayers(p))
  for lyr in fiona.listlayers(p):
   with fiona.open(p,layer=lyr) as src:
    print('layer',lyr,'count',len(src),'crs',src.crs,'schema',src.schema)
    print('bounds',src.bounds)
    for x in list(src)[:2]: print('sample props',dict(x['properties']))
 except Exception as e: print(type(e),e)