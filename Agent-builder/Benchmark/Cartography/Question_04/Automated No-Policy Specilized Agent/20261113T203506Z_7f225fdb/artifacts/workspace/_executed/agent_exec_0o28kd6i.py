import os, json
import fiona
D=os.environ['AGENT_DATA_DIR']
for fn in ['nta_population_brooklyn.gpkg','neighborhood_map_a.gpkg','neighborhood_map_b.gpkg']:
 p=os.path.join(D,fn)
 print('\n',fn, fiona.listlayers(p))
 for ly in fiona.listlayers(p):
  with fiona.open(p,layer=ly) as src:
   print('layer',ly,'n',len(src),'crs',src.crs,'schema',src.schema)
   print('sample props',dict(next(iter(src))['properties']))