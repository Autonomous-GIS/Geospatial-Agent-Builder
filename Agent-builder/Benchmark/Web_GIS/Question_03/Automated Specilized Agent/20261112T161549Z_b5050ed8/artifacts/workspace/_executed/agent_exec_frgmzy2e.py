import fiona, os, pathlib, json
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for fn in ['nta_brooklyn.gpkg','schools_brooklyn.gpkg']:
 p=D/fn
 print('\n',fn, fiona.listlayers(p))
 for layer in fiona.listlayers(p):
  with fiona.open(p,layer=layer) as src:
   print('layer',layer,'count',len(src),'crs',src.crs,'schema',src.schema,'bounds',src.bounds)
   for f in list(src)[:2]: print(dict(f['properties']), f['geometry']['type'])