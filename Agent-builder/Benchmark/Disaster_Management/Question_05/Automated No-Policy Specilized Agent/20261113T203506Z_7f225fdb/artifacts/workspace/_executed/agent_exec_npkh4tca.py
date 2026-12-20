import fiona, os
for fn in os.listdir(os.environ['AGENT_DATA_DIR']):
 p=os.path.join(os.environ['AGENT_DATA_DIR'],fn)
 print('\n',fn, fiona.listlayers(p))
 for lyr in fiona.listlayers(p):
  with fiona.open(p,layer=lyr) as src:
   print(lyr, 'n',len(src),'crs',src.crs,'bounds',src.bounds,'schema',src.schema)
   print('meta',src.meta)