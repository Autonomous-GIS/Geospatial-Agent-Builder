import fiona, os
for fn in ['tracts_az.gpkg','roads_az.gpkg']:
 p=os.path.join(os.environ['AGENT_DATA_DIR'],fn)
 print('\n',fn, fiona.listlayers(p))
 for l in fiona.listlayers(p):
  with fiona.open(p,layer=l) as s:
   print(l, len(s), s.schema, s.crs, s.bounds)