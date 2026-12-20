import os, fiona, json
b=os.environ['AGENT_DATA_DIR']
for fn in ['roads_pa.gpkg','tracts_pa.gpkg']:
 p=os.path.join(b,fn); print('\n',fn, fiona.listlayers(p))
 for lyr in fiona.listlayers(p):
  with fiona.open(p,layer=lyr) as s: print(lyr, len(s),s.crs, s.schema)
